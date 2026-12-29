"""29-1 Lampu Sensor Gerak (cerita-produk, keranjang kuning). 1080x1920, 30 fps.
Pakai: python3 build_lampu.py narr.wav out.mp4 [--preview]
Turunan rebranding/build_308.py: parallax 2.5D (remap berbasis kedalaman), lampu berkedip, watermark & EndCard.
"""
import sys, os, re, subprocess, json
import numpy as np, cv2
from scipy.io import wavfile

HERE = '/home/claude/k29'
ROOT = '/home/claude/barangworthit-media/theunanswered'
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'rebranding'))
import sfx_lib as S
import horror_sfx as HS
from logo_anim import Watermark, EndCard
from build_308 import assign, text_img, paste, phrases, GOLD
WM = Watermark(400); EC = EndCard()
W, H, FPS = 1080, 1920, 30
A = os.path.join(HERE, 'aset'); RB = os.path.join(ROOT, 'rebranding', 'aset_flow')
TMP = '/tmp/lampu29'; os.makedirs(TMP, exist_ok=True)

# (teks, gambar, gerak, titik hilang, posisi lampu (fraksi) atau None, Sang Penjaga?)
LINES = [
    ('Jam dua pagi, lampu lorong ini menyala sendiri… padahal rumahnya kosong.', 'lorong_lampu', 'push', (0.45, 0.42), (0.775, 0.40), False),
    ('Aku Sang Penjaga. Lampu ini dirancang menyala saat sensornya menangkap gerakan.', 'sp_pegang_lampu', 'pushsp', (0.5, 0.3), None, True),
    ('Kebanyakan sensornya menangkap panas inframerah dari benda hangat yang bergerak.', 'sensor_dekat', 'slide', (0.3, 0.45), (0.68, 0.40), False),
    ('Tapi yang bikin merinding… malam itu, lorongnya kosong.', 'sp_menoleh', 'push', (0.6, 0.45), None, True),
    ('Ia menyala tiga kali. Setiap kali aku menoleh, tidak ada siapa-siapa.', 'lorong_bayangan', 'creep', (0.52, 0.45), (0.335, 0.385), False),
    ('Sejak itu, lampu ini kupasang di setiap lorong yang kujaga: menyala saat ada gerakan, padam sendiri saat sepi.', 'sp_pasang_lampu', 'pull', (0.4, 0.4), (0.13, 0.33), True),
    ('Lampunya ada di keranjang kuning. Kalau malam ini lampumu menyala sendiri… kamu cek, atau pura-pura tidur?', 'sp_pegang_lampu@lampu', 'push', (0.5, 0.5), None, True),
    ('Ada pertanyaan yang memang tidak pernah dijawab. Ini The Unanswered.', 'sp_ssst', 'pendant', (0.5, 0.4), None, True),
]
SPOKEN = [l[0] for l in LINES]
CROPS = {'lampu': (0.33, 0.33, 1.0, 0.95)}


def load(name):
    key = None
    if '@' in name: name, key = name.split('@')
    p = os.path.join(RB, name[3:] + '.jpg') if name.startswith('RB:') else os.path.join(A, name + '.jpg')
    im = cv2.imread(p)
    if key:
        x0, y0, x1, y1 = CROPS[key]; h, w = im.shape[:2]
        im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    h, w = im.shape[:2]; s = max(W / w, H / h) * 1.15
    im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_LANCZOS4)
    im = cv2.addWeighted(im, 1.3, cv2.GaussianBlur(im, (0, 0), 1.4), -0.3, 0)
    return im


