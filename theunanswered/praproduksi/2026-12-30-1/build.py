"""KASUS #1 Batu Berjalan Death Valley. python3 build.py narr.wav out.mp4 [--preview] [--veo name=path ...]"""
import sys, os, subprocess, json, math
import numpy as np, cv2
from scipy.io import wavfile
from PIL import Image, ImageDraw, ImageFont
ROOT = '/home/claude/barangworthit-media/theunanswered'
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'rebranding'))
import sfx_lib as S
import horror_sfx as HS
from logo_anim import Watermark, EndCard
from build_308 import assign, text_img, paste, phrases, GOLD
WM = Watermark(400); EC = EndCard()
W, H, FPS = 1080, 1920, 30
A = '/home/claude/k30/aset'; TMP = '/home/claude/k30/tmp'; os.makedirs(TMP, exist_ok=True)
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
RED = (200, 30, 30)
# (spoken, subtitle, image, [(mode, vp)], label lines or None)
LINES = [
    ('Batu di gurun ini seolah berjalan sendiri.', None, 'batu_hook', [('track', (0.55, 0.62))], None),
    ('Menurutmu, siapa yang mendorongnya?', None, 'batu_hook', [('tilt', (0.55, 0.62))], [('SIAPA YANG MENDORONG?', GOLD)]),
    ('Racetrack Playa, Death Valley, Amerika.', None, 'udara', [('drone', (0.5, 0.3))], [('RACETRACK PLAYA', GOLD), ('DEATH VALLEY, AS', (255, 255, 255))]),
    ('Jejaknya ada yang sampai ratusan meter.', None, 'udara', [('lowpush', (0.5, 0.3))], [('RATUSAN METER', GOLD)]),
    ('Diteliti sejak tahun seribu sembilan ratus empat puluhan, tapi tak ada yang pernah merekam batunya bergerak.',
     'Diteliti sejak tahun 1940-an, tapi tak ada yang pernah merekam batunya bergerak.', 'penjelajah', [('push', (0.5, 0.55)), ('slide', (0.5, 0.55))], [('SEJAK 1940-AN', GOLD)]),
    ('Tahun dua ribu sebelas, peneliti menaruh batu ber-GPS dan kamera pengintai di sana.',
     'Tahun 2011, peneliti menaruh batu ber-GPS dan kamera pengintai di sana.', 'gps', [('push', (0.55, 0.62)), ('tiltup', (0.5, 0.4))], [('2011', GOLD)]),
    ('Lalu, dua puluh Desember dua ribu tiga belas, lebih dari enam puluh batu bergerak bersamaan.',
     'Lalu, 20 Desember 2013, lebih dari 60 batu bergerak bersamaan.', 'es_pagi', [('pull', (0.5, 0.3)), ('drift', (0.5, 0.3))], [('20 DES 2013', GOLD), ('60+ BATU BERGERAK', (255, 255, 255))]),
    ('Pelakunya: lapisan es setipis kaca jendela.', None, 'es_pagi', [('macro', (0.5, 0.75))], [('ES 3–6 MM', GOLD)]),
    ('Didorong angin pelan, es itu menggeser batu dua sampai lima meter per menit.',
     'Didorong angin pelan, es itu menggeser batu 2–5 meter per menit.', 'es_pagi', [('wind', (0.5, 0.55)), ('macro2', (0.5, 0.75))], [('2–5 METER / MENIT', GOLD)]),
    ('Menurutmu, misteri apa lagi yang jawabannya ternyata sesederhana ini?', None, 'sp_jejak', [('pushsp', (0.3, 0.35))], [('MENURUTMU?', GOLD)]),
    ('Follow, kasus nomor dua kubuka besok.', 'Follow, KASUS #2 kubuka besok.', 'sp_jejak', [('away', (0.3, 0.35))], [('FOLLOW', GOLD), ('KASUS #2 BESOK', (255, 255, 255))]),
]
SPOKEN = [l[0] for l in LINES]
VEO = {}  # name -> path (opsional, menggantikan gambar diam pada adegan tsb)
for a in sys.argv:
    if '=' in a and a.split('=')[0] in ('hook', 'es', 'sp'): VEO[a.split('=')[0]] = a.split('=')[1]


