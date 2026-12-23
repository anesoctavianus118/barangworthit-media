"""The Unanswered 2026-12-24-1 — STAR DUST & "STENDEC" (1947). Animasi 2.5D penuh 1080x1920 30fps, tanpa suara.
Mesin: bimo/tools/panggung.py · figur: tools/humanoid.py · aset bersama: tools/u25d.py.
Render:  python3 stardust_25d.py render out.mp4      Still: python3 stardust_25d.py still 3.0 7.5 ...
Bila durasi suara Neno berbeda: ubah CUES/SHOTS (detik) — tiap shot memakai waktu lokal lt sehingga cukup geser angka.
"""
import sys, math, random, os
sys.path.insert(0, "/home/claude/barangworthit-media/bimo/tools")
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/tools")
import panggung as P
from panggung import static, dyn, keys, handheld, shake, ease, W, H
import humanoid as Hm
import u25d as U

DUR = 45.7
SHOTS = [(0.00, "radio"), (2.40, "plane"), (4.60, "plane_close"), (6.14, "airfield"), (8.70, "map"), (11.00, "andes_fly"),
         (13.18, "operator"), (15.40, "tape"), (17.92, "tape2"), (19.40, "silence"), (20.81, "empty"), (22.85, "glacier"),
         (24.90, "climbers"), (27.60, "engine"), (30.40, "jet"), (33.00, "descend"), (35.60, "impact"), (37.06, "avalanche"),
         (38.40, "glacier_x"), (39.87, "stendec_end"), (41.15, "question"), (43.20, "radio_loop")]
# subtitle kata kunci (sesuai naskah.md; detik perkiraan — geser setelah suara Neno jadi)
GOLD = "#ffcf7a"; RED = "#ff6a5a"
CUES = [(0.25, 1.8, "PESAN TERAKHIR"), (1.8, 3.6, "HANYA SATU KATA…"), (3.6, 4.8, "TAK ADA YANG YAKIN"), (4.8, 6.1, "ARTINYA"),
        (6.14, 7.9, "2 AGUSTUS 1947"), (7.9, 9.2, "PESAWAT STAR DUST"), (9.2, 11.0, "BUENOS AIRES – SANTIAGO"), (11.0, 12.2, "MENYEBERANGI ANDES"),
        (12.2, 13.18, "11 ORANG", GOLD), (13.18, 15.0, "4 MENIT SEBELUM TIBA"), (15.0, 16.3, "KODE MORSE:"), (16.3, 17.92, "STENDEC", GOLD),
        (17.92, 19.19, "DIULANG 2 KALI"), (19.69, 20.81, "LALU… HENING.", "#c9d6e8"), (20.81, 22.85, "LENYAP TANPA JEJAK"),
        (22.85, 24.9, "YANG PALING ANEH…", GOLD), (24.9, 26.7, "51 TAHUN KEMUDIAN"), (26.7, 28.0, "DUA PENDAKI"), (28.0, 29.3, "MESIN ROLLS-ROYCE"),
        (29.3, 30.4, "DI GLETSER TUPUNGATO"), (30.4, 31.8, "ANGIN KENCANG"), (31.8, 33.0, "MEMPERLAMBAT PESAWAT"), (33.0, 34.6, "MENGIRA SUDAH LEWAT PUNCAK"),
        (34.6, 36.0, "TURUN MENEMBUS BADAI"), (36.0, 37.06, "MENABRAK GUNUNG", RED), (37.06, 38.4, "LONGSORAN SALJU"), (38.4, 39.87, "TERSIMPAN SETENGAH ABAD"),
        (39.87, 41.15, "STENDEC?", GOLD), (41.15, 43.0, "SALAH DENGAR…"), (43.0, 45.1, "ATAU PESAN?", GOLD)]
MORSE = {"S": "...", "T": "-", "E": ".", "N": "-.", "D": "-..", "C": "-.-."}
IMPACT = 36.30

# ---------------------------------------------------------------- lapisan statis
SKY = static("sky", U.sky(top="#0c1d38", mid="#24466c", bot="#5b7ea2"), d=6.0, cw=2400, ch=3200)
SKY_STORM = static("skys", U.sky(top="#0b1626", mid="#2a3f58", bot="#56708c", moon=None, stars=40, seed=9), d=6.0, cw=2400, ch=3200)
FAR = static("far", U.ridge(2800, 2600, 2, 1450, 700, "#182740"), d=4.0, cw=2800, ch=2600)
MID = static("mid", U.ridge(2600, 2600, 7, 1700, 520, "#22344f", 7), d=2.6, cw=2600, ch=2600)
NEAR = static("near", U.ridge(2400, 2600, 11, 2000, 380, "#2f4463", 5, snowcol="#e3ebf5"), d=1.6, cw=2400, ch=2600)


