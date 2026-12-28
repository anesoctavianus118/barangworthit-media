"""The Unanswered 2026-12-25-2 — KAMPUNG PITU, Nglanggeran, Gunungkidul (legenda 7 keluarga). 2.5D penuh 1080x1920 30fps, tanpa suara.
Mesin: bimo/tools/panggung.py · figur: tools/humanoid.py · aset bersama: tools/u25d.py.
Render:  python3 kampungpitu_25d.py render out.mp4      Still: python3 kampungpitu_25d.py still 3.0 7.5 ...
Bila durasi suara Neno berbeda: geser angka SHOTS/CUES/event (detik) — tiap shot memakai waktu lokal lt.
"""
import sys, math, random, os
sys.path.insert(0, "/home/claude/barangworthit-media/bimo/tools")
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/tools")
import panggung as P
from panggung import static, dyn, keys, handheld, shake, ease, W, H
import humanoid as Hm
import u25d as U

DUR = 44.0
SHOTS = [(0.00, "peak"), (2.30, "houses7"), (5.00, "eighth"), (6.79, "sign"), (8.70, "map"), (10.63, "path_dusk"),
         (12.70, "tree"), (15.00, "tree_glow"), (17.17, "keraton"), (19.20, "scroll"), (21.02, "climb"), (23.00, "settle"),
         (24.70, "aerial7"), (26.40, "villagers"), (27.50, "eighth_door"), (29.30, "lamp_out"), (30.87, "leaving"),
         (32.60, "sick"), (34.33, "no_rule"), (36.64, "eight_houses"), (38.80, "empty_house"), (40.74, "question"), (42.60, "peak_loop")]
GOLD = "#ffcf7a"; RED = "#ff6a5a"; WHISPER = "#c9d6e8"
CUES = [(0.25, 1.9, "DI PUNCAK GUNUNG API PURBA"), (1.9, 3.4, "ADA KAMPUNG"), (3.4, 5.0, "HANYA 7 KELUARGA", GOLD), (5.4, 6.79, "TIDAK BOLEH 8", RED),
        (6.79, 8.0, "KAMPUNG PITU", GOLD), (8.0, 8.9, "PITU = TUJUH"), (8.9, 10.63, "NGLANGGERAN, GUNUNGKIDUL"),
        (10.63, 12.4, "MENURUT CERITA…"), (12.4, 15.0, "POHON KINAH GADUNG WULUNG"), (15.0, 17.17, "TERSIMPAN PUSAKA", GOLD),
        (17.17, 19.2, "KERATON: SAYEMBARA"), (19.2, 21.02, "TANAH UNTUK KETURUNANNYA"),
        (21.02, 23.71, "EYANG IRO DIKROMO", GOLD), (23.71, 26.4, "DIJAGA TETAP TUJUH"), (26.4, 27.42, "WARGA PERCAYA…"),
        (27.92, 29.3, "KELUARGA KEDELAPAN…", WHISPER), (29.3, 30.87, "TAK AKAN BERTAHAN", WHISPER),
        (30.87, 32.6, "ADA YANG PINDAH"), (32.6, 34.33, "ADA YANG JATUH SAKIT"), (34.33, 36.64, "ATURAN TERTULIS? TIDAK ADA", GOLD),
        (36.64, 38.6, "KINI: 8 RUMAH"), (38.6, 40.74, "SATU KOSONG.", RED),
        (40.74, 42.0, "KEBETULAN…", GOLD), (42.0, 43.43, "ATAU ADA YANG MENJAGA?", GOLD)]
BOOST = ("peak", "houses7", "path_dusk", "climb", "aerial7", "eighth_door", "eight_houses", "empty_house", "question", "peak_loop")
DOOR = 39.30      # pintu rumah kosong berderit terbuka sedikit
LAMP_OUT = 30.30  # pelita padam

# ---------------------------------------------------------------- lapisan statis
SKY = static("sky", U.sky(top="#1c3456", mid="#4f6a8e", bot="#e39a62", moon=(0.70, 0.24), stars=90, seed=11, moon_r=80), d=6.0, cw=2400, ch=3200)
SKY_NIGHT = static("skyn", U.sky(top="#142a48", mid="#2f4c70", bot="#7f8fa6", moon=(0.30, 0.22), stars=200, seed=12, moon_r=95), d=6.0, cw=2400, ch=3200)


def boulders(cw, ch, seed, base, n, rmin, rmax, col, rim="#f0b070", rim_k=.45):
    """Bongkahan andesit raksasa Gunung Api Purba Nglanggeran (membulat, berlapis)."""
    rnd = random.Random(seed); out = [f'<rect x="0" y="{base}" width="{cw}" height="{ch-base}" fill="{col}"/>']
    items = sorted([(rnd.uniform(-100, cw + 100), base + rnd.uniform(-40, 60), rnd.uniform(rmin, rmax)) for _ in range(n)], key=lambda a: -a[2])
    for x, y, r in items:
        w = r * rnd.uniform(.8, 1.3)
        out.append(f'<path d="M{x-w:.0f},{y:.0f} C{x-w:.0f},{y-r*1.6:.0f} {x-w*0.3:.0f},{y-r*2.1:.0f} {x+w*0.1:.0f},{y-r*2.0:.0f} '
                   f'C{x+w*0.8:.0f},{y-r*1.9:.0f} {x+w:.0f},{y-r*1.2:.0f} {x+w:.0f},{y:.0f} Z" fill="{col}"/>'
                   f'<path d="M{x+w*0.1:.0f},{y-r*2.0:.0f} C{x+w*0.8:.0f},{y-r*1.9:.0f} {x+w:.0f},{y-r*1.2:.0f} {x+w:.0f},{y:.0f}" stroke="{rim}" stroke-width="{max(6, r*0.06):.0f}" fill="none" opacity="{rim_k}"/>'
                   f'<path d="M{x-w*0.5:.0f},{y-r*0.9:.0f} q{w*0.4:.0f},-{r*0.15:.0f} {w*0.8:.0f},0" stroke="#000" stroke-width="5" fill="none" opacity=".18"/>')
    return "".join(out)


