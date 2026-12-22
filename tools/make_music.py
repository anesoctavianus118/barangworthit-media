"""Musik latar orisinal (lo-fi santai) + efek 'pop' di pergantian adegan.
Pakai: python3 make_music.py DURASI_DETIK out.wav [waktu_transisi,...]"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

SR = 44100
dur = float(sys.argv[1]); out = sys.argv[2]
cuts = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] else []
rng = np.random.default_rng(int(__import__("os").environ.get("SEED", 7)))
N = int(dur * SR)
t = np.arange(N) / SR
mix = np.zeros(N)
bpm = float(__import__("os").environ.get("BPM", 96)); beat = 60 / bpm; bar = 4 * beat

def note(freq, start, length, amp, harm=(1, .45, .2, .08), decay=2.2):
    i0 = int(start * SR); n = int(length * SR)
    if i0 >= N: return
    n = min(n, N - i0)
    tt = np.arange(n) / SR
    env = np.minimum(1, tt / 0.012) * np.exp(-decay * tt)
    sig = sum(a * np.sin(2 * np.pi * freq * k * tt) for k, a in enumerate(harm, start=1))
    sig *= 1 + 0.004 * np.sin(2 * np.pi * 5 * tt)  # sedikit vibrato
    mix[i0:i0 + n] += amp * env * sig

def midi(m): return 440 * 2 ** ((m - 69) / 12)

# progresi: Cmaj7 - Am7 - Fmaj7 - G6 (berulang)
chords = [[48, 55, 59, 64], [45, 52, 55, 60], [41, 48, 52, 57], [43, 50, 55, 59]]
bass = [36, 33, 29, 31]
n_bars = int(np.ceil(dur / bar))
for b in range(n_bars):
    c = chords[b % 4]; s = b * bar
    for j, m in enumerate(c):  # akor "electric piano" sedikit di-strum
        note(midi(m + 12), s + j * 0.018, bar, 0.055, decay=0.9)
        note(midi(m + 12), s + 2.5 * beat + j * 0.012, 1.4 * beat, 0.03, decay=1.6)
    note(midi(bass[b % 4]), s, 1.8 * beat, 0.16, harm=(1, .25), decay=1.2)
    note(midi(bass[b % 4]), s + 2.5 * beat, 1.2 * beat, 0.12, harm=(1, .25), decay=1.6)
    # melodi kecil (pentatonik C) di bar genap
    if b % 2 == 1:
        mel = [76, 79, 81, 79] if (b // 2) % 2 == 0 else [74, 76, 72, 74]
        for k, m in enumerate(mel):
            note(midi(m), s + (k * 0.75 + 0.5) * beat, 0.7 * beat, 0.035, harm=(1, .15), decay=3.0)

# drum lembut
def kick(st):
    i0 = int(st * SR); n = min(int(0.25 * SR), N - i0)
    if n <= 0: return
    tt = np.arange(n) / SR
    f = 110 * np.exp(-tt * 18) + 45
    mix[i0:i0 + n] += 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 14)
def snap(st, amp=0.12):
    i0 = int(st * SR); n = min(int(0.12 * SR), N - i0)
    if n <= 0: return
    tt = np.arange(n) / SR
    nz = rng.standard_normal(n)
    b, a = butter(2, [1500 / (SR / 2), 6000 / (SR / 2)], "band")
    mix[i0:i0 + n] += amp * lfilter(b, a, nz) * np.exp(-tt * 38)
def hat(st, amp=0.035):
    i0 = int(st * SR); n = min(int(0.05 * SR), N - i0)
    if n <= 0: return
    tt = np.arange(n) / SR
    b, a = butter(2, 7000 / (SR / 2), "high")
    mix[i0:i0 + n] += amp * lfilter(b, a, rng.standard_normal(n)) * np.exp(-tt * 90)

drum_start = bar * 0.5
k = 0
while k * beat < dur:
    st = k * beat
    if st >= drum_start:
        if k % 4 in (0,) or (k % 8 == 6): kick(st)
        if k % 4 in (1, 3): snap(st)
    hat(st + beat / 2, 0.03 if st >= drum_start else 0.018)
    hat(st, 0.02)
    k += 1

# tekstur "vinyl" halus
b_, a_ = butter(1, 3000 / (SR / 2), "low")
mix += 0.004 * lfilter(b_, a_, rng.standard_normal(N))

# efek pop/whoosh di transisi
for c in cuts:
    i0 = int((c - 0.12) * SR); n = int(0.3 * SR)
    if i0 < 0 or i0 + n > N: continue
    tt = np.arange(n) / SR
    nz = rng.standard_normal(n)
    b, a = butter(2, [600 / (SR / 2), 4000 / (SR / 2)], "band")
    sw = lfilter(b, a, nz) * np.sin(np.pi * np.clip(tt / 0.3, 0, 1)) ** 2 * 0.06
    pop = 0.12 * np.sin(2 * np.pi * (900 + 700 * tt / 0.3) * tt) * np.exp(-tt * 30)
    j = int(0.12 * SR)
    mix[i0:i0 + n] += sw
    mix[i0 + j:i0 + n] += pop[: n - j]

# fade, normalisasi, stereo sederhana
fade = int(0.6 * SR)
mix[:int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))
mix[-fade:] *= np.linspace(1, 0, fade)
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 0.7
delay = int(0.011 * SR)
right = np.concatenate([np.zeros(delay), mix[:-delay]])
st = np.stack([mix, 0.85 * right + 0.15 * mix], axis=1)
wavfile.write(out, SR, (st * 32767).astype(np.int16))
print("ok", out, dur)
