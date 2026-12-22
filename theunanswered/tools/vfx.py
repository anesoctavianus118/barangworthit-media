"""vfx.py — modul efek visual (VFX) prosedural untuk mesin animasi The Unanswered.

Semua fungsi menggambar LANGSUNG ke frame BGR uint8 (default 1080x1920) pada waktu t (detik).
Deterministik per `seed` (tidak ada random saat render -> aman untuk render paralel 2 proses),
gerak mulus di 30 fps. Hanya numpy + OpenCV. Tekstur noise dihitung sekali saat import (±0,3 dtk);
asap/api dihitung di resolusi 1/2–1/4 lalu di-upscale, hanya di area lokal efek.

Gaya: 2D cinematic dark mystery. Api sedikit diredam (intensity default 0.85) supaya tidak "norak";
asap navy-abu gelap; salju/hujan/kilat berwarna cahaya bulan #DCE3EA. Tanpa gore.

FUNGSI
  fire(img,t,x,y,w,h,intensity=0.85,seed=0,smoke=True,embers=True,light=True,wind=0.0)
        api berlapis (x,y = titik dasar api di layar, w,h = lebar/tinggi lidah api)
  smoke(img,t,x,y,w,h,density=0.6,color=(38,40,44),seed=0,wind=0.0,lit=None)
        kepulan asap naik & melebar dari (x,y) setinggi h
  explosion(img,t,t0,x,y,scale=1.0,seed=0,ground_y=None,flash=True)   -> ledakan lengkap
  camera_shake(t,t0,amp=24,decay=3.0,seed=0) -> (dx,dy)  ;  shake(img,dx,dy) menggeser frame
  cannon(img,t,t0,x,y,dir=1,scale=1.0,seed=0,reflect_y=None)  (alias muzzle_flash)
  lightning(img,t,t0,seed=0,x0=None,y1=None,sky=0.55) -> kecerahan 0..1 (pakai utk menerangi siluet)
  snow(img,t,density=1.0,wind=0.3,seed=0,color=MOON)   ;  blizzard(img,t,strength=1.0,seed=0)
  rain(img,t,density=1.0,angle=12,seed=0,ground_y=None)
  sparks(img,t,x,y,rate=1.0,spread=55,speed=520,t0=None,seed=0)   ;  embers(img,t,x,y,w,h,n=40,seed=0)
  heat_haze(img,t,region=(x0,y0,x1,y1),strength=4.0)
  glow(img,x,y,r,color,strength=1.0,t=None,seed=0)   ;  flicker(t,seed)
  torch(img,t,x,y,scale=1.0,seed=0)   ;  lantern(img,t,x,y,scale=1.0,seed=0)

INTEGRASI KE engine.py (contoh)
    import sys; sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/tools")
    import vfx

    T_BOOM = TL[7]["chunks"][1][0]          # sinkron ke kata "meledak" (timeline_s.json)

    def scene(name, t, lt, d):
        ...
        if name == "rumah_terbakar":
            z = 1.1 + 0.05 * k
            img = base("rumah", z, 0.5, 0.6)
            hx, hy = to_scr(640, 1500, z, 0.5, 0.6)          # titik di lapisan -> layar (ikut kamera)
            vfx.heat_haze(img, t, (int(hx-300), int(hy-900), int(hx+300), int(hy-200)))
            vfx.fire(img, t, hx - 120, hy, 260 * z, 420 * z, 0.9, seed=1)
            vfx.fire(img, t, hx + 150, hy - 60, 200 * z, 330 * z, 0.8, seed=2)   # beberapa sumber api
            fog(img, t, 0.3, band=0.6)                         # kabut engine di atas efek
            return img
        if name == "ledakan":
            dx, dy = vfx.camera_shake(t, T_BOOM, amp=30)        # goyang kamera: geser cx/cy ...
            img = base("laut", 1.1, 0.5 + dx / 1296, 0.55 + dy / 2304)   # ... atau vfx.shake(img, dx, dy)
            vfx.explosion(img, t, T_BOOM, 540, 1100, scale=1.2, ground_y=1180)
            return img
        if name == "badai":
            img = base("gunung", ...)
            b = vfx.lightning(img, t, S(5) + 0.4, seed=3)       # kilat tepat di awal kalimat 5
            vfx.blizzard(img, t, 0.8)
    - Efek yang punya t0 (explosion/cannon/lightning/sparks t0) aman dipanggil tiap frame: di luar
      rentang hidupnya tidak menggambar apa pun. Pasang t0 = waktu kata di timeline_s.json, dan efek
      suara (horror_sfx) di detik yang sama -> gambar & bunyi sinkron.
    - Panggil efek SEBELUM subtitle/label dan SEBELUM grade() (grain & vignette menyatukan efek dgn latar).
    - Lapisan depan (figur/siluet) digambar SETELAH api/ledakan bila harus menutupinya; kilat
      mengembalikan kecerahan -> pakai untuk rim-light figur: glow(img, fx, fy, 300, MOON, 0.5*b).
"""
import math
import numpy as np
import cv2

W, H = 1080, 1920
MOON = (234, 227, 220)        # #DCE3EA (BGR)
GOLD = (97, 169, 201)         # #C9A961
FOGC = (166, 151, 140)        # #8C97A6
NAVY = (38, 22, 11)           # #0B1626


def hexc(s):
    s = s.lstrip("#"); return (int(s[4:6], 16), int(s[2:4], 16), int(s[0:2], 16))


def _c(col):
    return np.array(hexc(col) if isinstance(col, str) else col, np.float32)


def _ss(e0, e1, x):
    x = np.clip((x - e0) / (e1 - e0), 0, 1); return x * x * (3 - 2 * x)


def _fs(e0, e1, x):
    x = min(1.0, max(0.0, (x - e0) / (e1 - e0))); return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- noise (tileable, sekali saat import)
NS = 256


def _tile_fbm(seed, base=4, octs=5, size=NS):
    r = np.random.default_rng(seed); acc = np.zeros((size, size), np.float32); amp = 1.0; tot = 0
    for o in range(octs):
        n = base * 2 ** o
        if n > size // 2: break
        g = r.random((n, n)).astype(np.float32)
        big = cv2.resize(np.tile(g, (3, 3)), (size * 3, size * 3), interpolation=cv2.INTER_CUBIC)
        acc += big[size:2 * size, size:2 * size] * amp; tot += amp; amp *= 0.5
    acc /= tot
    return ((acc - acc.min()) / (acc.max() - acc.min())).astype(np.float32)