FAR = static("far", U.ridge(2800, 2600, 21, 1500, 300, "#3a4e68", snow=False), d=4.0, cw=2800, ch=2600)
ROCKS_MID = static("rmid", boulders(2600, 2600, 3, 1650, 9, 160, 300, "#2c3e4e"), d=2.4, cw=2600, ch=2600)
ROCKS_NEAR = static("rnear", boulders(2200, 2600, 7, 2250, 7, 150, 240, "#1c2a36"), d=1.3, cw=2200, ch=2600)


def house(x, y, s, lit=1.0, door=0.0, smoke_t=None, empty=False):
    """Rumah kampung Jawa (atap limasan genteng, dinding papan/gedek, jendela kayu menyala)."""
    wall = "#3e3226" if empty else "#6a4e34"; roof = "#3a2a22" if empty else "#7a3e2a"
    win = f'<rect x="{-150}" y="{-190}" width="90" height="100" fill="#ffcf7a" opacity="{lit:.2f}"/><rect x="{60}" y="{-190}" width="90" height="100" fill="#ffcf7a" opacity="{lit:.2f}"/>'
    glow = U.glow(0, -150, 300, "#ffcf7a", .35 * lit, f"hg{int(x)}{int(y)}") if lit > 0.05 else ""
    dr = f'<rect x="-45" y="-200" width="90" height="200" fill="#1a120c"/><rect x="-45" y="-200" width="{90*(1-door):.0f}" height="200" fill="{"#2a1e14" if empty else "#4a3020"}"/>'
    if door > 0:
        dr += f'<rect x="{-45+90*(1-door):.0f}" y="-200" width="{90*door:.0f}" height="200" fill="#ffcf7a" opacity="{0.0 if empty else .7}"/>'
    sm = ""
    if smoke_t is not None:
        sm = "".join(f'<circle cx="{120 + math.sin(smoke_t*1.2+i)*16 + i*8:.0f}" cy="{-470 - ((smoke_t*55 + i*60) % 360):.0f}" r="{20+i*6}" fill="#d8dde4" opacity="{.3-i*.04:.2f}"/>' for i in range(6))
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})">{glow}{sm}'
            f'<rect x="-230" y="-260" width="460" height="260" fill="{wall}"/>'
            + "".join(f'<line x1="{-230+i*46}" y1="-260" x2="{-230+i*46}" y2="0" stroke="#000" stroke-width="3" opacity=".15"/>' for i in range(11))
            + f'{win}{dr}<path d="M-300,-250 L-170,-420 L170,-420 L300,-250 Z" fill="{roof}"/>'
            f'<path d="M-170,-420 L170,-420 L300,-250 L230,-250 Z" fill="#e8a868" opacity="{0.08 if empty else .3}"/>'
            f'<rect x="120" y="-460" width="34" height="60" fill="{roof}"/></g>')


def javanese_tree(cx, base, s, t, glow=0.0):
    """Pohon besar (Kinah Gadung Wulung dalam legenda): batang berbonggol, tajuk berlapis bergoyang."""
    sway = math.sin(t * 0.8) * 10
    leaves = "".join(f'<ellipse cx="{cx + dx*s + sway*(1+dy/400):.0f}" cy="{base - (900 + dy)*s:.0f}" rx="{r*s:.0f}" ry="{r*0.7*s:.0f}" fill="{c}"/>'
                     for dx, dy, r, c in ((-260, 60, 300, "#1f3a34"), (240, 40, 320, "#1c3430"), (0, 260, 360, "#24443a"), (-120, 420, 260, "#2a4c40"),
                                          (180, 380, 250, "#28483c"), (20, 560, 220, "#2e5244")))
    lit = "".join(f'<ellipse cx="{cx + dx*s + sway:.0f}" cy="{base - (900 + dy)*s:.0f}" rx="{r*s:.0f}" ry="{r*0.5*s:.0f}" fill="#f0b070" opacity=".22"/>'
                  for dx, dy, r in ((200, 420, 160), (300, 120, 170), (60, 600, 120)))
    g = U.glow(cx, base - 420 * s, 260 * s, "#ffd9a0", glow, "tg") if glow > 0 else ""
    return (f'<path d="M{cx-120*s:.0f},{base:.0f} C{cx-80*s:.0f},{base-400*s:.0f} {cx-140*s:.0f},{base-700*s:.0f} {cx-40*s:.0f},{base-900*s:.0f} '
            f'L{cx+40*s:.0f},{base-900*s:.0f} C{cx+140*s:.0f},{base-700*s:.0f} {cx+90*s:.0f},{base-400*s:.0f} {cx+140*s:.0f},{base:.0f} Z" fill="#2a1e16"/>'
            f'<path d="M{cx+40*s:.0f},{base-900*s:.0f} C{cx+140*s:.0f},{base-700*s:.0f} {cx+90*s:.0f},{base-400*s:.0f} {cx+140*s:.0f},{base:.0f}" stroke="#e8a868" stroke-width="{10*s:.0f}" fill="none" opacity=".5"/>'
            f'{leaves}{lit}{g}')


