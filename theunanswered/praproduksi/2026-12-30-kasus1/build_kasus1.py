"""KASUS #1 — Batu Berjalan Racetrack Playa. 1080x1920, 30 fps, gaya komik 2.5D + pixel blok 4.
Pakai: python3 build_kasus1.py vo_final.wav out.mp4 [--preview]
Klip Veo opsional: veo/<nama>.mp4 menggantikan latar diam adegan yang sama (lihat VEO).
"""
import sys, os, re, subprocess, json
import numpy as np, cv2
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = '/home/claude/barangworthit-media/theunanswered'
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'rebranding'))
sys.path.insert(0, os.path.join(ROOT, 'praproduksi', '2026-12-29-1'))
import sfx_lib as S
import horror_sfx as HS
from logo_anim import Watermark, EndCard
from build_308 import assign, text_img, paste, phrases, GOLD, ANTON, CRIM
from build_lampu_komik import Par, chunks_from_silence, ease
WM = Watermark(400); EC = EndCard("Follow untuk KASUS #2")
W, H, FPS = 1080, 1920, 30
A = os.path.join(HERE, 'aset'); V = os.path.join(HERE, 'veo')
TMP = '/tmp/kasus1'; os.makedirs(TMP, exist_ok=True)
RED = (225, 40, 40)

# (teks diucapkan, gambar, gerak, titik hilang, label layar)
LINES = [
    ('Siapa yang menggeser batu tiga ratus kilo ini, di tengah gurun kosong?', '5_batu', 'push', (0.5, 0.42), None),
    ('Di Racetrack Playa, Death Valley, ratusan batu meninggalkan jejak panjang,', '4_lebar', 'tilt', (0.5, 0.33), 'RACETRACK PLAYA · DEATH VALLEY'),
    ('tapi puluhan tahun tak ada yang pernah melihatnya bergerak.', '0_penjaga', 'pushsp', (0.62, 0.55), None),
    ('Peneliti lalu memasang GPS.', '2_gps', 'push', (0.45, 0.3), 'GPS + KAMERA'),
    ('Dua puluh Desember dua ribu tiga belas, batunya jalan.', '3_peneliti', 'slide', (0.4, 0.38), '20 DESEMBER 2013'),
    ('Pelakunya? Es setipis kaca, pecah kena matahari, didorong angin pelan.', '1_es', 'drift', (0.55, 0.12), 'ES ± 3–5 MM · ANGIN ± 3–5 M/DTK'),
    ('Es, di salah satu tempat terpanas di bumi.', '4_lebar', 'pull', (0.5, 0.33), None),
    ('Misteri apa yang jawabannya ternyata sederhana? Tulis di komentar, dan follow untuk kasus berikutnya.', '0_penjaga', 'pull', (0.45, 0.4), None),
]
SPOKEN = [l[0] for l in LINES]
VEO = {0: '5_batu', 2: '0_penjaga', 5: '1_es'}   # adegan -> file veo/<nama>.mp4 bila ada
LANTERN = (0.41, 0.29)  # posisi api lentera di 0_penjaga (fraksi)


def load(name):
    im = cv2.imread(os.path.join(A, name + '.jpg'))
    h, w = im.shape[:2]; s = max(W / w, H / h) * 1.15
    im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_LANCZOS4)
    return cv2.addWeighted(im, 1.3, cv2.GaussianBlur(im, (0, 0), 1.4), -0.3, 0)


def camera(par, u, mode):
    e = ease(u); w, h = par.sw, par.sh
    if mode == 'push': return par.frame(w / 2, h / 2, 1.0 + 0.08 * e, 24 * (e - .5), 0, 0.10 * e)
    if mode == 'pushsp': return par.frame(w * 0.5, h * 0.5, 1.02 + 0.09 * e, -36 * (e - .5), 16 * (e - .5), 0.08 * e)
    if mode == 'tilt': return par.frame(w / 2, h * (0.56 - 0.10 * e), 1.06, 0, 0, 0.08 * e)
    if mode == 'slide': return par.frame(w * (0.47 + 0.06 * e), h / 2, 1.06, -50 * (e - .5), 0, 0.05)
    if mode == 'drift': return par.frame(w * (0.53 - 0.05 * e), h * (0.52 - 0.03 * e), 1.05 + 0.04 * e, 70 * (e - .5), 0, 0.06 * e)
    if mode == 'pull': return par.frame(w / 2, h / 2, 1.11 - 0.08 * e, -20 * (e - .5), 0, 0.10 * (1 - e))
    return par.frame(w / 2, h / 2, 1.04, 0, 0, 0)