def ice_field(cw=2200, ch=2600):
    rnd = random.Random(5)
    cracks = "".join(f'<path d="M{rnd.uniform(0,cw):.0f},{rnd.uniform(ch*.55,ch):.0f} l{rnd.uniform(-160,160):.0f},{rnd.uniform(20,90):.0f} l{rnd.uniform(-120,120):.0f},{rnd.uniform(10,60):.0f}" stroke="#5f7d9e" stroke-width="5" fill="none" opacity=".7"/>' for _ in range(40))
    return (f'<defs><linearGradient id="ice" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a9c2dc"/><stop offset="1" stop-color="#4f6d8f"/></linearGradient></defs>'
            f'<path d="M0,{ch*.56} C{cw*.3},{ch*.52} {cw*.65},{ch*.6} {cw},{ch*.54} L{cw},{ch} L0,{ch} Z" fill="url(#ice)"/>{cracks}'
            f'<path d="M0,{ch*.56} C{cw*.3},{ch*.52} {cw*.65},{ch*.6} {cw},{ch*.54}" stroke="#e8f1fb" stroke-width="10" fill="none" opacity=".6"/>')


ICE = static("ice", ice_field(), d=1.3, cw=2200, ch=2600)


def runway(cw=2400, ch=2600):
    lights = "".join(f'<circle cx="{200+i*180}" cy="{ch*0.70 + i*6}" r="9" fill="#ffd28a"/><circle cx="{200+i*180}" cy="{ch*0.70 + i*6}" r="30" fill="#ffcf7a" opacity=".25"/>' for i in range(12))
    return (f'<path d="M0,{ch*0.64} L{cw},{ch*0.62} L{cw},{ch} L0,{ch} Z" fill="#2c3a4e"/>'
            f'<path d="M0,{ch*0.68} L{cw},{ch*0.66} L{cw},{ch*0.80} L0,{ch*0.84} Z" fill="#3e4b5e"/>{lights}'
            f'<rect x="{cw*0.08}" y="{ch*0.47}" width="300" height="{ch*0.17}" fill="#1d2636"/>'
            f'<rect x="{cw*0.08+40}" y="{ch*0.50}" width="60" height="50" fill="#ffd28a" opacity=".85"/><rect x="{cw*0.08+160}" y="{ch*0.50}" width="60" height="50" fill="#ffd28a" opacity=".7"/>'
            f'<rect x="{cw*0.08+120}" y="{ch*0.40}" width="60" height="{ch*0.07}" fill="#1d2636"/><rect x="{cw*0.08+100}" y="{ch*0.38}" width="100" height="40" fill="#ffcf7a" opacity=".8"/>')


RUNWAY = static("runway", runway(), d=1.5, cw=2400, ch=2600)


def room(cw=1800, ch=2600):
    # ruang radio Santiago 1947: dinding panel kayu, jendela badai, rak pemancar dengan tombol & meter
    knobs = "".join(f'<circle cx="{420+i*110}" cy="1010" r="26" fill="#2a2218" stroke="#b89b5e" stroke-width="4"/>' for i in range(6))
    meters = "".join(f'<rect x="{430+i*240}" y="820" width="170" height="110" rx="12" fill="#e9d9a8" opacity=".9"/><path d="M{515+i*240},920 L{470+i*240+i*30},850" stroke="#2a1a10" stroke-width="5"/>' for i in range(3))
    return (f'<rect width="{cw}" height="{ch}" fill="#3a2e24"/>'
            + "".join(f'<rect x="{i*150}" y="0" width="140" height="{ch}" fill="#45372a" opacity=".6"/>' for i in range(13))
            + f'<rect x="1150" y="300" width="460" height="560" fill="#33506e"/><rect x="1150" y="300" width="460" height="560" fill="none" stroke="#1f1710" stroke-width="22"/>'
            f'<line x1="1380" y1="300" x2="1380" y2="860" stroke="#1f1710" stroke-width="14"/><line x1="1150" y1="580" x2="1610" y2="580" stroke="#1f1710" stroke-width="14"/>'
            f'<rect x="340" y="740" width="760" height="380" rx="20" fill="#26201a" stroke="#6b5434" stroke-width="6"/>{meters}{knobs}'
            f'<rect x="0" y="1500" width="{cw}" height="{ch-1500}" fill="#2a2018"/><rect x="0" y="1480" width="{cw}" height="40" fill="#5a4630"/>')


ROOM = static("room", room(), d=1.6, cw=1800, ch=2600)


