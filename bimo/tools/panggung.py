"""PANGGUNG v2 — mesin animasi 2.5D seri Bimo (kamera hidup, kedalaman, DOF, cahaya, partikel, motion blur).

Konsep
- Dunia tersusun dari LAPISAN pada kedalaman d (d=1: bidang tokoh; d<1 depan; d>1 belakang).
  Setiap lapisan punya kanvas (cw x ch) piksel; pada kamera netral (x=y=z=0, zoom 1) lapisan tampil 1:1 di tengah layar.
- Kamera: x, y (geser, satuan piksel dunia pada d=1), z (dolly maju +), zoom (lensa), roll (derajat).
  Lapisan dekat bergeser & membesar lebih cepat daripada lapisan jauh -> parallax/kedalaman sungguhan.
- Lapisan STATIS (svg sekali -> PNG 2x, di-warp OpenCV) atau DINAMIS (fungsi t -> svg, dirender rsvg tiap frame
  langsung dengan transform kamera sehingga tetap tajam saat close-up).
- blur per lapisan (sigma px layar) = depth of field; post: grading, B/W, bloom, sinar cahaya, vignette, grain,
  motion blur otomatis dari kecepatan kamera (whip pan), guncangan.
- UI layar (subtitle 1 kata ala referensi, judul, kartu akhir) digambar di atas tanpa kamera.

Pakai: lihat bimo/tools/ep01v2_gajian.py. render(shot_fn, dur, out) / still(shot_fn, t, png).
shot_fn(t) -> dict(layers=[...], cam=dict(...), post=dict(...), ui=svg_str)
"""
import os, sys, math, subprocess, hashlib, tempfile
import numpy as np, cv2

W, H, FPS = 1080, 1920, 30
RES = 2.0                         # resolusi pra-render lapisan statis
_TMP = tempfile.mkdtemp(prefix="panggung_")
_CACHE = {}
FONTS = '<style>@font-face{}</style>'


def svg_doc(inner, w, h, bg=None):
    b = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{b}{inner}</svg>')


def rsvg(svg, w, h):
    """svg string -> RGBA uint8 (BGRA untuk OpenCV)."""
    p = os.path.join(_TMP, f"{os.getpid()}.svg")
    with open(p, "w") as f:
        f.write(svg)
    png = subprocess.run(["rsvg-convert", "-w", str(w), "-h", str(h), p], check=True, capture_output=True).stdout
    im = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 3:
        im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    return im


# ------------------------------------------------------------------ lapisan
def static(name, svg_inner, d, cw=1600, ch=2400, blur=0.0, alpha=1.0, bg=None):
    return dict(kind="static", name=name, svg=svg_inner, d=d, cw=cw, ch=ch, blur=blur, alpha=alpha, bg=bg)


def dyn(svg_inner, d, cw=1600, ch=2400, blur=0.0, alpha=1.0):
    return dict(kind="dyn", svg=svg_inner, d=d, cw=cw, ch=ch, blur=blur, alpha=alpha)


def layer_matrix(L, cam):
    d = L["d"]; z = cam.get("z", 0.0); zoom = cam.get("zoom", 1.0)
    den = max(0.05, d - z)
    S = zoom * d / den
    Tx = -zoom * cam.get("x", 0.0) / den
    Ty = -zoom * cam.get("y", 0.0) / den
    M = np.array([[S, 0, W / 2 - S * L["cw"] / 2 + Tx], [0, S, H / 2 - S * L["ch"] / 2 + Ty], [0, 0, 1]], np.float64)
    roll = cam.get("roll", 0.0)
    if roll:
        R = cv2.getRotationMatrix2D((W / 2, H / 2), roll, 1.0)
        M = np.vstack([R, [0, 0, 1]]) @ M
    return M


def _static_img(L):
    key = hashlib.md5((L["svg"] + str(L["cw"]) + str(L["ch"]) + str(L.get("bg"))).encode()).hexdigest()
    if key not in _CACHE:
        _CACHE[key] = rsvg(svg_doc(L["svg"], L["cw"], L["ch"], L.get("bg")), int(L["cw"] * RES), int(L["ch"] * RES))
    return _CACHE[key]


