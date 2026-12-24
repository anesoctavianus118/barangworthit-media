"""The Unanswered 2026-12-25-1 — PERISTIWA TUNGUSKA (30 Juni 1908). 2.5D penuh 1080x1920 30fps, tanpa suara.
Mesin: bimo/tools/panggung.py · figur: tools/humanoid.py · aset bersama: tools/u25d.py.
Render:  python3 tunguska_25d.py render out.mp4      Still: python3 tunguska_25d.py still 3.0 7.5 ...
Timing = suara Neno ASLI (24 Des, atempo 1.15; /home/claude/work/2026-12-25-1/timeline.json). Render: 1 worker (2 worker OOM)."""
import sys, math, random, os
sys.path.insert(0, "/home/claude/barangworthit-media/bimo/tools")
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/tools")
import panggung as P
from panggung import static, dyn, keys, handheld, shake, ease, W, H
import humanoid as Hm
import u25d as U

DUR = 55.39
SHOTS = [(0.00, "fireball"), (2.76, "blast"), (4.82, "flattened"), (7.17, "map"), (9.23, "river"),
         (11.55, "post"), (13.88, "porch"), (16.89, "sky_split"), (18.64, "heat"), (21.69, "thrown"),
         (23.45, "windows"), (25.16, "skyglow"), (26.47, "skyglow2"), (29.25, "kulik"), (30.83, "kulik_close"),
         (32.73, "fallen_aerial"), (34.21, "fallen_ground"), (37.17, "bog"), (39.05, "standing"), (42.92, "standing_close"),
         (45.60, "airburst"), (47.41, "airburst2"), (48.89, "search"), (51.57, "question"), (53.32, "loop")]
GOLD = "#ffcf7a"; RED = "#ff6a5a"; PALE = "#dfe6ee"
CUES = [(0.25, 1.02, "LEDAKAN INI"), (1.02, 2.1, "MERATAKAN HUTAN"), (2.1, 4.65, "±3× LUAS JAKARTA", GOLD),
        (4.65, 6.79, "TANPA SATU KAWAH PUN", RED), (7.17, 9.49, "30 JUNI 1908"), (9.49, 10.53, "PAGI DI TUNGUSKA", GOLD),
        (10.53, 11.17, "SIBERIA"), (11.55, 13.06, "POS DAGANG VANAVARA"), (13.06, 14.91, "65 KM JAUHNYA"),
        (14.91, 16.51, "SEORANG PRIA DI BERANDA"), (16.89, 18.74, "LANGIT SEAKAN TERBELAH", GOLD), (18.74, 21.31, "BAJUNYA SEPERTI TERBAKAR", RED),
        (21.69, 23.6, "IA TERLEMPAR"), (23.6, 24.78, "KACA JENDELA PECAH"), (25.16, 26.57, "MALAM-MALAM BERIKUTNYA"),
        (26.57, 27.84, "LANGIT EROPA &amp; ASIA"), (27.84, 28.87, "BERCAHAYA ANEH", GOLD), (29.25, 30.93, "19 TAHUN KEMUDIAN"),
        (30.93, 32.35, "LEONID KULIK TIBA", GOLD), (32.73, 34.31, "POHON TUMBANG BERJAJAR"), (34.31, 36.79, "REBAH MENJAUHI SATU TITIK"),
        (37.17, 38.43, "IA MENCARI KAWAH…"), (38.43, 39.17, "TIDAK ADA.", RED), (39.63, 40.92, "DI TENGAHNYA…", PALE),
        (40.92, 43.22, "POHON MASIH BERDIRI", PALE), (43.22, 44.46, "HANGUS.", PALE), (44.46, 45.22, "TANPA DAHAN.", PALE),
        (45.6, 46.59, "DUGAAN TERKUAT"), (46.59, 47.43, "BATU ANGKASA"), (47.43, 48.61, "MELEDAK DI UDARA", GOLD),
        (48.99, 50.16, "TAPI BONGKAHAN BESAR"), (50.16, 51.29, "TAK PERNAH DITEMUKAN", RED), (51.67, 52.72, "ASTEROID…", GOLD),
        (52.72, 55.2, "ATAU KOMET ES?", GOLD)]
HOOK_FLASH = 3.08     # kilat ledakan di hook
SPLIT = 17.31          # langit terbelah (bola api melintas)
WAVE = 21.96          # gelombang kejut sampai di Vanavara (Semenov terlempar)
GLASS = 24.28         # kaca jendela pecah
AIRBURST = 46.72      # ledakan di udara (penjelasan)

# ---------------------------------------------------------------- aset statis
SKY_DAWN = static("skyd", U.sky(top="#1a3054", mid="#53648a", bot="#d6946a", moon=(0.30, 0.42), stars=30, moon_r=80, seed=5), d=6.0, cw=2400, ch=3200)
SKY_DAY = static("skyday", U.sky(top="#284a6c", mid="#62829e", bot="#d8ae80", moon=(0.72, 0.36), stars=0, moon_r=70, seed=6), d=6.0, cw=2400, ch=3200)
SKY_GLOW = static("skyg", U.sky(top="#18304e", mid="#4f6e8e", bot="#c8a47a", moon=None, stars=60, seed=7), d=6.0, cw=2400, ch=3200)
SKY_DUSK = static("skydu", U.sky(top="#1a2c4c", mid="#55607e", bot="#d08a5a", moon=(0.7, 0.3), stars=90, moon_r=90, seed=8), d=6.0, cw=2400, ch=3200)


def spruce(x, base, h, col, rim=None):
    w = h * 0.26
    pts = [(0, -1), (.35, -.72), (.2, -.72), (.62, -.45), (.4, -.45), (1, -.12), (-1, -.12), (-.4, -.45), (-.62, -.45), (-.2, -.72), (-.35, -.72)]
    d = "M" + " L".join(f"{x + px * w:.0f},{base + py * h:.0f}" for px, py in pts) + " Z"
    s = f'<path d="{d}" fill="{col}"/><rect x="{x - w * .07:.0f}" y="{base - h * .13:.0f}" width="{w * .14:.0f}" height="{h * .14:.0f}" fill="{col}"/>'
    if rim:
        s += f'<path d="M{x:.0f},{base - h:.0f} L{x + w * .35:.0f},{base - h * .72:.0f} M{x + w * .2:.0f},{base - h * .72:.0f} L{x + w * .62:.0f},{base - h * .45:.0f} M{x + w * .4:.0f},{base - h * .45:.0f} L{x + w:.0f},{base - h * .12:.0f}" stroke="{rim}" stroke-width="{max(2, h * .012):.0f}" opacity=".55"/>'
    return s


def taiga(cw, ch, seed, base, hmin, hmax, col, n, rim=None, ground=None):
    rnd = random.Random(seed)
    out = [f'<rect x="0" y="{base}" width="{cw}" height="{ch - base}" fill="{ground or col}"/>']
    for i in range(n):
        x = cw * i / (n - 1) + rnd.uniform(-30, 30)
        out.append(spruce(x, base + rnd.uniform(0, 30), rnd.uniform(hmin, hmax), col, rim))
    return "".join(out)


