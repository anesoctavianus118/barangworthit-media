"""KASUS #2 — Ourang Medan (format BEAT-SYNC 128 bpm, siluet manusia, teks 2 warna).
python3 build.py render A B out.mp4   -> frame A..B-1 (video saja)
python3 build.py still t out.jpg      -> satu frame
python3 build.py audio out.wav        -> musik + SFX
python3 build.py info
"""
import sys, os, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
TOOLS = '/home/claude/barangworthit-media/theunanswered/tools'
sys.path.insert(0, TOOLS)
import vfx
from logo_anim import Watermark, EndCard

W, H, FPS = 1080, 1920, 30
BPM = 128.0; B = 60.0 / BPM
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
WHITE = (255, 255, 255); YEL = (255, 214, 30); RED = (255, 58, 48)   # RGB untuk PIL

# ------------------------------------------------------------------ timeline (dalam beat)
# (beat_mulai, panjang_beat, adegan, baris1, baris2, warna2, beat_baris2)
TL = [
    (0, 8, 'radio', 'SIAPA YANG KIRIM SOS INI?', '"SEMUA PERWIRA MATI."', YEL, 2),
    (8, 8, 'radio_close', 'PESAN TERAKHIRNYA:', '"AKU... MATI."', YEL, 4),
    (16, 8, 'ship_fog', 'NAMA KAPALNYA', 'OURANG MEDAN.', YEL, 4),
    (24, 8, 'sea_wide', 'SELAT MALAKA,', 'TAHUN 1947.', YEL, 4),
    (32, 4, 'rescue', 'KAPAL SILVER STAR', 'DATANG MENOLONG.', YEL, 2),
    (36, 4, 'deck_walk', 'DEKNYA SUNYI.', 'SEMUA AWAK TAK BERNYAWA.', YEL, 2),
    (40, 4, 'bridge', 'TANPA LUKA.', 'TANPA JEJAK PERKELAHIAN.', YEL, 2),
    (44, 4, 'sun', 'KATANYA, SEMUA', 'MENATAP KE ARAH MATAHARI.', YEL, 2),
    (48, 4, 'smoke', 'LALU ASAP MUNCUL', 'DARI DALAM PALKA.', YEL, 2),
    (52, 4, 'explode', 'KAPALNYA MELEDAK', 'DAN TENGGELAM.', YEL, 2),
    (56, 8, 'ledger', 'TAPI YANG PALING ANEH:', 'KAPAL INI TAK PERNAH TERDAFTAR.', YEL, 4),
    (64, 4, 'montage', 'TEORI 1:', 'MUATAN KIMIA SELUNDUPAN', YEL, 1),
    (68, 4, 'montage', 'TEORI 2:', 'ASAP BERACUN DARI KETEL UAP', YEL, 1),
    (72, 4, 'montage', 'TEORI 3:', 'SISA SENJATA KIMIA PERANG', YEL, 1),
    (76, 8, 'montage_end', 'ATAU...', 'KAPAL INI CUMA LEGENDA?', YEL, 4),
    (84, 8, 'closing', 'MENURUTMU,', 'APA YANG TERJADI?', YEL, 2),
]
END_BEAT = 92
T_MAIN = END_BEAT * B
T_END = 3.0
DUR = T_MAIN + T_END
NF = int(round(DUR * FPS))

# ------------------------------------------------------------------ util
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def eoc(x):  # ease out cubic
    x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3


R0 = np.random.default_rng(7)