def keris(cx, cy, s, op):
    """Siluet pusaka keris (luk) bercahaya di dalam batang — tanpa simbol agama."""
    pts = " ".join(f"{cx + math.sin(i*0.9)*16*s:.0f},{cy - i*28*s:.0f}" for i in range(12))
    return (f'<g opacity="{op:.2f}"><polyline points="{pts}" stroke="#fff0c8" stroke-width="{18*s:.0f}" fill="none" stroke-linecap="round"/>'
            f'<rect x="{cx-40*s:.0f}" y="{cy:.0f}" width="{80*s:.0f}" height="{18*s:.0f}" rx="{8*s:.0f}" fill="#ffdf9a"/>'
            f'<rect x="{cx-12*s:.0f}" y="{cy+18*s:.0f}" width="{24*s:.0f}" height="{90*s:.0f}" rx="{10*s:.0f}" fill="#e8b860"/></g>')


def pendopo(t):
    """Gerbang/pendopo keraton (atap tumpang bertingkat, tiang, lampu gantung) — siluet arsitektur, tanpa tulisan."""
    lamps = "".join(U.glow(x, 1180 + math.sin(t*2+x)*6, 120, "#ffcf7a", .7, f"pl{x}") + f'<rect x="{x-14}" y="{1160 + math.sin(t*2+x)*6:.0f}" width="28" height="40" fill="#ffe2a8"/>' for x in (420, 800, 1180))
    pillars = "".join(f'<rect x="{x}" y="1150" width="40" height="560" fill="#3a2418"/><rect x="{x+26}" y="1150" width="14" height="560" fill="#e8a868" opacity=".4"/>' for x in (300, 560, 1000, 1260))
    return (f'<path d="M80,1160 L420,900 L1180,900 L1520,1160 Z" fill="#4a2a1e"/><path d="M420,900 L620,720 L980,720 L1180,900 Z" fill="#3e2218"/>'
            f'<path d="M620,720 L760,600 L840,600 L980,720 Z" fill="#331c14"/><path d="M80,1160 L1520,1160" stroke="#e8a868" stroke-width="10" opacity=".5"/>'
            f'{pillars}{lamps}<rect x="-800" y="1700" width="3200" height="700" fill="#5a4a3a"/><rect x="-800" y="1700" width="3200" height="30" fill="#8a7050"/>')


def scroll_svg(t, k, blank=False, blow=0.0):
    w = 120 + 900 * k
    txt = ("" if blank else
           f'<text x="0" y="-60" text-anchor="middle" font-family="DejaVu Serif" font-weight="700" font-size="64" fill="#3a2414" opacity="{max(0, k*2-1):.2f}">SAYEMBARA</text>'
           f'<text x="0" y="40" text-anchor="middle" font-family="DejaVu Serif" font-size="46" fill="#3a2414" opacity="{max(0, k*2-1):.2f}">jaga pusaka →</text>'
           f'<text x="0" y="110" text-anchor="middle" font-family="DejaVu Serif" font-size="46" fill="#3a2414" opacity="{max(0, k*2-1):.2f}">tanah untuk keturunan</text>')
    wob = math.sin(t * 7) * 6 * blow
    return (f'<g transform="translate(800,1150) rotate({-4 + wob:.1f})"><rect x="{-w/2:.0f}" y="-220" width="{w:.0f}" height="440" fill="#e8d6ac"/>'
            f'<rect x="{-w/2:.0f}" y="-220" width="{w:.0f}" height="440" fill="none" stroke="#a88a58" stroke-width="6"/>'
            f'<rect x="{-w/2-40:.0f}" y="-250" width="50" height="500" rx="24" fill="#6a4628"/><rect x="{w/2-10:.0f}" y="-250" width="50" height="500" rx="24" fill="#6a4628"/>{txt}</g>')


def java_map(t, prog):
    pulse = 30 + 16 * math.sin(t * 6)
    java = ("M120,1180 C260,1120 420,1150 560,1130 C700,1110 860,1150 1000,1140 C1160,1130 1320,1170 1480,1150 "
            "L1490,1230 C1330,1260 1160,1250 1000,1270 C860,1290 700,1280 560,1300 C420,1320 260,1290 120,1270 Z")
    return (f'<g transform="translate(800,1200) scale(0.8) translate(-800,-1200)"><rect x="80" y="560" width="1440" height="1280" rx="30" fill="#5f8299"/>'
            f'<rect x="80" y="560" width="1440" height="1280" rx="30" fill="none" stroke="#8a6d3e" stroke-width="12"/>'
            f'<path d="{java}" fill="#b8a478"/><path d="{java}" fill="none" stroke="#6a5434" stroke-width="6"/>'
            f'<text x="800" y="700" text-anchor="middle" font-family="{U.FONT}" font-weight="900" font-size="64" fill="#1e3448">PULAU JAWA</text>'
            f'<circle cx="760" cy="1270" r="{pulse*prog:.0f}" fill="#8a1c14" opacity=".35"/><circle cx="760" cy="1270" r="{16*prog:.0f}" fill="#8a1c14"/>'
            f'<line x1="760" y1="1270" x2="820" y2="1480" stroke="#3a2a16" stroke-width="5" opacity="{prog:.2f}"/>'
            f'<text x="840" y="1540" text-anchor="middle" font-family="{U.FONT}" font-weight="800" font-size="52" fill="#3a2a16" opacity="{prog:.2f}">GUNUNGKIDUL, DIY</text></g>')


