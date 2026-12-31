"""KASUS #2 Ourang Medan — format BEAT-SYNC 128 bpm, siluet manusia (Flow) + animasi kode.
python3 kasus2_build.py <dir_aset> <out.mp4>
aset: radio.png, sailors.png (siluet Flow 1129x2007)
"""
import sys, os, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from logo_anim import Watermark, EndCard

A, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1080, 1920, 30
BPM = 128; B = 60 / BPM; BAR = 4 * B
SR = 44100
rng = np.random.default_rng(7)
FONT = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
SFX = os.path.join(os.path.dirname(__file__), '..', 'sfx_lib')

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def load(n):
    im = cv2.imread(os.path.join(A, n)); return cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_CUBIC)
RADIO, SAIL = load('radio.png'), load('sailors.png')

# ---------- kapal (latar kode) ----------
def ship_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32)
    t = np.clip(yy / 1250, 0, 1)[..., None]
    img[:] = np.array([20, 15, 9]) + (np.array([78, 60, 34]) - np.array([20, 15, 9])) * t
    mx, my = 700, 640; d = np.hypot(xx - mx, yy - my)
    img += (np.exp(-(d / 330) ** 2) * 0.9 + np.exp(-(d / 95) ** 2))[..., None] * np.array([150, 170, 175])
    img[d < 82] = (212, 230, 236)
    sea = yy > 1240; img[sea] = (24, 18, 9)
    s = np.zeros((H, W), np.uint8)
    hull = np.array([[150, 1240], [930, 1240], [880, 1310], [205, 1310]]); cv2.fillPoly(s, [hull], 255)
    cv2.rectangle(s, (330, 1150), (720, 1240), 255, -1); cv2.rectangle(s, (420, 1080), (600, 1150), 255, -1)
    cv2.rectangle(s, (480, 960), (540, 1080), 255, -1)                       # cerobong
    cv2.line(s, (270, 1240), (270, 900), 255, 7); cv2.line(s, (820, 1240), (820, 930), 255, 7)
    for a, b in [((270, 900), (150, 1240)), ((270, 900), (400, 1150)), ((820, 930), (930, 1240)), ((820, 930), (700, 1150)), ((270, 905), (820, 935))]:
        cv2.line(s, a, b, 255, 2, cv2.LINE_AA)
    for x in range(360, 700, 60): cv2.circle(s, (x, 1270), 7, 0, -1)
    m = cv2.GaussianBlur(s, (0, 0), 1.2)[..., None] / 255.
    img = img * (1 - m) + np.array([10, 8, 6]) * m
    return np.clip(img, 0, 255).astype(np.uint8)
SHIP = ship_bg()
FOG = cv2.resize(cv2.GaussianBlur(rng.random((60, 30)).astype(np.float32), (0, 0), 2), (W * 2, H))
FOG = ((FOG - FOG.min()) / (FOG.max() - FOG.min())) ** 1.5

def ship_frame(t, boom=0.0):
    fr = cam(SAIL, (700, 520, 1.55), (700, 520, 1.55), 0).astype(np.float32)
    yy = np.arange(H)[:, None]
    # kilau bulan di laut
    xs = np.arange(W)[None, :]
    off = int(t * 40) % W; f = FOG[:, off:off + W][..., None]
    band = np.exp(-((yy - 1300) / 380) ** 2)[..., None]
    fr += f * band * np.array([60, 64, 60])
    if boom > 0:
        d = np.hypot(np.arange(W)[None, :] - 600, yy - 1500)
        g = (np.exp(-(d / (150 + 420 * boom)) ** 2) * min(1, boom * 2.2))[..., None]
        fr = fr * (1 - 0.5 * g) + g * np.array([30, 120, 255]) * 1.15
        sm = FOG[:, (int(t * 90)) % W:(int(t * 90)) % W + W][..., None] * np.clip((1500 - yy) / 1200, 0, 1)[..., None]
        fr = fr * (1 - 0.55 * sm * min(1, boom * 3)) + sm * min(1, boom * 3) * np.array([25, 30, 45])
    return np.clip(fr, 0, 255).astype(np.uint8)

# ---------- kamera Ken Burns ----------
def cam(img, r0, r1, p, shake=0.0, t=0):
    """r=(cx,cy,zoom) ; zoom 1 = full frame"""
    p = ease(p)
    cx = r0[0] + (r1[0] - r0[0]) * p; cy = r0[1] + (r1[1] - r0[1]) * p; z = r0[2] + (r1[2] - r0[2]) * p
    cx += shake * math.sin(t * 61) * 12; cy += shake * math.cos(t * 47) * 12
    w, h = W / z, H / z
    x0 = np.clip(cx - w / 2, 0, W - w); y0 = np.clip(cy - h / 2, 0, H - h)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------- teks 2 warna ----------