def render_layer(L, cam):
    M = layer_matrix(L, cam)
    if L["kind"] == "static":
        img = _static_img(L)
        Ms = M @ np.diag([1 / RES, 1 / RES, 1])
        out = cv2.warpAffine(img, Ms[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    else:
        a, b, c, d_, e, f = M[0, 0], M[1, 0], M[0, 1], M[1, 1], M[0, 2], M[1, 2]
        inner = f'<g transform="matrix({a:.5f},{b:.5f},{c:.5f},{d_:.5f},{e:.2f},{f:.2f})">{L["svg"]}</g>'
        out = rsvg(svg_doc(inner, W, H), W, H)
    s = L.get("blur", 0.0)
    if s > 0.6:
        out = blur_rgba(out, s)
    return out


def blur_rgba(img, s):
    """Gaussian premultiplied (tepi tidak menghitam); sigma besar dikerjakan di 1/4 resolusi."""
    f = img.astype(np.float32)
    a = f[:, :, 3:4] / 255.0
    pm = np.dstack([f[:, :, :3] * a, f[:, :, 3:4]])
    if s > 6:
        sm = cv2.resize(pm, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), s / 4)
        pm = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)
    else:
        pm = cv2.GaussianBlur(pm, (0, 0), s)
    al = np.clip(pm[:, :, 3:4], 1e-3, 255) / 255.0
    rgb = pm[:, :, :3] / al
    return np.dstack([np.clip(rgb, 0, 255), np.clip(pm[:, :, 3:4], 0, 255)]).astype(np.uint8)


def over(base, top, alpha=1.0):
    a = top[:, :, 3:4].astype(np.float32) * (alpha / 255.0)
    np.copyto(base, (base.astype(np.float32) * (1 - a) + top[:, :, :3].astype(np.float32) * a).astype(np.uint8))


