"""Iklan Makaroni Bantat v3 — klip Veo asli + teks kinetik ala Golda/Coca (tanpa kotak).
python3 build3.py out.mp4"""
import cv2, numpy as np, subprocess, sys, math, os, glob
sys.path.insert(0, '/home/claude/barangworthit-media/theunanswered/tools')
from PIL import Image, ImageDraw, ImageFont
from logo_anim import Watermark
from scipy.io import wavfile
import scipy.signal as ss
W, H, FPS = 1080, 1920, 30
FA = glob.glob('/usr/share/fonts/**/Anton*.ttf', recursive=True)[0]
FM = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'

# urutan shot: (file, mulai_klip, akhir_klip, durasi_tayang)
SHOTS = [('veo/orbit.mp4', 0.3, 6.3, 4.0), ('veo/minyak.mp4', 0.3, 8.0, 6.0), ('veo/mangkuk.mp4', 1.5, 8.0, 4.0)]  # potongan tepat di birama (120 bpm)
SHOTS = [s for s in SHOTS if os.path.exists(s[0])]
if len(SHOTS) == 2:  # tanpa orbit: mangkuk jadi hook, minyak, lalu mangkuk lagi
    SHOTS = [('veo/mangkuk.mp4', 3.0, 8.0, 3.6), ('veo/minyak.mp4', 0.3, 8.0, 5.4), ('veo/mangkuk.mp4', 0.0, 6.0, 5.0)]
END = sum(s[3] for s in SHOTS); TOT = END + 2.5
BPM = 120; BEAT = 60 / BPM


def load(f):
    cap = cv2.VideoCapture(f); fr = []
    while True:
        ok, im = cap.read()
        if not ok: break
        fr.append(im)
    return fr, cap.get(cv2.CAP_PROP_FPS) or 24


CL = {f: load(f) for f in set(s[0] for s in SHOTS)}


def grab(f, ts, zoom):
    frs, fps = CL[f]; im = frs[min(len(frs) - 1, int(ts * fps))]
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    if zoom != 1.0:
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, zoom); im = cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return im


def grade(im):  # kontras + hangat + vignet
    f = im.astype(np.float32) / 255
    f = np.clip((f - 0.5) * 1.12 + 0.5, 0, 1); f[..., 2] *= 1.04; f[..., 0] *= 0.96
    return (np.clip(f * VIG, 0, 1) * 255).astype(np.uint8)


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.45 * np.clip(((xx - W / 2) / W) ** 2 * 2 + ((yy - H / 2) / H) ** 2 * 2.2, 0, 1))[..., None]


def glyph(s, size, font=FA, color=(255, 255, 255)):
    f = ImageFont.truetype(font, size)
    try: f.set_variation_by_name('Bold')
    except Exception: pass
    asc, desc = f.getmetrics(); wdt = int(f.getlength(s)) + 8
    im = Image.new('L', (wdt + 40, asc + desc + 40), 0); ImageDraw.Draw(im).text((20, 20 + asc), s, font=f, fill=255, anchor='ls')
    a = np.array(im); out = np.zeros(a.shape + (4,), np.uint8); out[..., :3] = color[::-1]; out[..., 3] = a
    if font == FA:  # gradasi emas-putih vertikal pada huruf besar
        g = np.linspace(0, 1, a.shape[0])[:, None]
        out[..., 0] = np.clip(color[2] * (1 - 0.35 * g), 0, 255); out[..., 1] = np.clip(color[1] * (1 - 0.12 * g), 0, 255)
    return out


def over(dst, src, x, y, a):
    h, w = src.shape[:2]; x, y = int(x), int(y)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or a <= 0: return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]; al = s[..., 3:4].astype(np.float32) / 255 * a
    dst[y0:y1, x0:x1] = (dst[y0:y1, x0:x1] * (1 - al) + s[..., :3] * al).astype(np.uint8)


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


