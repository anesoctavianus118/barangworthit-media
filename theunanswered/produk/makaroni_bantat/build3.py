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
# potongan tepat di birama (120 bpm): hook putar -> minyak -> mangkuk -> varian rasa (di atas 3 bungkus)
HOOK = ('veo/putar.mp4', 0.0, 4.4, 4.0) if os.path.exists('veo/putar.mp4') else ('veo/orbit.mp4', 0.3, 6.3, 4.0)
SHOTS = [HOOK, ('veo/minyak.mp4', 0.3, 8.0, 6.0), ('veo/mangkuk.mp4', 1.5, 8.0, 4.0), ('veo/orbit.mp4', 3.0, 8.0, 3.0)]
VARIAN = ['ORIGINAL', 'PEDAS', 'DAUN JERUK', 'BALADO', 'JAGUNG MANIS', 'JAGUNG BAKAR']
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

    def __init__(self, word, size, t0, t1, y, color=(255, 236, 200), font=FA, sweep=True, kind=None, behind=None, tin=0.4, tout=0.22):
        self.tin, self.tout = tin, tout
        self.letters = [glyph(c, size, font, color) for c in word]
        self.kind = kind or ('sup' if font == FM else 'big'); self.word = word
        self.behind = (self.kind == 'big') if behind is None else behind
        self.base = -32 if font == FM else -38
        self.t0, self.t1, self.y, self.sweep = t0, t1, y, sweep

    def draw(self, fr, t):
        u = (t - self.t0) / self.tin; out = (self.t1 - t) / self.tout
        if u <= 0 or out <= 0: return
        a = ease(u) * ease(out); sp = 50 * (1 - ease(u)) + self.base
        ex = 1 - ease(out)  # keluar: membesar + blur, seperti terbang ke kamera
        ws = [g.shape[1] for g in self.letters]; tot = sum(ws) + sp * (len(ws) - 1)
        lay = np.zeros((self.letters[0].shape[0] + 40, int(tot) + 80, 4), np.uint8); x = 40
        for g in self.letters:
            h, w = g.shape[:2]; reg = lay[20:20 + h, int(x):int(x) + w]
            reg[...] = np.maximum(reg, g); x += w + sp
        if lay.shape[1] > W - 60:
            sc = (W - 60) / lay.shape[1]; lay = cv2.resize(lay, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        bl = 18 * (1 - ease(u)) + 14 * ex
        zs = 1 + 0.35 * (1 - ease(u)) ** 2 + 0.25 * ex
        if abs(zs - 1) > 0.01: lay = cv2.resize(lay, None, fx=zs, fy=zs, interpolation=cv2.INTER_LINEAR)
        if bl > 0.5: lay = cv2.GaussianBlur(lay, (0, 0), bl)
        if self.sweep:  # kilau cahaya melintas setelah huruf rapat
            v = (t - self.t0 - 0.5) / 0.6
            if 0 < v < 1:
                cx = -100 + (lay.shape[1] + 200) * v
                band = np.exp(-((np.arange(lay.shape[1]) - cx) / 45) ** 2)[None, :, None]
                lay[..., :3] = np.clip(lay[..., :3] + band * 120 * (lay[..., 3:4] / 255), 0, 255).astype(np.uint8)
        drift = 14 * math.sin((t - self.t0) * 1.6)
        x0 = (W - lay.shape[1]) / 2 + drift; y0 = self.y - 6 * (t - self.t0) - (lay.shape[0] - self.letters[0].shape[0] - 40) / 2
        h_, w_ = lay.shape[:2]; xi, yi = int(max(0, x0)), int(max(0, y0))
        reg = fr[yi:yi + h_, xi:xi + w_]
        if reg.shape[0] == h_ and reg.shape[1] == w_:
            wrap = cv2.GaussianBlur(reg, (0, 0), 25).astype(np.float32)
            edge = (cv2.GaussianBlur(lay[..., 3], (0, 0), 3).astype(np.float32) / 255)[..., None]
            core = (cv2.erode(lay[..., 3], np.ones((7, 7))).astype(np.float32) / 255)[..., None]
            rim = np.clip(edge - core, 0, 1) * 0.9 + 0.18
            lay[..., :3] = np.clip(lay[..., :3] * (1 - rim * 0.5) + wrap * rim * 0.5 * 1.6, 0, 255).astype(np.uint8)
        sh = lay.copy(); sh[..., :3] = 0; sh[..., 3] = (cv2.GaussianBlur(lay[..., 3], (0, 0), 14) * 0.85).astype(np.uint8)
        over(fr, sh, x0 + 6, y0 + 10, a)
        over(fr, lay, x0, y0, a)


SUP = lambda s, t0, t1, y: Kinetic(s, 50, t0, t1, y, (255, 255, 255), FM, False)
b = [0]
for s in SHOTS: b.append(b[-1] + s[3])
TX = [Kinetic('KRIUK!', 230, 0.15, b[1] - 0.1, 230), SUP('PEDASNYA BIKIN NAGIH', 0.6, b[1] - 0.1, 520),
      Kinetic('RENYAH', 210, b[1] + 0.15, b[2] - 0.1, 230), SUP('MAKARONI BANTAT', b[1] + 0.5, b[2] - 0.1, 500),
      Kinetic('SEKILO', 220, b[2] + 0.15, b[3] - 0.1, 230), SUP('PUAS BUAT RAME-RAME', b[2] + 0.5, b[3] - 0.1, 510),
      Kinetic('Rp37.900', 170, b[2] + 1.6, b[3] - 0.1, 1460, (255, 205, 60), kind='price', behind=False),
      SUP('PILIH RASAMU', b[3] + 0.05, b[4] - 0.05, 560)]
for i, v in enumerate(VARIAN):  # satu rasa per ketukan
    TX.append(Kinetic(v, 150, b[3] + i * BEAT, b[3] + (i + 1) * BEAT, 700, (255, 205, 60) if i % 2 else (255, 240, 215),
                      sweep=False, behind=False, tin=0.12, tout=0.08, kind='var'))
CTA = [Kinetic('CEK', 200, END + 0.05, TOT + 1, 560), Kinetic('KERANJANG', 175, END + 0.25, TOT + 1, 790, (255, 205, 60)),
       SUP('KUNING DI BAWAH', END + 0.55, TOT + 1, 1040), Kinetic('Rp37.900', 150, END + 0.8, TOT + 1, 1240, kind='price')]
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
        base = fr.copy()
        for tx in TX:
            if tx.behind: tx.draw(fr, t)
        hsv = cv2.cvtColor(base, cv2.COLOR_BGR2HSV)
        fg = ((hsv[..., 1] > 120) & (hsv[..., 2] > 140)).astype(np.float32)
        fg = cv2.GaussianBlur(cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3))), (0, 0), 2.0)[..., None] * 0.6
        fr = (fr * (1 - fg) + base * fg).astype(np.uint8)
        for tx in TX:
            if not tx.behind: tx.draw(fr, t)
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
    """Lagu orisinal R&B / trap-soul (grid 120 bpm, rasa half-time 60): kick & snare half-time, hihat roll,
    808 panjang & dalam dengan glide, akord Rhodes Am9-Fmaj9-Dm9-E7, melodi lembut, drop bass di tiap potongan."""
    t = np.arange(n) / sr; drums = np.zeros(n); keys = np.zeros(n); sub = np.zeros(n); rng = np.random.default_rng(7)
    def put(buf, x, at, g=1.0):
        s0 = int(at * sr)
        if s0 >= n or s0 < 0: return
        L = min(len(x), n - s0); buf[s0:s0 + L] += x[:L] * g
    def env(L, dec): return np.exp(-np.arange(L) / sr * dec)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    Lk = int(0.45 * sr)
    kick = np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(42 + 120 * env(Lk, 30)) / sr) * env(Lk, 6))
    sn = ss.lfilter(*ss.butter(2, [400 / (sr / 2), 6000 / (sr / 2)], 'band'), rng.normal(0, 1, int(0.3 * sr))) * env(int(0.3 * sr), 14)
    sn += 0.5 * np.sin(2 * np.pi * 190 * np.arange(len(sn)) / sr) * env(len(sn), 30)
    snap = ss.lfilter(*ss.butter(2, 2500 / (sr / 2), 'high'), rng.normal(0, 1, int(0.08 * sr))) * env(int(0.08 * sr), 45)
    hat = ss.lfilter(*ss.butter(2, 8000 / (sr / 2), 'high'), rng.normal(0, 1, int(0.04 * sr))) * env(int(0.04 * sr), 110)
    BAR = 4 * BEAT; nbar = int(TOT / BAR) + 1
    chords = [[57, 60, 64, 67, 71], [53, 57, 60, 64, 67], [50, 53, 57, 60, 64], [52, 56, 59, 62, 65]]  # Am9 Fmaj9 Dm9 E7(b9)
    roots = [33, 29, 26, 28]
    def rhodes(f, L):
        tt = np.arange(int(L * sr)) / sr
        w = np.sin(2 * np.pi * f * tt + 0.8 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 3)) + 0.2 * np.sin(2 * np.pi * 2 * f * tt)
        return w * np.exp(-tt * 1.6) * np.minimum(1, tt * 120) * (1 + 0.15 * np.sin(2 * np.pi * 5 * tt))
    for bar in range(nbar):
        b0 = bar * BAR; c = bar % 4
        # half-time: kick di 1 & "dan" ketukan 2, snare di 3 (dihitung ketukan 120)
        for pos, g in ((0, 1.0), (1.5, 0.8), (3.25, 0.5) if bar % 2 else (2.75, 0.0)):
            if g: put(drums, kick, b0 + pos * BEAT, g * 0.6)
        put(drums, sn, b0 + 2 * BEAT, 0.55); put(drums, snap, b0 + 2 * BEAT, 0.35)
        for q in range(8):  # hihat 8-an + roll triplet di akhir birama
            put(drums, hat, b0 + q * BEAT / 2, 0.11 if q % 2 else 0.07)
        if bar % 2 == 1:
            for q in range(6): put(drums, hat, b0 + 3 * BEAT + q * BEAT / 6, 0.06 + q * 0.012)
        # 808 panjang & dalam, glide ke root berikutnya di ujung birama
        L = int(BAR * sr); tt = np.arange(L) / sr
        f0, f1 = hz(roots[c]), hz(roots[(c + 1) % 4])
        f = np.where(tt < BAR - BEAT * 0.5, f0, f0 + (f1 - f0) * np.clip((tt - (BAR - BEAT * 0.5)) / (BEAT * 0.5), 0, 1))
        f = f * (1 + 0.5 * np.exp(-tt * 35))
        b808 = np.tanh(2.6 * np.sin(2 * np.pi * np.cumsum(f) / sr)) * np.exp(-tt * 0.7) * np.minimum(1, tt * 200)
        put(sub, b808, b0, 0.75)
        put(sub, b808[:int(BEAT * 0.9 * sr)] * np.exp(-np.arange(int(BEAT * 0.9 * sr)) / sr * 3), b0 + 1.5 * BEAT, 0.5)
    # melodi lembut (bell) di atas akord
    mel = [(0.5, 76), (1.0, 79), (1.5, 81), (2.5, 79), (3.0, 76), (4.5, 77), (5.0, 76), (5.5, 72), (6.5, 74),
           (8.5, 74), (9.0, 77), (9.5, 81), (10.5, 79), (12.5, 76), (13.0, 80), (13.5, 83)]
    for rep in range(int(TOT / (16 * BEAT)) + 1):
        for pos, m in mel:
            at = rep * 16 * BEAT + pos * BEAT
            pass  # tanpa melodi (permintaan pemilik)
    cuts = list(np.cumsum([s[3] for s in SHOTS]))
    for c in cuts:  # tarikan reverse + drop 808 berat di tiap potongan
        L = int(BEAT * 2 * sr); tt = np.arange(L) / sr
        rv = ss.lfilter(*ss.butter(2, [300 / (sr / 2), 7000 / (sr / 2)], 'band'), rng.normal(0, 1, L)) * (tt / tt[-1]) ** 3
        put(drums, rv, c - BEAT * 2, 0.22)
        Lb = int(1.6 * sr); tb = np.arange(Lb) / sr
        put(sub, np.tanh(3 * np.sin(2 * np.pi * np.cumsum(hz(33) * (1 + 1.2 * np.exp(-tb * 12))) / sr)) * np.exp(-tb * 1.4), c, 0.5)
    sc = 1 - 0.5 * np.exp(-((t % (BAR / 2)) / BEAT) * 6)  # sidechain halus
    keys = ss.lfilter(*ss.butter(2, 5000 / (sr / 2)), keys)
    reverb = np.zeros(n)
    for d, g in ((0.11, 0.35), (0.23, 0.25), (0.37, 0.18), (0.53, 0.12)):
        k0 = int(d * sr); reverb[k0:] += keys[:n - k0] * g
    sub = ss.lfilter(*ss.butter(2, 180 / (sr / 2)), sub)
    mix = drums * 0.9 + (keys + reverb) * sc * 0.9 + sub * 0.35
    mix = np.tanh(mix * 1.2) / np.tanh(1.2)
    return mix / (np.abs(mix).max() + 1e-9) * 0.8