FAR_T = static("fart", taiga(2800, 2600, 3, 1560, 120, 220, "#3c5468", 70), d=3.4, cw=2800, ch=2600)
MID_T = static("midt", taiga(2600, 2600, 5, 1700, 260, 420, "#25384a", 30, rim="#ffcf9a"), d=2.2, cw=2600, ch=2600)
NEAR_T = static("neart", taiga(2400, 2600, 9, 2120, 700, 1000, "#122230", 9, rim="#ffcf9a"), d=1.3, cw=2400, ch=2600)


def river_svg(cw=2600, ch=2600, y0=1760):
    refl = "".join(f'<rect x="{900 + (i * 53) % 160}" y="{y0 + 30 + i * 34}" width="{260 - i * 9}" height="8" rx="4" fill="#ffe2b0" opacity="{0.6 - i * 0.025:.2f}"/>' for i in range(20))
    return (f'<defs><linearGradient id="rv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9fb4c4"/><stop offset="1" stop-color="#3a5466"/></linearGradient></defs>'
            f'<path d="M0,{y0} C800,{y0 - 30} 1700,{y0 + 40} {cw},{y0 - 10} L{cw},{ch} L0,{ch} Z" fill="url(#rv)"/>{refl}')


RIVER = static("river", river_svg(), d=2.0, cw=2600, ch=2600)


def fallen_aerial(cw=2400, ch=2600, cx=1200, cy=1300):
    rnd = random.Random(21)
    out = [f'<rect width="{cw}" height="{ch}" fill="#6d6a48"/>']
    for _ in range(60):
        out.append(f'<ellipse cx="{rnd.uniform(0, cw):.0f}" cy="{rnd.uniform(0, ch):.0f}" rx="{rnd.uniform(80, 260):.0f}" ry="{rnd.uniform(40, 140):.0f}" fill="{rnd.choice(["#7d7652", "#5d6040", "#837a56"])}" opacity=".7"/>')
    for _ in range(1500):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(160, 1500)
        x = cx + math.cos(a) * r; y = cy + math.sin(a) * r * 0.9
        L = 40 + min(r, 900) * 0.07 * rnd.uniform(.7, 1.3)
        a2 = a + rnd.uniform(-.12, .12)
        out.append(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x + math.cos(a2) * L:.0f}" y2="{y + math.sin(a2) * L:.0f}" stroke="{rnd.choice(["#2c2418", "#3a2e1e", "#4a3a26"])}" stroke-width="{rnd.uniform(4, 8):.1f}" stroke-linecap="round"/>')
    for _ in range(90):   # pusat: batang berdiri (titik dari atas) hangus
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, 150)
        out.append(f'<circle cx="{cx + math.cos(a) * r:.0f}" cy="{cy + math.sin(a) * r:.0f}" r="{rnd.uniform(5, 9):.0f}" fill="#1a1410"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="200" fill="none" stroke="#ffcf7a" stroke-width="6" stroke-dasharray="20 16" opacity=".75"/>')
    return "".join(out)


FALLEN_AIR = static("fair", fallen_aerial(), d=1.0, cw=2400, ch=2600)


def log(x, y, L, ang, w=26, col="#3a2c1e"):
    dx, dy = math.cos(ang) * L, math.sin(ang) * L
    return (f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x + dx:.0f}" y2="{y + dy:.0f}" stroke="{col}" stroke-width="{w:.0f}" stroke-linecap="round"/>'
            f'<line x1="{x:.0f}" y1="{y - w * .3:.0f}" x2="{x + dx:.0f}" y2="{y + dy - w * .3:.0f}" stroke="#ffcf9a" stroke-width="{w * .18:.0f}" opacity=".45" stroke-linecap="round"/>'
            f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w * 1.6:.0f}" ry="{w * 1.9:.0f}" fill="#2a1e14"/>'
            + "".join(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x + math.cos(k) * w * 2.6:.0f}" y2="{y + math.sin(k) * w * 2.6:.0f}" stroke="#2a1e14" stroke-width="5"/>' for k in (1.2, 2.2, 3.4, 4.4, 5.4)))


def fallen_ground(cw, ch, seed, y0, n, scale=1.0, col="#3a2c1e"):
    rnd = random.Random(seed)
    out = [f'<path d="M0,{y0} C{cw * .4},{y0 - 30} {cw * .7},{y0 + 30} {cw},{y0} L{cw},{ch} L0,{ch} Z" fill="#4a4a30"/>']
    rows = sorted([(rnd.uniform(y0 + 20, ch - 60), rnd.uniform(-100, cw)) for _ in range(n)])
    for y, x in rows:
        k = (y - y0) / (ch - y0)
        out.append(log(x, y, rnd.uniform(260, 520) * (0.5 + k) * scale, rnd.uniform(-0.12, 0.1), w=(10 + 26 * k) * scale, col=col))
    return "".join(out)


FALLEN_G = static("fg", fallen_ground(2600, 2600, 4, 1650, 70), d=1.6, cw=2600, ch=2600)
FALLEN_G2 = static("fg2", fallen_ground(2000, 2400, 8, 1950, 14, scale=1.6, col="#2e2216"), d=0.75, cw=2000, ch=2400)


def burnt_pole(x, base, h, w, rnd):
    stubs = "".join(f'<line x1="{x:.0f}" y1="{base - h * k:.0f}" x2="{x + rnd.choice([-1, 1]) * w * 1.4:.0f}" y2="{base - h * k - w:.0f}" stroke="#141010" stroke-width="{w * .3:.0f}" stroke-linecap="round"/>' for k in (0.55, 0.7, 0.82))
    return (f'<path d="M{x - w:.0f},{base} L{x - w * .35:.0f},{base - h:.0f} L{x + w * .35:.0f},{base - h:.0f} L{x + w:.0f},{base} Z" fill="#161212"/>{stubs}'
            f'<path d="M{x + w * .55:.0f},{base} L{x + w * .2:.0f},{base - h:.0f}" stroke="#ffb070" stroke-width="{max(2, w * .18):.0f}" opacity=".5"/>')


def poles(cw, ch, seed, base, n, hmin, hmax, wmin, wmax):
    rnd = random.Random(seed)
    out = [f'<rect x="0" y="{base}" width="{cw}" height="{ch - base}" fill="#3a3426"/>']
    for i in range(n):
        x = cw * (i + .5) / n + rnd.uniform(-60, 60)
        out.append(burnt_pole(x, base + rnd.uniform(0, 40), rnd.uniform(hmin, hmax), rnd.uniform(wmin, wmax), rnd))
    return "".join(out)


POLES_FAR = static("pf", poles(2800, 2600, 2, 1700, 26, 300, 520, 8, 14), d=3.0, cw=2800, ch=2600)
POLES_MID = static("pm", poles(2600, 2600, 6, 1850, 12, 700, 1100, 18, 28), d=1.8, cw=2600, ch=2600)
POLES_NEAR = static("pn", poles(2000, 2400, 11, 2300, 4, 2000, 2300, 50, 70), d=0.8, cw=2000, ch=2400)


