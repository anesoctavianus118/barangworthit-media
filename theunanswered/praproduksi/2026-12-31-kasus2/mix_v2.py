"""KASUS #2 mix v2: VO Neno disinkron per baris teks + foley lengkap + organ arpeggio (pacing) + musik.
python3 mix_v2.py vo_raw.wav music.wav out.wav"""
import sys, os, subprocess, wave
import numpy as np
VO, MUS, OUT = sys.argv[1:4]
SR = 44100; B = 60 / 128.0
SFX = '/home/claude/barangworthit-media/theunanswered/sfx_lib'
rng = np.random.default_rng(3)

def rd(path, sr=SR, dur=None, ss=0):
    t = '/tmp/_m.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', path, '-ac', '1', '-ar', str(sr)] + (['-t', str(dur)] if dur else []) + [t], check=True)
    w = wave.open(t); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768

mus = rd(MUS); N = len(mus); DUR = N / SR
vo16 = rd(VO, 16000)
# ---- frasa VO (deteksi diam) ----
fr = 320; e = np.array([np.sqrt(np.mean(vo16[i:i + fr] ** 2)) for i in range(0, len(vo16) - fr, fr)]); v = e > 10 ** (-35 / 20)
segs = []; i = 0
while i < len(v):
    if v[i]:
        j = i
        while j < len(v) and v[j]: j += 1
        segs.append([i * 0.02, j * 0.02]); i = j
    else: i += 1
m = [segs[0][:]]
for s in segs[1:]:
    if s[0] - m[-1][1] < 0.3: m[-1][1] = s[1]
    else: m.append(s[:])
assert len(m) == 30, len(m)
ph = [m[k] for k in range(30) if k != 14]          # buang napas (frasa 15)
# frasa → (beat_target) mengikuti baris teks di layar (TL build.py)
TGT = [0, 2, 8, 12, 12.6, 16, 24, 32, 36, 38, 40, 42, 44, 46, 48, 52, 54, 56, 60, 64, 65, 68, 69, 72, 73, 76, 80, 84, 86]
SCENE_END = [8, 8, 16, 16, 16, 24, 32, 36, 38, 40, 42, 44, 46, 48, 52, 54, 56, 60, 64, 65, 68, 69, 72, 73, 76, 80, 84, 86, 92]
assert len(ph) == len(TGT) == 29
vo = np.zeros(N, np.float32); cur = 0.0
def stretch(x, f):
    if abs(f - 1) < 0.02: return x
    t1, t2 = '/tmp/_a.wav', '/tmp/_b.wav'
    w = wave.open(t1, 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', t1, '-af', f'atempo={f:.3f}', t2], check=True)
    w = wave.open(t2); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
voxs = []
for (a, b), tb, eb in zip(ph, TGT, SCENE_END):
    seg = rd(VO, SR, dur=b - a + 0.08, ss=max(0, a - 0.04))
    t0 = max(tb * B + 0.03, cur + 0.06)
    slot = eb * B - t0
    f = min(1.35, max(1.0, (len(seg) / SR) / max(slot, 0.3)))
    seg = stretch(seg, f)
    s = int(t0 * SR); vo[s:s + len(seg)] += seg[:max(0, N - s)][:len(seg)]
    cur = t0 + len(seg) / SR; voxs.append((t0, cur)); print(round(t0 - tb * B, 2), round(f, 2), end=" | ")
print('vo selesai di', round(cur, 2), 'dari', round(92 * B, 2))

# ---- foley & transisi ----
fx = np.zeros(N, np.float32)
def at(sig, t, g=1.0):
    s = int(t * SR); e = min(N, s + len(sig))
    if 0 <= s < N: fx[s:e] += sig[:e - s] * g
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)
def whoosh(d=0.5, up=True):
    n = int(d * SR); s = rng.normal(0, 1, n).astype(np.float32); x = np.linspace(0, 1, n)
    k = (x if up else 1 - x) ** 2 * np.sin(np.pi * x)
    s = np.convolve(s, np.ones(8) / 8, 'same'); return s * k * 0.5
def horn(d=2.2, f0=72):
    n = int(d * SR); x = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f0 * k * x) / k for k in range(1, 7)) * np.minimum(1, x / 0.15) * np.minimum(1, (d - x) / 0.5)
    return s * 0.35