for j, (f, c0, c1, d) in enumerate(SHOTS):
    x = clip_audio(f, c0, c1, d); s0 = int(b[j] * sr); a[s0:s0 + len(x)] += x[:n - s0] * 0.4
mu = music(n); mu = mu - 0.6 * ss.lfilter(*ss.butter(2, 110 / (sr / 2)), mu)  # bass dijinakkan
a += mu * 1.0
def sfx_text(kind, L=0.5):
    tt = np.arange(int(L * sr)) / sr; r = np.random.default_rng(len(kind))
    if kind == 'big':   # swoosh naik + hantaman rendah
        nz = ss.lfilter(*ss.butter(2, [400 / (sr / 2), 6000 / (sr / 2)], 'band'), r.normal(0, 1, len(tt)))
        sw = nz * np.clip(tt / 0.18, 0, 1) ** 2 * np.exp(-np.clip(tt - 0.18, 0, None) * 25) * 0.5
        th = np.sin(2 * np.pi * np.cumsum(60 + 140 * np.exp(-np.clip(tt - 0.2, 0, None) * 25)) / sr) * np.exp(-np.clip(tt - 0.2, 0, None) * 12) * (tt > 0.2)
        return sw + th * 0.8, 0.2
    if kind == 'var':   # pop pendek
        return np.sin(2 * np.pi * np.cumsum(900 - 500 * tt / L) / sr) * np.exp(-tt * 35) * 0.6, 0.0
    if kind == 'sup':   # klik halus
        return np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt * 60) * 0.35 + r.normal(0, 1, len(tt)) * np.exp(-tt * 150) * 0.15, 0.0
    # price: "ka-ching"
    ch = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 6) for f in (2093, 2637, 3136)) / 3
    return (ch * (tt > 0.06) + r.normal(0, 1, len(tt)) * np.exp(-tt * 80) * 0.3) * 0.6, 0.0