def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def load(name):
    im = cv2.imread(os.path.join(A, name + '.jpg')); h, w = im.shape[:2]; s = max(W / w, H / h) * 1.15
    im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_LANCZOS4)
    return cv2.addWeighted(im, 1.3, cv2.GaussianBlur(im, (0, 0), 1.4), -0.3, 0)


class Par:
    def __init__(self, im, vp):
        self.im = im; h, w = im.shape[:2]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); self.xx, self.yy = xx, yy
        # kedalaman: bawah layar = dekat (tanah datar), atas = jauh
        d = np.clip((yy / H - vp[1] * 0.6) / 0.9, 0, 1) * 0.8 + 0.2 * np.clip(np.hypot(xx / W - vp[0], yy / H - vp[1]) / 0.8, 0, 1)
        self.near = cv2.GaussianBlur(d.astype(np.float32), (0, 0), 25); self.sw, self.sh = w, h

    def frame(self, cx, cy, zoom, dx, dy, dz):
        z = zoom * (1 + dz * self.near); sc = (W / (self.sw / 1.15)) * z
        mx = (self.xx - W / 2) / sc + cx - dx * self.near / sc
        my = (self.yy - H / 2) / sc + cy - dy * self.near / sc
        return cv2.remap(self.im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def camera(p, u, mode):
    e = ease(u); w, h = p.sw, p.sh
    if mode == 'track': return p.frame(w * (0.56 - 0.05 * e), h * (0.62 - 0.06 * e), 1.18 - 0.08 * e, 50 * (e - .5), 30 * (e - .5), 0.10 * e)
    if mode == 'tilt': return p.frame(w * 0.51, h * (0.56 - 0.12 * e), 1.10 + 0.04 * e, 0, -40 * e, 0.06)
    if mode == 'drone': return p.frame(w * 0.5, h * (0.52 + 0.04 * e), 1.20 - 0.14 * e, 0, 0, 0.05 * (1 - e))
    if mode == 'lowpush': return p.frame(w * 0.5, h * (0.6 + 0.08 * e), 1.06 + 0.16 * e, 0, 30 * e, 0.12 * e)
    if mode == 'push': return p.frame(w / 2, h / 2, 1.02 + 0.08 * e, 30 * (e - .5), 0, 0.10 * e)
    if mode == 'slide': return p.frame(w * (0.46 + 0.08 * e), h * 0.52, 1.12, -50 * (e - .5), 0, 0.06)
    if mode == 'tiltup': return p.frame(w * 0.5, h * (0.55 - 0.15 * e), 1.10, 0, -30 * e, 0.06)
    if mode == 'pull': return p.frame(w / 2, h * 0.5, 1.16 - 0.12 * e, 0, 0, 0.10 * (1 - e))
    if mode == 'drift': return p.frame(w * (0.5 + 0.06 * e), h * 0.5, 1.06, 40 * (e - .5), 0, 0.05)
    if mode == 'macro': return p.frame(w * 0.42, h * (0.80 - 0.04 * e), 1.55 + 0.12 * e, 20 * (e - .5), 0, 0.08)
    if mode == 'wind': return p.frame(w * (0.62 - 0.12 * e), h * 0.45, 1.25, 60 * (e - .5), 0, 0.08)
    if mode == 'macro2': return p.frame(w * (0.62 - 0.06 * e), h * 0.85, 1.6, 30 * (e - .5), 0, 0.06)
    if mode == 'pushsp': return p.frame(w * 0.40, h * (0.47 - 0.03 * e), 1.0 + 0.08 * e, -30 * (e - .5), 10 * (e - .5), 0.08 * e)
    if mode == 'away': return p.frame(w * 0.36, h * (0.33 - 0.02 * e), 1.55 + 0.12 * e, 0, 0, 0.05)
    return p.frame(w / 2, h / 2, 1.04, 0, 0, 0)


def kasus_card():
    im = Image.new('RGBA', (W, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(ANTON, 150); f2 = ImageFont.truetype(ANTON, 40)
    t = 'KASUS #1'; tw = d.textlength(t, font=f); x = (W - tw) / 2
    d.rounded_rectangle((x - 40, 40, x + tw + 40, 250), 18, outline=RED + (255,), width=10)
    d.text((x, 45), t, font=f, fill=RED + (255,), stroke_width=4, stroke_fill=(20, 0, 0))
    d.text(((W - d.textlength('ARSIP THE UNANSWERED', font=f2)) / 2, 262), 'ARSIP THE UNANSWERED', font=f2, fill=(230, 220, 200, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    a = np.array(im).astype(np.float32)
    rng = np.random.default_rng(1); noise = cv2.GaussianBlur(rng.random(a.shape[:2]).astype(np.float32), (0, 0), 1.2)
    a[..., 3] *= np.clip((noise - 0.25) * 2.2, 0, 1)  # tekstur cap tinta
    return a.clip(0, 255).astype(np.uint8)


def cart_label():
    im = Image.new('RGBA', (W, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(ANTON, 58); f2 = ImageFont.truetype(ANTON, 40); x0, x1 = 150, W - 150
    d.rounded_rectangle((x0, 15, x1, 205), 34, fill=(250, 204, 21, 240), outline=(0, 0, 0, 255), width=6)
    cx, cy = x0 + 95, 105
    d.line((cx - 50, cy - 40, cx - 32, cy - 40, cx - 15, cy + 25, cx + 45, cy + 25, cx + 55, cy - 20, cx - 25, cy - 20), fill=(20, 20, 20), width=9, joint='curve')
    d.ellipse((cx - 15, cy + 35, cx + 3, cy + 53), fill=(20, 20, 20)); d.ellipse((cx + 30, cy + 35, cx + 48, cy + 53), fill=(20, 20, 20))
    d.text((x0 + 185, 32), 'SENTER KEPALA', font=f1, fill=(20, 20, 20)); d.text((x0 + 185, 120), 'BUAT JELAJAH MALAM 🛒'.replace(' 🛒', ''), font=f2, fill=(110, 30, 20))
    return np.array(im)


def video_frames(path):
    cap = cv2.VideoCapture(path); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        h0, w0 = f.shape[:2]; s = max(W / w0, H / h0) * 1.15; fr.append(cv2.resize(f, (int(w0 * s), int(h0 * s)), interpolation=cv2.INTER_CUBIC))
    return fr, (cap.get(cv2.CAP_PROP_FPS) or 24)


def main():
    narr, out = sys.argv[1], sys.argv[2]; preview = '--preview' in sys.argv
    ch = json.load(open(narr + '.chunks.json')); sr, na = wavfile.read(narr); D = len(na) / sr
    spans = json.load(open("/home/claude/k30/spans.json"))
    na = na.astype(np.float32) / 32768
    END = 2.4; TOT = D + END; nF = int(TOT * FPS)
    starts = [0.0] + [spans[i][0] - 0.08 for i in range(1, len(spans))]; ends = starts[1:] + [D]
    cache = {}
    def par(nm, vp):
        k = (nm, vp)
        if k not in cache: cache[k] = Par(load(nm), vp)
        return cache[k]
    veo = {k: video_frames(v) for k, v in VEO.items()}
    card = kasus_card(); cart = cart_label()
    hook = text_img([('BATU INI BERJALAN', (255, 255, 255)), ('SENDIRI?', GOLD)], 110)
    labels = [text_img(l[4], 96 if len(l[4]) == 1 else 84) if l[4] else None for l in LINES]
    subs = []
    for i, (s, e) in enumerate(spans):
        txt = LINES[i][1] or LINES[i][0]; ph = []
        for p in phrases(txt):
            ws = p.split()
            if len(p) > 24 and len(ws) > 1: ph += [' '.join(ws[:len(ws) // 2]), ' '.join(ws[len(ws) // 2:])]
            else: ph.append(p)
        L = sum(len(p) for p in ph); cur = s
        for p in ph:
            d = (e - s) * len(p) / L; subs.append((cur, cur + d, text_img([(p.upper(), (255, 255, 255))], 74, stroke=7))); cur += d
    rng = np.random.default_rng(30)
    fog = cv2.GaussianBlur(rng.random((H // 8, W // 4)).astype(np.float32), (0, 0), 5)
    fog = cv2.resize((fog - fog.min()) / (fog.max() - fog.min()), (W * 2, H)); fog = (fog ** 2 * 60).astype(np.uint8)
    grain = [(rng.normal(0, 5, (H // 2, W // 2))).astype(np.int16) for _ in range(8)]
    dust = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(20, 60), rng.uniform(0, 6.3), rng.uniform(1.5, 3.2)) for _ in range(40)]
    streaks = [(rng.uniform(0, W), rng.uniform(H * 0.3, H), rng.uniform(300, 600), rng.uniform(80, 220)) for _ in range(26)]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = (1 - 0.5 * np.clip(((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (H * 0.72)) ** 2, 0, 1)).astype(np.float32)[..., None]
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', f'{TMP}/v.mp4'], stdin=subprocess.PIPE)
    frames = [int(float(x) * FPS) for x in sys.argv[sys.argv.index('--at') + 1].split(',')] if '--at' in sys.argv else (range(0, nF, 10) if preview else range(nF))
    last = None; XF = 0.35
    def render_scene(k, t):
        txt, sub, nm, shots, lab = LINES[k]
        dur = max(0.1, ends[k] - starts[k]); u = (t - starts[k]) / dur
        ns = len(shots); si = min(ns - 1, int(u * ns)); su = u * ns - si
        mode, vp = shots[si]
        key = {0: 'hook', 1: 'hook', 6: 'es', 9: 'sp', 10: 'sp'}.get(k)
        if key in veo and (key != 'es' or si == 0):
            vf, vfps = veo[key]; off = 0 if k in (0, 6, 9) else (ends[k - 1] - starts[k - 1])
            idx = min(len(vf) - 1, int((t - starts[k] + (off if k in (1, 10) else 0)) * vfps))
            p = par(nm, vp); p2 = Par.__new__(Par); p2.__dict__ = dict(p.__dict__); p2.im = vf[idx]; p2.sw, p2.sh = vf[idx].shape[1], vf[idx].shape[0]
            return camera(p2, su, 'push' if mode not in ('away',) else 'away')
        return camera(par(nm, vp), su, mode)
    for fi in frames:
        t = fi / FPS
        if t >= D + 0.9:
            fr = EC.frame(t - D - 0.9, under=last); enc.stdin.write(fr.tobytes()); continue
        if t >= D:  # T5 lanjutan: lentera mengecil ke titik dalam kabut
            k = len(LINES) - 1
        else:
            k = max(i for i in range(len(starts)) if starts[i] <= t)
        fr = render_scene(k, min(t, D - 0.01))
        # crossfade antar adegan
        if k > 0 and t - starts[k] < XF and t < D:
            prev = render_scene(k - 1, starts[k] - 0.01); a = ease((t - starts[k]) / XF)
            fr = cv2.addWeighted(prev, 1 - a, fr, a, 0)
        f = fr.astype(np.float32)
        # efek per adegan
        if k in (0, 1):  # cahaya amber berdenyut di batu (jejak)
            g = np.exp(-(((xx - W * 0.52) / 260) ** 2 + ((yy - H * 0.70) / 200) ** 2))[..., None]
            f += g * np.array([20, 80, 160], np.float32) * (0.5 + 0.2 * math.sin(t * 2.2))
        if k == 4:  # lentera penjelajah berkedip lembut
            g = np.exp(-(((xx - W * 0.62) / 220) ** 2 + ((yy - H * 0.80) / 220) ** 2))[..., None]
            f += g * np.array([30, 110, 220], np.float32) * (0.35 + 0.12 * math.sin(t * 7) * math.sin(t * 2.3))
        if k == 5:  # LED GPS berdenyut teal
            g = np.exp(-(((xx - W * 0.53) / 120) ** 2 + ((yy - H * 0.62) / 140) ** 2))[..., None]
            f += g * np.array([200, 200, 40], np.float32) * (0.25 + 0.25 * (0.5 + 0.5 * math.sin(t * 4)))
        if k in (6, 7, 8):  # kilau es pelan
            g = np.exp(-(((xx - W * (0.3 + 0.4 * ((t * 0.15) % 1))) / 160) ** 2))[..., None] * (yy / H > 0.45)[..., None]
            f += g * np.array([60, 120, 160], np.float32) * 0.35
        if t >= D - 0.6 and k == len(LINES) - 1:  # T5: kabut menebal, sosok menjauh
            a = ease((t - (D - 0.6)) / 1.2)
            f = f * (1 - 0.75 * a) + np.array([70, 60, 45], np.float32) * 0.75 * a * (0.6 + 0.4 * (yy / H))[..., None]
            lx, ly = W * 0.53, H * (0.45 - 0.10 * a); rad = 90 * (1 - a) + 10
            g = np.exp(-(((xx - lx) / rad) ** 2 + ((yy - ly) / rad) ** 2))[..., None]
            f += g * np.array([60, 170, 255], np.float32) * (0.9 + 0.3 * a)
        fr = np.clip(f, 0, 255).astype(np.uint8)
        off = int(t * 20) % W; f1 = fog[:, off:off + W]
        fr = cv2.add(fr, cv2.merge([f1, f1, f1]) // 5)
        lay = np.zeros((H // 2, W // 2, 3), np.uint8)
        for x, y0, v, ph, s in dust:
            x_ = (x + v * 2.2 * t) % W; y = y0 + 20 * math.sin(t * 0.8 + ph); b = 0.4 + 0.4 * abs(math.sin(t * 2 + ph))
            cv2.circle(lay, (int(x_ / 2), int(y / 2)), max(1, int(s / 2)), (int(60 * b), int(150 * b), int(255 * b)), -1, cv2.LINE_AA)
        if k == 8:  # garis angin halus
            for x, y, ln, sp in streaks:
                x_ = (x + sp * 3 * t) % (W + ln) - ln
                cv2.line(lay, (int(x_ / 2), int(y / 2)), (int((x_ + ln) / 2), int(y / 2)), (90, 80, 60), 1, cv2.LINE_AA)
        lay = cv2.resize(lay, (W, H)); fr = cv2.add(fr, cv2.add(lay, cv2.GaussianBlur(lay, (0, 0), 4)))
        fr = (fr.astype(np.float32) * vig).astype(np.uint8)
        gr = cv2.resize(grain[fi % 8], (W, H), interpolation=cv2.INTER_NEAREST)
        fr = np.clip(fr.astype(np.int16) + gr[..., None], 0, 255).astype(np.uint8)
        fr = cv2.resize(cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_NEAREST)
        last = fr.copy()
        if t < D:
            # kartu KASUS #1 + hook
            if t < 2.6:
                a = min(1.0, t / 0.12) * min(1.0, (2.6 - t) / 0.3)
                cs = 1.0 + 0.25 * max(0.0, 1 - t / 0.15) ** 2
                c2 = card if cs == 1 else cv2.resize(card, (int(W * cs), int(card.shape[0] * cs)))[:, int(W * (cs - 1) / 2):int(W * (cs - 1) / 2) + W]
                paste(fr, c2, 470 - (c2.shape[0] - card.shape[0]) / 2, a)
                paste(fr, hook, 840, min(1.0, max(0.0, (t - 0.15) / 0.2)) * min(1.0, (2.6 - t) / 0.3))
            u = (t - starts[k]) / max(0.1, ends[k] - starts[k])
            lab = labels[k]
            if lab is not None and t > 2.4:
                a = min(1, (t - starts[k] - 0.1) / 0.2) * min(1, (ends[k] - t) / 0.2)
                if a > 0: paste(fr, lab, (950 if k == 9 else (1180 if k == 10 else 540)) + 25 * (1 - min(1, (t - starts[k]) / 0.3)), a)
            if k == 9 and t > starts[9] + 0.3:
                paste(fr, cart, 1170, min(1, (t - starts[9] - 0.3) / 0.25) * min(1, (ends[9] - t) / 0.2))
            for s, e, im in subs:
                if s <= t < e and t >= 2.5: paste(fr, im, 1440); break
        WM.paste(fr, t)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()
    if preview or '--at' in sys.argv: return
    # ---------- audio ----------
    SR = 44100; n = int(TOT * SR); trk = np.zeros(n); tt = np.arange(n) / SR
    trk += 0.025 * (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt + 1)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * tt))
    BPM = 100; beat = 60 / BPM
    def kick(at, vol):
        m = int(0.35 * SR); x = np.arange(m) / SR; s = np.sin(2 * np.pi * (45 + 60 * np.exp(-x * 25)) * x) * np.exp(-x * 9) * vol
        i0 = int(at * SR); mm = min(m, n - i0)
        if mm > 0: trk[i0:i0 + mm] += s[:mm]
    tb = 2.6
    while tb < D:
        kick(tb, 0.16); tb += beat
    def hs(kind, at, vol):
        s = HS.make(kind, SR) * vol; i0 = int(at * SR); m = min(len(s), n - i0)
        if m > 0 and i0 >= 0: trk[i0:i0 + m] += s[:m]
    hn = int(1.2 * SR); th = np.arange(hn) / SR
    trk[:hn] += 0.45 * np.sin(2 * np.pi * (38 + 40 * np.exp(-th * 9)) * th) * np.exp(-th * 3.2)  # hentak cap KASUS
    hs('hit_kecil', 0.0, 0.7)
    S.place(trk, 'malam_desa', 0, gain=-30, fade=1.0, loop_to=TOT)
    for i in range(1, len(LINES)): hs('whoosh', starts[i] - 0.2, 0.22)
    hs('statis_radio', starts[5] + 0.2, 0.10); hs('tik', starts[5] + 0.3, 0.6)
    hs('riser', starts[6] - 1.4, 0.3); hs('boom_sub', starts[6], 0.35)
    hs('hit_kecil', starts[7], 0.45); hs('tik', starts[7] + 0.4, 0.5)
    hs('whoosh', starts[8] + 0.3, 0.25)
    hs('hit_kecil', starts[9], 0.4)
    S.place(trk, 'api_whoosh', D - 0.3, gain=-14)
    S.place(trk, 'lonceng_pukul', D + 1.2, gain=-15)
    env = np.convolve(np.abs(np.pad(na, (0, max(0, n - len(na))))[:n]), np.ones(2205) / 2205, mode='same')
    duck = 1 - 0.45 * np.clip(env / (np.percentile(env, 90) + 1e-6), 0, 1)
    nn = np.zeros(n); nn[:len(na)] = na[:n] * 0.95
    mix = nn + trk * duck; mix = mix / max(1.0, np.max(np.abs(mix)) / 0.97)
    wavfile.write(f'{TMP}/a.wav', SR, (mix * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/a.wav', '-af', 'loudnorm=I=-14:TP=-1.5', '-ar', '44100', f'{TMP}/a14.wav'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/v.mp4', '-i', f'{TMP}/a14.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    json.dump({'spans': spans, 'durasi': TOT}, open(out + '.json', 'w'))
    print('selesai', out, round(TOT, 1))


if __name__ == '__main__':
    main()