def cabin(x, base, w, h, warm=1.0):
    logs = "".join(f'<line x1="{x}" y1="{base - k * h / 9:.0f}" x2="{x + w}" y2="{base - k * h / 9:.0f}" stroke="#2a1c10" stroke-width="5"/>' for k in range(1, 9))
    return (f'<rect x="{x}" y="{base - h}" width="{w}" height="{h}" fill="#5a3e26"/>{logs}'
            f'<path d="M{x - 40},{base - h} L{x + w / 2},{base - h - h * .7:.0f} L{x + w + 40},{base - h} Z" fill="#3a2818"/>'
            f'<path d="M{x - 40},{base - h} L{x + w / 2},{base - h - h * .7:.0f}" stroke="#ffd9a0" stroke-width="6" opacity=".6"/>'
            f'<rect x="{x + w * .62:.0f}" y="{base - h - h * .55:.0f}" width="{w * .08:.0f}" height="{h * .35:.0f}" fill="#2a1c10"/>'
            f'<rect x="{x + w * .15:.0f}" y="{base - h * .7:.0f}" width="{w * .2:.0f}" height="{h * .28:.0f}" fill="#ffd28a" opacity="{0.9 * warm:.2f}"/>'
            f'<rect x="{x + w * .62:.0f}" y="{base - h * .7:.0f}" width="{w * .2:.0f}" height="{h * .28:.0f}" fill="#ffd28a" opacity="{0.8 * warm:.2f}"/>'
            f'<rect x="{x + w * .42:.0f}" y="{base - h * .62:.0f}" width="{w * .14:.0f}" height="{h * .62:.0f}" fill="#2a1a0e"/>')


def smoke(x, y, t, s=1.0, seed=0, op=0.35):
    rnd = random.Random(seed); out = []
    for i in range(9):
        k = ((t * 0.35 + i / 9) % 1.0)
        out.append(f'<circle cx="{x + math.sin(k * 5 + i) * 30 * s + k * 120 * s:.0f}" cy="{y - k * 520 * s:.0f}" r="{(30 + k * 110) * s:.0f}" fill="#c8ccd0" opacity="{op * (1 - k):.2f}"/>')
    return "".join(out)


def post_scene(t, warm=1.0):
    return (cabin(250, 1880, 520, 330, warm) + cabin(1000, 1840, 420, 280, warm) + smoke(250 + 520 * .66, 1880 - 330 - 200, t, 1.0, 1)
            + smoke(1000 + 420 * .66, 1840 - 280 - 170, t + 1.3, 0.8, 2)
            + '<path d="M0,1880 C500,1860 1100,1900 1600,1860 L1600,2400 L0,2400 Z" fill="#5a5034"/>'
            + "".join(f'<rect x="{x}" y="1820" width="10" height="70" fill="#3a2a18"/>' for x in range(40, 1600, 90))
            + '<rect x="0" y="1830" width="1600" height="8" fill="#3a2a18"/>')


def porch(t, man_y=1300, man=True, look_up=0.0):
    """Beranda pos dagang: dinding kayu, jendela menyala, pagar beranda menutupi kaki (pria 'duduk' di balik pagar)."""
    logs = "".join(f'<rect x="0" y="{k * 90}" width="1600" height="82" rx="30" fill="{["#6a4a2c", "#5e4026"][k % 2]}"/>' for k in range(22))
    win = '<rect x="900" y="980" width="380" height="420" fill="#ffd28a" opacity=".92"/><rect x="900" y="980" width="380" height="420" fill="none" stroke="#2a1a0e" stroke-width="22"/><line x1="1090" y1="980" x2="1090" y2="1400" stroke="#2a1a0e" stroke-width="14"/><line x1="900" y1="1190" x2="1280" y2="1190" stroke="#2a1a0e" stroke-width="14"/>'
    out = [logs, U.glow(1090, 1190, 520, "#ffcf7a", 0.45, "pw"), win]
    if man:
        out.append(U.stander(620, man_y + 720, 720, t, phase=0.4, facing=1, coat="#3a3028", rim="#ffd9a0", rim_k=0.75, turn=-look_up * 8, scarf="#7a2a1c"))
    out.append('<rect x="0" y="1720" width="1600" height="40" fill="#3a2614"/>' + "".join(f'<rect x="{x}" y="1720" width="34" height="330" fill="#3a2614"/>' for x in range(30, 1600, 140))
               + '<rect x="0" y="1880" width="1600" height="26" fill="#3a2614"/><rect x="0" y="2040" width="1600" height="400" fill="#2a1a0e"/>'
               + '<rect x="0" y="1720" width="1600" height="8" fill="#ffd9a0" opacity=".5"/>')
    return "".join(out)


def fireball(x, y, t, s=1.0, ang=-0.45, trail=900, gid="fb"):
    ca, sa = math.cos(ang), math.sin(ang)
    tx, ty = x - ca * trail * s, y - sa * trail * s
    fl = 1 + 0.08 * math.sin(t * 31)
    sparks = "".join(f'<circle cx="{x - ca * (k * 60 + (t * 900 + k * 37) % 60) * s + math.sin(k * 7.1 + t * 9) * 20 * s:.0f}" cy="{y - sa * (k * 60) * s + math.cos(k * 3.3 + t * 7) * 20 * s:.0f}" r="{(9 - k * .5) * s:.1f}" fill="#fff0c0" opacity="{0.9 - k * 0.07:.2f}"/>' for k in range(12))
    return (f'<defs><linearGradient id="{gid}" x1="{tx:.0f}" y1="{ty:.0f}" x2="{x:.0f}" y2="{y:.0f}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="#ff9a40" stop-opacity="0"/><stop offset=".7" stop-color="#ffc070" stop-opacity=".7"/><stop offset="1" stop-color="#fff6d8" stop-opacity="1"/></linearGradient></defs>'
            f'<line x1="{tx:.0f}" y1="{ty:.0f}" x2="{x:.0f}" y2="{y:.0f}" stroke="url(#{gid})" stroke-width="{70 * s:.0f}" stroke-linecap="round"/>'
            f'<line x1="{tx + ca * trail * .4 * s:.0f}" y1="{ty + sa * trail * .4 * s:.0f}" x2="{x:.0f}" y2="{y:.0f}" stroke="#fff8e0" stroke-width="{22 * s:.0f}" stroke-linecap="round" opacity=".9"/>'
            + U.glow(x, y, 260 * s * fl, "#ffd88a", 0.85, gid + "g") + f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{40 * s * fl:.0f}" fill="#fffbea"/>' + sparks)


def bending_trees(t, t_wave, x0, speed, base, n, hmin, hmax, col, seed, direction=1, cw=1600):
    """Pohon cemara ditumbangkan gelombang kejut yang merambat (x0 → arah direction, px/dtk)."""
    rnd = random.Random(seed); out = []
    for i in range(n):
        x = cw * i / (n - 1) + rnd.uniform(-30, 30); h = rnd.uniform(hmin, hmax)
        arrive = t_wave + abs(x - x0) / speed
        k = 0.0 if t < arrive else min(1.0, (t - arrive) / 0.35)
        wob = math.sin(t * 6 + i) * 1.5 if k == 0 else 0
        ang = direction * (80 * ease(k)) + wob
        out.append(f'<g transform="rotate({ang:.1f} {x:.0f} {base:.0f})">{spruce(x, base, h, col, "#ffcf9a")}</g>')
    return "".join(out)


def blast_glow(x, y, t, t0, s=1.0, gid="bg"):
    dt = t - t0
    if dt < 0:
        return ""
    r = (200 + dt * 1400) * s
    op = max(0.0, 0.95 - dt * 0.35)
    ring = f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r * 1.4:.0f}" ry="{r * .35:.0f}" fill="none" stroke="#fff0c8" stroke-width="{20 * s:.0f}" opacity="{max(0, .8 - dt * .6):.2f}"/>'
    return U.glow(x, y, r, "#fff2c0", op, gid) + U.glow(x, y, r * .45, "#ffffff", min(1, op * 1.2), gid + "w") + ring


