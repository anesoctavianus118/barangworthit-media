"""Mesin animasi 'Misteri Mary Celeste' — komposit lapisan dengan OpenCV.
Kamera pelan (zoom/pan), parallax, kabut bergerak, cahaya bulan, film grain, fade, subtitle."""
import json, math, os, subprocess, sys
import numpy as np, cv2

W, H, FPS = 1080, 1920, 30
LW, LH = 1296, 2304
L = "layers"
TL = json.load(open("timeline_s.json"))
END = TL[-1]["end"] + 2.2
TXT = "txt"; os.makedirs(TXT, exist_ok=True)


def load(name):
    im = cv2.imread(os.path.join(L, name + ".png"), cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 3:
        im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    return im


LAY = {n: load(n) for n in ["sky", "sea_far", "sea_near", "ship_far", "ship_near", "ship_dg", "map", "people",
                            "deck", "hold", "barrels", "slate", "theory_bg"]}


def cam(img, zoom=1.0, cx=0.5, cy=0.5, rot=0.0, out=(W, H)):
    """Ambil jendela kamera dari lapisan 1296x2304 -> 1080x1920 (RGBA)."""
    s = (W / LW) * zoom
    M = cv2.getRotationMatrix2D((LW * cx, LH * cy), rot, s)
    M[0, 2] += W / 2 - LW * cx; M[1, 2] += H / 2 - LH * cy
    return cv2.warpAffine(img, M, out, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def over(base, top, alpha=1.0):
    a = top[:, :, 3:4].astype(np.float32) / 255 * alpha
    base[:] = (base.astype(np.float32) * (1 - a) + top[:, :, :3].astype(np.float32) * a).astype(np.uint8)
    return base


# ---------- kabut (noise multi-oktaf, dibuat sekali) ----------
rng = np.random.default_rng(4)
def fog_tex(seed, scale):
    r = np.random.default_rng(seed); acc = np.zeros((H // 4, W // 2), np.float32)
    for o, amp in [(4, 1.0), (8, .5), (16, .25), (32, .12)]:
        n = r.random((max(2, (H // 4) // (o * scale // 4 + 1)), max(2, (W // 2) // (o * scale // 4 + 1)))).astype(np.float32)
        acc += cv2.resize(n, (W // 2, H // 4), interpolation=cv2.INTER_CUBIC) * amp
    acc = (acc - acc.min()) / (acc.max() - acc.min())
    acc = cv2.GaussianBlur(acc, (0, 0), 6)
    acc = np.clip((acc - 0.35) * 1.8, 0, 1)
    big = cv2.resize(acc, (W * 2, H), interpolation=cv2.INTER_CUBIC)
    return np.concatenate([big[:, :W], big[:, :W][:, ::-1]], axis=1)  # tileable 2W
FOG1, FOG2 = fog_tex(1, 6), fog_tex(2, 3)
FOGCOL = np.array([150, 140, 128], np.float32)  # BGR abu kebiruan


def fog(img, t, dens=0.5, band=None, speed=1.0):
    off1 = int((t * 22 * speed) % W); off2 = int((t * 40 * speed) % W)
    f = FOG1[:, off1:off1 + W] * 0.6 + FOG2[:, off2:off2 + W] * 0.5
    if band is not None:  # kabut lebih tebal di area tertentu (y0,y1)
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        f = f * (0.35 + 0.65 * np.exp(-((y - band) ** 2) / 0.04))
    a = np.clip(f * dens, 0, 0.85)[:, :, None]
    img[:] = (img.astype(np.float32) * (1 - a) + FOGCOL * a).astype(np.uint8)


# ---------- efek akhir ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.75 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.58)) ** 2, 0, 1))[:, :, None]
GRAIN = [rng.normal(0, 9, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
def grade(img, t):
    f = img.astype(np.float32)
    # grading: dorong bayangan ke navy, sorotan sedikit dingin
    f = f * np.array([1.05, 0.98, 0.92]) + np.array([10, 4, 0])
    f *= VIG
    g = cv2.resize(GRAIN[int(t * FPS) % 6], (W, H), interpolation=cv2.INTER_NEAREST)[:, :, None]
    f += g
    return np.clip(f, 0, 255).astype(np.uint8)


# ---------- teks (dirender sekali lewat rsvg) ----------
CACHE = {}
def text_img(txt, size=64, color="#FFFFFF", family="Montserrat", weight=900, width=1060, shadow=True, spacing=0, italic=False):
    key = (txt, size, color, family, weight, shadow, spacing, italic)
    if key in CACHE: return CACHE[key]
    lines = txt.split("\n"); lh = size * 1.22; h = int(lh * len(lines) + size * 0.9)
    esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;")
    sh = ('<filter id="s" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>' if shadow else "")
    body = ""
    for i, ln in enumerate(lines):
        y = size * 1.0 + i * lh
        attrs = (f'x="{width/2}" y="{y:.0f}" font-family="{family}" font-weight="{weight}" font-size="{size}" '
                 f'text-anchor="middle" letter-spacing="{spacing}"' + (' font-style="italic"' if italic else ""))
        if shadow:
            body += f'<text {attrs} fill="#000" opacity="0.95" filter="url(#s)">{esc(ln)}</text>'
            body += f'<text {attrs} fill="#000" stroke="#000" stroke-width="{size*0.12:.0f}" opacity="0.65">{esc(ln)}</text>'
        body += f'<text {attrs} fill="{color}">{esc(ln)}</text>'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}"><defs>{sh}</defs>{body}</svg>'
    p = os.path.join(TXT, f"t{len(CACHE)}.svg"); open(p, "w").write(svg)
    subprocess.run(["rsvg-convert", p, "-o", p[:-4] + ".png"], check=True)
    im = cv2.imread(p[:-4] + ".png", cv2.IMREAD_UNCHANGED); CACHE[key] = im
    return im


def place(img, tim, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.01: return
    t = tim if scale == 1.0 else cv2.resize(tim, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    h, w = t.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xs, ys = max(0, x0), max(0, y0); xe, ye = min(W, x0 + w), min(H, y0 + h)
    if xe <= xs or ye <= ys: return
    sub = t[ys - y0:ye - y0, xs - x0:xe - x0]
    a = sub[:, :, 3:4].astype(np.float32) / 255 * alpha
    reg = img[ys:ye, xs:xe].astype(np.float32)
    img[ys:ye, xs:xe] = (reg * (1 - a) + sub[:, :, :3].astype(np.float32) * a).astype(np.uint8)


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


# ---------- subtitle: potongan 2-5 kata, waktu dibagi per chunk suara ----------
SUBS = []
for s in TL:
    words = s["text"].replace("seribu tujuh ratus", "±1.700").replace("tujuh November", "7 November") \
        .replace("empat Desember", "4 Desember").replace("dua puluh lima November", "25 November") \
        .replace("enam bulan", "6 bulan").replace("sembilan tong", "9 tong").replace("Sepuluh orang", "10 orang") \
        .replace("dua tahun", "2 tahun").replace("tujuh awak", "7 awak").split()
    groups, cur = [], []
    for w_ in words:
        if cur and (len(" ".join(cur + [w_])) > 22 or len(cur) >= 4):
            groups.append(cur); cur = []
        cur.append(w_)
        if w_.endswith((",", ".", "?")) and len(cur) >= 2:
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    tot = sum(len(" ".join(g)) for g in groups); t0, t1 = s["start"], s["end"]; acc = 0
    for g in groups:
        a = t0 + (t1 - t0) * acc / tot; acc += len(" ".join(g)); b = t0 + (t1 - t0) * acc / tot
        SUBS.append((a, b + 0.12, " ".join(g)))


def subtitle(img, t):
    for a, b, txt in SUBS:
        if a <= t < b:
            k = ease((t - a) / 0.12) * (1 - ease((t - b + 0.1) / 0.1))
            place(img, text_img(txt, 66), W / 2, 720, alpha=k, scale=0.96 + 0.04 * ease((t - a) / 0.2))
            return


def S(i): return TL[i]["start"]
def E(i): return TL[i]["end"]

# batas adegan (mulai, selesai, nama)
SCENES = [
    (0.0, S(2) - 0.2, "open"), (S(2) - 0.2, S(3) - 0.2, "title"), (S(3) - 0.2, S(4) - 0.2, "map"),
    (S(4) - 0.2, S(5) - 0.2, "people"), (S(5) - 0.2, S(6) - 0.2, "deigratia"), (S(6) - 0.2, S(10) - 0.2, "deck"),
    (S(10) - 0.2, S(12) - 0.2, "hold"), (S(12) - 0.2, S(13) - 0.2, "slate"), (S(13) - 0.2, S(14) - 0.2, "barrels"),
    (S(14) - 0.2, S(17) - 0.2, "theory"), (S(17) - 0.2, END + 1, "end"),
]


def seascape(t, lt, d, zoom0=1.0, zoom1=1.12, ship="ship_far", ship_scale=1.0, cx_ship=0.5, extra=None):
    k = lt / max(d, 0.1)
    img = cam(LAY["sky"], zoom0 + (zoom1 - zoom0) * k * 0.5, 0.5, 0.45)[:, :, :3].copy()
    over(img, cam(LAY["sea_far"], zoom0 + (zoom1 - zoom0) * k * 0.7, 0.5 + 0.01 * math.sin(t * .3), 0.5))
    bob = math.sin(t * 1.1) * 0.004; roll = math.sin(t * 0.8) * 1.6
    over(img, cam(LAY[ship], (zoom0 + (zoom1 - zoom0) * k) * ship_scale, cx_ship - 0.02 * k, 0.5 + bob, rot=roll))
    if extra: extra(img)
    over(img, cam(LAY["sea_near"], zoom0 + (zoom1 - zoom0) * k * 1.2, 0.5 + 0.02 * math.sin(t * .5), 0.5 + 0.003 * math.sin(t * 1.3)))
    return img


def scene(name, t, lt, d):
    if name == "open":
        img = seascape(t, lt, d, 1.0, 1.25, "ship_far")
        fog(img, t, 0.75, band=0.62)
        return img
    if name == "title":
        img = seascape(t, lt, d, 1.0, 1.08, "ship_near", 1.0, 0.5)
        fog(img, t, 0.45, band=0.7)
        k = ease((lt - 0.2) / 0.8)
        place(img, text_img("MARY CELESTE", 104, "#C9A961", "Noto Serif CJK JP", 700, spacing=10), W / 2, 1180, alpha=k)
        place(img, text_img("BRIGANTINE · 1872", 40, "#DCE3EA", "Montserrat", 600, spacing=8), W / 2, 1290, alpha=k * 0.85)
        return img
    if name == "map":
        k = lt / d
        img = cam(LAY["map"], 1.05 + 0.08 * k, 0.5, 0.5)[:, :, :3].copy()
        # rute New York -> Azores -> Genoa (dianimasikan), koordinat layar
        pts = np.array([[160, 620], [420, 820], [640, 960], [820, 900], [960, 760]], np.float32)
        prog = ease((lt - 0.3) / (d * 0.75)); seg = prog * (len(pts) - 1)
        lay = img.copy()
        for i in range(int(seg)):
            cv2.line(lay, tuple(pts[i].astype(int)), tuple(pts[i + 1].astype(int)), (97, 169, 201), 5, cv2.LINE_AA)
        if seg < len(pts) - 1:
            i = int(seg); f = seg - i; p = pts[i] + (pts[i + 1] - pts[i]) * f
            cv2.line(lay, tuple(pts[i].astype(int)), tuple(p.astype(int)), (97, 169, 201), 5, cv2.LINE_AA)
            cv2.circle(lay, tuple(p.astype(int)), 12, (150, 220, 240), -1, cv2.LINE_AA)
        img[:] = cv2.addWeighted(lay, 0.9, img, 0.1, 0)
        place(img, text_img("NEW YORK", 36, "#C9A961", "Montserrat", 800, shadow=True, spacing=4), 200, 580, ease(lt / .5))
        place(img, text_img("AZORES", 32, "#C9A961", "Montserrat", 800, spacing=4), 650, 1010, ease((lt - d * .45) / .5))
        place(img, text_img("GENOA", 36, "#C9A961", "Montserrat", 800, spacing=4), 960, 710, ease((lt - d * .7) / .5))
        place(img, text_img("7 NOVEMBER 1872", 54, "#DCE3EA", "Noto Serif CJK JP", 700, spacing=4), W / 2, 1450, ease((lt - .2) / .6))
        place(img, text_img("±1.700 TONG ALKOHOL", 42, "#C9A961", "Montserrat", 800, spacing=3), W / 2, 1540, ease((lt - d * .5) / .6))
        fog(img, t, 0.18)
        return img
    if name == "people":
        img = cam(LAY["people"], 1.35 + 0.06 * lt / d, 0.5, 0.58)[:, :, :3].copy()
        # siluet muncul bertahap dari kiri ke kanan
        reveal = ease(lt / (d * 0.8)) * W * 1.1
        mask = np.clip((reveal - xx) / 120, 0, 1)[:, :, None]
        base = np.clip(cam(LAY["people"], 1.35 + 0.06 * lt / d, 0.5, 0.58)[:, :, :3].astype(np.float32) * 1.6, 0, 255).astype(np.uint8)
        dark = (base.astype(np.float32) * 0.15)
        img[:] = (dark * (1 - mask) + base.astype(np.float32) * mask).astype(np.uint8)
        fog(img, t, 0.3, band=0.8)
        place(img, text_img("10 ORANG DI ATAS KAPAL", 48, "#C9A961", "Montserrat", 800, spacing=4), W / 2, 1420, ease((lt - d * .6) / .6))
        return img
    if name == "deigratia":
        k = lt / d
        def dg(img):
            over(img, cam(LAY["ship_dg"], 1.0 + 0.05 * k, 0.62 - 0.12 * k, 0.5 + math.sin(t) * .003, rot=math.sin(t * .9) * 1.2))
        img = seascape(t, lt, d, 1.0, 1.06, "ship_far", 1.0, 0.32, extra=dg)
        fog(img, t, 0.6, band=0.6)
        place(img, text_img("4 DESEMBER 1872", 54, "#DCE3EA", "Noto Serif CJK JP", 700, spacing=4), W / 2, 1450, ease((lt - .3) / .6))
        place(img, text_img("DEI GRATIA", 36, "#C9A961", "Montserrat", 800, spacing=6), W / 2, 1530, ease((lt - .8) / .6))
        return img
    if name == "deck":
        k = lt / d
        t_pan = ease((t - (S(9) - 0.3)) / 1.2)  # geser ke dewi-dewi sekoci saat kalimat "sekoci hilang"
        img = cam(LAY["deck"], 1.0 + 0.15 * k + 0.25 * t_pan, 0.5 + 0.33 * t_pan, 0.55 - 0.03 * t_pan)[:, :, :3].copy()
        fog(img, t, 0.45, band=0.45, speed=0.6)
        if t_pan > 0.5:
            place(img, text_img("SEKOCI HILANG", 46, "#C9A961", "Montserrat", 800, spacing=5), W / 2, 1460, ease((t_pan - .5) / .3))
        return img
    if name == "hold":
        k = lt / d
        img = cam(LAY["hold"], 1.0 + 0.12 * k, 0.5, 0.6 - 0.05 * k)[:, :, :3].copy()
        flick = 0.92 + 0.08 * math.sin(t * 13) * math.sin(t * 7.3)
        img[:] = np.clip(img.astype(np.float32) * flick, 0, 255).astype(np.uint8)
        fog(img, t, 0.15)
        place(img, text_img("PERSEDIAAN 6 BULAN", 46, "#C9A961", "Montserrat", 800, spacing=4), W / 2, 1480, ease((lt - .4) / .6))
        return img
    if name == "slate":
        k = lt / d
        img = cam(LAY["slate"], 1.0 + 0.2 * k, 0.5, 0.48 + 0.04 * k, rot=-1 + 2 * k)[:, :, :3].copy()
        fog(img, t, 0.12)
        return img
    if name == "barrels":
        k = lt / d
        img = cam(LAY["barrels"], 1.05 + 0.1 * k, 0.5, 0.52)[:, :, :3].copy()
        pulse = 0.85 + 0.15 * math.sin(t * 4)
        img[:] = np.clip(img.astype(np.float32) * pulse, 0, 255).astype(np.uint8)
        place(img, text_img("9 TONG KOSONG", 58, "#C9A961", "Montserrat", 900, spacing=5), W / 2, 1520, ease((lt - d * .45) / .5))
        return img
    if name == "theory":
        k = lt / d
        tilt = 0.0
        if t > S(15) - 0.2:  # teori 2: kapal dikira tenggelam
            tilt = 4 * ease((t - S(15)) / 2.0)
        img = cam(LAY["theory_bg"], 1.0, 0.5, 0.45)[:, :, :3].copy()
        over(img, cam(LAY["sea_far"], 1.05, 0.5, 0.5))
        over(img, cam(LAY["ship_near"], 1.0 + 0.1 * k, 0.5, 0.5 + math.sin(t * 1.2) * 0.004, rot=math.sin(t) * 1.5 + tilt))
        over(img, cam(LAY["sea_near"], 1.1, 0.5 + 0.02 * math.sin(t * .5), 0.5))
        if t < S(15) - 0.2:  # uap alkohol: kabut kehijauan naik dari lambung
            off = int((t * 60) % W)
            f = FOG2[:, off:off + W] * np.clip((yy - 700) / 900, 0, 1)
            a = np.clip(f * 0.6, 0, 0.6)[:, :, None]
            img[:] = (img.astype(np.float32) * (1 - a) + np.array([120, 150, 120], np.float32) * a).astype(np.uint8)
            lab = "TEORI 1: UAP ALKOHOL"
        elif t < S(16) - 0.2:
            lab = "TEORI 2: TAKUT TENGGELAM"
        else:
            lab = "HANYA TEORI"
        fog(img, t, 0.4, band=0.65)
        place(img, text_img(lab, 46, "#C9A961", "Montserrat", 800, spacing=5), W / 2, 1480, 1.0)
        return img
    if name == "end":
        k = lt / d
        img = seascape(t, lt, d, 1.12, 1.0, "ship_far", 1.0, 0.5)
        fog(img, t, 0.55 + 0.4 * ease((lt - 1.5) / 3), band=0.6)
        if t > S(18) - 0.1:
            q = ease((t - S(18)) / 0.8)
            place(img, text_img("APA YANG SEBENARNYA\nTERJADI?", 72, "#FFFFFF", "Montserrat", 900), W / 2, 1180, q)
            place(img, text_img("Tulis teorimu di kolom komentar", 42, "#C9A961", "Montserrat", 700), W / 2, 1400, ease((t - S(18) - 1.0) / 0.6))
        return img


def frame(t):
    cur = [s for s in SCENES if s[0] <= t < s[1]][0]
    img = scene(cur[2], t, t - cur[0], cur[1] - cur[0])
    # crossfade 0.5 dtk dari adegan sebelumnya
    i = SCENES.index(cur)
    if i > 0 and t - cur[0] < 0.5:
        p = SCENES[i - 1]
        prev = scene(p[2], t, t - p[0], p[1] - p[0])
        a = ease((t - cur[0]) / 0.5)
        img = cv2.addWeighted(img, a, prev, 1 - a, 0)
    if t >= SCENES[-1][0] and False: pass
    if cur[2] != "end" or t < S(18) - 0.1:
        subtitle(img, t)
    # watermark merek
    place(img, text_img("U?  THE UNANSWERED", 30, "#C9A961", "Montserrat", 800, shadow=True, spacing=4), 250, 118, 0.8)
    # fade dari hitam di awal & ke hitam di akhir
    fin = ease(t / 1.0) * (1 - ease((t - (END - 1.2)) / 1.2))
    img = (img.astype(np.float32) * fin).astype(np.uint8)
    return grade(img, t)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 2:
        for s in sys.argv[2:]:
            cv2.imwrite(os.path.join(out, f"c_{s}.jpg"), frame(float(s)), [cv2.IMWRITE_JPEG_QUALITY, 85])
    else:
        a, b = int(sys.argv[2]) if len(sys.argv) > 3 else 0, None
        n = int(END * FPS)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p", os.path.join(out, "video_only.mp4")],
                             stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait(); print("frames", n)