sfx = np.zeros(n)
for tx in TX + CTA:
    x, lead = sfx_text(tx.kind); s0 = int(max(0, tx.t0 + 0.05 - lead) * sr)
    if s0 < n: L = min(len(x), n - s0); sfx[s0:s0 + L] += x[:L]

vr, vo = wavfile.read('vo.wav'); vo = vo.astype(np.float32) / 32768
if vo.ndim > 1: vo = vo.mean(1)
vo = ss.resample_poly(vo, sr, vr)
st0 = int(0.2 * sr); vo = vo[:n - st0]
env = np.zeros(n); env[st0:st0 + len(vo)] = np.abs(vo); env = np.convolve(env, np.ones(4410) / 4410, 'same')
a = a / (np.abs(a).max() + 1e-9) * 0.48 * (1 - 0.45 * np.clip(env * 12, 0, 1))
a += sfx / (np.abs(sfx).max() + 1e-9) * 0.42
a[st0:st0 + len(vo)] += vo / np.abs(vo).max() * 0.95
a = a / np.abs(a).max() * 0.9; wavfile.write('/tmp/mk3_a.wav', sr, (a * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/mk3_v.mp4', '-i', '/tmp/mk3_a.wav', '-af', 'loudnorm=I=-14:TP=-1.5',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', sys.argv[1]], check=True)
print('ok', round(TOT, 2), 'dtk', [s[0] for s in SHOTS])