NA = _tile_fbm(11, 4, 6)     # fbm halus (asap, api)
NB = _tile_fbm(23, 8, 4)     # lebih detail (warp, turbulensi)
NC = _tile_fbm(37, 2, 5)     # sangat lebar (kabut hujan/badai)


def _samp(tex, X, Y):
    """sampel noise tileable; X,Y dalam satuan PERIODE tekstur (1.0 = satu ubin; NA=4 gumpal, NB=8, NC=2 per ubin)."""
    X = X * NS; Y = Y * NS
    X -= NS * math.floor(float(X.flat[0]) / NS); Y -= NS * math.floor(float(Y.flat[0]) / NS)   # geser global (tetap kecil, tanpa % per piksel)
    return cv2.remap(tex, X.astype(np.float32, copy=False), Y.astype(np.float32, copy=False), cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_WRAP)


# ---------------------------------------------------------------- utilitas komposit lokal
def _box(img, x0, y0, x1, y1):
    h, w = img.shape[:2]
    return max(0, int(x0)), max(0, int(y0)), min(w, int(math.ceil(x1))), min(h, int(math.ceil(y1)))


def _grid(x0, y0, x1, y1, q):
    """grid koordinat layar (px) untuk area [x0,x1)x[y0,y1) di resolusi 1/q."""
    nx, ny = max(2, int((x1 - x0) / q)), max(2, int((y1 - y0) / q))
    xs = x0 + (np.arange(nx, dtype=np.float32) + 0.5) * (x1 - x0) / nx
    ys = y0 + (np.arange(ny, dtype=np.float32) + 0.5) * (y1 - y0) / ny
    return np.meshgrid(xs, ys)


def _up(a, w, h):
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_LINEAR)


def _add(img, x0, y0, layer):
    """tambah lapisan cahaya (float atau uint8, (h,w,3)) ke img di (x0,y0) — saturasi cepat via OpenCV."""
    h, w = layer.shape[:2]
    if layer.dtype != np.uint8: layer = cv2.convertScaleAbs(layer)
    reg = img[y0:y0 + h, x0:x0 + w]
    cv2.add(reg, layer, dst=reg)


def _lerp(img, x0, y0, alpha, col):
    """alpha-blend warna (BGR skalar atau peta (h,w,3)) dengan peta alpha (h,w) — cv2.blendLinear."""
    h, w = alpha.shape[:2]
    reg = img[y0:y0 + h, x0:x0 + w]
    if isinstance(col, np.ndarray) and col.ndim == 3:
        cimg = cv2.convertScaleAbs(np.broadcast_to(col, (h, w, 3)) if col.shape[:2] != (h, w) else col)
    else:
        cimg = np.empty_like(reg); cimg[:] = np.clip(np.array(col, np.float32).reshape(-1)[:3], 0, 255).astype(np.uint8)
    a = np.ascontiguousarray(alpha, np.float32)
    reg[:] = cv2.blendLinear(cimg, reg, a, 1.0 - a)


def flicker(t, seed=0, amt=1.0):
    """faktor kedip api/lentera ±0.72..1.05 (mulus, tidak periodik jelas)."""
    s = seed * 1.7
    v = (0.5 * math.sin(t * 7.1 + s) + 0.3 * math.sin(t * 13.7 + 2.1 * s) + 0.2 * math.sin(t * 23.3 + 0.7 * s)
         + 0.25 * (NB[int(t * 9 + seed * 31) % NS, int(seed * 17) % NS] - 0.5))
    return 0.9 + 0.14 * amt * v