_fc = {}
def ftxt(size):
    if size not in _fc: _fc[size] = ImageFont.truetype(FONT, size)
    return _fc[size]
def text_rgba(s, size, color):
    f = ftxt(size); d = ImageDraw.Draw(Image.new('L', (1, 1)))
    l, t, r, b = d.textbbox((0, 0), s, font=f, stroke_width=8)
    im = Image.new('RGBA', (r - l + 20, b - t + 20), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.text((10 - l, 10 - t), s, font=f, fill=color, stroke_width=8, stroke_fill=(0, 0, 0))
    a = np.array(im); a[..., :3] = a[..., 2::-1][..., :3]; return a  # ke BGRA
_tc = {}
def put(fr, s, size, color, cy, alpha=1.0, scale=1.0):
    key = (s, size, color)
    if key not in _tc:
        g = text_rgba(s, size, color)
        if g.shape[1] > W - 80: g = cv2.resize(g, (W - 80, int(g.shape[0] * (W - 80) / g.shape[1])), interpolation=cv2.INTER_AREA)
        _tc[key] = g
    g = _tc[key]
    if scale != 1.0: g = cv2.resize(g, (max(1, int(g.shape[1] * scale)), max(1, int(g.shape[0] * scale))))
    h, w = g.shape[:2]; x = (W - w) // 2; y = int(cy - h / 2)
    x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, W), min(y + h, H)
    sub = g[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32); a = sub[..., 3:4] / 255 * alpha
    roi = fr[y0:y1, x0:x1].astype(np.float32); fr[y0:y1, x0:x1] = (roi * (1 - a) + sub[..., :3] * a).astype(np.uint8)

WHITE, YEL, RED = (255, 255, 255), (255, 214, 40), (235, 45, 45)
def two_line(fr, t, t0, l1, l2, col2=YEL):
    """baris 1 muncul di t0 (beat), baris 2 menghantam 1 beat kemudian"""
    a1 = ease((t - t0) / 0.12)
    if a1 > 0: put(fr, l1, 92, WHITE, 1350 - 18 * (1 - a1), a1)
    t2 = t0 + B
    if t >= t2:
        k = (t - t2) / 0.16; sc = 1.0 + 0.35 * max(0, 1 - k) ** 2
        put(fr, l2, 118, col2, 1475, ease(k * 2), sc)

def chip(fr, s, t, t0):
    a = ease((t - t0) / 0.2)
    if a <= 0: return
    f = ftxt(44); d = ImageDraw.Draw(Image.new('L', (1, 1))); l, tt, r, b = d.textbbox((0, 0), s, font=f)
    w, h = r - l, b - tt; x, y = (W - w) // 2, 330
    ov = fr.copy(); cv2.rectangle(ov, (x - 18, y - 12), (x + w + 18, y + h + 14), (40, 190, 245), -1)
    pi = Image.fromarray(ov[..., ::-1]); ImageDraw.Draw(pi).text((x - l, y - tt), s, font=f, fill=(15, 15, 15))
    ov = np.array(pi)[..., ::-1]; fr[:] = cv2.addWeighted(fr, 1 - a, ov, a, 0)

# ---------- timeline (dalam bar) ----------
S = [  # (bar_mulai, bar_panjang, fungsi_visual, teks1, teks2, warna2)
    (0, 2, 'hook', '"SEMUA AWAK MATI.', 'AKU JUGA."', RED),
    (2, 2, 'ship', 'Juni 1947, Selat Malaka.', 'SOS DARI KAPAL BELANDA.', YEL),
    (4, 2, 'radio_wide', 'Pesan terakhirnya:', '"AKU MATI."', RED),
    (6, 2, 'sail_wide', 'Kapal penolong datang.', 'TAK ADA YANG MENJAWAB.', YEL),
    (8, 2, 'sail_lamp', 'Semua awak ditemukan', 'MENATAP KE LANGIT.', YEL),
    (10, 2, 'radio_head', 'Mulut terbuka.', 'SEPERTI KETAKUTAN.', RED),
    (12, 2, 'deck', 'Tak ada luka.', 'TAK ADA DARAH.', YEL),
    (14, 2, 'climax1', 'Lalu dari palka...', 'ASAP. API.', RED),
    (16, 2, 'climax2', 'Kapal itu', 'MELEDAK & TENGGELAM.', RED),
    (18, 2, 'calm', 'Gas beracun? Kargo rahasia?', 'ATAU SESUATU YANG LAIN?', YEL),
]
END0 = 20 * BAR; DUR = END0 + 3.4