class Clip:
    def __init__(self, p):
        self.cap = cv2.VideoCapture(p); self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 24
        self.cache = {}

    def at(self, t):
        i = min(self.n - 1, max(0, int(t * self.fps)))
        if i not in self.cache:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = self.cap.read()
            h0, w0 = f.shape[:2]; s = max(W / w0, H / h0) * 1.15
            self.cache = {i: cv2.resize(f, (int(w0 * s), int(h0 * s)), interpolation=cv2.INTER_CUBIC)}
        return self.cache[i]


def stamp(text, size=120):
    """kartu 'KASUS #N': tinta merah, bingkai cap arsip, sedikit miring & tekstur."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(ANTON, size); pad = 34
    tmp = ImageDraw.Draw(Image.new('L', (10, 10))); tw = int(tmp.textlength(text, font=f))
    im = Image.new('RGBA', (tw + 2 * pad + 20, size + 2 * pad + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((8, 8, im.width - 8, im.height - 8), outline=RED + (255,), width=9)
    d.text((pad + 10, pad - 6), text, font=f, fill=RED + (255,))
    a = np.array(im); rng = np.random.default_rng(1)
    noise = cv2.GaussianBlur(rng.random(a.shape[:2]).astype(np.float32), (0, 0), 1.2)
    a[..., 3] = (a[..., 3] * np.clip(0.55 + noise * 0.9, 0, 1)).astype(np.uint8)
    M = cv2.getRotationMatrix2D((a.shape[1] / 2, a.shape[0] / 2), 4, 1.0)
    a = cv2.warpAffine(a, M, (a.shape[1], a.shape[0]))
    out = np.zeros((a.shape[0], W, 4), np.uint8); x = (W - a.shape[1]) // 2; out[:, x:x + a.shape[1]] = a
    return out


def smoke_layer(t, x, y):
    """asap tipis naik dari lentera (penutup T1)."""
    lay = np.zeros((H // 4, W // 4), np.float32); r = np.random.default_rng(5)
    for i in range(26):
        ph = r.uniform(0, 6.3); life = (t * 0.9 + i / 26) % 1.0
        px = x / 4 + 18 * np.sin(ph + life * 5) + life * 30; py = y / 4 - life * 160
        cv2.circle(lay, (int(px), int(py)), int(3 + life * 18), float(0.5 * (1 - life)), -1)
    return cv2.resize(cv2.GaussianBlur(lay, (0, 0), 6), (W, H))


def chunks30(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=noise=-30dB:d=0.06", "-f", "null", "-"], capture_output=True, text=True).stderr
    ss = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", out)]; se = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", out)]
    sr, a = wavfile.read(path); D = len(a) / sr; ch = []; cur = 0.0
    for s_, e_ in zip(ss, se):
        if s_ > cur + 0.04: ch.append([cur, s_])
        cur = e_
    if D > cur + 0.04: ch.append([cur, D])
    return ch, D


def main():
    narr, out = sys.argv[1], sys.argv[2]; preview = '--preview' in sys.argv
    sr0, na = wavfile.read(narr)
    if na.ndim > 1: na = na.mean(1)
    na = na.astype(np.float32) / 32768
    ch, D = chunks30(narr)
    spans = assign(ch, SPOKEN)
    T_CLOSE = 2.0; END = 2.4; TOT = D + 0.2 + T_CLOSE + END; nF = int(TOT * FPS)
    starts = [0.0] + [spans[i][0] - 0.08 for i in range(1, len(spans))]
    ends = starts[1:] + [D + 0.2]
    imgs = {n: load(n) for n in set(l[1] for l in LINES)}
    pars = [Par(imgs[l[1]], l[3]) for l in LINES]
    clips = {k: Clip(os.path.join(V, v + '.mp4')) for k, v in VEO.items() if os.path.exists(os.path.join(V, v + '.mp4'))}
    print('klip veo:', list(clips))
    card = stamp('KASUS #1')
    cover = text_img([("BATU 300 KG", GOLD), ("BERJALAN SENDIRI?", (255, 255, 255))], 112, stroke=8)
    labels = {i: text_img([(l[4], GOLD)], 58, stroke=6) for i, l in enumerate(LINES) if l[4]}
    hot = text_img([("SALAH SATU TEMPAT", (255, 255, 255)), ("TERPANAS DI BUMI", (255, 120, 60))], 92, stroke=7)
    ask = text_img([("KAMU PUNYA", (255, 255, 255)), ("JAWABANNYA? 👇".replace(' 👇', ''), GOLD)], 100, stroke=8)
    subs = []
    DISP = [x.replace('tiga ratus kilo', '300 kilo').replace('Dua puluh Desember dua ribu tiga belas,', '20 Desember 2013,') for x in SPOKEN]
    for t_, (s, e) in zip(DISP, spans):
        ph = []
        for p in phrases(t_):
            ws = p.split()
            if len(p) > 24 and len(ws) > 1: ph += [' '.join(ws[:len(ws) // 2]), ' '.join(ws[len(ws) // 2:])]
            else: ph.append(p)
        L = sum(len(p) for p in ph); cur = s
        for p in ph:
            d = (e - s) * len(p) / L; subs.append((cur, cur + d, text_img([(p.upper(), (255, 255, 255))], 74, stroke=7))); cur += d
    rng = np.random.default_rng(30)
    fog = cv2.GaussianBlur(rng.random((H // 8, W // 4)).astype(np.float32), (0, 0), 5)
    fog = cv2.resize((fog - fog.min()) / (fog.max() - fog.min()), (W * 2, H)); fog = (fog ** 2 * 70).astype(np.uint8)
    grain = [(rng.normal(0, 5, (H // 2, W // 2))).astype(np.int16) for _ in range(8)]
    dust = [(rng.uniform(0, W), rng.uniform(H * 0.35, H), rng.uniform(40, 120), rng.uniform(0, 6.3), rng.uniform(1.5, 3.2)) for _ in range(40)]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = (1 - 0.5 * np.clip(((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (H * 0.72)) ** 2, 0, 1)).astype(np.float32)[..., None]
    lx, ly = LANTERN[0] * W, LANTERN[1] * H
    lspot = np.exp(-(((xx - lx) / 150) ** 2 + ((yy - ly) / 170) ** 2))[..., None]
    par_close = Par(imgs['0_penjaga'], (0.45, 0.4))
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', f'{TMP}/v.mp4'], stdin=subprocess.PIPE)
    frames = range(0, nF, 12) if preview else range(nF)
    if preview: prev_comp = None
    last = None; prev_k = 0; xf_from = None; prev_comp = None
    hz_far = np.clip(1 - np.abs(yy / H - 0.42) / 0.22, 0, 1) * 0.9 + 0.15        # kabut tebal di cakrawala
    hz_near = np.clip((yy / H - 0.65) / 0.35, 0, 1) * 0.5                          # kabut tanah dekat kamera
    ang = np.arctan2(yy - ly, xx - lx); dist = np.hypot(xx - lx, yy - ly)
    rays = (0.5 + 0.5 * np.cos(ang * 9 + 0.7) ** 8) * np.exp(-dist / 520) * (dist > 40)  # berkas cahaya lentera
    for fi in frames:
        t = fi / FPS
        if t >= D + 0.2 + T_CLOSE:
            fr = EC.frame(t - (D + 0.2 + T_CLOSE), under=last)
            enc.stdin.write(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB).tobytes()); continue
        if t >= D + 0.2:  # penutup T1: api lentera padam ditiup angin, asap naik, sisa '?' samar
            u = (t - D - 0.2) / T_CLOSE
            fr = par_close.frame(par_close.sw / 2, par_close.sh / 2, 1.03 + 0.05 * ease(u), 0, 0, 0.05).astype(np.float32)
            lvl = 1.0 - ease((u - 0.1) / 0.45)          # api meredup
            fl = 0.85 + 0.15 * np.sin(t * 31) * np.sin(t * 7)
            fr = fr * (0.3 + 0.7 * lvl) * (1 - 0.85 * lspot * (1 - lvl)) + lspot * np.array([40, 140, 255]) * 0.6 * lvl * fl
            sm = smoke_layer(t, lx, ly) * ease(u / 0.4)
            fr = fr * (1 - 0.3 * sm[..., None]) + sm[..., None] * 140
            fr = np.clip(fr, 0, 255).astype(np.uint8)
        else:
            k = max(i for i in range(len(starts)) if starts[i] <= t)
            nm, mode = LINES[k][1], LINES[k][2]
            u = (t - starts[k]) / max(0.1, ends[k] - starts[k])
            if k in clips:
                pars[k].im = clips[k].at(t - starts[k])
            # adegan panjang: gerak kedua berbalik arah di paruh akhir (shot baru tiap ±3 dtk)
            if ends[k] - starts[k] > 4.2 and u > 0.5 and k not in clips:
                mode2 = {'push': 'pull', 'pull': 'push', 'tilt': 'push', 'pushsp': 'slide', 'slide': 'push', 'drift': 'push'}[mode]
                fr = camera(pars[k], (u - 0.5) * 2, mode2)
                if u - 0.5 < 0.08:  # crossfade halus antar gerak
                    a = (u - 0.5) / 0.08; fr = cv2.addWeighted(camera(pars[k], 1.0, mode), 1 - a, fr, a, 0)
            else:
                long_ = ends[k] - starts[k] > 4.2 and k not in clips
                fr = camera(pars[k], u * 2 if long_ else u, mode)
            if nm == '0_penjaga':  # api lentera berdenyut lembut
                fl = 0.88 + 0.12 * np.sin(t * 23) * np.sin(t * 7.3)
                fr = np.clip(fr.astype(np.float32) * (0.94 + 0.06 * fl) + lspot * np.array([30, 110, 230]) * 0.25 * fl, 0, 255).astype(np.uint8)
            if nm == '2_gps':  # LED GPS berkedip teal pelan
                b = 0.5 + 0.5 * np.sin(t * 5)
                spot = np.exp(-(((xx - 0.43 * W) / 90) ** 2 + ((yy - 0.655 * H) / 90) ** 2))[..., None]
                fr = np.clip(fr + spot * np.array([200, 230, 60]) * 0.35 * b, 0, 255).astype(np.uint8)
            if nm == '4_lebar' and k == 6:  # panas: gelombang udara tipis + rona hangat
                off = (np.sin(yy / 23 + t * 6) * 2.2 * (yy > H * 0.3)).astype(np.float32)
                fr = cv2.remap(fr, xx + off, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
                fr = np.clip(fr.astype(np.float32) * np.array([0.92, 1.0, 1.12]), 0, 255).astype(np.uint8)
            # transisi: crossfade 0,25 dtk dari frame terakhir adegan sebelumnya
            if k != prev_k: xf_from = last_raw.copy() if 'last_raw' in dir() else None; prev_k = k; xf_t0 = t
            if xf_from is not None and t - xf_t0 < 0.25:
                a = ease((t - xf_t0) / 0.25); fr = cv2.addWeighted(xf_from, 1 - a, fr, a, 0)
            last_raw = fr.copy()
            if t < 0.35:  # hook punch-zoom
                pz = 1.0 + 0.16 * (1 - t / 0.35) ** 2
                M = np.float32([[pz, 0, W / 2 * (1 - pz)], [0, pz, H / 2 * (1 - pz)]]); fr = cv2.warpAffine(fr, M, (W, H))
        # === sinematik (cinematic-3d-pipeline, versi 2.5D kode) ===
        ff = fr.astype(np.float32)
        # [4] kabut volumetrik: 2 lapis beda kecepatan (parallax), lebih tebal di bidang jauh/cakrawala
        o1 = int(t * 18) % W; o2 = int(t * 42) % W
        f_far = fog[:, o1:o1 + W].astype(np.float32); f_near = fog[:, o2:o2 + W].astype(np.float32)
        ff = ff + (f_far * hz_far + f_near * hz_near)[..., None] * np.array([0.85, 0.9, 0.95]) * 0.55
        # [3] key light bermotivasi: berkas cahaya amber dari lentera menembus kabut (god rays) di adegan Sang Penjaga
        if t < D + 0.2 + T_CLOSE:
            kk = max(i for i in range(len(starts)) if starts[i] <= t) if t < D + 0.2 else 7
            on_sp = LINES[kk][1] == '0_penjaga'
            lvl_r = 1.0 if t < D + 0.2 else max(0.0, 1.0 - ease(((t - D - 0.2) / T_CLOSE - 0.1) / 0.45))
            if on_sp and lvl_r > 0:
                ray = rays * (0.8 + 0.2 * np.sin(t * 9) * np.sin(t * 3.1))
                ff = ff + (ray * (f_far / 70 + 0.35))[..., None] * np.array([60, 150, 255]) * 0.32 * lvl_r
            elif not on_sp:  # sapuan cahaya rendah hangat pelan dari kiri bawah
                sw = np.exp(-(((xx * 0.8 + (H - yy) * 0.6) - (W * 0.2 + 600 * np.sin(t * 0.35))) / 260) ** 2)
                ff = ff * (1 + 0.06 * sw[..., None] * np.array([0.6, 0.9, 1.3]))
            # [5] pantulan: kilau spekular menyapu es/air (permukaan rata mengilap)
            if LINES[kk][1] == '1_es' and t < D + 0.2:
                lum = ff.mean(2); glint = np.clip((lum - 150) / 80, 0, 1)
                band = np.exp(-(((xx - yy * 0.35) - ((t * 260) % (W + 900) - 450)) / 90) ** 2)
                ff = ff + (glint * band)[..., None] * np.array([120, 170, 255]) * 0.5
        fr = np.clip(ff, 0, 255).astype(np.uint8)
        # [6] partikel 2 lapis kedalaman: jauh (kecil, pelan, blur) & dekat (besar, cepat, coretan gerak)
        lay = np.zeros((H // 2, W // 2, 3), np.uint8); lay2 = np.zeros_like(lay)
        for i_, (x, y0, v, ph, s_) in enumerate(dust):
            near = i_ % 3 == 0; vv = v * (2.2 if near else 0.6)
            x_ = (x + vv * t) % W; y = y0 + 10 * np.sin(t * 1.3 + ph); b = 0.4 + 0.4 * abs(np.sin(t * 2 + ph))
            col = (int(90 * b), int(150 * b), int(210 * b))
            if near:  # [7] motion blur partikel: coretan sepanjang arah gerak (shutter 180°)
                L_ = vv / FPS * 0.5
                cv2.line(lay2, (int((x_ - L_) / 2), int(y / 2)), (int(x_ / 2), int(y / 2)), col, max(1, int(s_ * 0.8)), cv2.LINE_AA)
            else:
                cv2.circle(lay, (int(x_ / 2), int(y / 2)), max(1, int(s_ / 3)), col, -1, cv2.LINE_AA)
        lay = cv2.GaussianBlur(cv2.resize(lay, (W, H)), (0, 0), 3); lay2 = cv2.GaussianBlur(cv2.resize(lay2, (W, H)), (0, 0), 1.5)
        fr = cv2.add(fr, cv2.add(lay, lay2))
        # [7] motion blur kamera: campur frame sebelumnya (setengah waktu frame) sebelum pixel
        if prev_comp is not None and t > 0.35 and not (t - xf_t0 < 0.05 if 'xf_t0' in dir() else False):
            fr = cv2.addWeighted(fr, 0.7, prev_comp, 0.3, 0)
        prev_comp = fr.copy()
        fr = (fr.astype(np.float32) * vig).astype(np.uint8)
        gr = cv2.resize(grain[fi % 8], (W, H), interpolation=cv2.INTER_NEAREST)
        fr = np.clip(fr.astype(np.int16) + gr[..., None], 0, 255).astype(np.uint8)
        fr = cv2.resize(cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_NEAREST)
        last = fr.copy()
        # teks (setelah pixel, tetap tajam)
        if t < 2.2:  # kartu KASUS #1 di detik 0 + sampul
            sc = 1.0 + 0.25 * max(0.0, 1 - t / 0.15)
            c2 = cv2.resize(card, (int(card.shape[1] * sc), int(card.shape[0] * sc)))
            x0 = (c2.shape[1] - W) // 2; c2 = c2[:, x0:x0 + W] if x0 > 0 else card
            paste(fr, c2, 470 - (c2.shape[0] - card.shape[0]) / 2, min(1.0, (2.2 - t) / 0.3))
            paste(fr, cover, 700, min(1.0, t / 0.12) * min(1.0, (2.2 - t) / 0.3))
        if t < D + 0.2:
            k = max(i for i in range(len(starts)) if starts[i] <= t); u = (t - starts[k]) / max(0.1, ends[k] - starts[k])
            if k in labels and t > 2.2:
                a = ease(u / 0.12) * min(1, (1 - u) / 0.1); paste(fr, labels[k], 475 + 20 * (1 - ease(u / 0.12)), a)
            if k == 6: paste(fr, hot, 430 + 24 * (1 - ease(u / 0.15)), ease(u / 0.15))
            if k == 7 and u < 0.55: paste(fr, ask, 430, ease(u / 0.1) * min(1, (0.55 - u) / 0.08))
            for s, e, im in subs:
                if s <= t < e and t >= 2.0: paste(fr, im, 1390); break
        if t < D + 0.2 + T_CLOSE: WM.paste(fr, t)
        enc.stdin.write(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB).tobytes())
    enc.stdin.close(); enc.wait()
    # ---------- audio ----------
    SR = 44100; n = int(TOT * SR); trk = np.zeros(n); tt = np.arange(n) / SR
    # alas: drone rendah tenang + denyut ±100 bpm lembut (tempo sedang)
    trk += 0.028 * (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt + 1)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * tt))
    beat = 60 / 100
    for b in np.arange(0, D, beat):
        i0 = int(b * SR); m = int(0.25 * SR)
        if i0 + m < n:
            tb = np.arange(m) / SR; trk[i0:i0 + m] += 0.12 * np.sin(2 * np.pi * (52 + 30 * np.exp(-tb * 30)) * tb) * np.exp(-tb * 14)
    def hs(kind, at, vol):
        s = HS.make(kind, SR) * vol; i0 = int(at * SR); m = min(len(s), n - i0)
        if m > 0 and i0 >= 0: trk[i0:i0 + m] += s[:m]
    st = lambda i: starts[i]
    hn = int(1.2 * SR); th = np.arange(hn) / SR
    trk[:hn] += 0.45 * np.sin(2 * np.pi * (38 + 40 * np.exp(-th * 9)) * th) * np.exp(-th * 3.2)
    hs('hit_kecil', 0.0, 0.7)                                   # cap KASUS
    S.place(trk, 'angin_melolong', 0, gain=-26, fade=1.0, loop_to=D + 0.2 + T_CLOSE)
    S.place(trk, 'kerikil_seret', 0.3, gain=-14)                # batu terseret
    for i in range(1, 8): hs('whoosh', st(i) - 0.2, 0.22)
    hs('tik', st(3) + 0.3, 0.6); hs('tik', st(3) + 1.0, 0.5)   # bip GPS
    S.place(trk, 'kerikil_seret', st(4) + 1.2, gain=-12)
    S.place(trk, 'kaca_pecah_2', st(5) + 0.9, gain=-24)        # es retak (lembut)
    S.place(trk, 'angin_hutan_kencang', st(5) + 1.5, gain=-22)
    hs('riser', st(6) - 1.2, 0.25); hs('boom_sub', st(6), 0.35)
    S.place(trk, 'api_whoosh', D + 0.4, gain=-13)               # angin meniup api
    S.place(trk, 'lonceng_pukul', D + 0.2 + T_CLOSE + 0.9, gain=-15)
    env = np.convolve(np.abs(np.pad(na, (0, max(0, n - len(na))))[:n] if sr0 == SR else np.zeros(n)), np.ones(2205) / 2205, mode='same')
    nn = np.zeros(n)
    if sr0 != SR:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', narr, '-ar', str(SR), '-ac', '1', f'{TMP}/n44.wav'], check=True)
        na = wavfile.read(f'{TMP}/n44.wav')[1].astype(np.float32) / 32768
        env = np.convolve(np.abs(np.pad(na, (0, max(0, n - len(na))))[:n]), np.ones(2205) / 2205, mode='same')
    nn[:min(n, len(na))] = na[:n] * 0.95
    duck = 1 - 0.45 * np.clip(env / (np.percentile(env, 90) + 1e-6), 0, 1)
    mix = nn + trk * duck
    mix = mix / max(1.0, np.max(np.abs(mix)) / 0.97)
    wavfile.write(f'{TMP}/a.wav', SR, (mix * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/a.wav', '-af', 'loudnorm=I=-14:TP=-1.5', '-ar', '44100', f'{TMP}/a14.wav'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/v.mp4', '-i', f'{TMP}/a14.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    json.dump({'spans': spans, 'starts': starts, 'durasi': TOT, 'veo': list(clips)}, open(out + '.json', 'w'))
    print('selesai', out, round(TOT, 1), 'dtk')


if __name__ == '__main__':
    main()