# ---------------------------------------------------------------- aset dinamis
def morse_key(t, cx=800, cy=1380, s=1.0, active=True):
    """Kunci Morse kuningan diketuk (pola titik-garis STENDEC berulang) + lampu meja amber."""
    seq = "".join(MORSE[c] + " " for c in "STENDEC")
    unit = 0.09; pat = []
    for ch in seq:
        if ch == ".": pat += [1, 0]
        elif ch == "-": pat += [1, 1, 1, 0]
        else: pat += [0, 0]
    down = active and pat[int(t / unit) % len(pat)] == 1
    a = 6 if down else -3
    return (f'<g transform="translate({cx},{cy}) scale({s})">'
            + U.glow(-260, -420, 560, "#ffcf7a", 0.75, "lamp")
            + f'<path d="M-330,-470 L-190,-470 L-150,-380 L-370,-380 Z" fill="#5a4220"/><rect x="-270" y="-380" width="16" height="300" fill="#3a2a16"/>'
            f'<rect x="-520" y="60" width="1040" height="420" fill="#4a3320"/><rect x="-520" y="40" width="1040" height="40" fill="#7a5530"/>'
            f'<rect x="-210" y="-20" width="420" height="70" rx="12" fill="#2a1c10"/>'
            f'<g transform="rotate({a} -120 -30)"><rect x="-150" y="-50" width="330" height="26" rx="10" fill="#c9a05a"/>'
            f'<rect x="150" y="-82" width="70" height="40" rx="18" fill="#1a120a"/><circle cx="185" cy="-62" r="30" fill="#2a1c10"/></g>'
            f'<circle cx="-120" cy="-30" r="22" fill="#e0bf7a"/><rect x="-60" y="-12" width="30" height="40" fill="#b08a48"/>'
            f'<circle cx="-330" cy="10" r="{14 if down else 8}" fill="#ffefb0" opacity="{1 if down else .35}"/>'
            f'</g>')


def tape_svg(t, reveal, cx=800, cy=1200, rot=-12, scroll=0.0, big=False):
    """Pita kertas telegraf dengan titik-garis STENDEC; huruf muncul satu per satu (reveal 0..7)."""
    out = [f'<g transform="translate({cx},{cy}) rotate({rot}) scale(0.62)">',
           f'<rect x="-1400" y="-90" width="2800" height="180" fill="#efe2bd"/><rect x="-1400" y="-90" width="2800" height="180" fill="none" stroke="#b9a274" stroke-width="5"/>']
    x = -560 - scroll
    for i, c in enumerate("STENDEC"):
        sym = MORSE[c]; x0 = x
        for m in sym:
            if m == ".":
                out.append(f'<circle cx="{x+14:.0f}" cy="-20" r="14" fill="#1a1410"/>'); x += 44
            else:
                out.append(f'<rect x="{x:.0f}" y="-32" width="62" height="24" rx="10" fill="#1a1410"/>'); x += 86
        k = max(0.0, min(1.0, reveal - i))
        if k > 0:
            out.append(f'<text x="{(x0+x)/2-20:.0f}" y="66" text-anchor="middle" font-family="{U.FONT}" font-weight="900" font-size="{64 if not big else 70}" fill="#8a1c14" opacity="{k:.2f}">{c}</text>')
        x += 60
    out.append('</g>')
    return "".join(out)


def route_map(t, prog):
    """Peta rute Buenos Aires → Santiago melintasi Andes; garis putus-putus tumbuh, ikon pesawat bergerak."""
    rnd = random.Random(2)
    peaks = "".join(f'<path d="M{560+rnd.uniform(-60,60):.0f},{600+i*90} l-60,90 l120,0 Z" fill="#7d8fa8" opacity=".9"/>' for i in range(14))
    bx, by = 1250, 1500; sx, sy = 380, 1020
    px = bx + (sx - bx) * prog; py = by + (sy - by) * prog - math.sin(prog * math.pi) * 160
    pts = []
    for i in range(int(prog * 40) + 1):
        k = i / 40
        pts.append(f'<circle cx="{bx+(sx-bx)*k:.0f}" cy="{by+(sy-by)*k - math.sin(k*math.pi)*160:.0f}" r="9" fill="{GOLD}"/>')
    return (f'<g transform="translate(800,1200) scale(0.72) translate(-800,-1200)"><rect x="150" y="450" width="1300" height="1500" rx="30" fill="#b3a078"/>'
            f'<rect x="150" y="450" width="1300" height="1500" rx="30" fill="none" stroke="#8a6d3e" stroke-width="12"/>'
            f'<path d="M180,500 C420,700 300,1200 470,1900 L180,1900 Z" fill="#9fb4c8" opacity=".55"/>{peaks}'
            f'<text x="560" y="560" text-anchor="middle" font-family="{U.FONT}" font-weight="900" font-size="54" fill="#3a2a16">ANDES</text>'
            f'<circle cx="{bx}" cy="{by}" r="22" fill="#3a2a16"/><text x="{bx}" y="{by+80}" text-anchor="middle" font-family="{U.FONT}" font-weight="800" font-size="50" fill="#3a2a16">BUENOS AIRES</text>'
            f'<circle cx="{sx}" cy="{sy}" r="22" fill="#8a1c14"/><text x="{sx+20}" y="{sy-50}" text-anchor="middle" font-family="{U.FONT}" font-weight="800" font-size="50" fill="#3a2a16">SANTIAGO</text>'
            + "".join(pts) + U.plane(px, py, 0.32, t, rot=-8 - 10 * prog, lit=False, col="#2a1c10") + '</g>')