CROPS = [('r', (760, 1150, 2.6)), ('s', (540, 560, 2.2)), ('r', (380, 760, 2.0)), ('s', (300, 1450, 2.0)), ('s', (900, 1000, 2.3)), ('r', (640, 300, 2.2))]

def visual(kind, t, p, tl):
    if kind == 'hook':   # tangan di kunci morse, dorong masuk + kedip lampu radio
        fr = cam(RADIO, (760, 1180, 2.2), (790, 1200, 2.9), p)
        if int(tl / (B / 2)) % 2 == 0: fr = cv2.convertScaleAbs(fr, alpha=1.12, beta=6)
        return fr
    if kind == 'ship': return cam(ship_frame(t), (540, 960, 1.0), (560, 900, 1.2), p)
    if kind == 'radio_wide': return cam(RADIO, (540, 500, 1.25), (540, 1200, 1.25), p)
    if kind == 'sail_wide': return cam(SAIL, (540, 1000, 1.0), (560, 1000, 1.25), p)
    if kind == 'sail_lamp': return cam(SAIL, (600, 900, 1.7), (520, 760, 2.4), p)
    if kind == 'radio_head': return cam(RADIO, (520, 900, 2.0), (520, 830, 2.5), p)
    if kind == 'deck': return cam(SAIL, (540, 1650, 1.6), (380, 1650, 1.8), p)
    if kind in ('climax1', 'climax2'):
        bi = int(tl / B) + (8 if kind == 'climax2' else 0)
        if kind == 'climax2' and tl > 4 * B:      # ledakan kapal di 2 bar terakhir
            boom = (tl - 4 * B) / (4 * B)
            fr = cam(ship_frame(t, boom), (560, 1100, 1.0), (580, 1200, 1.25), boom, shake=boom, t=t)
        else:
            src, r = CROPS[bi % len(CROPS)]
            img = RADIO if src == 'r' else SAIL
            q = (tl % B) / B
            fr = cam(img, r, (r[0], r[1], r[2] * 1.12), q, shake=0.6, t=t)
        # asap merah + kilat di tiap beat
        flash = max(0, 1 - (tl % B) / 0.12)
        red = np.zeros_like(fr); red[:] = (20, 20, 120)
        fr = cv2.addWeighted(fr, 1.0, red, 0.25 + 0.35 * flash, 0)
        return fr
    if kind == 'calm':
        fr = cam(ship_frame(t), (540, 1000, 1.25), (540, 1000, 1.0), p)
        return cv2.addWeighted(fr, 0.7, np.full_like(fr, (40, 30, 15)), 0.3, 0)
    return np.zeros((H, W, 3), np.uint8)

wm, ec = Watermark(300), EndCard()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.55 * np.clip(((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (H * 0.66)) ** 2, 0, 1))[..., None]
GRAIN = [rng.normal(0, 6, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]

def frame(i):
    t = i / FPS
    if t >= END0:
        return ec.frame(t - END0, under=clean_last[0])
    for (b0, bl, kind, l1, l2, c2) in S:
        t0, t1 = b0 * BAR, (b0 + bl) * BAR
        if t0 <= t < t1:
            tl = t - t0; fr = visual(kind, t, tl / (t1 - t0), tl)
            # transisi: kilat putih tipis di awal adegan (jatuh di beat)
            fl = max(0, 1 - tl / 0.08)
            if fl > 0 and b0 > 0: fr = cv2.addWeighted(fr, 1, np.full_like(fr, 255), 0.35 * fl, 0)
            fr = (fr.astype(np.float32) * VIG); clean[0] = None
            g = cv2.resize(GRAIN[i % 6], (W, H))[..., None]; fr = np.clip(fr + g, 0, 255).astype(np.uint8); clean[0] = fr.copy()
            if kind == 'ship' or kind == 'hook':
                chip(fr, 'JUNI 1947 · SELAT MALAKA', t, t0)
            two_line(fr, t, t0 + 0.02, l1, l2, c2)
            if kind == 'hook' or kind == 'ship':
                pass
            put(fr, 'KASUS #2', 40, (230, 220, 200), 1830, 0.8)
            wm.paste(fr, t, y=60)
            last[0] = fr; clean_last[0] = clean[0]
            return fr
    return last[0]
last = [np.zeros((H, W, 3), np.uint8)]; clean = [None]; clean_last = [np.zeros((H, W, 3), np.uint8)]

# ---------- audio ----------
N = int(DUR * SR); mix = np.zeros(N, np.float32)
def at(sig, t, g=1.0):
    s = int(t * SR); e = min(N, s + len(sig))
    if s < N: mix[s:e] += sig[:e - s] * g
def env(n, a, d):
    x = np.arange(n) / SR; return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)