class Par:
    """parallax 2.5D: kedalaman = jarak dari titik hilang (tepi = dekat). Remap dengan pergeseran & zoom per kedalaman."""
    def __init__(self, im, vp):
        self.im = im; h, w = im.shape[:2]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.xx, self.yy = xx, yy
        d = np.sqrt(((xx / W - vp[0]) / 0.7) ** 2 + ((yy / H - vp[1]) / 0.9) ** 2)
        self.near = np.clip(d, 0, 1) ** 1.3  # 0 jauh .. 1 dekat
        self.near = cv2.GaussianBlur(self.near, (0, 0), 25)
        self.sw, self.sh = w, h

    def frame(self, cx, cy, zoom, dx, dy, dz):
        """cx,cy pusat (px gambar), zoom dasar, dx/dy geser kamera (px), dz dolly (lapisan dekat membesar lebih)."""
        z = zoom * (1 + dz * self.near)
        sc = (W / (self.sw / 1.15)) * z
        mx = (self.xx - W / 2) / sc + cx - dx * self.near / sc
        my = (self.yy - H / 2) / sc + cy - dy * self.near / sc
        return cv2.remap(self.im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def chunks_from_silence(path, n, d=0.17):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", f"silencedetect=noise=-40dB:d={d}", "-f", "null", "-"], capture_output=True, text=True).stderr
    ss = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", out)]; se = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", out)]
    sr, a = wavfile.read(path); D = len(a) / sr; ch = []; cur = 0.0
    for s_, e_ in zip(ss, se):
        if s_ > cur + 0.05: ch.append([cur, s_])
        cur = e_
    if D > cur + 0.05: ch.append([cur, D])
    return ch, D


def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def camera(par, u, mode):
    e = ease(u); w, h = par.sw, par.sh
    if mode == 'push': return par.frame(w / 2, h / 2, 1.0 + 0.06 * e, 30 * (e - .5), 0, 0.10 * e)
    if mode == 'pushsp': return par.frame(w / 2, h * 0.47, 1.02 + 0.10 * e, -40 * (e - .5), 20 * (e - .5), 0.08 * e)
    if mode == 'slide': return par.frame(w * (0.53 - 0.06 * e), h / 2, 1.06, 60 * (e - .5), 0, 0.05)
    if mode == 'creep': return par.frame(w / 2, h / 2, 1.0 + 0.10 * e, 0, -20 * e, 0.12 * e)
    if mode == 'pull': return par.frame(w / 2, h / 2, 1.10 - 0.08 * e, -30 * (e - .5), 0, 0.10 * (1 - e))
    if mode == 'pendant': return par.frame(w * 0.545, h * (0.5 + 0.30 * e), 1.0 + 1.2 * e * e, 0, 0, 0)
    return par.frame(w / 2, h / 2, 1.04, 0, 0, 0)


def light_off(fr, lamp, level):
    """level 1 = menyala, 0 = padam: gelapkan bingkai & redam titik lampu."""
    if level >= 0.999: return fr
    f = fr.astype(np.float32)
    lx, ly = int(lamp[0] * W), int(lamp[1] * H)
    yy, xx = np.ogrid[0:H, 0:W]
    spot = np.exp(-(((xx - lx) / 260.0) ** 2 + ((yy - ly) / 340.0) ** 2))[..., None]
    dark = f * (0.22 - 0.15 * spot)
    return np.clip(dark + (f - dark) * level, 0, 255).astype(np.uint8)