def engine_ice(t):
    """Mesin Rolls-Royce Merlin & hub baling-baling mencuat dari es gletser; ukiran 'OLLS-ROYCE'."""
    return (U.glow(800, 1350, 700, "#ffd9a0", 0.35, "eg")
            + f'<g transform="translate(800,1420) rotate(-14)">'
            f'<rect x="-420" y="-170" width="760" height="300" rx="60" fill="#3d434c"/>'
            + "".join(f'<rect x="{-380+i*90}" y="-215" width="58" height="80" rx="10" fill="#2c3138"/>' for i in range(8))
            + f'<rect x="-420" y="-170" width="760" height="300" rx="60" fill="none" stroke="#a7b3c2" stroke-width="6" opacity=".6"/>'
            f'<circle cx="390" cy="-20" r="120" fill="#262a30"/><circle cx="390" cy="-20" r="60" fill="#5b636e"/>'
            f'<path d="M390,-20 L700,-330 L740,-290 Z" fill="#2c3138"/><path d="M390,-20 L520,330 L470,350 Z" fill="#2c3138"/>'
            f'<text x="-40" y="10" text-anchor="middle" font-family="DejaVu Serif" font-weight="700" font-size="74" fill="#c7ced8" opacity=".85" letter-spacing="6">OLLS-ROYCE</text></g>'
            f'<path d="M0,1520 C300,1470 600,1560 900,1500 C1200,1450 1400,1540 1600,1500 L1600,2400 L0,2400 Z" fill="#9db8d4"/>'
            f'<path d="M0,1520 C300,1470 600,1560 900,1500 C1200,1450 1400,1540 1600,1500" stroke="#eef5fc" stroke-width="16" fill="none"/>'
            + "".join(f'<path d="M{200+i*260},{1600+(i%3)*90} l60,120 l-40,90" stroke="#6b8bab" stroke-width="6" fill="none"/>' for i in range(6)))


def glacier_x(t):
    """Penampang gletser: puing pesawat di dalam lapisan es bergerak turun lereng selama puluhan tahun."""
    k = (t % 4) / 4
    layers = "".join(f'<path d="M0,{900+i*130} L1600,{1500+i*130}" stroke="#8fb0cf" stroke-width="40" opacity="{.25+.08*(i%3):.2f}"/>' for i in range(8))
    deb = ""
    for j in range(6):
        x = 300 + j * 190 + t * 22; y = 900 + 600 * (x / 1600) + 380 + (j % 3) * 60
        deb += f'<rect x="{x:.0f}" y="{y:.0f}" width="{40+j*8}" height="18" rx="5" fill="#1a2230" transform="rotate({20+j*13} {x:.0f} {y:.0f})"/>'
    return (f'<path d="M0,820 L1600,1420 L1600,2400 L0,2400 Z" fill="#5d7fa3"/>{layers}{deb}'
            f'<path d="M0,820 L1600,1420" stroke="#eef5fc" stroke-width="18"/>')


def avalanche(t, lt):
    """Longsoran salju: massa awan salju kelabu-biru yang menggulung turun diagonal (bukan bola putih)."""
    out = []
    rnd = random.Random(8)
    front = -600 + lt * 900
    for i in range(70):
        k = rnd.uniform(0, 1)
        x = front * 0.9 - k * 1400 + rnd.uniform(-200, 200)
        y = 300 + (x + 600) * 0.75 + rnd.uniform(-260, 260) + math.sin(t * 3 + i) * 20
        r = rnd.uniform(60, 170) * (1 + 0.3 * math.sin(t * 2 + i))
        col = ["#c9d6e6", "#a9bcd2", "#e2eaf4"][i % 3]
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="{col}" opacity="{rnd.uniform(.25,.6):.2f}"/>')
    return "".join(out)