def thump(): n = int(0.5 * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * (50 + 60 * np.exp(-x * 20)) * x) * env(n, 0.002, 0.15)
def paper(d=0.4): n = int(d * SR); s = rng.normal(0, 1, n); s = s - np.convolve(s, np.ones(4) / 4, 'same'); return s * (rng.random(n) > 0.7) * env(n, 0.01, d / 2) * 0.4
SC = [0, 8, 16, 24, 32, 36, 40, 44, 48, 52, 56, 64, 68, 72, 76, 84, 92]
for b in SC[1:-1]: at(whoosh(0.45), b * B - 0.42, 0.8)                    # transisi tiap ganti adegan
for b in (64, 68, 72): at(thump(), (b + 1) * B, 0.9); at(whoosh(0.25, False), (b + 1) * B, 0.5)   # teori: hantaman
at(rd(f'{SFX}/statis_radio/statis_gelombang_pendek.ogg', dur=8 * B * 2), 0, 0.35)
at(horn(2.6, 68), 16 * B + 0.2, 0.9)                                        # klakson kapal di kabut
at(rd(f'{SFX}/ombak_laut/ombak_laut.ogg', dur=10), 16 * B, 0.55)
at(rd(f'{SFX}/angin_badai/angin_melolong.ogg', dur=8), 22 * B, 0.35)
at(horn(1.6, 92), 32 * B + 0.1, 0.8)                                        # kapal penolong datang
at(rd(f'{SFX}/langkah_kayu/jembatan_kayu.ogg', dur=4 * B + 0.4), 36 * B, 1.1)  # derap kaki di dek
at(rd(f'{SFX}/derit_kayu/perahu_dermaga.ogg', dur=5), 36 * B, 0.7)
at(rd(f'{SFX}/derit_kayu/tangga_derit_turun.ogg', dur=4 * B), 40 * B, 0.6)  # kemudi berderit
at(rd(f'{SFX}/lonceng/lonceng_pukul.ogg', dur=3), 44 * B, 0.45)
at(rd(f'{SFX}/api_besar/kobaran_api.ogg', dur=4 * B + 1), 48 * B, 0.8)
at(rd(f'{SFX}/api_besar/api_whoosh.ogg'), 48 * B, 0.7)
at(rd(f'{SFX}/ledakan/ledakan_1.ogg'), 52 * B, 1.2)
at(rd(f'{SFX}/ledakan/letusan_jauh.ogg'), 53.5 * B, 0.7)
at(rd(f'{SFX}/puing_runtuh/' + sorted(os.listdir(f'{SFX}/puing_runtuh'))[0], dur=3), 53 * B, 0.6)
at(paper(0.5), 56 * B + 0.1, 0.9); at(thump(), 60 * B, 1.0)                  # buku register + cap
at(rd(f'{SFX}/angin_badai/angin_vent.ogg', dur=8 * B * 2), 76 * B, 0.4)
at(rd(f'{SFX}/ombak_laut/ombak_pantai.ogg', dur=6), 84 * B, 0.4)

# ---- organ arpeggio orisinal (A minor → F → C → G), naik intensitas ke klimaks ----
x = np.arange(N) / SR
chords = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 52, 55, 60], [55, 59, 62, 67]]
org = np.zeros(N, np.float32)
step = B / 2
nsteps = int(92 * B / step)
for k in range(nsteps):
    t = k * step; ch = chords[(k // 16) % 4]; note = ch[[0, 1, 2, 3, 2, 1, 3, 2][k % 8]]
    f = 440 * 2 ** ((note - 69) / 12); n = int(step * 1.6 * SR); xx = np.arange(n) / SR
    tone = (np.sin(2 * np.pi * f * xx) + 0.5 * np.sin(4 * np.pi * f * xx) + 0.25 * np.sin(6 * np.pi * f * xx) + 0.3 * np.sin(np.pi * f * xx))
    tone *= np.minimum(1, xx / 0.01) * np.exp(-xx / (step * 1.2))
    s = int(t * SR); e = min(N, s + n); org[s:e] += tone[:e - s].astype(np.float32)
inten = np.interp(x, [0, 8 * B, 32 * B, 52 * B, 56 * B, 64 * B, 84 * B, 92 * B, DUR], [0.25, 0.35, 0.45, 0.85, 0.3, 0.7, 0.9, 0.2, 0])
org = org * inten * 0.06
# ---- mix: ducking halus musik saat VO ----
venv = np.convolve(np.abs(vo), np.ones(2205) / 2205, 'same'); duck = 1 - 0.45 * np.clip(venv / 0.03, 0, 1)
out = mus * duck * 0.85 + org * (0.6 + 0.4 * duck) + fx * 0.9 + vo * 1.25
out = np.tanh(out * 1.1) / np.tanh(1.1)
st = np.stack([out, out], 1)
w = wave.open(OUT, 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st, -1, 1) * 32000).astype(np.int16).tobytes()); w.close()
print('ok', OUT)