def dust_wave(t, t0, y, cw=1600, speed=1500, x0=-200, op=0.6, seed=0):
    dt = t - t0
    if dt < 0:
        return ""
    rnd = random.Random(seed); front = x0 + dt * speed; out = []
    for i in range(26):
        xx = front - rnd.uniform(0, 900); yy = y + rnd.uniform(-160, 60)
        out.append(f'<circle cx="{xx:.0f}" cy="{yy:.0f}" r="{rnd.uniform(70, 180):.0f}" fill="#b8a888" opacity="{op * rnd.uniform(.3, 1) * max(0, 1 - dt * .4):.2f}"/>')
    return "".join(out)


def shards(t, t0, cx, cy, n=40, seed=3):
    dt = t - t0
    if dt < 0:
        return ""
    rnd = random.Random(seed); out = []
    for _ in range(n):
        a = rnd.uniform(-math.pi, math.pi); v = rnd.uniform(300, 1100); sz = rnd.uniform(14, 46)
        x = cx + math.cos(a) * v * dt + 250 * dt; y = cy + math.sin(a) * v * dt * .7 + 1400 * dt * dt
        rot = dt * rnd.uniform(-720, 720)
        out.append(f'<path d="M{x:.0f},{y - sz:.0f} L{x + sz * .7:.0f},{y + sz * .4:.0f} L{x - sz * .5:.0f},{y + sz * .6:.0f} Z" fill="#fff4d8" opacity="{max(0, .95 - dt * .5):.2f}" transform="rotate({rot:.0f} {x:.0f} {y:.0f})" stroke="#ffd28a" stroke-width="2"/>')
    return "".join(out)


def window_close(t):
    cracked = t >= GLASS
    pane = '#ffd28a'
    out = ['<rect width="1600" height="2400" fill="#5e4026"/>' + "".join(f'<rect x="0" y="{k * 120}" width="1600" height="112" rx="40" fill="{["#6a4a2c", "#5a3c22"][k % 2]}"/>' for k in range(20)),
           U.glow(800, 1150, 900, "#ffcf7a", 0.5, "wg")]
    out.append(f'<rect x="420" y="700" width="760" height="900" fill="{pane}" opacity="{0.35 if cracked else 0.9}"/>')
    if not cracked:
        out.append('<path d="M480,760 L640,760 L480,980 Z" fill="#ffffff" opacity=".35"/>')
    else:
        rnd = random.Random(9)
        for _ in range(16):
            a = rnd.uniform(0, 2 * math.pi); L = rnd.uniform(200, 520)
            out.append(f'<line x1="800" y1="1150" x2="{800 + math.cos(a) * L:.0f}" y2="{1150 + math.sin(a) * L:.0f}" stroke="#fff6e0" stroke-width="5" opacity=".8"/>')
    out.append('<rect x="420" y="700" width="760" height="900" fill="none" stroke="#2a1a0e" stroke-width="40"/><line x1="800" y1="700" x2="800" y2="1600" stroke="#2a1a0e" stroke-width="26"/><line x1="420" y1="1150" x2="1180" y2="1150" stroke="#2a1a0e" stroke-width="26"/>')
    return "".join(out)