def glow(fr, lamp, k):
    if k <= 0: return fr
    lay = np.zeros((H // 4, W // 4), np.float32)
    cv2.circle(lay, (int(lamp[0] * W / 4), int(lamp[1] * H / 4)), 10, 1.0, -1)
    lay = cv2.resize(cv2.GaussianBlur(lay, (0, 0), 22), (W, H)) * k
    return cv2.add(fr, np.dstack([lay * 120, lay * 200, lay * 255]).astype(np.uint8))


def cart_label():
    from PIL import Image, ImageDraw, ImageFont
    f1 = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf', 64)
    f2 = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf', 44)
    im = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, x1 = 150, W - 150
    d.rounded_rectangle((x0, 20, x1, 230), 36, fill=(250, 204, 21, 245), outline=(0, 0, 0, 255), width=6)
    # ikon keranjang sederhana
    cx, cy = x0 + 95, 118
    d.line((cx - 50, cy - 40, cx - 32, cy - 40, cx - 15, cy + 25, cx + 45, cy + 25, cx + 55, cy - 20, cx - 25, cy - 20), fill=(20, 20, 20), width=9, joint='curve')
    d.ellipse((cx - 15, cy + 35, cx + 3, cy + 53), fill=(20, 20, 20)); d.ellipse((cx + 30, cy + 35, cx + 48, cy + 53), fill=(20, 20, 20))
    d.text((x0 + 185, 40), 'LAMPU SENSOR GERAK', font=f1, fill=(20, 20, 20))
    d.text((x0 + 185, 135), 'ADA DI KERANJANG KUNING', font=f2, fill=(110, 30, 20))
    a = np.array(im); return a  # RGBA


def main():
    narr, out = sys.argv[1], sys.argv[2]; preview = '--preview' in sys.argv
    ch = json.load(open(narr + '.chunks.json')); D = wavfile.read(narr)[1].shape[0] / 44100
    spans = assign(ch, SPOKEN)
    sr, na = wavfile.read(narr); na = na.astype(np.float32) / 32768
    END = 1.7; TOT = D + END; nF = int(TOT * FPS)
    starts = [0.0] + [spans[i][0] - 0.10 for i in range(1, len(spans))]
    ends = starts[1:] + [D]
    pars = [Par(load(l[1]), l[3]) for l in LINES]
    par_empty = Par(load('lorong_lampu'), LINES[0][3])
    vid_ssst = None
    cover = text_img([("JAM 2 PAGI.", GOLD), ("LAMPU INI MENYALA", (255, 255, 255)), ("SENDIRI… SIAPA LEWAT?", (255, 255, 255))], 96)
    subs = []
    for t_, (s, e) in zip(SPOKEN, spans):
        ph = []
        for p in phrases(t_):
            ws = p.split()
            if len(p) > 24 and len(ws) > 1: ph += [' '.join(ws[:len(ws) // 2]), ' '.join(ws[len(ws) // 2:])]
            else: ph.append(p)
        L = sum(len(p) for p in ph); cur = s
        for p in ph:
            d = (e - s) * len(p) / L; subs.append((cur, cur + d, text_img([(p.upper(), (255, 255, 255))], 76, stroke=7))); cur += d
    q = text_img([("CEK  /  PURA-PURA TIDUR?", GOLD)], 96)
    cart = cart_label()
    tiga = text_img([("3×", GOLD)], 170)
    rng = np.random.default_rng(29)
    fog = cv2.GaussianBlur(rng.random((H // 8, W // 4)).astype(np.float32), (0, 0), 5)
    fog = cv2.resize((fog - fog.min()) / (fog.max() - fog.min()), (W * 2, H)); fog = (fog ** 2 * 60).astype(np.uint8)
    grain = [(rng.normal(0, 6, (H // 2, W // 2))).astype(np.int16) for _ in range(8)]
    emb = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(25, 70), rng.uniform(0, 6.3), rng.uniform(1.5, 3.5)) for _ in range(45)]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = (1 - 0.5 * np.clip(((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (H * 0.72)) ** 2, 0, 1)).astype(np.float32)[..., None]
    # pola kedip lampu adegan 5: 3 nyala (siluet terlihat di nyala 1 & 2, nyala 3 = lorong kosong)
    s5, e5 = starts[4], ends[4]; L5 = e5 - s5
    pulses = [(s5 + L5 * a, s5 + L5 * a + 0.55) for a in (0.02, 0.30, 0.58)]
    clicks = []
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', f'{TMP}/v.mp4'], stdin=subprocess.PIPE)
    frames = range(0, nF, 10) if preview else range(nF)
    last = None
    for fi in frames:
        t = fi / FPS
        if t >= D:  # kartu penutup
            fr = EC.frame(t - D, under=last)
            enc.stdin.write(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB).tobytes()); continue
        k = max(i for i in range(len(starts)) if starts[i] <= t)
        txt, nm, mode, vp, lamp, is_sp = LINES[k]
        u = (t - starts[k]) / max(0.1, ends[k] - starts[k])
        if k == 7 and vid_ssst is not None:
            vfps = vid_ssst.get(cv2.CAP_PROP_FPS) or 24; vn = int(vid_ssst.get(cv2.CAP_PROP_FRAME_COUNT))
            vid_ssst.set(cv2.CAP_PROP_POS_FRAMES, min(vn - 1, int((t - starts[k]) * vfps)))
            ok, vf = vid_ssst.read()
            h0, w0 = vf.shape[:2]; s_ = max(W / w0, H / h0) * 1.15
            pars[7].im = cv2.resize(vf, (int(w0 * s_), int(h0 * s_)))
        fr = camera(pars[k], u, mode)
        # efek lampu
        if k == 0:
            lv = 1.0 if t < 0.12 else (0.0 if t < 0.30 else (1.0 if t < 0.55 else (0.0 if t < 0.72 else (1.0 if t < 3.0 else (0.2 if t < 3.12 else 1.0)))))
            fr = glow(light_off(fr, lamp, lv), lamp, 0.5 * lv)
        elif k == 2:
            fr = glow(fr, lamp, 0.25 + 0.25 * (0.5 + 0.5 * np.sin(t * 6)))
        elif k == 4:
            on = [p for p in pulses if p[0] <= t < p[1]]
            if t >= pulses[2][0]:
                fr = camera(par_empty, min(1, (t - pulses[2][0]) / 2.5), 'push')
                lv = 1.0 if t > pulses[2][0] + 0.12 else 0.5
                fr = glow(light_off(fr, LINES[0][4], lv), LINES[0][4], 0.5 * lv)
            else:
                lv = 0.0
                if on:
                    tt = t - on[0][0]; lv = 0.3 if tt < 0.06 else (1.0 if tt < 0.45 else max(0, 1 - (tt - 0.45) / 0.1))
                fr = glow(light_off(fr, lamp, lv), lamp, 0.6 * lv)
            if pulses[0][0] <= t < pulses[0][0] + 1.4: paste(fr, tiga, 330, min(1, (t - pulses[0][0]) / 0.2) * min(1, (pulses[0][0] + 1.4 - t) / 0.3))
        elif k == 5:
            lv = 0.35 if u < 0.12 else 1.0
            fr = glow(light_off(fr, lamp, lv), lamp, 0.55 * lv)
        # transisi: kilat putih tipis pada pergantian adegan (potongan tegas)
        if k > 0 and t - starts[k] < 3 / FPS:
            fr = cv2.addWeighted(fr, 1.0, np.full_like(fr, 255), 0.18 * (1 - (t - starts[k]) * FPS / 3), 0)
        # hook punch-zoom
        if t < 0.4:
            pz = 1.0 + 0.2 * (1 - t / 0.4) ** 2
            M = np.float32([[pz, 0, W / 2 * (1 - pz)], [0, pz, H / 2 * (1 - pz)]]); fr = cv2.warpAffine(fr, M, (W, H))
        # kabut, bara, vignet, grain
        off = int(t * 20) % W; f1 = fog[:, off:off + W]
        fr = cv2.add(fr, cv2.merge([f1, f1, f1]) // 5)
        lay = np.zeros((H // 2, W // 2, 3), np.uint8)
        for x, y0, v, ph, s in emb:
            y = (y0 - v * t) % H; xx_ = x + 14 * np.sin(t * 1.2 + ph); b = 0.5 + 0.5 * abs(np.sin(t * 3 + ph))
            cv2.circle(lay, (int(xx_ / 2), int(y / 2)), max(1, int(s / 2)), (int(60 * b), int(150 * b), int(255 * b)), -1, cv2.LINE_AA)
        lay = cv2.resize(lay, (W, H)); fr = cv2.add(fr, cv2.add(lay, cv2.GaussianBlur(lay, (0, 0), 4)))
        fr = (fr.astype(np.float32) * vig).astype(np.uint8)
        gr = cv2.resize(grain[fi % 8], (W, H), interpolation=cv2.INTER_NEAREST)
        fr = np.clip(fr.astype(np.int16) + gr[..., None], 0, 255).astype(np.uint8)
        fr = cv2.resize(cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_NEAREST)  # pixel blok 4
        last = fr.copy()
        # teks
        if t < 2.8:
            cs = 1.0 + 0.05 * max(0.0, 1 - t / 0.18)
            cv_ = cover if cs == 1.0 else cv2.resize(cover, (int(cover.shape[1] * cs), int(cover.shape[0] * cs)))[:, int(cover.shape[1] * (cs - 1) / 2):int(cover.shape[1] * (cs - 1) / 2) + W]
            paste(fr, cv_, 420 - (cv_.shape[0] - cover.shape[0]) / 2, min(1.0, (2.8 - t) / 0.3))
        if k == 6:
            paste(fr, cart, 1080 + 40 * (1 - ease(u / 0.08)), min(1, u / 0.08))
            if u > 0.5: paste(fr, q, 330, min(1, (u - 0.5) / 0.1))
        for s, e, im in subs:
            if s <= t < e and t >= 2.6: paste(fr, im, 1440 if k == 6 else 1390); break
        WM.paste(fr, t)
        enc.stdin.write(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB).tobytes())
    enc.stdin.close(); enc.wait()
    # ---------- audio ----------
    SR = 44100; n = int(TOT * SR); trk = np.zeros(n); tt = np.arange(n) / SR
    trk += 0.03 * (np.sin(2 * np.pi * 41 * tt) + 0.6 * np.sin(2 * np.pi * 61.5 * tt + 1)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.08 * tt))
    def hs(kind, at, vol):
        s = HS.make(kind, SR) * vol; i0 = int(at * SR); m = min(len(s), n - i0)
        if m > 0 and i0 >= 0: trk[i0:i0 + m] += s[:m]
    st = lambda i: spans[i][0]
    hn = int(1.2 * SR); th = np.arange(hn) / SR
    trk[:hn] += 0.5 * np.sin(2 * np.pi * (38 + 40 * np.exp(-th * 9)) * th) * np.exp(-th * 3.2)
    for c in (0.0, 0.30, 0.72, 3.0): hs('tik', c, 0.9)        # saklar lampu berkedip di hook
    S.place(trk, 'dentum_jauh', 0.0, gain=-9, fade=0.0)
    S.place(trk, 'malam_desa', 0, gain=-27, fade=1.0, loop_to=TOT)
    S.place(trk, 'langkah_dalam', st(1) - 0.2, gain=-16)
    S.place(trk, 'langkah_dalam', st(1) + 0.35, gain=-18)
    hs('whoosh', st(1) - 0.25, 0.35); hs('whoosh', st(2) - 0.25, 0.3); hs('hit_kecil', st(3) - 0.1, 0.5)
    hs('statis_radio', st(2) + 0.2, 0.12); hs('tik', st(2) + 0.1, 0.6)
    hs('riser', st(3) - 1.5, 0.35); hs('stinger', spans[3][1] - 0.6, 0.45)
    S.place(trk, 'tangga_derit', st(3) + 0.4, gain=-20)
    for p in pulses: hs('tik', p[0], 1.0); hs('tik', p[1] - 0.08, 0.7)
    hs('detak', st(4), 0.55); hs('napas', st(4) + 1.0, 0.25)
    hs('boom_sub', pulses[2][0], 0.5)
    hs('whoosh', st(5) - 0.25, 0.3); hs('tik', st(5) + 0.15, 0.9); hs('hit_kecil', st(6) - 0.05, 0.5)
    S.place(trk, 'pintu_derit_buka', st(6) + (spans[6][1] - st(6)) * 0.5, gain=-20)
    hs('whoosh', st(7) - 0.25, 0.3)
    S.place(trk, 'lonceng_pukul', D + 1.0, gain=-15)
    S.place(trk, 'api_whoosh', D, gain=-12)
    trk[int(D * SR):int((D + 1.2) * SR)] += 0.4 * np.sin(2 * np.pi * (36 + 30 * np.exp(-np.arange(int(1.2 * SR)) / SR * 6)) * np.arange(int(1.2 * SR)) / SR) * np.exp(-np.arange(int(1.2 * SR)) / SR * 2.2)
    # ducking efek saat narasi
    env = np.convolve(np.abs(np.pad(na, (0, max(0, n - len(na))))[:n]), np.ones(2205) / 2205, mode='same')
    duck = 1 - 0.45 * np.clip(env / (np.percentile(env, 90) + 1e-6), 0, 1)
    nn = np.zeros(n); nn[:len(na)] = na[:n] * 0.95
    mix = nn + trk * duck
    mix = mix / max(1.0, np.max(np.abs(mix)) / 0.97)
    wavfile.write(f'{TMP}/a.wav', SR, (mix * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/a.wav', '-af', 'loudnorm=I=-14:TP=-1.5', '-ar', '44100', f'{TMP}/a14.wav'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/v.mp4', '-i', f'{TMP}/a14.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    json.dump({'spans': spans, 'durasi': TOT, 'pulses': pulses}, open(out + '.json', 'w'))
    print('selesai', out, round(TOT, 1), 'dtk')


if __name__ == '__main__':
    main()