def signpost(t):
    sw = math.sin(t * 1.5) * 1.5
    return (f'<g transform="rotate({sw:.2f} 800 2000)"><rect x="780" y="1300" width="40" height="760" fill="#4a3220"/>'
            f'<rect x="420" y="1260" width="760" height="220" rx="14" fill="#7a5634"/><rect x="420" y="1260" width="760" height="220" rx="14" fill="none" stroke="#3a2614" stroke-width="10"/>'
            f'<text x="800" y="1400" text-anchor="middle" font-family="{U.FONT}" font-weight="900" font-size="92" fill="#f3e2b8">KAMPUNG PITU</text></g>')


def lamp(cx, cy, s, t, k=1.0):
    """Pelita/teplok minyak: nyala bergoyang; k mengecil saat padam."""
    fl = 1 + 0.12 * math.sin(t * 17) + 0.08 * math.sin(t * 29)
    return (U.glow(cx, cy - 60 * s, 420 * s * max(k, .05), "#ffcf7a", .7 * k, f"lp{int(cx)}")
            + f'<path d="M{cx-60*s:.0f},{cy:.0f} L{cx+60*s:.0f},{cy:.0f} L{cx+40*s:.0f},{cy-50*s:.0f} L{cx-40*s:.0f},{cy-50*s:.0f} Z" fill="#8a6a3a"/>'
            f'<rect x="{cx-6*s:.0f}" y="{cy-70*s:.0f}" width="{12*s:.0f}" height="{20*s:.0f}" fill="#3a2a1a"/>'
            + (f'<path d="M{cx:.0f},{cy-70*s - 70*s*fl*k:.0f} C{cx+22*s*k:.0f},{cy-90*s:.0f} {cx+16*s*k:.0f},{cy-70*s:.0f} {cx:.0f},{cy-68*s:.0f} C{cx-16*s*k:.0f},{cy-70*s:.0f} {cx-22*s*k:.0f},{cy-90*s:.0f} {cx:.0f},{cy-70*s - 70*s*fl*k:.0f} Z" fill="#ffe7a8"/>' if k > 0.03 else
               "".join(f'<circle cx="{cx + math.sin(t*3+i)*10*s:.0f}" cy="{cy - 90*s - i*30*s - (t*40 % 30)*s:.0f}" r="{(8+i*4)*s:.0f}" fill="#c8ccd4" opacity="{.35-i*.05:.2f}"/>' for i in range(6))))


def villager(x, y, h, t, ph=0.0, facing=1, coat="#4a3a2a", walk=False, rim_k=0.65, sash="#8a5a2a", back=False):
    if walk:
        return Hm.walker(x, y, h, t, phase=ph, facing=facing, coat=coat, rim="#ffd9a0", rim_k=rim_k, scarf=sash, view="back" if back else "side")
    return U.stander(x, y, h, t, phase=ph, facing=facing, coat=coat, rim="#ffd9a0", rim_k=rim_k, scarf=sash)


def bundle(x, y, s):
    return f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{60*s:.0f}" ry="{48*s:.0f}" fill="#8a6a44"/><path d="M{x-40*s:.0f},{y-30*s:.0f} q{40*s:.0f},-{30*s:.0f} {80*s:.0f},0" stroke="#4a3220" stroke-width="{8*s:.0f}" fill="none"/>'


def village_row(t, n, lit_n, cx=800, y=1820, s=0.62, gap=330, empty_idx=None, door=0.0):
    out = ""
    x0 = cx - gap * (n - 1) / 2
    for i in range(n):
        out += house(x0 + i * gap, y - (i % 2) * 40, s * (0.95 if i % 2 else 1.0), lit=1.0 if i < lit_n and i != empty_idx else 0.0,
                     empty=(i == empty_idx), door=door if i == empty_idx else 0.0, smoke_t=t + i if i % 3 == 0 and i != empty_idx else None)
    return out


def rain(t, seed=5, n=60, op=.35):
    return U.streaks(t, seed, n, 1500, op=op, length=120, angle=1.35, col="#cfe0f0")