def town(cw=2600, ch=2600, base=1900):
    rnd = random.Random(31); out = []
    x = 0
    while x < cw:
        w = rnd.uniform(160, 320); h = rnd.uniform(260, 560)
        out.append(f'<rect x="{x:.0f}" y="{base - h:.0f}" width="{w:.0f}" height="{h + 700:.0f}" fill="#1c2638"/>'
                   f'<path d="M{x - 10:.0f},{base - h:.0f} L{x + w / 2:.0f},{base - h - w * .45:.0f} L{x + w + 10:.0f},{base - h:.0f} Z" fill="#162032"/>'
                   f'<rect x="{x + w * .7:.0f}" y="{base - h - w * .5:.0f}" width="26" height="{w * .35:.0f}" fill="#162032"/>')
        for k in range(int(h // 120)):
            if rnd.random() < .5:
                out.append(f'<rect x="{x + w * .25:.0f}" y="{base - h + 50 + k * 110:.0f}" width="40" height="56" fill="#ffd28a" opacity="{rnd.uniform(.5, .95):.2f}"/>')
        x += w + rnd.uniform(0, 30)
    out.append(f'<path d="M{0},{base - 380} L{cw},{base - 380}" stroke="#e8d8b0" stroke-width="3" opacity=".25"/>')
    return "".join(out)


TOWN = static("town", town(), d=2.0, cw=2600, ch=2600)
STREET = static("street", '<rect x="0" y="1980" width="1600" height="420" fill="#2a2a30"/><rect x="0" y="1980" width="1600" height="10" fill="#e8d8b0" opacity=".35"/>'
                + '<rect x="1180" y="1240" width="18" height="760" fill="#1a1a20"/><rect x="1150" y="1210" width="78" height="60" rx="10" fill="#1a1a20"/>'
                + U.glow(1189, 1260, 360, "#ffcf7a", .7, "lamp") + '<circle cx="1189" cy="1262" r="22" fill="#fff0c0"/>', d=1.0, cw=1600, ch=2400)


def skyglow_bands(t, cw=2400, ch=3200):
    out = []
    for i in range(5):
        y = 1250 + i * 110 + math.sin(t * .6 + i) * 30
        out.append(f'<ellipse cx="{cw / 2 + math.sin(t * .3 + i * 2) * 200:.0f}" cy="{y:.0f}" rx="{1500 - i * 120}" ry="{90 + i * 10}" fill="{["#f2d9b0", "#d8e4f0", "#f0c8a0", "#c8dce8", "#f6e2c0"][i]}" opacity="{0.34 + 0.1 * math.sin(t * 1.3 + i):.2f}"/>')
    return "".join(out)


def bog_svg(cw=2400, ch=2600):
    rnd = random.Random(14)
    out = [f'<path d="M0,1700 C700,1660 1500,1740 {cw},1690 L{cw},{ch} L0,{ch} Z" fill="#4e5034"/>']
    for _ in range(14):
        x = rnd.uniform(0, cw); y = rnd.uniform(1760, 2500); w = rnd.uniform(120, 380)
        out.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w:.0f}" ry="{w * .18:.0f}" fill="#8fa8b4" opacity=".85"/><ellipse cx="{x - w * .2:.0f}" cy="{y - w * .03:.0f}" rx="{w * .35:.0f}" ry="{w * .04:.0f}" fill="#fff0d0" opacity=".5"/>')
    for _ in range(60):
        x = rnd.uniform(0, cw); y = rnd.uniform(1720, 2550)
        out.append(f'<path d="M{x:.0f},{y:.0f} l-8,-50 M{x:.0f},{y:.0f} l6,-60 M{x:.0f},{y:.0f} l16,-40" stroke="#2e3420" stroke-width="5"/>')
    return "".join(out)


BOG = static("bog", bog_svg(), d=1.4, cw=2400, ch=2600)


def siberia_map(t, prog):
    k = ease(prog)
    pulse = 1 + 0.15 * math.sin(t * 6)
    return (f'<g transform="translate(800,1200) scale(0.8) translate(-800,-1200)">'
            f'<rect x="150" y="430" width="1300" height="1560" rx="30" fill="#c2b088"/><rect x="150" y="430" width="1300" height="1560" rx="30" fill="none" stroke="#7a5a30" stroke-width="12"/>'
            f'<path d="M190,820 C420,700 700,760 900,640 C1100,560 1300,620 1420,560 L1420,1960 L190,1960 Z" fill="#a89a70"/>'
            f'<path d="M260,1700 C500,1500 640,1380 800,1240 C900,1150 1100,1100 1380,980" stroke="#4f7488" stroke-width="{18 * k + 1:.0f}" fill="none" stroke-linecap="round"/>'
            f'<path d="M800,1240 C760,1400 700,1600 640,1900" stroke="#4f7488" stroke-width="{26 * k + 1:.0f}" fill="none" stroke-linecap="round"/>'
            f'<circle cx="860" cy="1180" r="{60 * pulse * k:.0f}" fill="none" stroke="#8a1c14" stroke-width="8" opacity="{k:.2f}"/>'
            f'<circle cx="860" cy="1180" r="18" fill="#8a1c14" opacity="{k:.2f}"/>'
            f'<text x="860" y="1090" text-anchor="middle" font-family="{U.FONT}" font-weight="900" font-size="64" fill="#3a2010" opacity="{k:.2f}">TUNGUSKA</text>'
            f'<text x="640" y="1500" text-anchor="middle" font-family="{U.FONT}" font-weight="800" font-size="42" fill="#2a2a20" opacity="{k:.2f}" transform="rotate(-38 640 1500)">S. TUNGUSKA</text>'
            f'<text x="800" y="600" text-anchor="middle" font-family="{U.FONT}" font-weight="900" font-size="80" fill="#3a2010" opacity=".8">SIBERIA</text>'
            f'<circle cx="840" cy="1420" r="12" fill="#3a2010" opacity="{k:.2f}"/><text x="870" y="1435" font-family="{U.FONT}" font-weight="800" font-size="40" fill="#3a2010" opacity="{k:.2f}">VANAVARA</text></g>')


def rock(x, y, r, t, col="#5a4a3e", gid="rk"):
    rnd = random.Random(4); rot = t * 40
    pts = " ".join(f"{x + math.cos(a) * r * rnd.uniform(.75, 1.05):.0f},{y + math.sin(a) * r * rnd.uniform(.75, 1.05):.0f}" for a in [i * math.pi / 6 for i in range(12)])
    return (U.glow(x, y, r * 2.4, "#ffb060", .55, gid) + f'<g transform="rotate({rot:.0f} {x:.0f} {y:.0f})"><polygon points="{pts}" fill="{col}"/>'
            f'<circle cx="{x - r * .3:.0f}" cy="{y - r * .2:.0f}" r="{r * .2:.0f}" fill="#3a2e24"/><circle cx="{x + r * .35:.0f}" cy="{y + r * .3:.0f}" r="{r * .14:.0f}" fill="#3a2e24"/></g>'
            f'<path d="M{x - r * .8:.0f},{y - r * .5:.0f} A{r},{r} 0 0 1 {x + r * .5:.0f},{y - r * .85:.0f}" stroke="#ffd9a0" stroke-width="8" fill="none" opacity=".7"/>')


def comet(x, y, r, t, gid="cm"):
    tail = "".join(f'<path d="M{x:.0f},{y:.0f} Q{x + 260:.0f},{y - 120 - k * 40 + math.sin(t * 2 + k) * 20:.0f} {x + 620 + k * 40:.0f},{y - 300 - k * 60:.0f}" stroke="#d8ecff" stroke-width="{40 - k * 7:.0f}" fill="none" opacity="{0.35 - k * 0.05:.2f}" stroke-linecap="round"/>' for k in range(5))
    return tail + U.glow(x, y, r * 3, "#cfe6ff", .7, gid) + f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="#eaf4ff"/><circle cx="{x - r * .3:.0f}" cy="{y + r * .2:.0f}" r="{r * .3:.0f}" fill="#b8d0e8"/>'


def lantern(x, y, t, seed=0, s=1.0):
    f = 1 + .08 * math.sin(t * 13 + seed)
    return U.glow(x, y, 160 * s * f, "#ffc060", .6, f"ln{seed}") + f'<rect x="{x - 12 * s:.0f}" y="{y - 18 * s:.0f}" width="{24 * s:.0f}" height="{34 * s:.0f}" rx="6" fill="#fff0c0"/>'


def expedition(t, lt, x0, y, h, n=3, speed=70, facing=1, lanterns=False):
    out = []
    for i in range(n):
        x = x0 + facing * (lt * speed - i * h * 0.55)
        out.append(Hm.walker(x, y + (i % 2) * 14, h * (1 - i * .05), t, phase=i * 1.7, facing=facing,
                             coat=["#4a3a2a", "#2e3a40", "#3a3024"][i % 3], rim="#ffd9a0", rim_k=0.7, scarf=["#8a3a22", "#a07030", "#5a2a1a"][i % 3]))
        if lanterns:
            out.append(lantern(x + facing * h * .22, y - h * .5, t, seed=i, s=h / 300))
    return "".join(out)


# ---------------------------------------------------------------- shot
def main(t):
    name, t0, t1 = U.shot_at(SHOTS, t, DUR); lt = t - t0; L = t1 - t0
    hx, hy, hr = handheld(t, amp=7, seed=3)
    post = dict(bloom=0.5, vignette=True, sat=1.05, bright=0.86)
    ui = ""
    mist = lambda y=1750, op=.3, col="#e0d8c8", gid="f": dyn(U.fog(t, y=y, op=op, col=col, speed=50, gid=gid), d=1.4, cw=2600, ch=2600)
    dust = lambda s, n=20: dyn(U.fireflies(t, s, n, col="#ffe2b0", op=.5), d=0.7, blur=3)
    if name in ("fireball", "loop"):
        tt = lt if name == "fireball" else lt - L   # loop berakhir tepat di keadaan frame 0
        bx = 1180 + tt * 300; by = 1000 + tt * 140
        cam = dict(x=keys(lt, [(0, -140), (L, 60)]) + hx + (tt * 0 if name == "fireball" else 0), y=keys(lt, [(0, -260), (L, -200)]) + hy, z=keys(lt, [(0, 0.05), (L, 0.22)]), roll=hr - 3)
        if name == "loop":
            cam = dict(x=keys(lt, [(0, -260), (L, -140)]) + hx, y=keys(lt, [(0, -300), (L, -260)]) + hy, z=keys(lt, [(0, -0.05), (L, 0.05)]), roll=hr - 3)
        layers = [SKY_DAWN, FAR_T, dyn(fireball(bx, by, t, 1.4, ang=0.42, trail=1100), d=2.6, cw=2600, ch=2600), MID_T, mist(1700, .35),
                  NEAR_T, dust(1)]
        post["bloom"] = 0.8; post["rays"] = (W * 0.62, 520, 0.28, (255, 226, 170))
        if name == "fireball":
            ui += U.kinetic("TANPA KAWAH?", t, 0.0, y=430, size=112, col=GOLD, flicker=True)
    elif name == "blast":
        sx, sy, sr = shake(t, HOOK_FLASH + 0.25, dur=0.8, amp=30)
        cam = dict(x=keys(lt, [(0, 120), (L, -60)]) + hx + sx, y=keys(lt, [(0, -120), (L, -40)]) + hy + sy, z=keys(lt, [(0, 0.1), (L, 0.28)]), roll=hr + sr)
        layers = [SKY_DAWN, dyn(blast_glow(1300, 1520, t, HOOK_FLASH, 1.3), d=3.4, cw=2800, ch=2600), FAR_T,
                  dyn(bending_trees(t, HOOK_FLASH + 0.15, 1900, 2200, 1760, 22, 300, 460, "#25384a", 5, direction=-1, cw=2600), d=2.2, cw=2600, ch=2600),
                  dyn(dust_wave(t, HOOK_FLASH + 0.3, 1780, cw=2600, speed=-1800, x0=2600, seed=2), d=2.0, cw=2600, ch=2600),
                  dyn(bending_trees(t, HOOK_FLASH + 0.35, 1700, 2400, 2140, 7, 700, 950, "#122230", 9, direction=-1, cw=1600), d=1.2, cw=1600, ch=2400)]
        post["bloom"] = 0.9
        if 0 <= t - HOOK_FLASH < 0.3:
            post["flash"] = 0.75 * (1 - (t - HOOK_FLASH) / 0.3)
        post["tint"] = (255, 150, 80, 0.10)
    elif name == "flattened":
        cam = dict(x=keys(lt, [(0, -160), (L, 120)]) + hx * .7, y=keys(lt, [(0, 160), (L, -60)]) + hy * .7, z=keys(lt, [(0, -0.25), (L, 0.12)]), roll=keys(lt, [(0, -10), (L, 6)]) + hr)
        layers = [FALLEN_AIR, mist(1300, .25, "#f0e0c0"), dyn(U.fog(t, y=900, op=.2, col="#f0e0c0", gid="f2"), d=0.6, cw=2600, ch=2600, blur=4)]
        post["rays"] = (W * 0.8, 200, 0.2, (255, 226, 170))
        ui += U.kinetic("±2.150 KM²", t, 4.95, y=330, size=72, col=GOLD)
    elif name == "map":
        cam = dict(x=keys(lt, [(0, 140), (L, -80)]) + hx * .5, y=keys(lt, [(0, 120), (L, -40)]) + hy * .5, z=keys(lt, [(0, -0.05), (L, 0.2)]), roll=hr + 3)
        layers = [static("desk", '<rect width="2000" height="2800" fill="#3a2a1c"/>' + U.glow(1000, 1300, 1000, "#ffcf7a", .5, "dg"), d=1.4, cw=2000, ch=2800),
                  dyn(siberia_map(t, min(1, lt / 1.4)), d=1.0, cw=1600, ch=2400), dust(4, 14)]
    elif name == "river":
        cam = dict(x=keys(lt, [(0, -240), (L, 180)]) + hx, y=keys(lt, [(0, 60), (L, 140)]) + hy, z=keys(lt, [(0, 0.05), (L, 0.3)]), roll=hr + 2)
        layers = [SKY_DAWN, FAR_T, MID_T, RIVER, dyn("".join(f'<line x1="{(i * 173 - t * 40) % 2600:.0f}" y1="{1800 + (i * 61) % 700}" x2="{(i * 173 - t * 40) % 2600 + 160:.0f}" y2="{1800 + (i * 61) % 700}" stroke="#e8f0f4" stroke-width="4" opacity=".35"/>' for i in range(30)), d=2.0, cw=2600, ch=2600),
                  mist(1800, .4), dust(5)]
        post["rays"] = (W * 0.35, 640, 0.3, (255, 226, 170))
        ui += U.kinetic("SUNGAI TUNGUSKA", t, 9.37, y=330, size=60, col=GOLD)
    elif name == "post":
        cam = dict(x=keys(lt, [(0, -200), (L, 140)]) + hx, y=keys(lt, [(0, 60), (L, 120)]) + hy, z=keys(lt, [(0, 0.1), (L, 0.32)]), roll=hr - 1)
        man = Hm.walker(1500 - lt * 150, 1980, 300, t, phase=0.0, facing=-1, coat="#3a3028", rim="#ffd9a0", rim_k=0.75, scarf="#7a2a1c")
        layers = [SKY_DAY, FAR_T, MID_T, dyn(post_scene(t), d=1.0, cw=1600, ch=2400), dyn(man, d=1.0, cw=1600, ch=2400), mist(1950, .25), dust(6, 12)]
        post["rays"] = (W * 0.75, 560, 0.28, (255, 226, 170))
        ui += U.kinetic("VANAVARA · ±65 KM", t, 11.7, y=330, size=58, col=GOLD)
    elif name == "porch":
        cam = dict(x=keys(lt, [(0, 120), (L, -60)]) + hx * .8, y=keys(lt, [(0, -40), (L, 40)]) + hy * .8, z=keys(lt, [(0, 0.08), (L, 0.36)]), roll=hr)
        layers = [dyn(porch(t), d=1.0, cw=1600, ch=2400), dyn(smoke(1350, 600, t, .8, 4, .25), d=0.9, cw=1600, ch=2400, blur=2), dust(7, 16)]
        post["bloom"] = 0.6
    elif name == "sky_split":
        bx = 500 + (t - (SPLIT - 0.6)) * 1100; by = 820 + (t - (SPLIT - 0.6)) * 160
        cam = dict(x=keys(lt, [(0, -160), (L, 160)]) + hx, y=keys(lt, [(0, -160), (L, -60)]) + hy, z=keys(lt, [(0, 0.0), (L, 0.2)]), roll=hr + 4)
        man = U.stander(980, 2050, 330, t, phase=1.0, facing=-1, coat="#3a3028", rim="#ffd9a0", rim_k=0.9, turn=-6, scarf="#7a2a1c")
        layers = [SKY_DAY, dyn(fireball(bx, by, t, 1.9, ang=0.22, trail=1600, gid="fb2"), d=3.0, cw=2800, ch=2600), FAR_T, MID_T,
                  dyn(post_scene(t) + man, d=1.0, cw=1600, ch=2400), mist(1950, .2)]
        post["bloom"] = 0.6; post["rays"] = (W * 0.5, 300, 0.25, (255, 220, 160))
        if 0 <= t - SPLIT < 0.25:
            post["flash"] = 0.3 * (1 - (t - SPLIT) / 0.25)
    elif name == "heat":
        k = ease(lt / L)
        cam = dict(x=hx * 1.4 + keys(lt, [(0, -60), (L, -120)]), y=hy * 1.4 + keys(lt, [(0, 0), (L, -40)]), z=keys(lt, [(0, 0.3), (L, 0.55)]), roll=hr * 1.5)
        waves = "".join(f'<path d="M{200 + i * 140},{2200 - ((t * 500 + i * 120) % 1400):.0f} q30,-60 0,-120 q-30,-60 0,-120" stroke="#ffe0a0" stroke-width="8" fill="none" opacity="{0.35 * k:.2f}"/>' for i in range(10))
        layers = [dyn(porch(t, man_y=1180, look_up=1.0), d=1.0, cw=1600, ch=2400), dyn(U.glow(800, 300, 1300, "#ffb050", 0.55 + 0.3 * k, "heatg") + waves, d=0.8, cw=1600, ch=2400, blur=2)]
        post["bloom"] = 1.0; post["tint"] = (255, 130, 60, 0.12 + 0.12 * k); post["bright"] = 1.15
    elif name == "thrown":
        sx, sy, sr = shake(t, WAVE, dur=0.7, amp=38)
        dt = max(0.0, t - WAVE)
        fx = 1080 - min(dt, 0.9) * 620; fy = 2010 - math.sin(min(dt, 0.9) / 0.9 * math.pi) * 260 + (0 if dt < 0.9 else 60)
        rot = -min(dt, 0.9) / 0.9 * 75
        fig = (f'<g transform="rotate({rot:.1f} {fx:.0f} {fy - 150:.0f})">' + Hm.walker(fx, fy, 380, t, phase=0.5, facing=1, coat="#3a3028", rim="#ffd9a0", rim_k=0.8, panic=1.0 if dt > 0 else 0.0, scarf="#7a2a1c") + '</g>')
        cam = dict(x=keys(lt, [(0, 100), (L, -80)]) + hx + sx, y=keys(lt, [(0, 80), (L, 120)]) + hy + sy, z=keys(lt, [(0, 0.2), (L, 0.32)]), roll=hr + sr)
        layers = [SKY_DAY, FAR_T, dyn(bending_trees(t, WAVE - 0.1, 2600, 2600, 1720, 26, 260, 420, "#25384a", 5, direction=-1, cw=2600), d=2.2, cw=2600, ch=2600),
                  dyn(post_scene(t), d=1.0, cw=1600, ch=2400), dyn(fig, d=1.0, cw=1600, ch=2400),
                  dyn(dust_wave(t, WAVE - 0.05, 1950, speed=-1700, x0=1800, seed=5, op=.7), d=0.9, cw=1600, ch=2400, blur=2)]
        post["bloom"] = 0.7
        if 0 <= t - WAVE < 0.2:
            post["flash"] = 0.4 * (1 - (t - WAVE) / 0.2)
    elif name == "windows":
        sx, sy, sr = shake(t, GLASS, dur=0.5, amp=26)
        cam = dict(x=hx + sx + keys(lt, [(0, -40), (L, 40)]), y=hy + sy, z=keys(lt, [(0, 0.15), (L, 0.4)]), roll=hr + sr)
        layers = [dyn(window_close(t), d=1.0, cw=1600, ch=2400), dyn(shards(t, GLASS, 800, 1150), d=0.85, cw=1600, ch=2400), dust(8, 10)]
        post["bloom"] = 0.7
        if 0 <= t - GLASS < 0.12:
            post["flash"] = 0.3
    elif name in ("skyglow", "skyglow2"):
        two = name == "skyglow2"
        cam = dict(x=keys(lt, [(0, -80 if not two else 160), (L, 60 if not two else -60)]) + hx, y=keys(lt, [(0, 40), (L, 120)]) + hy,
                   z=keys(lt, [(0, 0.0 if not two else 0.25), (L, 0.2 if not two else 0.45)]), roll=hr + (2 if two else -2))
        reader = U.stander(720, 1900, 380, t, phase=0.7, facing=1, coat="#2a3040", rim="#ffd9a0", rim_k=0.8, scarf="#6a2a2a")
        paper = f'<g transform="translate(790,{1670 + math.sin(t * 2) * 3:.0f}) rotate(-8)"><rect x="0" y="0" width="120" height="86" fill="#efe6cc"/>' + "".join(f'<rect x="10" y="{12 + k * 14}" width="{90 - (k % 2) * 30}" height="6" fill="#6a6050"/>' for k in range(5)) + '</g>'
        walker2 = Hm.walker(1500 - lt * 90, 2010, 300, t, phase=2.0, facing=-1, coat="#30283a", rim="#ffd9a0", rim_k=0.7, scarf="#3a5a7a") if two else ""
        layers = [SKY_GLOW, dyn(skyglow_bands(t), d=6.0, cw=2400, ch=3200, blur=6), TOWN, STREET, dyn(reader + paper + walker2, d=1.0, cw=1600, ch=2400), mist(2000, .2, "#d8d8e8")]
        post["bloom"] = 0.6
        if not two:
            ui += U.kinetic("EROPA · TENGAH MALAM", t, 25.29, y=330, size=56, col=GOLD)
    elif name in ("kulik", "kulik_close"):
        close = name == "kulik_close"
        cam = dict(x=keys(lt, [(0, -120), (L, 140)]) + hx, y=keys(lt, [(0, 300 if close else 220), (L, 340 if close else 260)]) + hy,
                   z=keys(lt, [(0, 0.3 if close else 0.05), (L, 0.5 if close else 0.25)]), roll=hr)
        exp = expedition(t, lt, 760 if close else 640, 2000 if close else 1960, 400 if close else 300, n=3, speed=80)
        layers = [SKY_DAY, FAR_T, POLES_FAR, FALLEN_G, dyn(exp, d=1.0, cw=1600, ch=2400), mist(1900, .25), dust(9, 14)]
        if close:
            layers.append(FALLEN_G2)
        post["rays"] = (W * 0.7, 520, 0.3, (255, 226, 170))
        if not close:
            ui += U.kinetic("1927", t, 29.39, y=330, size=120, col=GOLD)
    elif name == "fallen_aerial":
        cam = dict(x=keys(lt, [(0, 100), (L, -60)]) + hx * .6, y=keys(lt, [(0, -80), (L, 60)]) + hy * .6, z=keys(lt, [(0, 0.3), (L, -0.2)]), roll=keys(lt, [(0, 8), (L, -6)]) + hr)
        layers = [FALLEN_AIR, dyn(U.fog(t, y=1000, op=.22, col="#f0e0c0", gid="f3"), d=0.6, cw=2600, ch=2600, blur=4)]
        post["rays"] = (W * 0.2, 200, 0.2, (255, 226, 170))
    elif name == "fallen_ground":
        cam = dict(x=keys(lt, [(0, 160), (L, -120)]) + hx, y=keys(lt, [(0, 240), (L, 280)]) + hy, z=keys(lt, [(0, 0.15), (L, 0.4)]), roll=hr + 2)
        exp = expedition(t, lt, 1100, 2000, 320, n=2, speed=70, facing=-1)
        layers = [SKY_DAY, FAR_T, POLES_FAR, FALLEN_G, dyn(exp, d=1.0, cw=1600, ch=2400), FALLEN_G2, mist(1900, .25), dust(10, 12)]
        post["rays"] = (W * 0.75, 520, 0.3, (255, 226, 170))
        ui += U.kinetic("SEMUA MENJAUHI PUSAT", t, 35.25, y=330, size=56, col=GOLD)
    elif name == "bog":
        cam = dict(x=keys(lt, [(0, -100), (L, 100)]) + hx, y=keys(lt, [(0, 260), (L, 300)]) + hy, z=keys(lt, [(0, 0.15), (L, 0.42)]), roll=hr - 1)
        k = U.stander(800, 2000, 400, t, phase=0.2, facing=1, coat="#4a3a2a", rim="#ffd9a0", rim_k=0.8, turn=4, scarf="#8a3a22")
        layers = [SKY_DAY, FAR_T, POLES_FAR, BOG, dyn(k, d=1.0, cw=1600, ch=2400), mist(1900, .35), dust(11, 12)]
        post["rays"] = (W * 0.7, 500, 0.3, (255, 226, 170))
    elif name in ("standing", "standing_close"):
        close = name == "standing_close"
        cam = dict(x=keys(lt, [(0, -80), (L, 60)]) + hx * .5, y=keys(lt, [(0, -160), (L, -120)]) + hy * .5,
                   z=keys(lt, [(0, 0.05 if not close else 0.35), (L, 0.3 if not close else 0.6)]), roll=hr * .5)
        layers = [SKY_DAWN, POLES_FAR, mist(1700, .45, "#d8d0c0"), POLES_MID, dyn(U.fog(t, y=2000, op=.5, col="#cfc8b8", speed=30, gid="f4"), d=1.2, cw=2600, ch=2600),
                  dyn(U.fireflies(t, 12, 30, col="#ffd0a0", op=.6), d=0.9, blur=1.5), POLES_NEAR]
        post["rays"] = (W * 0.5, 560, 0.38, (255, 220, 170)); post["sat"] = 0.9
        if not close:
            ui += U.kinetic("PUSAT LEDAKAN", t, 39.69, y=330, size=58, col=PALE)
    elif name == "airburst":
        bx = 300 + min(lt, AIRBURST - t0) * 700; by = 300 + min(lt, AIRBURST - t0) * 520
        sx, sy, sr = shake(t, AIRBURST + 0.2, dur=0.7, amp=24)
        cam = dict(x=keys(lt, [(0, -100), (L, 80)]) + hx + sx, y=keys(lt, [(0, -420), (L, -300)]) + hy + sy, z=keys(lt, [(0, 0.0), (L, 0.18)]), roll=hr + sr)
        obj = rock(bx + 300, by + 300, 60, t) if t < AIRBURST else ""
        trail = fireball(bx + 300, by + 300, t, 1.0, ang=0.64, trail=700, gid="fb3") if t < AIRBURST else ""
        layers = [SKY_DAY, dyn(trail + obj + blast_glow(1120, 960, t, AIRBURST, 1.0, "bg2"), d=2.4, cw=2600, ch=2600), FAR_T, MID_T,
                  dyn('<line x1="1500" y1="960" x2="1500" y2="1700" stroke="#fff0c8" stroke-width="6" stroke-dasharray="24 18" opacity=".8"/>', d=2.4, cw=2600, ch=2600)]
        post["bloom"] = 0.9
        if 0 <= t - AIRBURST < 0.25:
            post["flash"] = 0.6 * (1 - (t - AIRBURST) / 0.25)
        ui += U.kinetic("5–10 KM DI ATAS TANAH", t, 45.77, y=330, size=54, col=GOLD)
    elif name == "airburst2":
        cam = dict(x=keys(lt, [(0, 60), (L, -60)]) + hx, y=keys(lt, [(0, 120), (L, 200)]) + hy, z=keys(lt, [(0, 0.05), (L, 0.25)]), roll=hr)
        cone = (f'<path d="M800,700 L{800 - 900 * ease(min(1, lt / 0.8)):.0f},2000 L{800 + 900 * ease(min(1, lt / 0.8)):.0f},2000 Z" fill="#fff0c8" opacity=".18"/>'
                + U.glow(800, 700, 360, "#fff2c0", 0.7, "cg"))
        trees = []
        for i in range(17):
            x = 80 + i * 90; dx = x - 800
            k = ease(min(1.0, max(0.0, (lt - abs(dx) / 1200) / 0.4)))
            ang = (0 if abs(dx) < 120 else (1 if dx > 0 else -1) * 78) * k
            trees.append(f'<g transform="rotate({ang:.1f} {x} 2000)">' + (spruce(x, 2000, 260, "#1e2e3c", "#ffcf9a") if abs(dx) >= 120 else burnt_pole(x, 2000, 260, 12, random.Random(i))) + '</g>')
        layers = [SKY_DAY, FAR_T, dyn(cone + '<rect x="0" y="2000" width="1600" height="400" fill="#4a4a30"/>' + "".join(trees), d=1.0, cw=1600, ch=2400), mist(2000, .2)]
        post["bloom"] = 0.7
    elif name == "search":
        cam = dict(x=keys(lt, [(0, -100), (L, 120)]) + hx, y=keys(lt, [(0, 240), (L, 280)]) + hy, z=keys(lt, [(0, 0.1), (L, 0.32)]), roll=hr - 2)
        exp = expedition(t, lt, 700, 2000, 320, n=3, speed=45, lanterns=True)
        layers = [SKY_DUSK, FAR_T, POLES_FAR, FALLEN_G, dyn(exp, d=1.0, cw=1600, ch=2400), mist(1950, .3, "#c8c0b0"), dust(13, 18)]
        post["bloom"] = 0.75
    else:  # question — asteroid vs komet
        cam = dict(x=keys(lt, [(0, -60), (L, 60)]) + hx * .6, y=keys(lt, [(0, -20), (L, 40)]) + hy * .6, z=keys(lt, [(0, 0.0), (L, 0.15)]), roll=hr * .5)
        k = ease(min(1, lt / 0.6))
        art = (rock(520, 1100 + math.sin(t * 1.5) * 20, 110, t, gid="rq") + comet(1080, 1240 + math.cos(t * 1.3) * 20, 70, t)
               + f'<line x1="800" y1="760" x2="800" y2="1560" stroke="#ffcf7a" stroke-width="5" opacity="{.7 * k:.2f}"/>'
               + f'<text x="520" y="1420" text-anchor="middle" font-family="{U.FONT}" font-weight="900" font-size="64" fill="#ffcf7a" stroke="#05080f" stroke-width="8" paint-order="stroke" opacity="{k:.2f}">ASTEROID</text>'
               + f'<text x="1080" y="1420" text-anchor="middle" font-family="{U.FONT}" font-weight="900" font-size="64" fill="#dcecff" stroke="#05080f" stroke-width="8" paint-order="stroke" opacity="{k:.2f}">KOMET ES</text>')
        layers = [SKY_DAWN, FAR_T, MID_T, dyn(art, d=1.0, cw=1600, ch=2400), mist(1800, .3), dust(14)]
        post["bloom"] = 0.8; post["rays"] = (W * 0.5, 500, 0.25, (255, 226, 170))
    ui += U.subtitle(t, CUES) + U.watermark()
    return dict(shot=name, layers=layers, cam=cam, post=post, ui=ui, bg=(14, 20, 30))


if __name__ == "__main__":
    me = os.path.abspath(__file__)
    if sys.argv[1] == "still":
        for a in sys.argv[2:]:
            P.still(main, float(a), f"/home/claude/work25/t1_{float(a):05.1f}.png")
    elif sys.argv[1] == "render":
        P.render(me, "main", float(os.environ.get("T1", DUR)), sys.argv[2], workers=int(os.environ.get("WORKERS","1")), t0=float(os.environ.get("T0","0")))