class Kinetic:
    """Kata besar: blur->tajam, tracking menyempit, sapuan cahaya, ikut kamera, bayangan lembut."""

    def __init__(self, word, size, t0, t1, y, color=(255, 236, 200), font=FA, sweep=True):
        self.letters = [glyph(c, size, font, color) for c in word]
        self.base = -32 if font == FM else -38
        self.t0, self.t1, self.y, self.sweep = t0, t1, y, sweep

    def draw(self, fr, t):
        u = (t - self.t0) / 0.45; out = (self.t1 - t) / 0.25
        if u <= 0 or out <= 0: return
        a = ease(u) * ease(out); sp = 50 * (1 - ease(u)) + self.base
        ws = [g.shape[1] for g in self.letters]; tot = sum(ws) + sp * (len(ws) - 1)
        lay = np.zeros((self.letters[0].shape[0] + 40, int(tot) + 80, 4), np.uint8); x = 40
        for g in self.letters:
            h, w = g.shape[:2]; reg = lay[20:20 + h, int(x):int(x) + w]
            reg[...] = np.maximum(reg, g); x += w + sp
        if lay.shape[1] > W - 60:
            sc = (W - 60) / lay.shape[1]; lay = cv2.resize(lay, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        bl = 18 * (1 - ease(u))
        if bl > 0.5: lay = cv2.GaussianBlur(lay, (0, 0), bl)
        if self.sweep:  # kilau cahaya melintas setelah huruf rapat
            v = (t - self.t0 - 0.5) / 0.6
            if 0 < v < 1:
                cx = -100 + (lay.shape[1] + 200) * v
                band = np.exp(-((np.arange(lay.shape[1]) - cx) / 45) ** 2)[None, :, None]
                lay[..., :3] = np.clip(lay[..., :3] + band * 120 * (lay[..., 3:4] / 255), 0, 255).astype(np.uint8)
        drift = 14 * math.sin((t - self.t0) * 1.6)
        x0 = (W - lay.shape[1]) / 2 + drift; y0 = self.y - 6 * (t - self.t0)
        sh = lay.copy(); sh[..., :3] = 0; sh[..., 3] = (cv2.GaussianBlur(lay[..., 3], (0, 0), 14) * 0.85).astype(np.uint8)
        over(fr, sh, x0 + 6, y0 + 10, a)
        over(fr, lay, x0, y0, a)


SUP = lambda s, t0, t1, y: Kinetic(s, 50, t0, t1, y, (255, 255, 255), FM, False)
b = [0]
for s in SHOTS: b.append(b[-1] + s[3])
TX = [Kinetic('KRIUK!', 230, 0.15, b[1] - 0.1, 230), SUP('PEDASNYA BIKIN NAGIH', 0.6, b[1] - 0.1, 520),
      Kinetic('RENYAH', 210, b[1] + 0.15, b[2] - 0.1, 230), SUP('MAKARONI BANTAT', b[1] + 0.5, b[2] - 0.1, 500),
      Kinetic('SEKILO', 220, b[2] + 0.15, b[3] - 0.1, 230), SUP('PUAS BUAT RAME-RAME', b[2] + 0.5, b[3] - 0.1, 510),
      Kinetic('Rp37.900', 170, b[2] + 1.6, b[3] - 0.1, 1460, (255, 205, 60))]
CTA = [Kinetic('CEK', 200, END + 0.05, TOT + 1, 560), Kinetic('KERANJANG', 175, END + 0.25, TOT + 1, 790, (255, 205, 60)),
       SUP('KUNING DI BAWAH', END + 0.55, TOT + 1, 1040), Kinetic('Rp37.900', 150, END + 0.8, TOT + 1, 1240)]
WM = Watermark(360)

p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '/tmp/mk3_v.mp4'], stdin=subprocess.PIPE)
last = None
for i in range(int(TOT * FPS)):
    t = i / FPS
    if t < END:
        k = max(j for j in range(len(SHOTS)) if b[j] <= t); f, c0, c1, d = SHOTS[k]; u = (t - b[k]) / d
        ph = (t % BEAT) / BEAT; pulse = 0.018 * math.exp(-ph * 6)
        fr = grade(grab(f, c0 + (c1 - c0) * u, 1.0 + 0.06 * u + pulse))
        tk = t - b[k]
        if k > 0 and tk < 0.18:  # potongan cepat: flash putih + zoom-punch
            al = 1 - tk / 0.18; M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 + 0.12 * al)
            fr = cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
            fr = cv2.addWeighted(fr, 1, np.full_like(fr, 255), 0.35 * al, 0)
        last = fr.copy()
        for tx in TX: tx.draw(fr, t)
    else:
        tt = t - END; dm = ease(tt / 0.3) * 0.62
        fr = cv2.addWeighted(cv2.GaussianBlur(last, (0, 0), 1 + 8 * ease(tt / 0.4)), 1 - dm, np.zeros_like(last), dm, 0)
        for tx in CTA: tx.draw(fr, t)
        y0 = int(1480 + 26 * abs(math.sin(tt * 6)))
        pts = np.array([[W // 2 - 70, y0], [W // 2 + 70, y0], [W // 2, y0 + 95]], np.int32)
        cv2.fillPoly(fr, [pts], (60, 205, 255), cv2.LINE_AA)
    WM.paste(fr, t, y=70, alpha=0.9)
    p.stdin.write(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB).tobytes())
p.stdin.close(); p.wait()

# audio: suara asli klip (desis minyak, kriuk) + beat + VO teman
sr = 44100; n = int(TOT * sr); a = np.zeros(n)


def clip_audio(f, c0, c1, d):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(c0), '-t', str(c1 - c0), '-i', f, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True)
    x = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768
    return ss.resample(x, int(d * sr)) if len(x) else np.zeros(int(d * sr))


def music(n):
    """Lagu orisinal gaya DJ remix jedag-jedug 120 bpm (A minor): kick tebal + sub 808 meluncur,
    sidechain memompa, clap 2&4, hihat, vocal-chop sintetis 'hey', hook pluck, riser + drop di tiap potongan."""
    t = np.arange(n) / sr; drums = np.zeros(n); synth = np.zeros(n); sub = np.zeros(n); rng = np.random.default_rng(5)
    def put(buf, x, at, g=1.0):
        s0 = int(at * sr)
        if s0 >= n or s0 < 0: return
        L = min(len(x), n - s0); buf[s0:s0 + L] += x[:L] * g
    def env(L, dec): return np.exp(-np.arange(L) / sr * dec)
    Lk = int(0.4 * sr)
    kick = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(48 + 160 * env(Lk, 32)) / sr) * env(Lk, 7))
    kick[:300] += rng.normal(0, 0.5, 300) * env(300, 300)
    clap = sum(np.roll(ss.lfilter(*ss.butter(2, [900 / (sr / 2), 7000 / (sr / 2)], 'band'), rng.normal(0, 1, int(0.22 * sr))) * env(int(0.22 * sr), 20), d) for d in (0, 300, 650))
    hat = ss.lfilter(*ss.butter(2, 7500 / (sr / 2), 'high'), rng.normal(0, 1, int(0.05 * sr))) * env(int(0.05 * sr), 90)
    ohat = ss.lfilter(*ss.butter(2, 6000 / (sr / 2), 'high'), rng.normal(0, 1, int(0.18 * sr))) * env(int(0.18 * sr), 22)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    nb = int(TOT / BEAT) + 1
    for k in range(nb):
        tb = k * BEAT
        put(drums, kick, tb, 1.0)
        if k % 2 == 1: put(drums, clap, tb, 0.5)
        put(drums, ohat, tb + BEAT / 2, 0.14)
        for q in range(4): put(drums, hat, tb + q * BEAT / 4, 0.1 if q % 2 else 0.05)
        if k % 4 == 3: put(drums, kick, tb + BEAT * 0.75, 0.7)  # kick ganda khas jedag-jedug
    # sub 808 meluncur mengikuti kick
    roots = [33, 33, 31, 29]
    for k in range(nb):
        r = roots[(k // 4) % 4]; L = int(BEAT * 0.95 * sr); tt = np.arange(L) / sr
        f = hz(r) * (1 + 0.6 * np.exp(-tt * 40))
        put(sub, np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / sr)) * np.exp(-tt * 2.5), k * BEAT, 0.6)
    # sidechain memompa: synth & sub turun tiap kick
    pump = 1 - 0.8 * np.exp(-((t % BEAT) / BEAT) * 7)
    def pl(f, L, dec=6):
        tt = np.arange(int(L * sr)) / sr
        w = sum(np.sign(np.sin(2 * np.pi * f * d * tt)) * 0.25 for d in (1, 1.007, 0.993)) + 0.4 * np.sin(2 * np.pi * f * 2 * tt)
        return ss.lfilter(*ss.butter(2, 3500 / (sr / 2)), w) * np.exp(-tt * dec) * np.minimum(1, tt * 300)
    hook = [(0, 69), (0.5, 72), (0.75, 74), (1.5, 76), (2.0, 74), (2.5, 72), (3.0, 76), (3.5, 79),
            (4.0, 81), (4.5, 79), (4.75, 76), (5.5, 74), (6.0, 76), (6.5, 72), (7.0, 74), (7.5, 69)]
    for rep in range(int(TOT / (8 * BEAT)) + 1):
        for pos, m in hook:
            at = rep * 8 * BEAT + pos * BEAT
            if at < END: put(synth, pl(hz(m), BEAT * 0.45, 9), at, 0.2)
    # vocal-chop 'hey' sintetis (formant) di ketukan 4 tiap 2 birama
    def hey(L=0.22):
        tt = np.arange(int(L * sr)) / sr; src = ss.sawtooth(2 * np.pi * (220 + 60 * np.exp(-tt * 20)) * tt)
        v = sum(ss.lfilter(*ss.butter(2, [fc * 0.85 / (sr / 2), fc * 1.15 / (sr / 2)], 'band'), src) for fc in (700, 1800, 2600))
        return v * np.minimum(1, tt * 200) * np.exp(-tt * 9)
    for k in range(7, nb, 8):
        if k * BEAT < END: put(synth, hey(), k * BEAT, 0.5)
    cuts = list(np.cumsum([s[3] for s in SHOTS]))
    for c in cuts:  # riser naik 2 ketukan, lalu drop + boom sub
        L = int(BEAT * 2 * sr); tt = np.arange(L) / sr
        rs = ss.lfilter(*ss.butter(2, [600 / (sr / 2), 9000 / (sr / 2)], 'band'), rng.normal(0, 1, L)) * (tt / tt[-1]) ** 2
        rs += 0.3 * np.sin(2 * np.pi * np.cumsum(200 + 1400 * (tt / tt[-1]) ** 2) / sr) * (tt / tt[-1])
        put(synth, rs, c - BEAT * 2, 0.3)
        Lb = int(1.2 * sr); tb = np.arange(Lb) / sr
        put(drums, np.tanh(2 * np.sin(2 * np.pi * np.cumsum(30 + 90 * np.exp(-tb * 10)) / sr)) * np.exp(-tb * 2.2), c, 0.8)
    for q in range(8): put(drums, clap, END - BEAT * 2 + q * BEAT / 4, 0.12 + q * 0.05)
    mix = drums * 0.9 + (synth * 0.8 + sub * 1.1) * pump
    mix = np.tanh(mix * 1.3) / np.tanh(1.3)  # saturasi ringan supaya tebal
    return mix / (np.abs(mix).max() + 1e-9) * 0.8