def fbm(shape, seed, octs=4):
    r = np.random.default_rng(seed); h, w = shape; acc = np.zeros(shape, np.float32); amp = 1.0; tot = 0
    for o in range(octs):
        g = r.random((max(2, h // (32 >> o) if (32 >> o) else h), max(2, w // (32 >> o) if (32 >> o) else w))).astype(np.float32)
        acc += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * amp; tot += amp; amp *= 0.5
    acc /= tot; acc = (acc - acc.min()) / (acc.max() - acc.min()); return acc


FOG = cv2.resize(fbm((H // 6, (2 * W) // 6), 3), (2 * W, H)) ** 1.6
VIG = np.clip(1 - 0.62 * (((xx - W / 2) / (W * 0.78)) ** 2 + ((yy - H / 2) / (H * 0.66)) ** 2), 0.28, 1)[..., None]
GRAIN = [np.random.default_rng(100 + i).normal(0, 5.5, (H // 2, W // 2, 1)).astype(np.float32) for i in range(6)]


def fog(fr, t, k=0.5, y0=900, y1=1500, col=(150, 140, 120), speed=30, seed=0):
    off = int((t * speed + seed * 333) % W)
    f = FOG[:, off:off + W]
    band = np.clip(np.minimum((yy[:, :1] - y0 + 300) / 300, (y1 + 300 - yy[:, :1]) / 300), 0, 1)
    a = (f * band * k)[..., None]
    return fr * (1 - a * 0.55) + np.array(col, np.float32) * a * 0.55


def cam(img, z, cx, cy, dx=0, dy=0, rot=0.0, border=cv2.BORDER_REFLECT):
    M = cv2.getRotationMatrix2D((cx, cy), rot, z); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=border)


def over_rgba(fr, rgba, a_mul=1.0):
    a = rgba[..., 3:4].astype(np.float32) / 255 * a_mul
    return fr * (1 - a) + rgba[..., :3].astype(np.float32) * a


def add_light(fr, x, y, r, col, k, ry=None):
    ry = ry or r
    x0, x1 = int(max(0, x - 2.5 * r)), int(min(W, x + 2.5 * r)); y0, y1 = int(max(0, y - 2.5 * ry)), int(min(H, y + 2.5 * ry))
    if x1 <= x0 or y1 <= y0: return
    g = np.exp(-((yy[y0:y1, x0:x1] - y) / ry) ** 2 - ((xx[y0:y1, x0:x1] - x) / r) ** 2)[..., None]
    fr[y0:y1, x0:x1] += g * np.array(col, np.float32) * k


# ------------------------------------------------------------------ siluet manusia
def P(m, pts, col=255):
    cv2.fillPoly(m, [np.round(np.array(pts) * 16).astype(np.int32)], col, cv2.LINE_AA, shift=4)


def C(m, c, r, col=255):
    cv2.circle(m, (int(c[0] * 16), int(c[1] * 16)), max(1, int(r * 16)), col, -1, cv2.LINE_AA, shift=4)


def E(m, c, ax, ang=0, col=255):
    cv2.ellipse(m, (int(c[0] * 16), int(c[1] * 16)), (max(1, int(ax[0] * 16)), max(1, int(ax[1] * 16))), ang, 0, 360, col, -1, cv2.LINE_AA, shift=4)


def limb(m, a, b, wa, wb):
    a = np.array(a, np.float32); b = np.array(b, np.float32); d = b - a; L = np.linalg.norm(d) + 1e-6
    n = np.array([-d[1], d[0]]) / L
    P(m, [a + n * wa / 2, b + n * wb / 2, b - n * wb / 2, a - n * wa / 2]); C(m, a, wa / 2); C(m, b, wb / 2)


def ik(s, t, L1, L2, bend):
    s = np.array(s, np.float32); t = np.array(t, np.float32); d = t - s; D = np.linalg.norm(d)
    D = min(max(D, 1e-3), (L1 + L2) * 0.999)
    a = (L1 * L1 - L2 * L2 + D * D) / (2 * D); h = math.sqrt(max(0.0, L1 * L1 - a * a))
    u = d / (np.linalg.norm(d) + 1e-6); n = np.array([-u[1], u[0]]) * bend
    e = s + u * a + n * h; t2 = s + u * D
    return e, t2


def fk(j, ang, L, facing):
    return (j[0] + math.sin(ang) * L * facing, j[1] + math.cos(ang) * L)


def human(m, x, y, h, t=0.0, walk=0.0, facing=1, panic=0.0, view='side', hands=None, look=0.0, cap=True,
          coat=True, seated=False, phase=0.0, wind=1.0, lean=None):
    """Siluet manusia proporsional (±7,5 kepala). y = telapak kaki (atau dudukan pinggul bila seated).
    walk = kecepatan siklus (rad/dtk). hands = {'f': (x,y), 'b': (x,y)} target tangan (IK)."""
    u = h / 7.5; hands = hands or {}
    p = t * walk + phase; moving = walk > 0
    lean_a = math.radians((3 + 14 * panic) if moving else 1.5 + 1.2 * math.sin(t * 0.8 + phase)) if lean is None else math.radians(lean)
    bob = abs(math.sin(p)) * u * 0.16 * (1 + panic) if moving else 0.0
    breath = math.sin(t * 2.0 + phase) * u * 0.035
    if seated:
        hip = (x, y)
    else:
        hip = (x, y - 3.95 * u + bob)
    neck = (hip[0] + math.sin(lean_a) * 2.85 * u * facing, hip[1] - math.cos(lean_a) * 2.85 * u + breath)
    side = view == 'side'
    out = {}
    # --- kaki
    legs = []
    for sd, ph in ((-1, math.pi), (1, 0.0)):
        if seated:
            k1 = fk(hip, math.radians(84), 1.95 * u, facing); ft = (k1[0] + facing * 0.15 * u, k1[1] + 1.9 * u)
            legs.append((hip, k1, ft))
            continue
        if moving:
            stride = 0.42 + 0.28 * panic
            a1 = stride * math.sin(p + ph)
            kb = max(0.0, math.sin(p + ph + 1.5)) * (0.6 + 0.4 * panic)
            a2 = -kb
        else:
            a1 = sd * 0.05 + 0.02 * math.sin(t * 0.9 + phase); a2 = -0.02
        if not side:
            a1 *= 0.3; a2 *= 0.45
        hx = hip[0] + (0 if side else sd * 0.33 * u)
        kn = fk((hx, hip[1]), a1, 2.0 * u, facing)
        an = fk(kn, a1 + a2, 1.95 * u, facing)
        legs.append(((hx, hip[1]), kn, an))
    for (hp, kn, an) in legs:
        limb(m, hp, kn, 0.68 * u, 0.5 * u); limb(m, kn, an, 0.5 * u, 0.34 * u)
        if side or seated:
            E(m, (an[0] + facing * 0.28 * u, an[1] + 0.05 * u), (0.5 * u, 0.17 * u))
        else:
            E(m, (an[0], an[1] + 0.05 * u), (0.2 * u, 0.2 * u))
    # --- badan + mantel
    sw = (0.52 if side else 0.92) * u; ww = (0.42 if side else 0.66) * u; hw = (0.5 if side else 0.74) * u
    nx, ny = neck
    perp = (math.cos(lean_a) * facing, math.sin(lean_a))
    def at(fr, w):  # titik di sumbu badan (fr 0=leher,1=pinggul) + lebar
        cx = nx + (hip[0] - nx) * fr; cy = ny + (hip[1] - ny) * fr
        return (cx + perp[0] * w, cy + perp[1] * w)
    chest = 0.12 * u if side else 0
    if side:
        torso = [at(0.08, -sw), at(0.18, -sw * 1.02), at(0.6, -ww), at(1.0, -hw), at(1.0, hw), at(0.6, ww + chest * 0.5), at(0.25, sw + chest), at(0.08, sw)]
    else:
        torso = [at(-0.02, -0.3 * u), at(0.06, -0.72 * u), at(0.14, -sw), at(0.32, -sw * 0.97), at(0.62, -ww), at(1.0, -hw),
                 at(1.0, hw), at(0.62, ww), at(0.32, sw * 0.97), at(0.14, sw), at(0.06, 0.72 * u), at(-0.02, 0.3 * u)]
        for sd in (-1, 1): C(m, at(0.15, sd * (sw - 0.22 * u)), 0.27 * u)
    P(m, torso)
    if coat:
        fl = math.sin(p * 2 + 0.7) * u * 0.22 * (1 + panic) if moving else math.sin(t * 2.7 + phase) * u * 0.14 * wind
        if seated:
            P(m, [at(0.9, -hw), at(0.9, hw), (hip[0] + facing * 1.4 * u, hip[1] + 0.25 * u), (hip[0] - facing * 0.5 * u, hip[1] + 0.3 * u)])
        else:
            bl = (hip[0] - (0.62 if side else 0.98) * u * facing - fl * facing * 0.6, hip[1] + 1.55 * u)
            br = (hip[0] + (0.7 if side else 0.98) * u * facing + fl * 0.4 * facing, hip[1] + 1.5 * u)
            if not side:
                bl = (hip[0] - 0.86 * u + fl * 0.5, hip[1] + 1.55 * u); br = (hip[0] + 0.88 * u + fl, hip[1] + 1.5 * u)
            P(m, [at(0.55, -ww * 1.05), at(0.55, ww * 1.05), br, (hip[0] + fl * 0.3, hip[1] + 1.6 * u), bl])
    # --- leher + kepala
    hd = (nx + math.sin(lean_a) * 0.62 * u * facing + look * 0.06 * u * facing, ny - 0.72 * u)
    limb(m, (nx, ny + 0.1 * u), (hd[0], hd[1] + 0.3 * u), 0.36 * u, 0.32 * u)
    E(m, hd, (0.43 * u if side else 0.42 * u, 0.53 * u))
    if side:  # hidung/dagu halus menunjukkan arah hadap
        E(m, (hd[0] + facing * (0.38 + 0.05 * look) * u, hd[1] + 0.12 * u), (0.12 * u, 0.1 * u))
    if cap:
        E(m, (hd[0], hd[1] - 0.36 * u), (0.48 * u, 0.2 * u))
        if side:
            P(m, [(hd[0] - facing * 0.1 * u, hd[1] - 0.3 * u), (hd[0] + facing * 0.72 * u, hd[1] - 0.24 * u),
                  (hd[0] + facing * 0.7 * u, hd[1] - 0.17 * u), (hd[0] - facing * 0.1 * u, hd[1] - 0.2 * u)])
        else:
            E(m, (hd[0], hd[1] - 0.26 * u), (0.56 * u, 0.09 * u))
    out['head'] = hd
    # --- lengan
    for key, sd, ph in (('b', -1, 0.0), ('f', 1, math.pi)):
        sh = at(0.1, (0 if side else sd * 0.86 * u)) if not side else (nx + perp[0] * 0.05 * u, ny + 0.32 * u)
        L1, L2 = 1.45 * u, 1.35 * u
        if key in hands and hands[key] is not None:
            el, hn = ik(sh, hands[key], L1, L2, bend=(-facing if side else -sd))
        else:
            if moving:
                a1 = (0.38 + 0.4 * panic) * math.sin(p + ph) + lean_a; a2 = (0.3 + 0.6 * panic) * (0.7 + 0.3 * math.sin(p + ph))
            else:
                a1 = lean_a * 0.3 + (0.0 if side else -sd * 0.1) + 0.03 * math.sin(t * 1.1 + phase + sd); a2 = 0.14
            if not side:
                el = (sh[0] + sd * 0.2 * u + math.sin(a1) * 0.2 * u, sh[1] + L1 * 0.97); hn = (el[0] + sd * 0.02 * u + 0.08 * u * math.sin(t * 1.3 + sd), el[1] + L2 * 0.96)
            else:
                el = fk(sh, a1, L1, facing); hn = fk(el, a1 + a2, L2, facing)
        limb(m, sh, el, 0.48 * u, 0.38 * u); limb(m, el, hn, 0.38 * u, 0.3 * u)
        E(m, hn, (0.2 * u, 0.25 * u)); out[key] = hn
    return out


def put_fig(fr, m, rim=(1, -1), rim_col=(200, 220, 230), rim_k=0.9, dark=(7, 6, 5), rim_w=5):
    x, y, w, h = cv2.boundingRect((m > 8).astype(np.uint8))
    if w == 0: return fr
    pad = 12; x0, y0, x1, y1 = max(0, x - pad), max(0, y - pad), min(W, x + w + pad), min(H, y + h + pad)
    mf = m[y0:y1, x0:x1].astype(np.float32) / 255
    sh = np.roll(np.roll(mf, int(-rim[0] * rim_w), 1), int(-rim[1] * rim_w), 0)
    r = cv2.GaussianBlur(np.clip(mf - sh, 0, 1), (0, 0), 1.4)[..., None]
    roi = fr[y0:y1, x0:x1]
    roi = roi * (1 - mf[..., None]) + np.array(dark, np.float32) * mf[..., None]
    fr[y0:y1, x0:x1] = roi + r * np.array(rim_col, np.float32) * rim_k
    return fr


def newm():
    return np.zeros((H, W), np.uint8)


# ------------------------------------------------------------------ kapal
def ship_mask(m, x, y, s, flip=1):
    L = 820 * s
    def q(a, b): return (x + a * L * flip, y + b * L)
    P(m, [q(-0.5, -0.062), q(-0.47, -0.075), q(0.40, -0.072), q(0.52, -0.105), q(0.47, 0.012), q(-0.46, 0.012)])
    P(m, [q(-0.13, -0.07), q(-0.13, -0.15), q(0.13, -0.15), q(0.13, -0.07)])
    P(m, [q(-0.07, -0.15), q(-0.07, -0.205), q(0.085, -0.205), q(0.095, -0.15)])
    P(m, [q(-0.03, -0.205), q(-0.022, -0.3), q(0.032, -0.3), q(0.036, -0.205)])
    P(m, [q(-0.44, -0.07), q(-0.44, -0.11), q(-0.33, -0.11), q(-0.33, -0.07)])
    th = max(2, int(0.008 * L))
    for mx, top in ((0.29, -0.43), (-0.3, -0.37)):
        cv2.line(m, tuple(map(int, q(mx, -0.07))), tuple(map(int, q(mx, top))), 255, th, cv2.LINE_AA)
        cv2.line(m, tuple(map(int, q(mx - 0.05, top + 0.08))), tuple(map(int, q(mx + 0.05, top + 0.08))), 255, max(1, th - 1), cv2.LINE_AA)
    for a, b in (((0.29, -0.43), (0.51, -0.1)), ((0.29, -0.43), (0.1, -0.2)), ((-0.3, -0.37), (-0.49, -0.07)), ((-0.3, -0.37), (-0.05, -0.2)),
                 ((0.29, -0.36), (0.42, -0.08)), ((-0.3, -0.3), (-0.2, -0.08))):
        cv2.line(m, tuple(map(int, q(*a))), tuple(map(int, q(*b))), 255, max(1, th // 3), cv2.LINE_AA)
    return [q(-0.1, -0.12), q(-0.03, -0.12), q(0.04, -0.12), q(0.1, -0.12), q(0.0, -0.18), q(0.05, -0.18), q(0.29, -0.43)]


def ship_layer(x, y, s, col, flip=1):
    m = newm(); lights = ship_mask(m, x, y, s, flip)
    rgba = np.zeros((H, W, 4), np.uint8); rgba[..., :3] = col; rgba[..., 3] = m
    return rgba, lights


# ------------------------------------------------------------------ latar (cache)
CACHE = {}


def night(horizon=1150, moon=(760, 520), top=(18, 14, 8), hor=(80, 62, 34), sea=(34, 25, 13), seabot=(10, 8, 5), moon_k=1.0):
    img = np.zeros((H, W, 3), np.float32)
    yv = yy[:, :1]
    k = np.clip(yv / horizon, 0, 1) ** 1.4
    sky = np.array(top, np.float32) + (np.array(hor, np.float32) - top) * k[..., None]
    ks = np.clip((yv - horizon) / (H - horizon), 0, 1)
    seac = np.array(sea, np.float32) + (np.array(seabot, np.float32) - sea) * ks[..., None]
    img[:] = np.where((yv < horizon)[..., None], sky, seac)
    if moon is not None:
        d = np.sqrt((xx - moon[0]) ** 2 + (yy - moon[1]) ** 2)
        img += ((np.exp(-(d / 330) ** 2) * 0.8 + np.exp(-(d / 95) ** 2) * 0.9) * moon_k)[..., None] * np.array([150, 168, 175]) * (yy < horizon)[..., None]
        img[(d < 66)] = np.array([212, 230, 236]) * moon_k + img[(d < 66)] * (1 - moon_k)
    r = np.random.default_rng(5)
    for _ in range(90):
        sx, sy = r.uniform(0, W), r.uniform(0, horizon * 0.7)
        cv2.circle(img, (int(sx), int(sy)), 1, (150 + r.uniform(0, 80),) * 3, -1, cv2.LINE_AA)
    return img


def shimmer(fr, t, mx, horizon, k=1.0, w=70):
    x0, x1 = int(max(0, mx - 3 * w)), int(min(W, mx + 3 * w))
    X = xx[horizon:, x0:x1]; Y = yy[horizon:, x0:x1]
    s = (np.sin(Y * 0.33 + np.sin(X * 0.03 + t * 1.3) * 2.2 + t * 2.6) > 0.35).astype(np.float32)
    g = np.exp(-((X - mx) / w) ** 2) * np.exp(-(Y - horizon) / 520) * s * k
    fr[horizon:, x0:x1] += g[..., None] * np.array([120, 140, 148], np.float32)


def get(name):
    if name in CACHE: return CACHE[name]
    if name == 'radio':
        img = np.zeros((H, W, 3), np.float32)
        img[:] = (np.array([30, 27, 16]) + (np.array([16, 13, 8]) - np.array([30, 27, 16])) * (yy[:, :1] / H)[..., None])
        for x in range(0, W, 135): cv2.line(img, (x, 0), (x, 1230), (14, 12, 8), 5)
        cx, cy, r = 830, 620, 150
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        win = d < r
        sk = night(horizon=900, moon=(880, 560))
        img[win] = sk[win] * 1.1
        cv2.circle(img, (cx, cy), r + 14, (58, 56, 48), 28, cv2.LINE_AA)
        for i in range(8):
            a = i * math.pi / 4; cv2.circle(img, (int(cx + (r + 14) * math.cos(a)), int(cy + (r + 14) * math.sin(a))), 6, (90, 88, 78), -1, cv2.LINE_AA)
        beam = np.zeros((H, W), np.float32)
        cv2.fillPoly(beam, [np.array([[cx - 110, cy - 80], [cx + 120, cy + 60], [520, 1240], [180, 1240]])], 1.0)
        beam = cv2.GaussianBlur(beam, (0, 0), 40) * np.clip(1 - d / 900, 0, 1)
        img += beam[..., None] * np.array([70, 78, 80])
        cv2.rectangle(img, (0, 1232), (W, H), (14, 12, 9), -1)
        cv2.rectangle(img, (0, 1226), (W, 1240), (40, 46, 52), -1)
        # radio
        cv2.rectangle(img, (300, 900), (770, 1228), (36, 40, 34), -1)
        cv2.rectangle(img, (318, 918), (752, 1212), (26, 30, 25), -1)
        for (dx, dy) in ((410, 1030), (560, 1030)):
            cv2.circle(img, (dx, dy), 56, (16, 18, 15), -1, cv2.LINE_AA); cv2.circle(img, (dx, dy), 56, (60, 66, 58), 4, cv2.LINE_AA)
        cv2.rectangle(img, (635, 975), (735, 1055), (40, 70, 52), -1)
        for i in range(6): cv2.circle(img, (360 + i * 70, 1150), 14, (60, 64, 58), -1, cv2.LINE_AA)
        for y in range(1180, 1206, 6): cv2.line(img, (340, y), (500, y), (16, 18, 15), 2)
        # kunci morse
        cv2.rectangle(img, (650, 1214), (760, 1232), (30, 34, 40), -1)
        # lampu meja kiri
        cv2.rectangle(img, (150, 1100), (230, 1228), (12, 10, 8), -1)
        cv2.fillPoly(img, [np.array([[120, 1000], [260, 1000], [215, 940], [165, 940]])], (14, 12, 9))
        CACHE[name] = img
    elif name.startswith('sea'):
        hz = {'sea': 1150, 'sea_hi': 1000, 'sea_wide': 1080}[name]
        img = night(horizon=hz, moon=(760, 500) if name != 'sea_wide' else (300, 480))
        if name == 'sea_wide':
            land = np.zeros((H, W), np.float32)
            xs = np.arange(W)
            top = hz - (40 + 60 * np.clip((620 - xs) / 620, 0, 1) + 22 * np.sin(xs * 0.012) + 12 * np.sin(xs * 0.05 + 1)) * (xs < 700)
            land[(yy < hz) & (yy > top[None, :].repeat(H, 0))] = 1
            land = cv2.GaussianBlur(land, (0, 0), 1.5)[..., None]
            img = img * (1 - land * 0.85) + np.array([46, 38, 24]) * land * 0.85
        CACHE[name] = img
    elif name in ('bridge', 'bridge_sun'):
        img = np.zeros((H, W, 3), np.float32); img[:] = (22, 19, 12)
        if name == 'bridge':
            out = night(horizon=880, moon=(760, 600))
        else:
            out = np.zeros((H, W, 3), np.float32)
            k = np.clip((yy[:, :1] - 450) / 450, 0, 1)
            out[:] = np.array([60, 70, 90]) + (np.array([60, 150, 245]) - np.array([60, 70, 90])) * k[..., None]
            d = np.sqrt((xx - 540) ** 2 + (yy - 870) ** 2)
            out += (np.exp(-(d / 300) ** 2) * 1.0)[..., None] * np.array([90, 190, 255])
            out[d < 70] = (200, 240, 255)
            out[yy > 880] = np.array([40, 70, 110])
        win = np.zeros((H, W), bool); win[520:1000, 80:1000] = True
        img[win] = out[win]
        for x in (80, 380, 690, 1000): cv2.rectangle(img, (x - 22, 500), (x + 22, 1020), (12, 10, 7), -1)
        cv2.rectangle(img, (58, 490), (1022, 530), (12, 10, 7), -1); cv2.rectangle(img, (58, 990), (1022, 1040), (12, 10, 7), -1)
        cv2.rectangle(img, (0, 1500), (W, H), (14, 12, 9), -1)
        for x in range(-200, W + 200, 140): cv2.line(img, (540 + (x - 540) // 3, 1500), (x, H), (9, 8, 6), 4)
        CACHE[name] = img
    elif name == 'ledger':
        img = np.zeros((H, W, 3), np.float32)
        img[:] = (18, 26, 40)
        g = fbm((H // 4, W // 4), 11); g = cv2.resize(g, (W, H))
        img *= (0.7 + 0.5 * g)[..., None]
        page = np.zeros((H, W), np.uint8)
        P(page, [(110, 620), (540, 660), (540, 1560), (90, 1500)]); P(page, [(540, 660), (980, 610), (1000, 1490), (540, 1560)])
        pf = cv2.GaussianBlur(page, (0, 0), 2)[..., None] / 255
        paper = np.array([120, 160, 185], np.float32) * (0.8 + 0.3 * g[..., None])
        img = img * (1 - pf) + paper * pf
        r = np.random.default_rng(4)
        for side, (xa, xb) in enumerate(((150, 510), (575, 960))):
            for i in range(17):
                yv = 760 + i * 44 + (side * -10)
                cv2.line(img, (xa, yv + 14), (xb, yv + 14 - side * 4), (90, 110, 130), 1, cv2.LINE_AA)
                x = xa + 6
                while x < xb - 40:
                    L = r.uniform(20, 70)
                    pts = np.array([[x + j, yv + 4 * math.sin(j * 0.5 + r.uniform(0, 6))] for j in range(0, int(L), 3)], np.int32)
                    cv2.polylines(img, [pts], False, (40, 50, 60), 2, cv2.LINE_AA); x += L + r.uniform(8, 20)
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 34)
        pim = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(pim)
        dr.text((170, 690), "REGISTER OF SHIPS", font=f, fill=(35, 30, 25)); dr.text((600, 670), "1947 – 1948", font=f, fill=(35, 30, 25))
        img = np.array(pim).astype(np.float32)
        cv2.line(img, (540, 660), (540, 1560), (40, 60, 80), 6, cv2.LINE_AA)
        CACHE[name] = img
    return CACHE[name]


SHIPC = (30, 23, 15)
SHIPS = {}


def ship(key, *a, **k):
    if key not in SHIPS: SHIPS[key] = ship_layer(*a, **k)
    return SHIPS[key]


def railing(m, y_top, y_bot, slope=0.0, step=150, th=16):
    cv2.line(m, (0, int(y_top + W * slope)), (W, int(y_top)), 255, th, cv2.LINE_AA)
    cv2.line(m, (0, int(y_top + 110 + W * slope)), (W, int(y_top + 110)), 255, th // 2 + 2, cv2.LINE_AA)
    for x in range(-20, W + 40, step):
        yt = int(y_top + (W - x) * slope)
        cv2.rectangle(m, (x, yt), (x + 14, y_bot), 255, -1)


# ------------------------------------------------------------------ adegan
def sc_radio(lt, d, zm=1.0, close=False):
    fr = get('radio').copy()
    # morse: SOS pada 1/16 beat
    sx = B / 4
    pat = [1, 0, 1, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0]
    if close:
        pat = [1, 0, 1, 1, 1, 0, 0, 1, 0, 0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0]
    i = int(lt / sx) % len(pat); on = pat[i] == 1
    keyk = 1.0 if on else 0.0
    # lampu indikator
    add_light(fr, 700, 945, 18, (40, 90, 255), 1.6 * keyk + 0.15)
    add_light(fr, 700, 945, 120, (20, 50, 160), 0.35 * keyk)
    fl = vfx.flicker(lt, 3)
    add_light(fr, 190, 1010, 230, (20, 70, 150), 0.55 * fl)
    add_light(fr, 410, 1030, 45, (20, 90, 160), 0.5); add_light(fr, 560, 1030, 45, (20, 90, 160), 0.5)
    # operator duduk menghadap kiri
    m = newm()
    tap = 10 * keyk
    o = human(m, 905, 1300, 860, t=lt, facing=-1, seated=True, hands={'f': (716, 1214 + tap), 'b': (790, 1222)}, lean=12, cap=False, phase=1.0)
    hd = o['head']; u = 860 / 7.5
    cv2.ellipse(m, (int(hd[0]), int(hd[1])), (int(0.5 * u), int(0.62 * u)), 0, 190, 350, 255, int(0.09 * u), cv2.LINE_AA)
    E(m, (hd[0] + 0.05 * u, hd[1] + 0.02 * u), (0.2 * u, 0.26 * u))
    cv2.rectangle(m, (850, 1300), (990, 1330), 255, -1); cv2.rectangle(m, (965, 1050), (990, 1320), 255, -1)
    cv2.rectangle(m, (860, 1320), (875, 1600), 255, -1); cv2.rectangle(m, (960, 1320), (975, 1600), 255, -1)
    fr = put_fig(fr, m, rim=(1, -0.6), rim_col=(170, 190, 200), rim_k=0.8)
    add_light(fr, 716, 1214, 50, (40, 90, 255), 0.6 * keyk)
    # debu di sinar jendela
    r = np.random.default_rng(1)
    for j in range(40):
        px = (r.uniform(200, 900) + lt * r.uniform(-8, 8)) % W; py = (r.uniform(600, 1240) + lt * r.uniform(-12, -3)) % 1240
        cv2.circle(fr, (int(px), int(py)), 1 + j % 2, (150, 165, 170), -1, cv2.LINE_AA)
    fr = np.clip(fr, 0, 255)
    k = lt / d
    if close:
        z = (1.75 + 0.12 * ease(k)) * zm; return cam(fr.astype(np.uint8), z, 640, 1150, dx=0, dy=0)
    z = (1.0 + 0.09 * ease(k)) * zm
    return cam(fr.astype(np.uint8), z, 640, 1120)


def sc_ship_fog(lt, d, zm=1.0):
    fr = get('sea').copy()
    shimmer(fr, lt, 760, 1150, 0.9)
    rg, _ = ship('big', 540, 1180, 1.05, (22, 17, 11))
    rot = 0.7 * math.sin(lt * 1.1)
    shp = cam(rg, 1.0, 540, 1180, dy=4 * math.sin(lt * 1.3), rot=rot, border=cv2.BORDER_CONSTANT)
    fr = over_rgba(fr, shp, 0.92)
    fr = fog(fr, lt, 0.9, 950, 1300, speed=26)
    fr = fog(fr, lt * 1.6, 0.5, 1150, 1500, speed=40, seed=2)
    k = lt / d
    return cam(np.clip(fr, 0, 255).astype(np.uint8), (1.04 + 0.1 * ease(k)) * zm, 540 + 60 * k, 1050)


def sc_sea_wide(lt, d, zm=1.0):
    fr = get('sea_wide').copy()
    shimmer(fr, lt, 300, 1080, 0.7, 60)
    rg, _ = ship('small', 680, 1095, 0.32, (40, 32, 20))
    fr = over_rgba(fr, cam(rg, 1.0, 680, 1095, dy=2 * math.sin(lt), rot=0.6 * math.sin(lt * 1.2), border=cv2.BORDER_CONSTANT), 0.85)
    fr = fog(fr, lt, 0.8, 950, 1200, speed=22)
    # penanda lokasi merah berdenyut
    pk = 0.5 + 0.5 * math.sin(lt * 4)
    add_light(fr, 680, 1040, 14, (40, 50, 255), 1.2 + 0.5 * pk)
    fr = np.clip(fr, 0, 255).astype(np.uint8)
    cv2.circle(fr, (680, 1040), int(26 + 20 * ((lt * 1.0) % 1)), (60, 60, 230), 2, cv2.LINE_AA)
    k = lt / d
    return cam(fr, (1.12 - 0.08 * ease(k)) * zm, 600 - 80 * k, 1080)


def sc_rescue(lt, d, zm=1.0):
    fr = get('sea').copy(); shimmer(fr, lt, 760, 1150, 0.7)
    a, _ = ship('dark_l', 300, 1165, 0.46, (24, 18, 12))
    b, lights = ship('star_r', 830, 1178, 0.56, (16, 13, 9), flip=-1)
    fr = over_rgba(fr, a, 0.85); fr = over_rgba(fr, cam(b, 1.0, 830, 1178, dy=3 * math.sin(lt * 1.4)), 1.0)
    for (lx, ly) in lights[:6]:
        add_light(fr, lx, ly, 6, (80, 190, 255), 1.4); add_light(fr, lx, ly, 26, (30, 90, 200), 0.3)
    add_light(fr, lights[6][0], lights[6][1], 10, (220, 230, 240), 1.2)
    # sorot lampu
    k = lt / d; ang = math.radians(196 - 12 * ease(k))
    ox, oy = 790, 1045; Lb = 700
    beam = np.zeros((H // 2, W // 2), np.float32)
    p1 = (ox + math.cos(ang - 0.05) * Lb, oy - math.sin(ang - 0.05) * Lb * -1)
    pts = np.array([[ox, oy], [ox + math.cos(ang - 0.06) * Lb, oy + math.sin(ang - 0.06) * Lb], [ox + math.cos(ang + 0.06) * Lb, oy + math.sin(ang + 0.06) * Lb]]) / 2
    cv2.fillPoly(beam, [pts.astype(np.int32)], 1.0); beam = cv2.resize(cv2.GaussianBlur(beam, (0, 0), 6), (W, H))
    fr += beam[..., None] * np.array([150, 170, 175]) * 0.55
    add_light(fr, ox, oy, 22, (220, 235, 245), 1.5)
    fr = fog(fr, lt, 0.6, 1000, 1250, speed=24)
    return cam(np.clip(fr, 0, 255).astype(np.uint8), (1.05 + 0.05 * k) * zm, 560, 1100)


def sc_deck(lt, d, zm=1.0, runners=False):
    fr = get('sea_hi').copy(); shimmer(fr, lt, 760, 1000, 0.6)
    fr = fog(fr, lt, 0.8, 850, 1150, speed=20)
    m = newm(); railing(m, 1300, 1520, slope=0.0)
    cv2.rectangle(m, (0, 1500), (W, H), 255, -1)
    cv2.rectangle(m, (70, 300), (100, 1500), 255, -1)
    fr = put_fig(fr, m, rim=(1, -1), rim_col=(120, 140, 150), rim_k=0.5, dark=(10, 9, 7))
    k = lt / d
    m = newm()
    if not runners:
        x = 230 + 470 * k
        o = human(m, x, 1650, 760, t=lt, walk=math.pi / B, facing=1, hands={'f': (x + 150, 1250 + 8 * math.sin(lt * math.pi / B * 2))})
        fr = put_fig(fr, m, rim=(1, -1), rim_col=(190, 210, 220), rim_k=0.9)
        vfx_l = o['f']
        add_light(fr, vfx_l[0], vfx_l[1] + 30, 260, (20, 70, 160), 0.55 * vfx.flicker(lt, 5))
        add_light(fr, vfx_l[0], vfx_l[1] + 30, 30, (60, 160, 255), 1.4)
        fr = np.clip(fr, 0, 255)
        return cam(fr.astype(np.uint8), 1.05 * zm, 540 + 120 * (k - 0.5), 1300)
    return fr


def sc_bridge(lt, d, zm=1.0, sun=False):
    fr = get('bridge_sun' if sun else 'bridge').copy()
    if not sun:
        fr = fog(fr, lt, 1.0, 780, 1000, speed=35)
    m = newm()
    if sun:
        o = human(m, 560, 1660, 900, t=lt, view='back', facing=1)
        fr = put_fig(fr, m, rim=(0, -1), rim_col=(120, 200, 255), rim_k=1.1, rim_w=6)
        # sinar dewa
        ang = np.arctan2(yy - 870, xx - 540); d0 = np.sqrt((xx - 540) ** 2 + (yy - 870) ** 2)
        if 'rays' not in CACHE:
            CACHE['rays'] = ((0.5 + 0.5 * np.sin(ang * 22)) * np.exp(-d0 / 900) * (d0 > 60)).astype(np.float32)
        fr += CACHE['rays'][..., None] * np.array([40, 110, 170]) * (0.6 + 0.15 * math.sin(lt * 2))
        k = lt / d
        return cam(np.clip(fr, 0, 255).astype(np.uint8), (1.0 + 0.08 * ease(k)) * zm, 540, 1000)
    # kemudi berputar sendiri
    ang = 0.25 * lt + 0.1 * math.sin(lt * 1.3)
    cx, cy, R = 430, 1180, 190
    cv2.circle(m, (cx, cy), R, 255, 24, cv2.LINE_AA); cv2.circle(m, (cx, cy), 40, 255, -1, cv2.LINE_AA)
    for i in range(8):
        a = ang + i * math.pi / 4
        p0 = (int(cx + math.cos(a) * 30), int(cy + math.sin(a) * 30)); p1 = (int(cx + math.cos(a) * (R + 60)), int(cy + math.sin(a) * (R + 60)))
        cv2.line(m, p0, p1, 255, 14, cv2.LINE_AA); cv2.circle(m, p1, 14, 255, -1, cv2.LINE_AA)
    cv2.rectangle(m, (405, 1200), (455, 1500), 255, -1); P(m, [(360, 1500), (500, 1500), (470, 1440), (390, 1440)])
    E(m, (780, 1330), (70, 60)); cv2.rectangle(m, (750, 1330), (810, 1500), 255, -1)
    k = lt / d
    look = math.sin(min(1, k * 1.3) * math.pi) * 2
    o = human(m, 900, 1640, 820, t=lt, facing=-1, hands={'f': (760, 1150)}, look=look)
    fr = put_fig(fr, m, rim=(-0.5, -1), rim_col=(170, 190, 205), rim_k=0.8)
    hn = o['f']; add_light(fr, hn[0], hn[1] + 35, 300, (20, 70, 160), 0.6 * vfx.flicker(lt, 2)); add_light(fr, hn[0], hn[1] + 35, 30, (60, 160, 255), 1.4)
    return cam(np.clip(fr, 0, 255).astype(np.uint8), (1.02 + 0.06 * ease(k)) * zm, 600, 1150)


def sc_smoke(lt, d, zm=1.0):
    fr = sc_deck(lt, d, runners=True)
    fr = np.clip(fr, 0, 255).astype(np.uint8)
    hx, hy = 560, 1560
    cv2.rectangle(fr, (hx - 170, hy - 40), (hx + 170, hy + 20), (6, 5, 4), -1)
    vfx.glow(fr, hx, hy - 20, 220, (30, 90, 220), 0.9, t=lt, seed=4)
    vfx.smoke(fr, lt + 2.5, hx, hy - 30, 300, 900, density=0.8, color=(40, 42, 46), seed=3, wind=0.15)
    vfx.embers(fr, lt + 2, hx, hy - 50, 260, 500, n=26, seed=6, wind=0.2)
    f = fr.astype(np.float32)
    m = newm(); k = lt / d
    for j, (x0, ph) in enumerate(((760, 0.0), (900, 1.7))):
        x = x0 - 700 * ease(min(1, k * 1.1 + j * 0.05))
        human(m, x, 1690 + j * 30, 700 - j * 40, t=lt, walk=11, facing=-1, panic=1.0, phase=ph)
    f = put_fig(f, m, rim=(1, -0.5), rim_col=(60, 140, 240), rim_k=1.0)
    dx, dy = vfx.camera_shake(lt, 0.0, amp=6, decay=0.5, seed=2)
    return cam(np.clip(f, 0, 255).astype(np.uint8), 1.06 * zm, 540, 1300, dx=dx, dy=dy)


def sc_explode(lt, d, zm=1.0):
    t0 = B * 1.0
    fr = get('sea').copy(); shimmer(fr, lt, 760, 1150, 0.6)
    a = max(0.0, lt - t0)
    rg, _ = ship('far', 560, 1150, 0.55, (24, 18, 12))
    sink = cam(rg, 1.0, 560, 1150, dy=40 * ease(a / 3), rot=-6 * ease(a / 3), border=cv2.BORDER_CONSTANT)
    sink[1152:, :, 3] = 0
    fr = over_rgba(fr, sink, 0.9)
    fr = np.clip(fr, 0, 255).astype(np.uint8)
    vfx.explosion(fr, lt, t0, 560, 1110, scale=0.9, seed=2, ground_y=1150, flash=False, water=True)
    f = fr.astype(np.float32)
    m = newm(); railing(m, 1560, 1760, step=170)
    cv2.rectangle(m, (0, 1740), (W, H), 255, -1)
    human(m, 250, 1960, 1000, t=lt, view='back')
    glowk = 1.0 if a > 0 else 0.0
    f = put_fig(f, m, rim=(1, -1), rim_col=(60, 150, 255), rim_k=0.4 + 1.0 * glowk * math.exp(-a * 0.5))
    dx, dy = vfx.camera_shake(lt, t0, amp=22, decay=2.5, seed=1)
    return cam(np.clip(f, 0, 255).astype(np.uint8), 1.04 * zm, 540, 1200, dx=dx, dy=dy)


STAMP = None


def sc_ledger(lt, d, zm=1.0):
    global STAMP
    fr = get('ledger').copy()
    add_light(fr, 300, 600, 600, (20, 60, 120), 0.6 * vfx.flicker(lt, 7))
    k = lt / d
    # tangan menelusuri daftar
    m = newm()
    fx = 700 + 40 * math.sin(lt * 1.5); fy = 780 + 560 * ease(min(1, k * 1.6))
    wrist = (fx + 230, fy + 300)
    limb(m, (W + 200, H + 100), wrist, 230, 150)
    E(m, (wrist[0] - 60, wrist[1] - 70), (95, 120), ang=-35)
    limb(m, (wrist[0] - 110, wrist[1] - 130), (fx, fy), 42, 34)
    for j in range(3):
        limb(m, (wrist[0] - 60 + j * 35, wrist[1] - 140 + j * 18), (wrist[0] - 90 + j * 30, wrist[1] - 190 + j * 20), 44, 40)
    limb(m, (wrist[0] - 130, wrist[1] - 40), (wrist[0] - 175, wrist[1] - 110), 46, 38)
    fr = put_fig(fr, m, rim=(-1, -1), rim_col=(90, 160, 230), rim_k=0.8)
    fr = np.clip(fr, 0, 255).astype(np.uint8)
    ts = 4 * B
    if lt >= ts:
        if STAMP is None:
            im = Image.new('RGBA', (820, 200), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
            dr.rectangle((8, 8, 812, 192), outline=(200, 30, 30, 230), width=12)
            f = ImageFont.truetype(ANTON, 104); w = dr.textlength('TIDAK DITEMUKAN', font=f)
            dr.text(((820 - w) / 2, 26), 'TIDAK DITEMUKAN', font=f, fill=(200, 30, 30, 230))
            a = np.array(im.rotate(14, expand=True, resample=Image.BICUBIC)); STAMP = cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA)
        s = 1 + 0.6 * (1 - eoc((lt - ts) / 0.12))
        st = cv2.resize(STAMP, None, fx=s, fy=s)
        h2, w2 = st.shape[:2]; x0, y0 = 540 - w2 // 2, 930 - h2 // 2
        x0c, y0c = max(0, x0), max(0, y0); x1c, y1c = min(W, x0 + w2), min(H, y0 + h2)
        roi = fr[y0c:y1c, x0c:x1c].astype(np.float32); src = st[y0c - y0:y1c - y0, x0c - x0:x1c - x0]
        al = src[..., 3:4] / 255 * min(1, (lt - ts) / 0.06) * 0.85
        fr[y0c:y1c, x0c:x1c] = (roi * (1 - al) + src[..., :3] * al).astype(np.uint8)
    dx, dy = vfx.camera_shake(lt, ts, amp=14, decay=6, seed=4)
    return cam(fr, (1.05 + 0.08 * ease(k)) * zm, 540, 1080, dx=dx, dy=dy)


def sc_closing(lt, d, zm=1.0):
    fr = get('sea_hi').copy(); shimmer(fr, lt, 760, 1000, 0.9)
    rg, _ = ship('ghost', 230, 1003, 0.3, (60, 48, 30))
    fr = over_rgba(fr, rg, 0.35 + 0.1 * math.sin(lt))
    fr = fog(fr, lt, 0.9, 850, 1150, speed=18)
    m = newm(); railing(m, 1330, 1560, slope=0.05)
    cv2.rectangle(m, (0, 1540), (W, H), 255, -1)
    fr = put_fig(fr, m, rim=(1, -1), rim_col=(120, 140, 150), rim_k=0.5, dark=(10, 9, 7))
    m = newm(); human(m, 610, 1720, 1000, t=lt, view='back', wind=1.6)
    fr = put_fig(fr, m, rim=(1, -1), rim_col=(190, 210, 220), rim_k=0.95)
    add_light(fr, 170, 1480, 200, (20, 70, 160), 0.6 * vfx.flicker(lt, 1)); add_light(fr, 170, 1480, 14, (120, 210, 255), 1.5)
    k = lt / d
    return cam(np.clip(fr, 0, 255).astype(np.uint8), (1.12 - 0.08 * ease(k)) * zm, 560, 1250)


SCENES = {'radio': lambda lt, d, zm=1.0: sc_radio(lt, d, zm), 'radio_close': lambda lt, d, zm=1.0: sc_radio(lt, d, zm, True),
          'ship_fog': sc_ship_fog, 'sea_wide': sc_sea_wide, 'rescue': sc_rescue, 'deck_walk': sc_deck,
          'bridge': sc_bridge, 'sun': lambda lt, d, zm=1.0: sc_bridge(lt, d, zm, True), 'smoke': sc_smoke,
          'explode': sc_explode, 'ledger': sc_ledger, 'closing': sc_closing}
MONT = [('explode', B * 1.3), ('radio_close', 0.2), ('smoke', 1.0), ('bridge', 1.0), ('ship_fog', 2.0), ('ledger', B * 4.3),
        ('sun', 1.0), ('deck_walk', 1.0), ('explode', B * 1.8), ('radio', 1.0), ('smoke', 1.6), ('rescue', 1.0)]


# ------------------------------------------------------------------ teks
TXT = {}


def tglyph(s, col, size=118):
    key = (s, col, size)
    if key in TXT: return TXT[key]
    f = ImageFont.truetype(ANTON, size)
    while True:
        w = ImageDraw.Draw(Image.new('L', (1, 1))).textlength(s, font=f)
        if w < 960 or size < 60: break
        size -= 4; f = ImageFont.truetype(ANTON, size)
    pad = 30
    bb = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), s, font=f, stroke_width=9)
    im = Image.new('RGBA', (bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((pad - bb[0] + 6, pad - bb[1] + 8), s, font=f, fill=(0, 0, 0, 170), stroke_width=9, stroke_fill=(0, 0, 0, 170))
    a = cv2.GaussianBlur(np.array(sh), (0, 0), 6)
    im = Image.alpha_composite(Image.fromarray(a), im)
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), s, font=f, fill=col + (255,), stroke_width=9, stroke_fill=(0, 0, 0, 255))
    g = cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA); TXT[key] = g; return g


def blit(fr, g, cx, cy, s=1.0, a=1.0):
    if a <= 0: return
    if abs(s - 1) > 0.01: g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
    h, w = g.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    x0c, y0c, x1c, y1c = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if x1c <= x0c or y1c <= y0c: return
    src = g[y0c - y0:y1c - y0, x0c - x0:x1c - x0]; al = src[..., 3:4].astype(np.float32) / 255 * a
    fr[y0c:y1c, x0c:x1c] = (fr[y0c:y1c, x0c:x1c].astype(np.float32) * (1 - al) + src[..., :3] * al).astype(np.uint8)


def draw_text(fr, lt, l1, l2, c2, b2):
    y1, y2 = 1150, 1280
    g1 = tglyph(l1, WHITE, 104); a1 = min(1, 0.45 + lt / 0.06)
    blit(fr, g1, W / 2, y1, 1 + 0.18 * (1 - eoc(lt / 0.14)), a1)
    t2 = lt - b2 * B
    if t2 >= 0:
        g2 = tglyph(l2, c2, 124)
        s = 1 + 0.5 * (1 - eoc(t2 / 0.13)) - 0.04 * math.sin(min(1, t2 / 0.3) * math.pi)
        blit(fr, g2, W / 2 + 6 * math.sin(t2 * 60) * math.exp(-t2 * 18), y2, s, min(1, t2 / 0.05))


KTAG = None


def kasus_tag(fr, lt):
    global KTAG
    if KTAG is None:
        im = Image.new('RGBA', (440, 130), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        dr.rectangle((6, 6, 434, 124), outline=(225, 40, 40, 255), width=8, fill=(10, 8, 8, 150))
        f = ImageFont.truetype(ANTON, 84); w = dr.textlength('KASUS #2', font=f)
        dr.text(((440 - w) / 2, 8), 'KASUS #2', font=f, fill=(235, 45, 45, 255))
        KTAG = cv2.cvtColor(np.array(im.rotate(-4, expand=True, resample=Image.BICUBIC)), cv2.COLOR_RGBA2BGRA)
    blit(fr, KTAG, W / 2, 470, 1 + 0.5 * (1 - eoc(lt / 0.12)), min(1, lt / 0.04 + 0.6))


CHIP = None


def chip(fr, lt):
    global CHIP
    if CHIP is None:
        f = ImageFont.truetype(ANTON, 48); txt = 'JUNI 1947  ·  SELAT MALAKA'
        w = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(txt, font=f))
        im = Image.new('RGBA', (w + 60, 84), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        dr.rounded_rectangle((0, 0, w + 59, 83), radius=40, fill=(12, 12, 14, 190), outline=(255, 214, 30, 230), width=3)
        dr.text((30, 10), txt, font=f, fill=(255, 255, 255, 255))
        CHIP = cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)
    blit(fr, CHIP, W / 2, 575, 1.0, min(1, lt / 0.15))

# ------------------------------------------------------------------ frame
WM = None; EC = None


def scene_at(t):
    beat = t / B
    for (b0, nb, sc, l1, l2, c2, b2) in TL:
        if b0 <= beat < b0 + nb: return (b0, nb, sc, l1, l2, c2, b2)
    return None


def raw_scene(t):
    seg = scene_at(t)
    b0, nb, sc, *_ = seg
    lt = t - b0 * B; d = nb * B
    if sc in ('montage', 'montage_end'):
        bi = int(round(b0)) - 64 + int(lt / B)
        if sc == 'montage_end' and lt >= 4 * B:   # kapal menghilang dalam kabut
            ll = lt - 4 * B
            f = sc_ship_fog(2.0 + ll, 4 * B).astype(np.float32)
            fade = ease(ll / (4 * B))
            f = f * (1 - 0.75 * fade) + np.array([60, 55, 45], np.float32) * 0.75 * fade
            return np.clip(f, 0, 255).astype(np.uint8), lt, seg, True
        if sc == 'montage_end':
            step = B / 2; bi = 12 + int(lt / step); ll = lt % step
        else:
            step = B; ll = lt % B
        name, off = MONT[bi % len(MONT)]
        zm = 1.0 + 0.14 * (1 - eoc(ll / 0.22))
        return SCENES[name](off + ll, 3.0, zm), lt, seg, ll < 1 / FPS * 0.5
    return SCENES[sc](lt, d), lt, seg, lt < 1 / FPS * 0.5


def frame(i, prev=None):
    global WM, EC
    t = i / FPS
    if t >= T_MAIN:
        if EC is None: EC = EndCard()
        if 'LAST' not in CACHE:
            CACHE['LAST'] = np.clip(frame_main(int(T_MAIN * FPS) - 1)[1] * VIG, 0, 255).astype(np.uint8)
        return EC.frame(t - T_MAIN, under=CACHE['LAST']), None
    return frame_main(i, prev)


def frame_main(i, prev=None):
    global WM
    t = i / FPS
    img, lt, seg, cut = raw_scene(t)
    f = img.astype(np.float32)
    if prev is not None and not cut:
        f = f * 0.78 + prev * 0.22        # motion blur ringan
    base = f.copy()
    f = f * VIG
    g = GRAIN[i % 6]; f += cv2.resize(g, (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
    out = np.clip(f, 0, 255).astype(np.uint8)
    b0, nb, sc, l1, l2, c2, b2 = seg
    draw_text(out, lt, l1, l2, c2, b2)
    if sc == 'radio' or sc == 'closing':
        kasus_tag(out, lt)
    if b0 < 32:
        chip(out, t)
    if sc == 'closing' and lt > 4 * B:
        g = tglyph('TULIS TEORIMU DI KOMENTAR · FOLLOW BUAT KASUS #3', (235, 230, 215), 50)
        blit(out, g, W / 2, 1410, 1.0, min(1, (lt - 4 * B) / 0.2))
    if WM is None: WM = Watermark(400)
    WM.paste(out, t)
    return out, base


def render(a, b, path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    prev = None
    if a > 0 and a / FPS < T_MAIN:
        prev = frame_main(a - 1)[1]
    for i in range(a, b):
        out, base = frame(i, prev)
        prev = base
        p.stdin.write(out.tobytes())
    p.stdin.close(); p.wait()


# ------------------------------------------------------------------ audio
def audio(path):
    import sfx_lib as S
    from scipy.io import wavfile
    from scipy.signal import butter, sosfilt
    sr = 44100; n = int((DUR + 0.5) * sr); mus = np.zeros(n); sfx = np.zeros(n)
    tt = np.arange(n) / sr
    r = np.random.default_rng(1)
    def add(tr, sig, t, g=1.0):
        i = int(t * sr); j = min(n, i + len(sig))
        if i < n: tr[i:j] += sig[:j - i] * g
    def kick(g=1.0):
        x = np.arange(int(0.35 * sr)) / sr; f = 44 + 90 * np.exp(-x * 28)
        return np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-x * 7) * g
    def snare():
        x = np.arange(int(0.22 * sr)) / sr
        nz = sosfilt(butter(2, [1200, 6000], 'band', fs=sr, output='sos'), r.normal(0, 1, len(x)))
        return (nz * 0.6 + np.sin(2 * np.pi * 185 * x) * 0.5) * np.exp(-x * 16)
    def hat(dec=60):
        x = np.arange(int(0.06 * sr)) / sr
        return sosfilt(butter(2, 7000, 'high', fs=sr, output='sos'), r.normal(0, 1, len(x))) * np.exp(-x * dec)
    def bassn(f, L):
        x = np.arange(int(L * sr)) / sr; s = 2 * (x * f % 1) - 1
        s = sosfilt(butter(2, 220, 'low', fs=sr, output='sos'), s)
        return s * np.minimum(1, x / 0.005) * np.exp(-x * 5)
    def whoosh(L=0.3):
        x = np.arange(int(L * sr)) / sr; nz = r.normal(0, 1, len(x))
        nz = sosfilt(butter(2, [400, 3000], 'band', fs=sr, output='sos'), nz)
        return nz * (x / L) ** 2
    def boom(L=2.0):
        x = np.arange(int(L * sr)) / sr
        return (np.sin(2 * np.pi * (32 + 40 * np.exp(-x * 4)) * x) + sosfilt(butter(2, 150, 'low', fs=sr, output='sos'), r.normal(0, 1, len(x))) * 0.6) * np.exp(-x * 2.2)
    KK, SN = kick(), snare()
    for bt in range(END_BEAT):
        t = bt * B
        sec = 'a' if bt < 32 else 'b' if bt < 56 else 'drop' if bt < 64 else 'm' if bt < 84 else 'end'
        if sec in ('a', 'b', 'm'): add(mus, KK, t, 0.9 if sec != 'a' else 0.75)
        if sec == 'drop' and bt % 4 == 0: add(mus, KK, t, 0.8)
        if sec in ('b', 'm') and bt % 2 == 1: add(mus, SN, t, 0.32)
        if sec == 'a': add(mus, hat(), t + B / 2, 0.12)
        if sec == 'b':
            for q in (0.5,): add(mus, hat(), t + B * q, 0.14)
            for q in (0, 0.5): add(mus, bassn(73.4 if (bt // 8) % 2 == 0 else 69.3, B * 0.45), t + B * q, 0.35)
        if sec == 'm':
            for q in (0, 0.25, 0.5, 0.75): add(mus, hat(80), t + B * q, 0.1 + 0.05 * (q == 0.5))
            for q in (0, 0.25, 0.5, 0.75): add(mus, bassn([73.4, 73.4, 87.3, 65.4][(bt // 4) % 4], B * 0.22), t + B * q, 0.32)
    add(mus, KK, 84 * B, 1.0)
    # pad drone Dm
    env = np.interp(tt, [0, 0.05, 56 * B, 64 * B, 64 * B + 0.01, 84 * B, 92 * B, DUR], [0.3, 1, 1, 1.4, 1, 1, 0.8, 0])
    pad = sum(np.sin(2 * np.pi * f * tt + np.sin(tt * 0.3 * (i + 1)) * 2) for i, f in enumerate((73.42, 110.0, 174.6, 220.0))) / 4
    pad = sosfilt(butter(2, 900, 'low', fs=sr, output='sos'), pad)
    mus += pad * env * 0.22 * (tt < T_MAIN + 0.3)
    # riser di drop
    x0 = int(56 * B * sr); x1 = int(64 * B * sr); L = x1 - x0
    rs = sosfilt(butter(2, [300, 5000], 'band', fs=sr, output='sos'), r.normal(0, 1, L)) * np.linspace(0, 1, L) ** 2.5
    mus[x0:x1] += rs * 0.35
    for t, g in ((0, 1.0), (64 * B, 1.0), (84 * B, 0.7)): add(mus, boom(), t, g)
    # whoosh pada baris kedua
    for (b0, nb, sc, l1, l2, c2, b2) in TL:
        tb = (b0 + b2) * B
        add(sfx, whoosh(0.28), tb - 0.28, 0.18)
    # SFX cerita
    for b0, nb, sc, *_ in TL:
        t = b0 * B; d = nb * B
        if sc in ('radio', 'radio_close'):
            S.place(sfx, 'statis_radio', t, gain=-20, fade=0.05, loop_to=t + d)
            sx = B / 4
            pat = [1, 0, 1, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0] if sc == 'radio' else \
                  [1, 0, 1, 1, 1, 0, 0, 1, 0, 0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0]
            k = 0
            while k * sx < d:
                if pat[k % len(pat)]:
                    x = np.arange(int(sx * sr)) / sr
                    add(sfx, np.sin(2 * np.pi * 760 * x) * np.minimum(1, np.minimum(x, sx - x) / 0.004), t + k * sx, 0.16)
                k += 1
        if sc in ('ship_fog', 'sea_wide', 'rescue', 'closing'):
            S.place(sfx, 'ombak_laut', t, gain=-15, fade=0.3, loop_to=t + d)
        if sc == 'ship_fog':
            x = np.arange(int(2.6 * sr)) / sr
            horn = sum(np.sin(2 * np.pi * f * x) for f in (98, 147, 196)) * np.minimum(1, x / 0.2) * np.exp(-np.maximum(0, x - 1.8) * 4)
            add(sfx, sosfilt(butter(2, 700, 'low', fs=sr, output='sos'), horn), t + 0.1, 0.22)
        if sc in ('deck_walk', 'bridge', 'smoke'):
            S.place(sfx, 'angin_melolong', t, gain=-20, fade=0.2, loop_to=t + d)
        if sc == 'deck_walk':
            for q in range(4): add(sfx, kick(0.5)[:3000] + 0, t + q * B, 0.5)
        if sc == 'smoke':
            S.place(sfx, 'kobaran_api', t, gain=-12, fade=0.2, loop_to=t + d)
            S.place(sfx, 'lari_kabur', t + 0.2, gain=-14, fade=0.1, loop_to=t + d)
        if sc == 'explode':
            S.place(sfx, 'ledakan_1', t + B, gain=-4, fade=0.005)
        if sc == 'ledger':
            add(sfx, boom(0.6), t + 4 * B, 0.7); add(sfx, kick(1.0), t + 4 * B, 0.8)
    # end card
    S.place(sfx, 'api_whoosh', T_MAIN, gain=-10, fade=0.01)
    S.place(sfx, 'lonceng_pukul', T_MAIN + 1.05, gain=-16, fade=0.01)
    mix = mus * 0.8 + sfx
    mix = mix / (np.abs(mix).max() / 0.95)
    st = np.stack([mix, mix], 1)
    wavfile.write(path, sr, (st * 32767).astype(np.int16))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'render': render(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif cmd == 'still':
        t = float(sys.argv[2]); i = int(t * FPS)
        cv2.imwrite(sys.argv[3], frame(i)[0])
    elif cmd == 'audio': audio(sys.argv[2])
    elif cmd == 'info': print('durasi', DUR, 'frame', NF)