# ---------------------------------------------------------------- shot
def main(t):
    name, t0, t1 = U.shot_at(SHOTS, t, DUR); lt = t - t0; L = t1 - t0
    hx, hy, hr = handheld(t, amp=10, seed=4, freq=1.3)
    post = dict(bloom=0.5, vignette=True, sat=1.05, bright=0.82)
    ui = ""
    ff = lambda s, n=16: dyn(U.fireflies(t, s, n, col="#ffe2a8", op=.6), d=0.6, blur=3.5)
    if name in ("peak", "peak_loop"):
        cam = dict(x=keys(lt, [(0, -180), (L, 120)]) + hx, y=keys(lt, [(0, -120), (L, -40)]) + hy, z=keys(lt, [(0, 0.05), (L, 0.32)]), roll=hr - 2)
        top = village_row(t, 7, 7, cx=1320, y=1350, s=0.2, gap=80)
        mound = ('<path d="M300,2600 C500,1900 800,1450 1050,1360 C1200,1310 1450,1300 1600,1370 C1850,1480 2100,1900 2300,2600 Z" fill="#2c3e4e"/>'
                 '<path d="M1050,1360 C1200,1310 1450,1300 1600,1370 C1850,1480 2100,1900 2300,2600" stroke="#f0b070" stroke-width="12" fill="none" opacity=".45"/>')
        layers = [SKY, FAR, dyn(mound + top, d=2.4, cw=2600, ch=2600), ROCKS_NEAR,
                  dyn(U.fog(t, y=1900, op=.35, col="#e8c8a8"), d=1.1), ff(3)]
        post["rays"] = (W * 0.72, 480, 0.25, (255, 226, 170)); post["bloom"] = 0.7
        if name == "peak":
            ui += U.kinetic("HANYA 7 KELUARGA", t, 0.0, y=420, size=96, col=GOLD, flicker=True)
    elif name == "houses7":
        lit_n = min(7, int(lt / 0.32) + 1)
        cam = dict(x=keys(lt, [(0, -120), (L, 120)]) + hx, y=keys(lt, [(0, 160), (L, 120)]) + hy, z=keys(lt, [(0, 0.2), (L, 0.32)]), roll=hr)
        layers = [SKY, FAR, ROCKS_MID, dyn(village_row(t, 7, lit_n, cx=1300, y=1880, s=0.36, gap=160), d=1.6, cw=2600, ch=2600),
                  dyn(U.fog(t, y=2000, op=.3, col="#e8c8a8"), d=1.0), ff(5)]
        ui += U.kinetic(str(lit_n), t, 2.4, y=430, size=200, col=GOLD, track=False)
    elif name == "eighth":
        k = ease(min(1, lt / 0.6))
        cam = dict(x=keys(lt, [(0, 120), (L, -40)]) + hx, y=keys(lt, [(0, 140), (L, 200)]) + hy, z=keys(lt, [(0, 0.2), (L, 0.5)]), roll=hr + 2)
        h8 = f'<g opacity="{.25 + .45*k:.2f}">' + house(800, 1950, 1.0, lit=0, empty=True) + '</g>'
        cross = (f'<g opacity="{max(0, min(1, (t-5.45)*3)):.2f}" stroke="#d8402e" stroke-width="40" stroke-linecap="round">'
                 '<line x1="520" y1="1380" x2="1080" y2="1980"/><line x1="1080" y1="1380" x2="520" y2="1980"/></g>')
        layers = [SKY_NIGHT, FAR, ROCKS_MID, dyn(h8 + cross, d=1.0, cw=1600, ch=2400), dyn(U.fog(t, y=2000, op=.35), d=0.9), ff(7, 8)]
        post["tint"] = (150, 30, 30, 0.08); post["sat"] = 0.9; post["bright"] = 0.95
        ui += U.kinetic("8 ?", t, 5.1, y=420, size=170, col=RED, flicker=True)
    elif name == "sign":
        cam = dict(x=keys(lt, [(0, -100), (L, 80)]) + hx, y=keys(lt, [(0, 120), (L, 40)]) + hy, z=keys(lt, [(0, 0.15), (L, 0.42)]), roll=hr - 3)
        layers = [SKY, FAR, ROCKS_MID, dyn(signpost(t) + lamp(1150, 2060, 1.4, t), d=1.0, cw=1600, ch=2400), dyn(U.fog(t, y=2050, op=.3, col="#e8c8a8"), d=0.9), ff(9)]
        post["bloom"] = 0.65
        ui += U.kinetic("PITU = 7", t, 7.9, y=420, size=110, col=GOLD)
    elif name == "map":
        prog = ease(min(1, lt / 1.0))
        cam = dict(x=keys(lt, [(0, 120), (L, -40)]) + hx * .6, y=keys(lt, [(0, -60), (L, 100)]) + hy * .6, z=keys(lt, [(0, 0.0), (L, 0.3)]), roll=hr - 3)
        layers = [static("desk", '<rect width="2000" height="2800" fill="#3a2a1c"/>' + U.glow(1000, 1300, 1000, "#ffcf7a", .45, "dg"), d=1.4, cw=2000, ch=2800),
                  dyn(java_map(t, prog), d=1.0, cw=1600, ch=2400), dyn(U.fog(t, y=1200, op=.10, col="#ffe2b0"), d=0.8)]
        ui += U.kinetic("YOGYAKARTA", t, 9.0, y=330, size=62, col=GOLD)
    elif name == "path_dusk":
        cam = dict(x=keys(lt, [(0, 200), (L, -160)]) + hx, y=keys(lt, [(0, -40), (L, 60)]) + hy, z=keys(lt, [(0, 0.0), (L, 0.35)]), roll=hr + 2)
        path = '<path d="M500,2400 C700,2100 900,1900 820,1700 C760,1560 880,1480 960,1420" stroke="#b89a70" stroke-width="90" fill="none" opacity=".7" stroke-linecap="round"/>'
        walker = villager(480 + lt * 70, 1420, 260, t, 0.7, facing=1, coat="#3a3a2a", walk=True, rim_k=0.9) + lamp(565 + lt * 70, 1270, 0.55, t)
        layers = [SKY, FAR, ROCKS_MID, dyn(walker, d=1.6, cw=1600, ch=2400), ROCKS_NEAR, dyn(U.fog(t, y=1700, op=.45, col="#e8c8a8"), d=1.3), ff(11)]
        post["rays"] = (W * 0.7, 520, 0.28, (255, 226, 170))
    elif name in ("tree", "tree_glow"):
        if name == "tree":
            cam = dict(x=keys(lt, [(0, -160), (L, 120)]) + hx, y=keys(lt, [(0, -200), (L, -60)]) + hy, z=keys(lt, [(0, 0.05), (L, 0.3)]), roll=hr - 1)
            layers = [SKY, FAR, ROCKS_MID, dyn(javanese_tree(800, 2050, 1.25, t, glow=.25 + .2 * ease(lt / L)), d=1.0, cw=1600, ch=2400),
                      dyn(U.fog(t, y=2050, op=.35, col="#e8c8a8"), d=0.9), ff(13, 22)]
            post["rays"] = (W * 0.65, 420, 0.25, (255, 226, 170)); post["bright"] = 0.95
            ui += U.kinetic("KINAH GADUNG WULUNG", t, 12.9, y=320, size=58, col=GOLD)
        else:
            k = ease(min(1, lt / 1.2))
            cam = dict(x=keys(lt, [(0, 40), (L, -30)]) + hx * .6, y=keys(lt, [(0, 260), (L, 200)]) + hy * .6, z=keys(lt, [(0, 0.45), (L, 0.68)]), roll=hr * .6)
            trunk = (javanese_tree(800, 2600, 2.2, t, glow=.5 + .4 * k)
                     + '<path d="M760,1700 C700,1500 720,1350 800,1250 C880,1350 900,1500 840,1700 Z" fill="#120c08"/>'
                     + keris(800, 1600, 1.1, k))
            layers = [SKY_NIGHT, dyn(trunk, d=1.0, cw=1600, ch=2400), ff(15, 26)]
            post["bloom"] = 0.9
    elif name == "keraton":
        cam = dict(x=keys(lt, [(0, -80), (L, 70)]) + hx, y=keys(lt, [(0, 100), (L, 60)]) + hy, z=keys(lt, [(0, 0.1), (L, 0.36)]), roll=hr)
        figs = villager(560, 1720, 360, t, 0.3, facing=1, coat="#2a2a3a", sash="#b08a48") + villager(1040, 1720, 360, t, 1.7, facing=-1, coat="#2a2a3a", sash="#b08a48")
        layers = [SKY, FAR, dyn(pendopo(t) + figs, d=1.0, cw=1600, ch=2400), dyn(U.fog(t, y=1900, op=.25, col="#e8c8a8"), d=0.9), ff(17)]
        post["bloom"] = 0.7
        ui += U.kinetic("KERATON YOGYAKARTA", t, 17.4, y=320, size=58, col=GOLD)
    elif name in ("scroll", "no_rule"):
        k = ease(min(1, lt / 0.9))
        blank = name == "no_rule"
        cam = dict(x=keys(lt, [(0, -80), (L, 80)]) + hx * .8, y=keys(lt, [(0, 60), (L, -40)]) + hy * .8, z=keys(lt, [(0, 0.08), (L, 0.32)]), roll=hr + 3)
        bg = (static("desk3", '<rect width="2000" height="2800" fill="#4a3424"/>' + U.glow(1000, 1300, 1000, "#ffcf7a", .4, "dg3"), d=1.4, cw=2000, ch=2800) if not blank
              else static("rockbg", '<rect width="2000" height="2800" fill="#2c3e4e"/>' + U.glow(1000, 1100, 900, "#f0b070", .35, "rb"), d=1.4, cw=2000, ch=2800))
        layers = [bg, dyn(scroll_svg(t, k, blank=blank, blow=1.0 if blank else 0.0), d=1.0, cw=1600, ch=2400)]
        if blank:
            layers.append(dyn(U.streaks(t, 51, 26, 900, op=.25, length=380), d=0.7, blur=2))
            ui += U.kinetic("0 ATURAN TERTULIS", t, 34.6, y=360, size=80, col=GOLD)
        layers.append(ff(19, 10))
    elif name == "climb":
        cam = dict(x=keys(lt, [(0, -120), (L, 180)]) + hx, y=keys(lt, [(0, 180), (L, 60)]) + hy, z=keys(lt, [(0, 0.2), (L, 0.42)]), roll=hr - 4)
        x = 600 + lt * 95; y = 2020 - lt * 70
        fig = villager(x, y, 420, t, 0.0, facing=1, coat="#4a3a2a", walk=True) + lamp(x + 120, y - 230, 0.8, t)
        path = '<path d="M0,2300 C400,2150 900,2000 1600,1820" stroke="#b89a70" stroke-width="140" fill="none" opacity=".55"/>'
        layers = [SKY, FAR, ROCKS_MID, dyn(path + fig, d=1.0, cw=1600, ch=2400), dyn(U.fog(t, y=2150, op=.3, col="#e8c8a8"), d=0.9), ff(21)]
        post["bloom"] = 0.65
    elif name == "settle":
        cam = dict(x=keys(lt, [(0, 100), (L, -100)]) + hx, y=keys(lt, [(0, 140), (L, 100)]) + hy, z=keys(lt, [(0, 0.15), (L, 0.4)]), roll=hr + 1)
        sc = house(900, 1950, 1.05, lit=1.0, smoke_t=t) + villager(560, 1990, 420, t, 0.5, facing=1, coat="#4a3a2a")
        layers = [SKY, FAR, ROCKS_MID, dyn(sc, d=1.0, cw=1600, ch=2400), dyn(U.fog(t, y=2050, op=.3, col="#e8c8a8"), d=0.9), ff(23)]
    elif name == "aerial7":
        cam = dict(x=hx * .5, y=hy * .5, z=keys(lt, [(0, 0.35), (L, 0.05)]), roll=keys(lt, [(0, -10), (L, 6)]))
        rnd = random.Random(4); roofs = '<rect width="1600" height="2400" fill="#33463a"/>' + "".join(
            f'<ellipse cx="{rnd.uniform(100,1500):.0f}" cy="{rnd.uniform(100,2300):.0f}" rx="{rnd.uniform(60,160):.0f}" ry="{rnd.uniform(50,120):.0f}" fill="#283a30"/>' for _ in range(40))
        for i in range(7):
            a = i / 7 * 2 * math.pi + 0.4; x, y = 800 + math.cos(a) * 420, 1200 + math.sin(a) * 520
            roofs += (U.glow(x, y, 200, "#ffcf7a", .45, f"ar{i}") + f'<rect x="{x-110:.0f}" y="{y-80:.0f}" width="220" height="160" fill="#7a3e2a" transform="rotate({i*23} {x:.0f} {y:.0f})"/>'
                      f'<line x1="{x-110:.0f}" y1="{y:.0f}" x2="{x+110:.0f}" y2="{y:.0f}" stroke="#3a1e14" stroke-width="10" transform="rotate({i*23} {x:.0f} {y:.0f})"/>')
        layers = [dyn(roofs, d=1.0, cw=1600, ch=2400), dyn(U.fog(t, y=900, op=.25, col="#e8d8c0"), d=0.7, cw=1600, ch=2400), ff(25, 20)]
        ui += U.kinetic("7", t, 24.9, y=420, size=200, col=GOLD, track=False)
    elif name == "villagers":
        cam = dict(x=keys(lt, [(0, -60), (L, 60)]) + hx, y=keys(lt, [(0, 220), (L, 260)]) + hy, z=keys(lt, [(0, 0.35), (L, 0.5)]), roll=hr)
        figs = villager(600, 2050, 560, t, 0.2, facing=1, coat="#4a3a2a") + villager(1000, 2060, 520, t, 1.4, facing=-1, coat="#5a4630", sash="#2e4a6a") + lamp(800, 1640, 1.1, t)
        layers = [SKY_NIGHT, FAR, ROCKS_MID, dyn(house(800, 1500, 0.8, lit=1.0) + figs, d=1.0, cw=1600, ch=2400), ff(27, 10)]
        post["bloom"] = 0.7
    elif name == "eighth_door":
        # HENING lalu bisik: rumah kedelapan gelap, pintu bergeming, kabut
        cam = dict(x=keys(lt, [(0, -40), (L, 30)]) + hx * .4, y=keys(lt, [(0, 160), (L, 200)]) + hy * .4, z=keys(lt, [(0, 0.2), (L, 0.5)]), roll=hr * .4)
        layers = [SKY_NIGHT, FAR, ROCKS_MID, dyn(house(800, 2000, 1.15, lit=0, empty=True, door=0.15), d=1.0, cw=1600, ch=2400),
                  dyn(U.fog(t, y=1950, op=.5, col="#b8c7dc", speed=25), d=0.9), ff(29, 6)]
        post["tint"] = (150, 30, 30, 0.10); post["sat"] = 0.85; post["bright"] = 0.98
    elif name == "lamp_out":
        k = 1.0 if t < LAMP_OUT else max(0.0, 1 - (t - LAMP_OUT) / 0.25)
        cam = dict(x=hx * .4 + keys(lt, [(0, 30), (L, -30)]), y=hy * .4, z=keys(lt, [(0, 0.3), (L, 0.5)]), roll=hr * .4)
        room = '<rect width="1600" height="2400" fill="#4a3a2c"/>' + "".join(f'<rect x="{i*120}" y="0" width="110" height="2400" fill="#5a4634" opacity=".6"/>' for i in range(14))
        win = '<rect x="980" y="700" width="380" height="460" fill="#4a6a8c"/><path d="M1170,700 V1160 M980,930 H1360" stroke="#2a1c10" stroke-width="20"/>'
        layers = [dyn(room + win + '<rect x="0" y="1700" width="1600" height="700" fill="#3a2a1c"/>' + lamp(760, 1380, 2.2, t, k), d=1.0, cw=1600, ch=2400), ff(31, 6)]
        post["bloom"] = 0.8; post["bright"] = 0.82 * (0.75 + 0.25 * k) + 0.1
        post["tint"] = (150, 30, 30, 0.08)
    elif name == "leaving":
        cam = dict(x=keys(lt, [(0, 160), (L, -160)]) + hx, y=keys(lt, [(0, 120), (L, 200)]) + hy, z=keys(lt, [(0, 0.2), (L, 0.42)]), roll=hr + 3)
        fam = ""
        for i, (ph, h, c) in enumerate(((0.0, 420, "#4a3a2a"), (1.6, 390, "#5a4630"), (3.1, 260, "#6a4e34"))):
            x = 1180 - lt * 90 - i * 220; y = 1900 + lt * 40 + i * 20
            fam += villager(x, y, h, t, ph, facing=-1, coat=c, walk=True) + (bundle(x + 30, y - h * 0.62, h / 400) if i < 2 else "")
        path = '<path d="M1600,1800 C1100,1900 600,2050 0,2250" stroke="#b89a70" stroke-width="150" fill="none" opacity=".55"/>'
        layers = [SKY, FAR, ROCKS_MID, dyn(path + fam, d=1.0, cw=1600, ch=2400), dyn(U.fog(t, y=2150, op=.3, col="#e8c8a8"), d=0.9), ff(33)]
        post["rays"] = (W * 0.25, 600, 0.25, (255, 220, 160))
        ui += U.kinetic("PINDAH", t, 31.1, y=360, size=80, col=GOLD)
    elif name == "sick":
        cam = dict(x=keys(lt, [(0, -80), (L, 60)]) + hx * 1.6, y=keys(lt, [(0, 0), (L, 40)]) + hy * 1.6, z=keys(lt, [(0, -0.05), (L, 0.1)]), roll=hr * 1.6 - 2 + 2.5 * math.sin(lt * 1.5))
        sc = house(760, 1900, 1.0, lit=0.45) + villager(1060, 1960, 380, t, 0.9, facing=-1, coat="#3a3a4a", rim_k=0.5)
        layers = [SKY_NIGHT, FAR, ROCKS_MID, dyn(sc, d=1.0, cw=1600, ch=2400), dyn(rain(t), d=0.8, blur=1.2), dyn(U.fog(t, y=2050, op=.3), d=0.9)]
        post["sat"] = 0.9
    elif name == "eight_houses":
        n_count = min(8, int(lt / 0.22) + 1)
        cam = dict(x=keys(lt, [(0, -120), (L, 120)]) + hx, y=keys(lt, [(0, 160), (L, 120)]) + hy, z=keys(lt, [(0, 0.22), (L, 0.32)]), roll=hr)
        layers = [SKY_NIGHT, FAR, ROCKS_MID, dyn(village_row(t, 8, 8, cx=1300, y=1880, s=0.33, gap=145, empty_idx=6), d=1.6, cw=2600, ch=2600),
                  dyn(U.fog(t, y=2000, op=.3), d=1.0), ff(35)]
        ui += U.kinetic(str(n_count), t, 36.8, y=430, size=200, col=GOLD if n_count < 8 else RED, track=False)
    elif name == "empty_house":
        door = ease(max(0.0, min(1.0, (t - DOOR) / 0.9))) * 0.35
        cam = dict(x=hx * .5 + keys(lt, [(0, 40), (L, -20)]), y=keys(lt, [(0, 120), (L, 260)]) + hy * .5, z=keys(lt, [(0, 0.2), (L, 0.62)]), roll=hr * .5)
        layers = [SKY_NIGHT, FAR, ROCKS_MID, dyn(house(800, 2050, 1.25, lit=0, empty=True, door=door), d=1.0, cw=1600, ch=2400),
                  dyn(U.fog(t, y=2000, op=.45, col="#b8c7dc", speed=30), d=0.9), ff(37, 6)]
        post["tint"] = (150, 30, 30, 0.14); post["sat"] = 0.85; post["bright"] = 1.0
    else:  # question — warga berdiri di atas batu memandang kampung bercahaya di bawah bulan
        cam = dict(x=keys(lt, [(0, 120), (L, -80)]) + hx, y=keys(lt, [(0, 40), (L, -100)]) + hy, z=keys(lt, [(0, 0.3), (L, 0.08)]), roll=hr)
        sc = village_row(t, 8, 8, cx=1100, y=1600, s=0.28, gap=120, empty_idx=6)
        fig = villager(760, 1690, 360, t, 0.4, facing=1, coat="#4a3a2a", rim_k=0.8)
        rock = '<path d="M440,1690 C460,1570 660,1530 880,1550 C1040,1560 1100,1630 1100,1690 Z" fill="#1c2a36"/><rect x="-400" y="1680" width="2400" height="900" fill="#1c2a36"/>'
        layers = [SKY_NIGHT, FAR, dyn(sc, d=2.0, cw=2200, ch=2600), dyn(rock + fig, d=1.0, cw=1600, ch=2400), dyn(U.fog(t, y=1950, op=.3), d=0.9), ff(39)]
        post["rays"] = (W * 0.3, 420, 0.3, (255, 226, 180))
    # gerak ekstra (target ukur_gerak ≥10): perlebar lintasan kamera, dolly tambahan, partikel debu/serbuk kabut melayang
    cam["x"] = cam["x"] * 2.0
    cam["z"] = cam.get("z", 0.0) + 0.18 * ease(lt / L)
    if name in BOOST:   # shot yang terukur paling tenang: ayunan kamera & roll tambahan
        cam["x"] += (0 if name == "question" else 150) * math.sin(lt * 1.7 + 0.5)
        cam["roll"] = cam.get("roll", 0.0) + 2.6 * math.sin(lt * 1.3)
        cam["z"] += 0.12 * ease(lt / L)
    layers = layers + [dyn(U.snow(t, 61, 95, 3.2, 150, op=.34, wind=1.5, col="#ffe6c0"), d=0.75, blur=1.0),
                       dyn(U.snow(t, 62, 26, 7, 260, op=.24, wind=1.8, col="#f3e2c8"), d=0.45, blur=5)]
    ui += U.subtitle(t, CUES) + U.watermark()
    return dict(shot=name, layers=layers, cam=cam, post=post, ui=ui, bg=(8, 12, 24))


if __name__ == "__main__":
    me = os.path.abspath(__file__)
    if sys.argv[1] == "still":
        os.makedirs("/home/claude/w25b", exist_ok=True)
        for a in sys.argv[2:]:
            P.still(main, float(a), f"/home/claude/w25b/k2_{float(a):05.1f}.png")
    elif sys.argv[1] == "render":
        P.render(me, "main", DUR, sys.argv[2], workers=2)