for j, (f, c0, c1, d) in enumerate(SHOTS):
    x = clip_audio(f, c0, c1, d); s0 = int(b[j] * sr); a[s0:s0 + len(x)] += x[:n - s0] * 0.25
a += music(n) * 1.0
vr, vo = wavfile.read('vo.wav'); vo = vo.astype(np.float32) / 32768
if vo.ndim > 1: vo = vo.mean(1)
vo = ss.resample_poly(vo, sr, vr)
st0 = int(0.2 * sr); vo = vo[:n - st0]
env = np.zeros(n); env[st0:st0 + len(vo)] = np.abs(vo); env = np.convolve(env, np.ones(4410) / 4410, 'same')
a = a / (np.abs(a).max() + 1e-9) * 0.62 * (1 - 0.4 * np.clip(env * 12, 0, 1))
a[st0:st0 + len(vo)] += vo / np.abs(vo).max() * 0.95
a = a / np.abs(a).max() * 0.9; wavfile.write('/tmp/mk3_a.wav', sr, (a * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/mk3_v.mp4', '-i', '/tmp/mk3_a.wav', '-af', 'loudnorm=I=-14:TP=-1.5',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', sys.argv[1]], check=True)
print('ok', round(TOT, 2), 'dtk', [s[0] for s in SHOTS])