def cliff(t):
    """Dinding gunung gelap bersalju di kanan (titik tabrak)."""
    return ('<path d="M980,300 L1180,520 L1100,760 L1260,1000 L1180,1300 L1400,1600 L1600,1700 L1600,2400 L700,2400 L860,1900 L800,1500 L940,1100 L880,700 Z" fill="#1d2a40"/>'
            '<path d="M980,300 L1180,520 L1100,760 L1040,700 L1010,560 Z" fill="#dfe8f2" opacity=".8"/>'
            '<path d="M940,1100 L1010,1180 L1260,1000 L1180,1300 L1050,1250 Z" fill="#cfdbe8" opacity=".55"/>')


def climber(x, y, h, t, ph, coat):
    return Hm.walker(x, y, h, t, phase=ph, facing=1, coat=coat, rim="#ffe2b0", rim_k=0.6, scarf="#a3462e")


# ---------------------------------------------------------------- shot
def main(t):
    name, t0, t1 = U.shot_at(SHOTS, t, DUR); lt = t - t0; L = t1 - t0
    hx, hy, hr = handheld(t, amp=7, seed=1)
    post = dict(bloom=0.45, vignette=True, sat=1.05)
    ui = ""
    sn_fg = lambda s: dyn(U.snow(t, s, 34, 12, 340, op=.55), d=0.5, blur=4.5)
    if name in ("radio", "radio_loop"):
        cam = dict(x=keys(lt, [(0, -120), (L, 90)]) + hx, y=keys(lt, [(0, 120), (L, -40)]) + hy, z=keys(lt, [(0, 0.20), (L, 0.48)]), roll=hr - 2)
        layers = [ROOM, dyn(morse_key(t), d=1.0, cw=1600, ch=2400),
                  dyn(tape_svg(t, 7 if name == "radio" else (lt * 3), cx=900, cy=1850, rot=-6, scroll=t * 60), d=0.8, cw=1600, ch=2400, blur=1.2),
                  dyn(U.fog(t, y=900, op=.12, col="#ffd9a0"), d=1.2)]
        post["bloom"] = 0.75
        if name == "radio":
            ui += U.kinetic("1 KATA.", t, 0.0, y=430, size=130, col=GOLD, flicker=True)
    elif name == "plane":
        cam = dict(x=keys(lt, [(0, -260), (L, 160)]) + hx, y=keys(lt, [(0, -200), (L, -280)]) + hy, z=keys(lt, [(0, 0.0), (L, 0.25)]), roll=hr + 3)
        layers = [SKY, FAR, dyn(U.clouds(t, y=1500, op=.55, speed=120, seed=1), d=2.0, cw=2600, ch=2600),
                  dyn(U.plane(500 + lt * 180, 1050, 1.25, t, rot=-3), d=1.4, cw=1600, ch=2400),
                  dyn(U.clouds(t, y=1300, op=.6, speed=260, seed=5, ry=220), d=0.8, cw=2600, ch=2600, blur=3)]
        post["rays"] = (W * 0.75, 420, 0.25, (255, 226, 170))
    elif name == "plane_close":
        cam = dict(x=keys(lt, [(0, 200), (L, -160)]) + hx * 1.5, y=hy * 1.5 + keys(lt, [(0, -60), (L, 40)]), z=keys(lt, [(0, 0.35), (L, 0.55)]), roll=hr * 2 - 4)
        layers = [SKY_STORM, FAR, dyn(U.clouds(t, y=1400, op=.5, speed=200, seed=2), d=2.0, cw=2600, ch=2600),
                  dyn(U.plane(1100 - lt * 260, 1180, 2.3, t, rot=-2 + math.sin(t * 2) * 1.5), d=1.0, cw=1600, ch=2400),
                  dyn(U.streaks(t, 3, 40, 1400, op=.25), d=0.6, blur=2), sn_fg(7)]
        post["bloom"] = 0.7
    elif name == "airfield":
        cam = dict(x=keys(lt, [(0, -220), (L, 120)]) + hx, y=keys(lt, [(0, 260), (L, 200)]) + hy, z=keys(lt, [(0, 0.15), (L, 0.4)]), roll=hr)
        walkers = "".join(Hm.walker(260 + i * 150 + lt * 75, 1830 - (i % 2) * 30, 300 - (i % 3) * 18, t, phase=i * 1.9, facing=1,
                                    coat=["#2a2f3a", "#3a2c24", "#1f2a36", "#30302c"][i % 4], rim="#ffd9a0", rim_k=0.6, scarf=["#7a3a2a", "#2e4a6a"][i % 2]) for i in range(4))
        layers = [SKY, FAR, RUNWAY, dyn(U.plane(1350, 1560, 1.15, t, rot=0, lit=True), d=1.25, cw=2400, ch=2600),
                  dyn(walkers, d=1.0, cw=1600, ch=2400, blur=0.5), dyn(U.fog(t, y=1900, op=.25), d=0.9), dyn(U.snow(t, 11, 40, 3, 60, op=.4), d=0.8)]
        post["rays"] = (W * 0.2, 760, 0.22, (255, 220, 160))
        ui += U.kinetic("BUENOS AIRES", t, 6.3, y=300, size=60, col=GOLD)
    elif name == "map":
        prog = ease(lt / L)
        cam = dict(x=keys(lt, [(0, 160), (L, -120)]) + hx * .6, y=keys(lt, [(0, 160), (L, -60)]) + hy * .6, z=keys(lt, [(0, 0.12), (L, -0.05)]), roll=hr - 3)
        layers = [static("desk", '<rect width="2000" height="2800" fill="#3a2a1c"/>' + U.glow(1000, 1300, 1000, "#ffcf7a", .5, "dg"), d=1.4, cw=2000, ch=2800),
                  dyn(route_map(t, prog), d=1.0, cw=1600, ch=2400), dyn(U.fog(t, y=1200, op=.10, col="#ffe2b0"), d=0.8)]
        post["bloom"] = 0.5
    elif name == "andes_fly":
        cam = dict(x=keys(lt, [(0, -300), (L, 260)]) + hx, y=keys(lt, [(0, -380), (L, -220)]) + hy, z=keys(lt, [(0, 0.1), (L, 0.4)]), roll=hr + 4)
        layers = [SKY_STORM, FAR, MID, dyn(U.clouds(t, y=1250, op=.6, speed=180, seed=4), d=2.2, cw=2600, ch=2600),
                  dyn(U.plane(300 + lt * 330, 900 - lt * 10, 0.6, t, rot=-2), d=2.0, cw=2600, ch=2600),
                  NEAR, dyn(U.snow(t, 12, 120, 4, 200, wind=.6), d=1.0), sn_fg(13)]
        if 1.1 < lt < 1.35:
            post["flash"] = 0.35 * (1 - (lt - 1.1) / 0.25)
    elif name == "operator":
        cam = dict(x=keys(lt, [(0, 160), (L, -60)]) + hx, y=keys(lt, [(0, 40), (L, 120)]) + hy, z=keys(lt, [(0, 0.1), (L, 0.42)]), roll=hr)
        op = U.stander(620, 1860, 620, t, facing=1, coat="#2b2620", rim="#ffcf7a", rim_k=0.7)
        layers = [ROOM, dyn('<clipPath id="win"><rect x="1150" y="300" width="460" height="560"/></clipPath><g clip-path="url(#win)">' + U.streaks(t, 9, 40, 900, cw=1800, ch=2600, op=.6, angle=1.25) + '</g>', d=1.6, cw=1800, ch=2600),
                  dyn(op, d=1.1, cw=1600, ch=2400), dyn(morse_key(t, cx=1050, cy=1560, s=0.7), d=0.95, cw=1600, ch=2400),
                  dyn(U.fog(t, y=1000, op=.1, col="#ffd9a0"), d=1.0)]
        post["bloom"] = 0.7
        ui += U.kinetic("RADIO SANTIAGO", t, 13.4, y=300, size=56, col=GOLD)
    elif name in ("tape", "tape2", "stendec_end"):
        rev = {"tape": min(7, lt * 4.5), "tape2": 7, "stendec_end": 7}[name]
        cam = dict(x=keys(lt, [(0, -90), (L, 90)]) + hx * 1.3, y=hy + keys(lt, [(0, 50), (L, -50)]), z=keys(lt, [(0, 0.12), (L, 0.32)]), roll=hr - 5 + (3 if name == "tape2" else 0))
        layers = [static("dark", '<rect width="2000" height="2800" fill="#1e1812"/>' + U.glow(1000, 1300, 800, "#ffcf7a", .45, "tg"), d=1.6, cw=2000, ch=2800),
                  dyn(U.fireflies(t, 40, 26, col="#ffe2a8", op=.6), d=1.3, cw=1600, ch=2400, blur=2),
                  dyn(tape_svg(t, rev, cx=800, cy=1150, rot=-10, scroll=lt * 25, big=True), d=1.0, cw=1600, ch=2400),
                  dyn(U.fireflies(t, 41, 10, col="#ffe2a8", op=.5), d=0.6, cw=1600, ch=2400, blur=5)]
        if name == "tape2":
            layers.append(dyn(tape_svg(t, 7, cx=800, cy=1500, rot=-10, scroll=-lt * 60), d=0.9, cw=1600, ch=2400))
        post["bloom"] = 0.6
        if name == "stendec_end":
            post["tint"] = (150, 30, 30, 0.12)
            ui += U.kinetic("S T E N D E C", t, 39.95, y=520, size=110, col=GOLD, flicker=True)
    elif name == "silence":
        cam = dict(x=hx * .5, y=hy * .5 + keys(lt, [(0, 0), (L, -40)]), z=keys(lt, [(0, 0.3), (L, 0.5)]), roll=hr * .5)
        fade = max(0.0, 1 - lt / 0.8)
        layers = [ROOM, dyn(morse_key(t, active=False), d=1.0, cw=1600, ch=2400), dyn(U.fog(t, y=1300, op=.18), d=0.9)]
        post["bright"] = 0.75 + 0.25 * fade; post["sat"] = 0.8
    elif name == "empty":
        cam = dict(x=keys(lt, [(0, 260), (L, -200)]) + hx, y=keys(lt, [(0, -300), (L, -380)]) + hy, z=keys(lt, [(0, 0.3), (L, 0.05)]), roll=hr - 2)
        layers = [SKY_STORM, FAR, MID, dyn(U.clouds(t, y=1300, op=.65, speed=160, seed=6), d=2.1, cw=2600, ch=2600), NEAR,
                  dyn(U.snow(t, 14, 140, 4, 220, wind=.8), d=1.0), sn_fg(15)]
        post["sat"] = 0.85
    elif name == "glacier":
        cam = dict(x=keys(lt, [(0, -200), (L, 180)]) + hx, y=keys(lt, [(0, -420), (L, -120)]) + hy, z=keys(lt, [(0, 0.0), (L, 0.3)]), roll=hr + 2)
        layers = [SKY, FAR, MID, ICE, dyn(U.fog(t, y=1500, op=.3), d=1.6, cw=2600, ch=2400), dyn(U.snow(t, 16, 90, 3, 90), d=1.0), sn_fg(17)]
        post["rays"] = (W * 0.72, 480, 0.30, (255, 226, 170))
        ui += U.kinetic("TUPUNGATO · 1998", t, 23.1, y=300, size=58, col=GOLD)
    elif name == "climbers":
        cam = dict(x=keys(lt, [(0, -160), (L, 200)]) + hx, y=keys(lt, [(0, 140), (L, 260)]) + hy, z=keys(lt, [(0, 0.2), (L, 0.5)]), roll=hr - 1)
        cl = climber(560 + lt * 90, 1900, 360, t, 0.0, "#8a3a26") + climber(880 + lt * 90, 1840, 330, t, 2.3, "#2f4a6a")
        layers = [SKY, FAR, MID, ICE, dyn(cl, d=1.0, cw=1600, ch=2400, blur=0.4), dyn(U.fog(t, y=1950, op=.35), d=1.0),
                  dyn(U.snow(t, 18, 110, 4, 150), d=0.9), sn_fg(19)]
        post["rays"] = (W * 0.8, 380, 0.25, (255, 226, 170))
    elif name == "engine":
        cam = dict(x=keys(lt, [(0, 240), (L, -120)]) + hx, y=keys(lt, [(0, 0), (L, 80)]) + hy, z=keys(lt, [(0, 0.25), (L, 0.6)]), roll=hr + 3)
        layers = [SKY, FAR, dyn(engine_ice(t), d=1.0, cw=1600, ch=2400), dyn(U.snow(t, 20, 100, 4, 140), d=0.9), sn_fg(21)]
        post["bloom"] = 0.6
        ui += U.kinetic("51 TAHUN", t, 27.8, y=330, size=96, col=GOLD)
    elif name == "jet":
        cam = dict(x=keys(lt, [(0, 0), (L, 60)]) + hx * 1.8, y=hy * 1.8 - 120, z=keys(lt, [(0, 0.2), (L, 0.45)]), roll=hr * 2 + math.sin(t * 3) * 2)
        layers = [SKY_STORM, FAR, dyn(U.clouds(t, y=1300, op=.55, speed=-420, seed=7), d=2.0, cw=2600, ch=2600),
                  dyn(U.plane(820 - lt * 25, 1100 + math.sin(t * 2.5) * 30, 1.1, t, rot=math.sin(t * 2) * 3), d=1.2, cw=1600, ch=2400),
                  dyn(U.streaks(t, 22, 70, 1800, op=.45, length=420), d=0.8, blur=1.5), dyn(U.streaks(t, 23, 20, 2600, op=.35, length=600), d=0.5, blur=4)]
        post["sat"] = 0.95
    elif name == "descend":
        cam = dict(x=keys(lt, [(0, -100), (L, 100)]) + hx * 1.5, y=keys(lt, [(0, -120), (L, 40)]) + hy * 1.5, z=keys(lt, [(0, 0.1), (L, 0.5)]), roll=hr * 2 + 6)
        layers = [SKY_STORM, FAR, MID, dyn(U.clouds(t, y=1300 + lt * 60, op=.75, speed=250, seed=8, ry=260), d=2.0, cw=2600, ch=2600),
                  dyn(U.plane(500 + lt * 220, 800 + lt * 160, 0.9, t, rot=8), d=1.6, cw=2600, ch=2600),
                  dyn(U.snow(t, 24, 160, 4, 260, wind=.9), d=1.0), sn_fg(25)]
    elif name == "impact":
        sx, sy, sr = shake(t, IMPACT, dur=0.8, amp=40)
        cam = dict(x=keys(lt, [(0, -80), (L, 40)]) + hx + sx, y=keys(lt, [(0, -60), (L, 20)]) + hy + sy, z=keys(lt, [(0, 0.25), (L, 0.45)]), roll=hr + sr)
        pre = t < IMPACT
        layers = [SKY_STORM, FAR, MID, dyn(U.clouds(t, y=1300, op=.45, speed=300, seed=9, ry=200), d=1.6, cw=2600, ch=2600)]
        if pre:
            k = (t - 35.6) / (IMPACT - 35.6)
            layers.append(dyn(U.plane(250 + k * 620, 1350 - k * 260, 0.75, t, rot=-6), d=1.0, cw=1600, ch=2400))
        layers += [dyn(cliff(t), d=1.0, cw=1600, ch=2400), dyn(U.snow(t, 26, 200, 5, 300, wind=1.0), d=0.9), sn_fg(27)]
        if not pre:
            post["flash"] = max(0.0, 0.85 - (t - IMPACT) * 2.2)
            post["tint"] = (150, 30, 30, min(0.22, (t - IMPACT) * 0.3))
            layers.append(dyn(avalanche(t, 0.9 + (t - IMPACT) * 0.8), d=1.0, cw=1600, ch=2400, blur=3))
    elif name == "avalanche":
        sx, sy, sr = shake(t, 37.06, dur=1.2, amp=18)
        cam = dict(x=keys(lt, [(0, 100), (L, -100)]) + hx + sx, y=keys(lt, [(0, -200), (L, 100)]) + hy + sy, z=keys(lt, [(0, 0.2), (L, 0.45)]), roll=hr + sr)
        layers = [SKY_STORM, FAR, MID, NEAR, dyn(cliff(t), d=1.1, cw=1600, ch=2400), dyn(avalanche(t, lt + 1.5), d=1.0, cw=1600, ch=2400, blur=3), dyn(U.snow(t, 28, 220, 6, 420, wind=.5), d=0.8), sn_fg(29)]
        post["sat"] = 0.85
    elif name == "glacier_x":
        cam = dict(x=keys(lt, [(0, -150), (L, 150)]) + hx, y=keys(lt, [(0, 100), (L, 200)]) + hy, z=keys(lt, [(0, 0.15), (L, 0.4)]), roll=hr - 4)
        layers = [SKY, FAR, dyn(glacier_x(t), d=1.0, cw=1600, ch=2400), dyn(U.snow(t, 30, 80, 3, 100), d=0.9)]
        ui += U.kinetic("± 50 TAHUN", t, 38.5, y=330, size=90, col=GOLD)
    else:  # question — dua pendaki berdiri menatap puncak di bawah bulan
        cam = dict(x=keys(lt, [(0, 120), (L, -80)]) + hx, y=keys(lt, [(0, 40), (L, -120)]) + hy, z=keys(lt, [(0, 0.30), (L, 0.05)]), roll=hr)
        fig = (U.stander(640, 1800, 300, t, phase=0.0, facing=-1, coat="#8a3a26", rim="#ffe2b0", rim_k=0.7)
               + U.stander(860, 1790, 280, t, phase=1.7, facing=-1, coat="#2f4a6a", rim="#ffe2b0", rim_k=0.7))
        layers = [SKY, FAR, MID, ICE, dyn(fig, d=1.0, cw=1600, ch=2400), dyn(U.fog(t, y=1900, op=.35), d=1.0), dyn(U.snow(t, 31, 120, 4, 160), d=0.9), sn_fg(32)]
        post["rays"] = (W * 0.7, 420, 0.32, (255, 226, 170))
    ui += U.subtitle(t, CUES) + U.watermark()
    return dict(shot=name, layers=layers, cam=cam, post=post, ui=ui, bg=(8, 12, 24))


if __name__ == "__main__":
    me = os.path.abspath(__file__)
    if sys.argv[1] == "still":
        for a in sys.argv[2:]:
            P.still(main, float(a), f"/home/claude/work24/s1_{float(a):05.1f}.png")
    elif sys.argv[1] == "render":
        P.render(me, "main", DUR, sys.argv[2], workers=2)