def kick():
    n = int(0.45 * SR); x = np.arange(n) / SR; f = 45 + 110 * np.exp(-x * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.18) * 0.95
def snare():
    n = int(0.3 * SR); return (rng.normal(0, 1, n) * env(n, 0.001, 0.07) * 0.5 + np.sin(2 * np.pi * 190 * np.arange(n) / SR) * env(n, 0.001, 0.05) * 0.4)
def hat(o=False):
    n = int((0.18 if o else 0.05) * SR); s = rng.normal(0, 1, n); s = s - np.convolve(s, np.ones(6) / 6, 'same')
    return s * env(n, 0.001, 0.06 if o else 0.015) * 0.22
def beep(dur):
    n = int(dur * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * 820 * x) * np.minimum(1, np.minimum(x, dur - x) / 0.005) * 0.18
def load_sfx(rel, dur=None):
    p = os.path.join(SFX, rel); w = '/tmp/_sfx.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-ac', '1', '-ar', str(SR)] + (['-t', str(dur)] if dur else []) + [w], check=True)
    import wave; f = wave.open(w); a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768; return a
K, SN = kick(), snare()
nbars = 20
for bar in range(nbars):
    t0 = bar * BAR; climax = 14 <= bar < 18; intro = bar < 2
    for k in range(8):
        tt = t0 + k * B / 2
        if not intro or k % 2 == 0: at(hat(k == 7), tt, 0.9 if climax else 0.7)
    if intro:
        at(K, t0, 0.8)
    elif climax:
        for k in range(4): at(K, t0 + k * B)
        at(SN, t0 + B); at(SN, t0 + 3 * B); at(SN, t0 + 3.5 * B, 0.6)
    else:   # half-time trap gelap
        at(K, t0); at(K, t0 + 1.5 * B, 0.8); at(SN, t0 + 2 * B)
        if bar % 2 == 1: at(K, t0 + 3.5 * B, 0.7)
# sub-bass drone D minor, ikut kick
x = np.arange(N) / SR
root = np.where(x < 14 * BAR, 36.7, np.where(x < 18 * BAR, 36.7, 32.7))
sub = np.sin(2 * np.pi * np.cumsum(root) / SR) * 0.22
pump = np.ones(N)
for bar in range(nbars):
    for k in range(4):
        s = int((bar * BAR + k * B) * SR); e = min(N, s + int(0.25 * SR))
        if s < N: pump[s:e] = np.minimum(pump[s:e], 0.35 + 0.65 * np.linspace(0, 1, e - s))
mix += (sub * pump * (x < END0)).astype(np.float32)
pad = (np.sin(2 * np.pi * 146.8 * x) + 0.6 * np.sin(2 * np.pi * 174.6 * x) + 0.4 * np.sin(2 * np.pi * 220 * x)) * 0.025
mix += (pad * (0.6 + 0.4 * np.sin(x * 0.7)) * (x < END0)).astype(np.float32)
# morse di hook: S-O-S di beat
tm = 0.05
for d in [0.08, 0.08, 0.08, 0.24, 0.24, 0.24, 0.08, 0.08, 0.08]:
    at(beep(d), tm); tm += d + 0.07
at(beep(0.08), 2 * BAR - B);
# riser ke klimaks + impact
rn = int(2 * BAR * SR); xr = np.arange(rn) / SR
riser = rng.normal(0, 1, rn) * (xr / xr[-1]) ** 2 * 0.18
at(riser.astype(np.float32), 12 * BAR)
try:
    at(load_sfx('statis_radio/statis_radio.ogg', 2 * BAR), 0, 0.25)
    at(load_sfx('statis_radio/statis_radio.ogg', 2 * BAR), 4 * BAR, 0.15)
    at(load_sfx('ombak_laut/ombak_laut.ogg', 4 * BAR), 2 * BAR, 0.35)
    at(load_sfx('ombak_laut/ombak_laut.ogg', 2 * BAR), 18 * BAR, 0.4)
    at(load_sfx('api_besar/api_whoosh.ogg'), 14 * BAR, 0.6)
    at(load_sfx('api_besar/kobaran_api.ogg', 2 * BAR), 14 * BAR, 0.3)
    at(load_sfx('ledakan/ledakan_1.ogg'), 16 * BAR + 4 * B, 0.9)
except Exception as e: print('sfx', e)
# kick kosong saat ledakan biar menghantam
mix = np.tanh(mix * 1.2) * 0.9
import wave
wv = wave.open('/tmp/k2_audio.wav', 'w'); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
wv.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes()); wv.close()

# ---------- render ----------
NF = int(DUR * FPS)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', '/tmp/k2_audio.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(NF):
    p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait(); print('ok', OUT, DUR)