def glow(img, x, y, r, color=(60, 140, 230), strength=1.0, t=None, seed=0, ry=None):
    """cahaya aditif radial (lentera/obor/api). Jika t diberikan -> berkedip."""
    if strength <= 0.003 or r <= 1: return
    k = strength * (flicker(t, seed) if t is not None else 1.0)
    ry = ry or r
    x0, y0, x1, y1 = _box(img, x - r * 2.4, y - ry * 2.4, x + r * 2.4, y + ry * 2.4)
    if x1 <= x0 or y1 <= y0: return
    q = max(1, int(min(r, ry) / 12))            # cahaya halus -> hitung di resolusi rendah
    xs = np.arange(x0, x1, q, dtype=np.float32); ys = np.arange(y0, y1, q, dtype=np.float32)
    g = np.exp(-((ys - y) / ry) ** 2)[:, None] * np.exp(-((xs - x) / r) ** 2)[None, :] * k
    lay = cv2.convertScaleAbs(g[:, :, None] * _c(color))
    if q > 1: lay = cv2.resize(lay, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    _add(img, x0, y0, lay)


# ---------------------------------------------------------------- api
_LUT_STOPS = [(0.0, (0, 0, 0)), (0.14, (6, 8, 50)), (0.32, (10, 30, 155)), (0.52, (18, 78, 232)),
              (0.72, (48, 145, 255)), (0.88, (105, 190, 255)), (1.0, (190, 228, 255))]


def _mk_lut():
    xs = np.linspace(0, 1, 256); lut = np.zeros((256, 3), np.float32)
    for c in range(3):
        lut[:, c] = np.interp(xs, [s[0] for s in _LUT_STOPS], [s[1][c] for s in _LUT_STOPS])
    return lut


FIRE_LUT = _mk_lut()


def _firecol(T):
    return FIRE_LUT[np.clip(T * 255, 0, 255).astype(np.uint8)]


def fire(img, t, x, y, w, h, intensity=0.85, seed=0, smoke=True, embers=True, light=True, wind=0.0):
    """Api berlapis. (x,y)=dasar api di layar; w=lebar, h=tinggi lidah api; wind=-1..1 condong."""
    if intensity <= 0.01: return
    fl = flicker(t, seed)
    if light:   # cahaya api menerangi sekitar (lebar + inti)
        glow(img, x, y - h * 0.35, w * 1.9, (22, 58, 140), 0.32 * intensity * fl, ry=h * 1.25)
        glow(img, x, y - h * 0.25, w * 0.75, (30, 85, 190), 0.3 * intensity * fl, ry=h * 0.6)
    if smoke:
        _smoke_plume(img, t, x + wind * w * 0.4, y - h * 0.6, w * 2.0, h * 2.8, 0.9 * min(1, intensity + 0.15),
                     (42, 42, 46), seed + 7, wind + 0.15, lit=((30, 62, 125), 0.6 * intensity * fl))
    # ---- lidah api (resolusi 1/2)
    x0, y0, x1, y1 = x - w * 0.85, y - h * 1.15, x + w * 0.85, y + h * 0.08
    bx0, by0, bx1, by1 = _box(img, x0, y0, x1, y1)
    if bx1 - bx0 < 4 or by1 - by0 < 4: return
    q = 2.0 if w * h > 60000 else 1.0
    X, Y = _grid(bx0, by0, bx1, by1, q)
    U = (X - x) / w; V = (y - Y) / h                       # V: 0 di dasar, 1 di puncak
    f = max(w, 40) * 1.1                                   # periode noise (px) ~ 4 lidah api selebar w
    so = seed * 0.137
    rise = t * h * 1.25
    wx = _samp(NB, X / (f * 2.2) + so, (Y + rise * 0.7) / (f * 2.2)) - 0.5
    Vp = np.clip(V, 0, None)
    U2 = U - wx * 0.22 * Vp - wind * Vp ** 1.6 * 0.5 - 0.06 * math.sin(t * 2.1 + seed) * V
    n1 = _samp(NA, (X + wx * f * 0.25) / f + so, (Y + rise) / (f * 2.0))
    n2 = _samp(NB, X / (f * 1.3) + so * 2, (Y + rise * 1.35) / (f * 1.6))
    n = 0.62 * n1 + 0.38 * n2
    hw = 0.5 * (1.0 - 0.55 * np.clip(V, 0, 1)) + 0.03
    sh = np.clip(1 - (U2 / hw) ** 2, 0, 1) ** 0.7
    base = _ss(-0.1, 0.1, V)
    heat = sh * np.clip(1 - 0.88 * V, 0, 1) ** 0.5 * base * (1 - _ss(0.75, 1.1, V))
    F = np.clip(heat * 1.1 * (0.25 + 1.5 * n) - 0.38 + 0.06 * (fl - 0.9), 0, 1)
    T = np.clip(F * (0.7 + 0.22 * intensity), 0, 1)
    colr = _firecol(T) * np.clip(F * 2.2, 0, 1)[:, :, None] * (0.55 + 0.45 * intensity)
    colr = _up(colr, bx1 - bx0, by1 - by0)
    colr = cv2.GaussianBlur(colr, (0, 0), 1.1)
    _add(img, bx0, by0, colr)
    if embers:
        globals()["embers"](img, t, x, y - h * 0.4, w * 1.1, h * 2.4, int(34 * intensity * max(0.5, w / 220)), seed + 3,
                            wind + 0.2)


# ---------------------------------------------------------------- asap
def _smoke_plume(img, t, x, y, w, h, density, color, seed, wind, lit=None, rise=None):
    """kepulan naik. (x,y)=sumber; w=lebar puncak; h=tinggi; wind -> condong ke kanan(+)."""
    x0, y0, x1, y1 = x - w * 0.6 + min(0, wind) * w * 0.8, y - h, x + w * 0.6 + max(0, wind) * w * 0.8, y + w * 0.08
    bx0, by0, bx1, by1 = _box(img, x0, y0, x1, y1)
    if bx1 - bx0 < 8 or by1 - by0 < 8: return
    X, Y = _grid(bx0, by0, bx1, by1, 4.0)
    V = (y - Y) / h
    Vc = np.clip(V, 0, 1)
    so = seed * 0.413
    f = max(w, 60) * 1.4
    sp = (rise if rise is not None else h * 0.22) * t
    wx = _samp(NB, X / (f * 2) + so, (Y + sp) / (f * 2)) - 0.5
    cx = x + wind * w * 0.8 * Vc ** 1.5 + wx * w * 0.2 * Vc
    hw = w * 0.5 * (0.14 + 0.86 * Vc ** 0.7)
    m = np.exp(-np.abs((X - cx) / hw) ** 2.5 * 1.2) * _ss(-0.02, 0.1, V)
    top = 1 - _ss(0.45, 1.0, V)
    n = 0.65 * _samp(NA, X / f + so + t * 0.01, (Y + sp) / f) + 0.35 * _samp(NB, X / (f * 0.8) - so, (Y + sp * 1.4) / (f * 0.8))
    d = _ss(0.05, 0.32, n - (1 - m) * 0.75) * np.clip(m * 3, 0, 1)
    a = np.clip(d * top * density * 1.3, 0, 0.94)
    a = _up(a, bx1 - bx0, by1 - by0)
    nb = cv2.GaussianBlur(n, (0, 0), 2.0)
    rim = nb - np.roll(nb, 4, axis=0)   # sisi atas gumpalan lebih terang (cahaya bulan)
    shade = _up(np.clip(0.8 + 0.4 * (nb - 0.5) + 2.5 * rim, 0.5, 1.3), bx1 - bx0, by1 - by0)
    col = _c(color)[None, None, :] * shade[:, :, None]
    if lit is not None:   # bagian bawah asap disinari api
        lc, lk = lit
        Vf = _up(Vc, bx1 - bx0, by1 - by0)
        col = col + _c(lc)[None, None, :] * (np.exp(-Vf * 4.0) * lk)[:, :, None]
    _lerp(img, bx0, by0, a, col)


def smoke(img, t, x, y, w, h, density=0.6, color=(38, 40, 44), seed=0, wind=0.0, lit=None):
    """Kepulan asap naik/melebar dari (x,y) setinggi h, lebar puncak w. color BGR atau hex."""
    _smoke_plume(img, t, x, y, w, h, density, color, seed, wind, lit)


def _puff(img, t, cx, cy, rx, ry, alpha, col, seed, heat=0.0, rough=0.35, lit_dir=None):
    """bola asap/api bergumpal (dipakai ledakan & meriam). heat 0..1 -> inti api aditif."""
    if (alpha <= 0.01 and heat <= 0.01) or rx < 3: return
    bx0, by0, bx1, by1 = _box(img, cx - rx * 1.35, cy - ry * 1.35, cx + rx * 1.35, cy + ry * 1.35)
    if bx1 - bx0 < 4 or by1 - by0 < 4: return
    q = 4.0 if rx > 160 else 2.0
    X, Y = _grid(bx0, by0, bx1, by1, q)
    dx = (X - cx) / rx; dy = (Y - cy) / ry
    r = np.sqrt(dx * dx + dy * dy)
    so = seed * 0.297
    n = 0.6 * _samp(NA, dx * 0.85 + so, dy * 0.85 - t * 0.05 + so) + 0.4 * _samp(NB, dx * 1.3 - so, dy * 1.3 - t * 0.09)
    d = r - rough * (n - 0.5) * 1.6
    m = _ss(1.0, 0.72, d)
    if alpha > 0.01:
        a = np.clip(m * (0.75 + 0.5 * n) * alpha, 0, 0.95)
        sh = np.clip(0.7 + 0.6 * (n - 0.5) - 0.25 * dy, 0.4, 1.2)   # atas lebih terang (cahaya bulan), bawah gelap
        colm = _c(col)[None, None, :] * sh[:, :, None]
        _lerp(img, bx0, by0, _up(a, bx1 - bx0, by1 - by0), _up(colm, bx1 - bx0, by1 - by0))
    if heat > 0.01:
        T = np.clip((1.05 - r * 0.8) * (0.2 + 1.5 * n ** 1.5) * heat * m, 0, 1)
        lay = _firecol(T) * T[:, :, None] ** 0.35 * 0.95
        _add(img, bx0, by0, _up(lay, bx1 - bx0, by1 - by0))


# ---------------------------------------------------------------- partikel
def _particles(seed, n):
    r = np.random.default_rng(seed * 7919 + n)
    return {k: r.random(n).astype(np.float32) for k in "abcdefgh"}


_PC = {}


def _P(seed, n):
    key = (seed, n)
    if key not in _PC: _PC[key] = _particles(seed, n)
    return _PC[key]


def _splat(shape, xs, ys, vals):
    h, w = shape
    ok = (xs >= 0) & (xs < w) & (ys >= 0) & (ys < h)
    idx = ys[ok].astype(np.int64) * w + xs[ok].astype(np.int64)
    return np.bincount(idx, weights=vals[ok], minlength=h * w).reshape(h, w).astype(np.float32)


def embers(img, t, x, y, w, h, n=40, seed=0, wind=0.2):
    """bara naik bergoyang dari area dasar (x,y) lebar w, setinggi h."""
    if n <= 0: return
    P = _P(seed + 500, n)
    life = 1.6 + 2.2 * P["a"]
    ph = t / life + P["b"]
    age = ph % 1.0; cyc = np.floor(ph)
    u = (P["c"] + cyc * 0.618) % 1.0 - 0.5
    px = x + u * w * 0.7 + np.sin(t * (1.5 + 2 * P["d"]) + P["e"] * 6.28) * w * 0.12 * age + wind * age ** 1.4 * w * 0.9
    py = y - age * h * (0.7 + 0.5 * P["f"])
    b = (1 - age) ** 1.6 * _ss(0.0, 0.06, age) * (0.55 + 0.45 * np.sin(t * (9 + 8 * P["g"]) + P["h"] * 30) ** 2)
    bx0, by0, bx1, by1 = _box(img, x - w, y - h * 1.2, x + w * 1.2 + abs(wind) * w, y + 20)
    if bx1 - bx0 < 4 or by1 - by0 < 4: return
    q = 2
    sw, sh = (bx1 - bx0) // q + 1, (by1 - by0) // q + 1
    a = _splat((sh, sw), ((px - bx0) / q).astype(np.int32), ((py - by0) / q).astype(np.int32), b.astype(np.float32))
    core = cv2.GaussianBlur(a, (0, 0), 0.7) * 2.2
    halo = cv2.GaussianBlur(a, (0, 0), 3.0) * 6.0
    lay = core[:, :, None] * np.array([120, 205, 255], np.float32) + halo[:, :, None] * np.array([20, 70, 200], np.float32)
    lay = _up(lay, sw * q, sh * q)[:by1 - by0, :bx1 - bx0]
    _add(img, bx0, by0, lay)


def sparks(img, t, x, y, rate=1.0, spread=55, speed=520, t0=None, seed=0, n=None, gravity=900, direction=-90):
    """percikan api. t0=None -> semburan terus-menerus (obor/gerinda); t0=angka -> satu semburan saat t0."""
    n = n or int(26 * rate) + 4
    P = _P(seed + 900, n)
    if t0 is None:
        life = 0.35 + 0.55 * P["a"]
        age = ((t / life + P["b"]) % 1.0) * life
    else:
        age = np.full(n, t - t0, np.float32) - P["b"] * 0.05
        life = 0.5 + 0.9 * P["a"]
        if t - t0 < 0 or t - t0 > 1.6: return
    th = np.deg2rad(direction + (P["c"] - 0.5) * 2 * spread)
    sp = speed * (0.45 + 0.75 * P["d"])
    vx, vy = np.cos(th) * sp, np.sin(th) * sp
    def pos(a): return x + vx * a, y + vy * a + 0.5 * gravity * a * a
    p1x, p1y = pos(age); p0x, p0y = pos(np.maximum(age - 0.028, 0))
    alive = (age > 0) & (age < life)
    R = speed * 1.6 + 40
    bx0, by0, bx1, by1 = _box(img, x - R, y - R, x + R, y + R)
    if bx1 - bx0 < 4: return
    q = 2
    can = np.zeros(((by1 - by0) // q + 1, (bx1 - bx0) // q + 1, 3), np.float32)
    for i in np.nonzero(alive)[0]:
        k = float(1 - age[i] / life[i])
        col = (40 + 150 * k ** 3, 110 + 120 * k, 255)   # putih-kuning -> oranye saat mendingin
        cv2.line(can, (int((p0x[i] - bx0) / q), int((p0y[i] - by0) / q)), (int((p1x[i] - bx0) / q), int((p1y[i] - by0) / q)),
                 tuple(float(c) * k for c in col), 1, cv2.LINE_AA)
    can = can + cv2.GaussianBlur(can, (0, 0), 2.5) * 1.6
    lay = _up(can, can.shape[1] * q, can.shape[0] * q)[:by1 - by0, :bx1 - bx0]
    _add(img, bx0, by0, lay)
    if t0 is not None:
        glow(img, x, y, 70, (40, 120, 230), 1.2 * max(0, 1 - (t - t0) / 0.25))
    else:
        glow(img, x, y, 45, (40, 110, 220), 0.6 * rate, t, seed)


# ---------------------------------------------------------------- ledakan
def camera_shake(t, t0, amp=24.0, decay=3.0, seed=0):
    """offset (dx,dy) px untuk goyang kamera setelah ledakan/meriam di t0. 0 sebelum t0."""
    a = t - t0
    if a < 0 or a > 6.0 / decay: return 0.0, 0.0
    e = amp * math.exp(-a * decay) * _fs(0, 0.03, a)
    s = seed * 2.3
    dx = math.sin(a * 41 + s) * 0.6 + math.sin(a * 23.7 + 1.3 * s) * 0.4
    dy = math.sin(a * 37 + 2 * s + 1) * 0.6 + math.sin(a * 19.3 + s) * 0.4
    return e * dx, e * dy


def shake(img, dx, dy, zoom=1.02):
    """terapkan goyang ke frame (zoom kecil menyembunyikan tepi)."""
    if abs(dx) < 0.3 and abs(dy) < 0.3: return img
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), 0, zoom); M[0, 2] += dx; M[1, 2] += dy
    img[:] = cv2.warpAffine(img, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    return img


def _flash(img, k, col=(215, 235, 255)):
    if k <= 0.005: return
    c = np.empty_like(img); c[:] = col
    cv2.addWeighted(img, 1 - 0.6 * k, c, k, 0, dst=img)


def _shockwave(img, R, width, amp, glowk, cx, cy, col=(200, 225, 245)):
    bx0, by0, bx1, by1 = _box(img, cx - R - width * 3, cy - R - width * 3, cx + R + width * 3, cy + R + width * 3)
    if bx1 - bx0 < 4 or by1 - by0 < 4: return
    X, Y = np.meshgrid(np.arange(bx0, bx1, dtype=np.float32), np.arange(by0, by1, dtype=np.float32))
    dx, dy = X - cx, Y - cy
    d = np.sqrt(dx * dx + dy * dy) + 1e-3
    ring = np.exp(-((d - R) / width) ** 2)
    if amp > 0.1:
        disp = amp * ring
        mx = (X - dx / d * disp).astype(np.float32); my = (Y - dy / d * disp).astype(np.float32)
        img[by0:by1, bx0:bx1] = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if glowk > 0.01:
        _add(img, bx0, by0, (ring * glowk)[:, :, None] * np.array(col, np.float32))


def explosion(img, t, t0, x, y, scale=1.0, seed=0, ground_y=None, flash=True, smoke_col=(36, 37, 42), water=False):
    """Ledakan: flash layar, bola api mengembang -> asap gelap naik, gelombang kejut, puing bergravitasi, debu.
    (x,y)=pusat ledakan di layar. Hidup ±7 dtk setelah t0. ground_y = garis tanah/laut (bola api dipotong di garis ini; debu & puing berhenti).
    water=True -> bagian bawah garis jadi pantulan air (bola api terpantul bergelombang)."""
    a = t - t0
    if a < 0 or a > 7.5: return
    s = scale
    gy = ground_y if ground_y is not None else y + 140 * s
    r = np.random.default_rng(seed * 31 + 5)
    # cahaya lingkungan (oranye) menyala lalu meredup
    env = math.exp(-a * 1.6) * _fs(-0.03, 0.02, a)
    glow(img, x, y, 620 * s, (30, 75, 170), 0.85 * env, ry=520 * s)
    glow(img, x, gy, 700 * s, (20, 55, 130), 0.5 * env, ry=120 * s)
    hgt, wid = img.shape[:2]
    gyi = int(min(hgt, max(0, gy)))
    below = img[gyi:].copy() if ground_y is not None else None
    # gumpalan asap & api (beberapa sub-puff -> bentuk organik), naik pelan
    puffs = [(0.0, 0.0, 1.0)] + [((r.random() - 0.5) * 1.2, (r.random() - 0.85) * 0.9, 0.55 + 0.35 * r.random()) for _ in range(5)]
    grow = 1 - math.exp(-a * 4.5)
    R = 230 * s * (0.15 + 0.85 * grow) * (1 + 0.12 * a)
    lift = 55 * s * a ** 1.25
    heat = math.exp(-a * 0.95) * _fs(-0.03, 0.02, a)
    smk = _fs(0.3, 1.7, a) * (1 - _fs(4.5, 7.5, a))
    scol = tuple(c + l * min(1.0, heat * 1.3) for c, l in zip(smoke_col, (25, 55, 120)))   # asap disinari api
    for i, (ox, oy, rs) in enumerate(puffs):   # 1) bola api (aditif)
        cx = x + ox * R * 0.9; cy = y + oy * R * 0.9 - lift
        rr = R * rs * 0.95
        _puff(img, t, cx, cy, rr, rr * 0.9, 0.0, smoke_col, seed + i, heat=heat * (1.0 if i == 0 else 0.8), rough=0.55)
    for i, (ox, oy, rs) in enumerate(puffs):   # 2) asap gelap menyelimuti dari luar, berlubang
        cx = x + ox * R; cy = y + oy * R - lift * (1 + 0.3 * i / 5)
        rr = R * rs * (1.05 + 0.15 * a * (i % 3))
        _puff(img, t, cx, cy, rr, rr * 0.92, 0.9 * smk, scol, seed + i + 20, heat=0.0, rough=0.5)
    if smk > 0.05 and heat > 0.03:             # 3) bara yang masih menyala menembus asap
        _puff(img, t, x, y - lift, R * 0.7, R * 0.62, 0.0, smoke_col, seed + 40, heat=0.95 * heat * smk, rough=0.75)
    if below is not None and gyi < hgt:   # potong di garis tanah/air (+ pantulan air)
        if water:
            L = min(hgt - gyi, gyi, int(700 * s))
            src = cv2.resize(img[gyi - L:gyi][::-1], (wid // 2, L // 2), interpolation=cv2.INTER_AREA)
            yy_ = np.arange(L // 2, dtype=np.float32)
            wob = (np.sin(yy_ * 0.7 + t * 6) * (1 + yy_ * 0.03)).astype(np.float32)
            mx = np.arange(wid // 2, dtype=np.float32)[None, :] + wob[:, None]
            my = np.broadcast_to(yy_[:, None], mx.shape).astype(np.float32)
            ref = cv2.remap(src, mx.astype(np.float32), my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            ref = cv2.GaussianBlur(ref, (0, 0), sigmaX=1, sigmaY=3)
            ref = cv2.resize(ref, (wid, L), interpolation=cv2.INTER_LINEAR)
            bel = below[:L]
            fall = (0.42 * np.exp(-np.arange(L, dtype=np.float32) / (220 * s)))[:, None, None]
            lit = cv2.subtract(ref, bel)                     # hanya cahaya yang lebih terang dari air
            img[gyi:gyi + L] = cv2.add(bel, cv2.convertScaleAbs(lit * fall))
            img[gyi + L:] = below[L:]
        else:
            img[gyi:] = below
    # debu/semburan permukaan menyebar mendatar
    if a > 0.08:
        da = a - 0.08
        rr = 150 * s + 520 * s * (1 - math.exp(-da * 1.4))
        _puff(img, t, x, gy - 20 * s, rr, rr * 0.2, 0.6 * _fs(0, 0.3, da) * math.exp(-da * 0.35), (52, 54, 60) if not water else (90, 92, 96),
              seed + 3, heat=0.25 * math.exp(-da * 3), rough=0.5)
    # puing terlempar dengan gravitasi
    if a < 3.0:
        n = 46
        P = _P(seed + 77, n)
        th = np.deg2rad(-90 + (P["a"] - 0.5) * 150)
        sp = (500 + 1300 * P["b"] ** 1.5) * s
        g = 1400 * s
        drag = 1.6   # hambatan udara: puing melambat
        def pos(tt):
            e = (1 - np.exp(-drag * tt)) / drag
            return x + np.cos(th) * sp * e, y + np.sin(th) * sp * e + 0.5 * g * tt * tt
        p1x, p1y = pos(a); p0x, p0y = pos(max(0, a - 0.02))
        hot = math.exp(-a * 1.8)
        h_, w_ = img.shape[:2]
        cx0 = int(max(0, min(p1x.min(), p0x.min()) - 20)); cy0 = int(max(0, min(p1y.min(), p0y.min()) - 20))
        cx1 = int(min(w_, max(p1x.max(), p0x.max()) + 20)); cy1 = int(min(h_, max(p1y.max(), p0y.max()) + 20))
        can = np.zeros(((cy1 - cy0) // 2 + 1, (cx1 - cx0) // 2 + 1, 3), np.float32) if (hot > 0.05 and cx1 > cx0 and cy1 > cy0) else None
        for i in range(n):
            if p1y[i] > gy + 6 or a > 1.2 + 1.8 * P["c"][i]: continue
            rr = max(1, int((1.2 + 2.5 * P["d"][i] ** 2) * s))
            if P["e"][i] < 0.7 and can is not None:   # pecahan membara (garis cahaya pendek)
                k = hot * (0.6 + 0.4 * P["f"][i])
                cv2.line(can, (int((p0x[i] - cx0) / 2), int((p0y[i] - cy0) / 2)), (int((p1x[i] - cx0) / 2), int((p1y[i] - cy0) / 2)),
                         (float(70 * k), float(160 * k), float(255 * k)), 1, cv2.LINE_AA)
            else:                                       # puing gelap tak beraturan
                ang = a * (8 + 10 * P["f"][i]) + P["g"][i] * 6
                pts = np.array([(p1x[i] + math.cos(ang + j * 1.6 + P["h"][i]) * rr * (0.6 + 0.6 * ((j * 7 + i) % 3) / 2),
                                 p1y[i] + math.sin(ang + j * 1.6 + P["h"][i]) * rr * (0.6 + 0.6 * ((j * 7 + i) % 3) / 2)) for j in range(4)], np.int32)
                cv2.fillConvexPoly(img, pts, (16, 16, 19), cv2.LINE_AA)
        if can is not None:
            can += cv2.GaussianBlur(can, (0, 0), 3) * 1.5
            _add(img, cx0, cy0, _up(can, can.shape[1] * 2, can.shape[0] * 2)[:cy1 - cy0, :cx1 - cx0])
    # gelombang kejut (distorsi + cincin terang tipis)
    if a < 0.7:
        k = 1 - a / 0.7
        kr = k * _fs(0.02, 0.08, a)   # cincin muncul setelah bola api, bukan di frame pertama
        _shockwave(img, 60 * s + a * 1500 * s, 22 * s, 16 * s * kr, 0.1 * k * k * kr, x, y)
    # flash layar putih-hangat singkat
    if flash and a < 0.4:
        _flash(img, 0.7 * math.exp(-a * 13) * _fs(-0.01, 0.02, a))


def cannon(img, t, t0, x, y, dir=1, scale=1.0, seed=0, reflect_y=None):
    """Tembakan meriam di cakrawala: kilat moncong memanjang ke arah dir (+1 kanan, -1 kiri),
    cahaya kilat di langit (+ pantulan di air bila reflect_y), lalu kepulan asap tebal yang hanyut ±5 dtk."""
    a = t - t0
    if a < 0 or a > 6.5: return
    s = scale
    fk = math.exp(-a * 9) * _fs(-0.01, 0.015, a)
    # asap hanyut
    for i in range(4):
        da = a - 0.02 * i
        if da <= 0: continue
        gr = 1 - math.exp(-da * 3.2)
        rr = (18 + 70 * gr + 12 * da) * s * (1 - 0.15 * i)
        cx = x + dir * (30 + 120 * gr + 18 * da + 40 * i * gr) * s
        cy = y - (10 + 12 * da + 14 * i * gr) * s
        _puff(img, t, cx, cy, rr, rr * 0.8, 0.8 * _fs(0, 0.08, da) * (1 - _fs(2.5, 6.5, da)), (120, 118, 116), seed + i,
              heat=0.6 * math.exp(-da * 9), rough=0.4)
    if fk > 0.01:
        glow(img, x, y, 520 * s, (40, 100, 190), 0.75 * fk, ry=260 * s)
        glow(img, x + dir * 40 * s, y, 90 * s, (120, 200, 255), 1.6 * fk, ry=26 * s)
        glow(img, x + dir * 12 * s, y, 26 * s, (220, 245, 255), 2.0 * fk)
        if reflect_y is not None:
            ry = 2 * reflect_y - y
            glow(img, x, ry, 160 * s, (30, 90, 180), 0.6 * fk, ry=40 * s)
        _flash(img, 0.08 * fk)


muzzle_flash = cannon


# ---------------------------------------------------------------- petir
_BOLTS = {}


def _bolt(seed, x0, y0, x1, y1):
    key = (seed, int(x0), int(y0), int(x1), int(y1))
    if key in _BOLTS: return _BOLTS[key]
    r = np.random.default_rng(seed * 101 + 3)
    segs = []   # (pts, width, level)

    def make(p0, p1, rough, depth, lvl, wdt):
        pts = [p0, p1]
        disp = rough
        for _ in range(depth):
            npts = [pts[0]]
            for a_, b_ in zip(pts[:-1], pts[1:]):
                mx, my = (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2
                dx, dy = b_[0] - a_[0], b_[1] - a_[1]; L = math.hypot(dx, dy) + 1e-6
                o = (r.random() - 0.5) * disp
                npts += [(mx - dy / L * o, my + dx / L * o), b_]
            pts = npts; disp *= 0.55
        segs.append((pts, wdt, lvl))
        if lvl < 2:
            nb = 4 if lvl == 0 else 2
            for _ in range(nb):
                i = int(r.integers(2, max(3, len(pts) * 3 // 4)))
                p = pts[i]
                L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * (0.25 + 0.25 * r.random()) * (0.6 if lvl else 1)
                ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0]) + (r.random() - 0.5) * 1.6
                make(p, (p[0] + math.cos(ang) * L, p[1] + math.sin(ang) * L), L * 0.35, depth - 2, lvl + 1, wdt * 0.5)
    make((x0, y0), (x1, y1), abs(y1 - y0) * 0.35, 8, 0, 3.0)
    _BOLTS[key] = segs
    return segs


def lightning(img, t, t0, seed=0, x0=None, y1=None, sky=0.55, x1=None):
    """Petir bercabang + flash langit. Mengembalikan kecerahan 0..1 (untuk rim-light siluet/kabut).
    x0 = x awal di atas layar (default acak per seed), y1 = ujung bawah (mis. puncak gunung)."""
    a = t - t0
    if a < 0 or a > 0.9: return 0.0
    r = np.random.default_rng(seed + 9)
    h_, w_ = img.shape[:2]
    x0 = x0 if x0 is not None else w_ * (0.25 + 0.5 * r.random())
    y1 = y1 if y1 is not None else h_ * 0.5
    x1 = x1 if x1 is not None else x0 + (r.random() - 0.5) * w_ * 0.35
    pulses = [(0.0, 1.0), (0.09, 0.55), (0.19, 0.85), (0.36, 0.35)]
    b = sum(amp * math.exp(-max(0, a - st) / 0.045) * (1 if a >= st else 0) for st, amp in pulses)
    b = min(1.0, b)
    if b < 0.02: return 0.0
    segs = _bolt(seed, x0, -40, x1, y1)
    q = 2
    can = np.zeros((h_ // q, w_ // q), np.float32)
    for pts, wd, lvl in segs:
        vis = b if lvl == 0 else b * (0.8 if a < 0.25 else 0.25) / (1 + lvl * 0.3)
        p = (np.array(pts) / q).astype(np.int32)
        cv2.polylines(can, [p], False, float(vis), max(1, int(round(wd / q + 0.4))), cv2.LINE_AA)
    g1 = cv2.GaussianBlur(can, (0, 0), 4); g2 = cv2.GaussianBlur(can[::4, ::4], (0, 0), 8)
    g2 = _up(g2, w_ // q, h_ // q)
    lay = (can[:, :, None] * np.array([255, 250, 245], np.float32) + g1[:, :, None] * np.array([255, 225, 200], np.float32) * 2.2
           + g2[:, :, None] * np.array([210, 170, 130], np.float32) * 5.0)
    lay = _up(lay, w_, h_)
    # flash langit: atas lebih terang, warna cahaya bulan dingin
    ys = np.linspace(0, 1, h_, dtype=np.float32)
    sk = (np.exp(-ys / max(0.05, y1 / h_ * 0.9)) * sky * b)[:, None, None] * np.array([150, 135, 120], np.float32)
    _add(img, 0, 0, lay + sk)
    return b


# ---------------------------------------------------------------- salju & hujan
_SNOW_L = [  # (n per density, kecepatan jatuh px/s, sigma blur(px layar), alpha, res)
    (1400, 70, 0.9, 0.5, 2), (480, 160, 1.6, 0.7, 2), (90, 360, 5.0, 0.55, 4)]


def snow(img, t, density=1.0, wind=0.3, seed=0, color=MOON, streak=0.0, layers=(0, 1, 2)):
    """salju jatuh 3 lapis parallax (jauh kecil lambat, dekat besar buram cepat). wind -1..2 (kanan +).
    streak 0..1 -> garis gerak (badai)."""
    h_, w_ = img.shape[:2]
    acc = np.zeros((h_ // 2, w_ // 2), np.float32)
    for li in layers:
        n0, vs, sg, al, q = _SNOW_L[li]
        n = int(n0 * density)
        if n <= 0: continue
        P = _P(seed * 10 + li + 1200, n)
        v = vs * (0.8 + 0.4 * P["a"])
        hw = w_ + 200
        py = (P["b"] * (h_ + 100) + v * t) % (h_ + 100) - 50
        px = (P["c"] * hw + wind * v * 1.3 * t + np.sin(t * (0.6 + P["d"]) + P["e"] * 6.28) * (10 + 25 * li)) % hw - 100
        sw, sh = w_ // q, h_ // q
        lay = _splat((sh, sw), (px / q).astype(np.int32), (py / q).astype(np.int32), (0.5 + 0.5 * P["f"]) * al)
        sgq = max(0.5, sg / q)
        lay = cv2.GaussianBlur(lay, (0, 0), sgq) * (2 * math.pi * sgq * sgq * 0.85)   # puncak serpih ~ alpha
        if streak > 0.05:
            L = int(3 + streak * (3 + 12 * li * li) / q) | 1
            ang = math.atan2(1.0, wind * 1.3 + 1e-6)
            lay = cv2.filter2D(lay, -1, _line_kernel(L, ang)) * (1 + L * 0.3)
        if q != 2: lay = _up(lay, w_ // 2, h_ // 2)
        acc += lay
    a = _up(np.clip(acc, 0, 1), w_, h_)
    _lerp(img, 0, 0, a, _c(color))


def blizzard(img, t, strength=1.0, seed=0, color=MOON):
    """badai salju: salju miring cepat bergaris + selubung salju tertiup (spindrift) + whiteout ringan."""
    h_, w_ = img.shape[:2]
    # selubung tertiup angin (noise lebar bergerak cepat ke kanan)
    X, Y = _grid(0, 0, w_, h_, 8.0)
    n = 0.6 * _samp(NC, (X - t * 900) / 1800, (Y + t * 60) / 700) + 0.4 * _samp(NA, (X - t * 1300) / 900, Y / 380)
    a = np.clip((n - 0.35) * 1.4, 0, 1) * (0.25 + 0.35 * (Y / h_)) * strength
    _lerp(img, 0, 0, _up(a.astype(np.float32), w_, h_) * 0.6, _c(color) * 0.82)
    snow(img, t, 1.15 * strength, 0.95 * strength, seed, color, streak=0.75 * strength)


_LK = {}


def _line_kernel(L, ang):
    key = (L, round(ang, 2))
    if key not in _LK:
        k = np.zeros((L, L), np.float32); c = L // 2
        dx, dy = math.cos(ang), math.sin(ang)
        cv2.line(k, (int(round(c - dx * c)), int(round(c - dy * c))), (int(round(c + dx * c)), int(round(c + dy * c))), 1.0, 1, cv2.LINE_AA)
        _LK[key] = k / max(k.sum(), 1e-6)
    return _LK[key]


def rain(img, t, density=1.0, angle=12, seed=0, ground_y=None, color=(225, 220, 212), mist=0.25):
    """hujan miring 3 lapis (garis gerak) + kabut hujan + percikan tipis di ground_y. angle derajat dari vertikal (+ ke kanan)."""
    h_, w_ = img.shape[:2]
    ang = math.radians(90 - angle)
    acc = np.zeros((h_ // 2, w_ // 2), np.float32)
    for li, (n0, vs, L, al) in enumerate([(900, 1500, 9, 0.18), (380, 2100, 17, 0.28), (90, 2800, 33, 0.38)]):
        n = int(n0 * density)
        P = _P(seed * 10 + li + 3000, n)
        v = vs * (0.85 + 0.3 * P["a"])
        py = (P["b"] * (h_ + 200) + v * t) % (h_ + 200) - 100
        px = (P["c"] * (w_ + 400) + v * math.tan(math.radians(angle)) * t) % (w_ + 400) - 200
        lay = _splat((h_ // 2, w_ // 2), (px / 2).astype(np.int32), (py / 2).astype(np.int32), al * (0.6 + 0.4 * P["d"]) * L * 0.8)
        lay = cv2.filter2D(lay, -1, _line_kernel(L | 1, ang))
        if li == 2: lay = cv2.GaussianBlur(lay, (0, 0), 0.8)
        acc += lay
    if mist > 0:   # tirai hujan (lembar kabut miring bergerak)
        X, Y = _grid(0, 0, w_ // 2, h_ // 2, 4.0)
        m = _samp(NC, (X - Y * math.tan(math.radians(angle))) / 700 - t * 0.12, (Y - t * 500) / 1100)
        acc += _up(np.clip((m - 0.4) * 0.9, 0, 1) * mist * 0.5, w_ // 2, h_ // 2)
    _lerp(img, 0, 0, _up(np.clip(acc, 0, 1), w_, h_), _c(color))
    if ground_y is not None:   # percikan: cincin elips kecil berumur 0.18 dtk
        n = int(60 * density); P = _P(seed + 3100, n)
        life = 0.18
        ph = t / life + P["a"] * 7; age = ph % 1.0; cyc = np.floor(ph)
        xs = ((P["b"] + cyc * 0.381) % 1.0) * w_
        ys = ground_y + ((P["c"] + cyc * 0.27) % 1.0) * (h_ - ground_y) * 0.9
        for i in range(n):
            depth = (ys[i] - ground_y) / max(1, h_ - ground_y)
            rr = (3 + 10 * age[i]) * (0.5 + depth)
            c = tuple(float(v) * (1 - age[i]) * 0.55 for v in color)
            base = img[int(min(h_ - 1, ys[i])), int(min(w_ - 1, xs[i]))].astype(np.float32)
            col = tuple(float(min(255, b_ + c_)) for b_, c_ in zip(base, c))
            cv2.ellipse(img, (int(xs[i]), int(ys[i])), (int(rr), max(1, int(rr * 0.3))), 0, 180, 360, col, 1, cv2.LINE_AA)


# ---------------------------------------------------------------- distorsi panas
def heat_haze(img, t, region, strength=4.0, seed=0):
    """distorsi udara panas di region=(x0,y0,x1,y1) (di atas api). Paling kuat di bawah, memudar ke atas & tepi."""
    x0, y0, x1, y1 = _box(img, *region)
    if x1 - x0 < 8 or y1 - y0 < 8: return
    X, Y = _grid(x0, y0, x1, y1, 4.0)
    so = seed * 0.137
    dx = _samp(NB, X / 260 + so, (Y + t * 120) / 300) - 0.5
    dy = _samp(NB, X / 300 - so, (Y + t * 140) / 260 + 0.5) - 0.5
    fx = np.sin(np.pi * (X - x0) / (x1 - x0)); fy = (Y - y0) / (y1 - y0)
    m = fx * fy * strength * 2
    w, h = x1 - x0, y1 - y0
    gx, gy = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32))
    mx = gx + _up((dx * m).astype(np.float32), w, h); my = gy + _up((dy * m).astype(np.float32), w, h)
    img[y0:y1, x0:x1] = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------- obor & lentera
def torch(img, t, x, y, scale=1.0, seed=0, embers_on=True):
    """nyala obor kecil berkedip + cahaya sekitar + sedikit bara. (x,y)=mulut obor."""
    glow(img, x, y - 40 * scale, 420 * scale, (26, 62, 150), 0.55, t, seed)
    glow(img, x, y - 30 * scale, 90 * scale, (50, 120, 230), 0.5, t, seed + 1)
    fire(img, t, x, y, 84 * scale, 170 * scale, 1.0, seed, smoke=False, embers=False, light=False)
    fire(img, t, x, y - 6 * scale, 36 * scale, 80 * scale, 1.0, seed + 50, smoke=False, embers=False, light=False)   # inti terang
    if embers_on:
        embers(img, t, x, y - 40 * scale, 50 * scale, 260 * scale, 8, seed + 2, 0.15)


def lantern(img, t, x, y, scale=1.0, seed=0):
    """cahaya lentera (kaca): inti hangat kecil + halo lebar berkedip halus. (x,y)=pusat kaca lentera."""
    glow(img, x, y, 300 * scale, (26, 66, 150), 0.6, t, seed)
    glow(img, x, y, 60 * scale, (60, 150, 240), 0.8, t, seed + 1)
    glow(img, x, y + 4 * scale, 12 * scale, (170, 230, 255), 1.4, t, seed + 2, ry=18 * scale)