# ------------------------------------------------------------------ post
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.55 * np.clip(((_xx - W / 2) / (W * 0.7)) ** 2 + ((_yy - H / 2) / (H * 0.62)) ** 2, 0, 1))[:, :, None]
_rng = np.random.default_rng(5)
GRAIN = [_rng.normal(0, 5, (H // 2, W // 2)).astype(np.float32) for _ in range(4)]


def rays(cx, cy, n=9, spread=0.55, length=2600, seed=1):
    """Tekstur sinar cahaya (god rays) 0..1, dibuat sekali per parameter."""
    key = ("rays", cx, cy, n, spread, length, seed)
    if key not in _CACHE:
        r = np.random.default_rng(seed)
        m = np.zeros((H // 4, W // 4), np.float32)
        for i in range(n):
            ang = math.pi / 2 + r.uniform(-spread, spread)
            w = r.uniform(10, 28)
            x2 = cx / 4 + math.cos(ang) * length / 4; y2 = cy / 4 + math.sin(ang) * length / 4
            pts = np.array([[cx / 4, cy / 4], [x2 - w, y2], [x2 + w, y2]], np.int32)
            cv2.fillConvexPoly(m, pts, r.uniform(0.35, 1.0))
        m = cv2.GaussianBlur(m, (0, 0), 6)
        fall = np.exp(-np.hypot(_xx[::4, ::4] - cx / 4, _yy[::4, ::4] - cy / 4) / (length / 4 * 0.45))
        _CACHE[key] = cv2.resize(m * fall, (W, H))[:, :, None]
    return _CACHE[key]


def post(img, t, P, speed=(0.0, 0.0)):
    f = img.astype(np.float32)
    if P.get("rays"):
        cx, cy, k, col = P["rays"]
        f += rays(cx, cy) * k * np.array(col, np.float32)[::-1]
    if P.get("bloom", 0) > 0:
        sm = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        hi = np.clip(sm - 185, 0, 255)
        hi = cv2.GaussianBlur(hi, (0, 0), 9)
        f += cv2.resize(hi, (W, H)) * P["bloom"]
    tint = P.get("tint")
    if tint:  # (r,g,b, k)
        f = f * (1 - tint[3]) + f * np.array(tint[2::-1], np.float32) / 255 * tint[3]
    sat = P.get("sat", 1.0)
    if sat != 1.0:
        g = (f[:, :, 0] * 0.114 + f[:, :, 1] * 0.587 + f[:, :, 2] * 0.299)[:, :, None]
        f = g + (f - g) * sat
    if P.get("bright", 1.0) != 1.0:
        f *= P["bright"]
    f *= VIG if P.get("vignette", True) else 1.0
    f += cv2.resize(GRAIN[int(t * FPS) % 4], (W, H), interpolation=cv2.INTER_NEAREST)[:, :, None]
    out = np.clip(f, 0, 255).astype(np.uint8)
    # motion blur dari gerak kamera (whip pan)
    sx, sy = speed
    k = int(min(36, abs(sx) * 0.22)); kv = int(min(36, abs(sy) * 0.22))   # blur arah gerak; terlalu besar = gambar kabur
    if k >= 5:
        out = cv2.blur(out, (k, 1))
    if kv >= 5:
        out = cv2.blur(out, (1, kv))
    fl = P.get("flash", 0.0)
    if fl > 0:
        out = cv2.addWeighted(out, 1 - fl, np.full_like(out, 255), fl, 0)
    return out


# ------------------------------------------------------------------ frame
def frame(shot_fn, t):
    S = shot_fn(t)
    cam = S["cam"]
    img = np.zeros((H, W, 3), np.uint8); img[:] = S.get("bg", (20, 20, 30))[::-1]
    for L in S["layers"]:
        if L is None:
            continue
        over(img, render_layer(L, cam), L.get("alpha", 1.0))
    # kecepatan kamera (px layar / frame) untuk motion blur
    S2 = shot_fn(t + 1 / FPS) if S.get("mblur", True) else None
    spd = (0.0, 0.0)
    if S2 is not None and S2.get("shot") == S.get("shot"):
        c2 = S2["cam"]
        z = cam.get("zoom", 1.0)
        spd = ((c2.get("x", 0) - cam.get("x", 0)) * z + math.radians(c2.get("roll", 0) - cam.get("roll", 0)) * 700,
               (c2.get("y", 0) - cam.get("y", 0)) * z)
    img = post(img, t, S.get("post", {}), spd)
    if S.get("ui"):
        over(img, rsvg(svg_doc(S["ui"], W, H), W, H))
    return img


def still(shot_fn, t, png):
    cv2.imwrite(png, frame(shot_fn, t))


def _job(args):
    shot_fn_path, name, t = args
    import importlib.util
    spec = importlib.util.spec_from_file_location("epmod", shot_fn_path)
    if "epmod" not in sys.modules:
        mod = importlib.util.module_from_spec(spec); sys.modules["epmod"] = mod; spec.loader.exec_module(mod)
    mod = sys.modules["epmod"]
    return cv2.imencode(".jpg", frame(getattr(mod, name), t), [cv2.IMWRITE_JPEG_QUALITY, 94])[1].tobytes()


def render(module_path, shot_name, dur, out, t0=0.0, workers=2):
    """Render paralel (2 proses) -> ffmpeg H.264. Menulis ke nama sementara lalu rename."""
    from multiprocessing import Pool
    n = int(round((dur - t0) * FPS))
    tmp = out + ".tmp.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    with Pool(workers) as pool:
        for i, jpg in enumerate(pool.imap(_job, [(module_path, shot_name, t0 + k / FPS) for k in range(n)], chunksize=4)):
            ff.stdin.write(jpg)
            if i % 150 == 0:
                print(f"  frame {i}/{n}", flush=True)
    ff.stdin.close(); ff.wait()
    if ff.returncode == 0:
        os.replace(tmp, out)
    return out


# ------------------------------------------------------------------ util kamera & gerak
def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def ease_out(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3


def keys(t, pts):
    """Interpolasi keyframe [(t, value), ...] dengan easing halus (value float atau tuple)."""
    if t <= pts[0][0]:
        return pts[0][1]
    for (ta, va), (tb, vb) in zip(pts, pts[1:]):
        if t <= tb:
            k = ease((t - ta) / max(1e-6, tb - ta))
            if isinstance(va, (tuple, list)):
                return tuple(a + (b - a) * k for a, b in zip(va, vb))
            return va + (vb - va) * k
    return pts[-1][1]


def handheld(t, amp=6.0, seed=0, freq=1.0):
    """Goyang kamera tangan (smooth noise) -> (dx, dy, droll)."""
    def n(s):
        return sum(math.sin(t * freq * f + s * 1.7 + i) / (i + 1) for i, f in enumerate((1.3, 2.9, 5.1)))
    return amp * n(seed), amp * n(seed + 4), amp * 0.05 * n(seed + 9)


def shake(t, start, dur=0.45, amp=26.0, seed=3):
    if not (start <= t < start + dur):
        return 0.0, 0.0, 0.0
    k = 1 - (t - start) / dur
    r = np.random.default_rng(int(t * FPS) + seed)
    return r.uniform(-amp, amp) * k, r.uniform(-amp, amp) * k, r.uniform(-1.5, 1.5) * k


def squash(t, t_land, amount=0.18, dur=0.35):
    """Skala (sx, sy) squash & stretch saat mendarat/melompat."""
    if t < t_land or t > t_land + dur:
        return 1.0, 1.0
    k = (t - t_land) / dur
    v = amount * math.exp(-k * 4) * math.cos(k * 9)
    return 1 + v, 1 - v
