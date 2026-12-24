"""The Unanswered 2026-12-24-2 — PONTIANAK: kota yang konon dinamai dari nama hantu (1771). 2.5D penuh 1080x1920 30fps, tanpa suara.
Mesin: bimo/tools/panggung.py · figur: tools/humanoid.py · aset bersama: tools/u25d.py.
Render:  python3 pontianak_25d.py render out.mp4      Still: python3 pontianak_25d.py still 3.0 7.5 ...
Timing = suara Neno ASLI (24 Des, atempo 1.15; /home/claude/work/2026-12-24-2/timeline.json)."""
import sys, math, random, os
sys.path.insert(0, "/home/claude/barangworthit-media/bimo/tools")
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/tools")
import panggung as P
from panggung import static, dyn, keys, handheld, shake, ease, W, H
import humanoid as Hm
import u25d as U

DUR = 49.5
SHOTS = [(0.00, "tree_night"), (2.15, "river_wide"), (4.12, "map"), (7.61, "boats"), (10.87, "boats_close"), (12.62, "jungle_pov"),
         (15.46, "boat_turn"), (17.93, "tree_close"), (20.55, "ghost"), (23.68, "ghost_far"), (25.63, "moon_tree"), (27.51, "cannon_load"),
         (29.20, "cannon_fire"), (31.76, "ball_arc"), (33.16, "palace"), (34.69, "scroll"), (36.74, "punti"), (38.71, "pirates"),
         (40.86, "karbit"), (43.06, "karbit_close"), (45.20, "question"), (47.02, "tree_loop")]
GOLD = "#ffcf7a"; RED = "#ff6a5a"
CUES = [(0.25, 1.43, "ADA KOTA DI INDONESIA"), (1.43, 2.76, "YANG KONON DINAMAI"), (2.76, 3.74, "DARI NAMA HANTU", RED),
        (4.12, 6.01, "PONTIANAK", GOLD), (6.01, 10.16, "BERDIRI 23 OKTOBER"), (10.16, 11.03, "PERTEMUAN SUNGAI"),
        (11.03, 12.24, "KAPUAS &amp; LANDAK"), (12.62, 13.37, "MENURUT LEGENDA…", GOLD), (13.37, 15.9, "ROMBONGAN SYARIF ABDURRAHMAN"),
        (15.9, 17.25, "MENYUSURI SUNGAI"), (17.25, 18.22, "DARI HUTAN TERDENGAR"), (18.22, 19.09, "TANGIS…"),
        (19.09, 20.12, "LALU TAWA PEREMPUAN", RED), (20.55, 21.67, "PONTIANAK.", "#dfe6ee"), (21.67, 23.3, "KUNTILANAK.", "#dfe6ee"),
        (23.68, 25.05, "KONON, ARWAH PEREMPUAN"), (25.05, 26.25, "YANG MENINGGAL SAAT HAMIL"), (26.25, 27.13, "ATAU MELAHIRKAN"),
        (27.51, 28.19, "SANG PENDIRI"), (28.19, 29.05, "MEMERINTAHKAN MERIAM"), (29.05, 30.4, "DITEMBAKKAN KE HUTAN"),
        (30.4, 31.38, "UNTUK MENGUSIR MEREKA"), (31.76, 33.26, "DI TEMPAT PELURU JATUH"), (33.26, 34.31, "KESULTANAN DIDIRIKAN", GOLD),
        (34.69, 36.45, "SEJARAWAN: VERSI LAIN"), (36.45, 38.05, "NAMA DARI POHON TINGGI…"), (38.05, 39.08, "ATAU 'HANTU' ITU"),
        (39.08, 40.48, "KIASAN PEROMPAK SUNGAI"), (40.86, 42.52, "SETIAP MALAM LEBARAN"), (42.52, 44.01, "MERIAM KARBIT MASIH BERDENTUM", GOLD),
        (44.01, 44.82, "DI TEPI KAPUAS"), (45.2, 46.96, "KAMU DI ROMBONGAN ITU…"), (46.96, 48.12, "IKUT MENEMBAK…"),
        (48.12, 49.2, "ATAU PUTAR BALIK?", GOLD)]
FIRE = [29.65, 30.78]             # meriam ditembakkan (kilat moncong + guncang)
KARBIT = [42.52, 43.21, 43.7, 44.36]  # dentuman meriam karbit
LAND = 32.59                       # peluru jatuh

# ---------------------------------------------------------------- lapisan statis
SKY = static("sky", U.sky(top="#143450", mid="#2f6474", bot="#7aa6a0", moon=(0.66, 0.26), stars=160, moon_r=110), d=6.0, cw=2400, ch=3200)
SKY_DUSK = static("skyd", U.sky(top="#1a2a44", mid="#6a4a4a", bot="#d9925a", moon=(0.3, 0.2), stars=40, moon_r=70, seed=8), d=6.0, cw=2400, ch=3200)


def treeline(cw, ch, seed, base, amp, col, n=26):
    rnd = random.Random(seed); out = [f'<rect x="0" y="{base}" width="{cw}" height="{ch-base}" fill="{col}"/>']
    for i in range(n):
        x = cw * i / (n - 1) + rnd.uniform(-40, 40); r = rnd.uniform(80, 190); y = base - rnd.uniform(0.2, 1) * amp
        out.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r:.0f}" ry="{r*1.2:.0f}" fill="{col}"/><rect x="{x-14:.0f}" y="{y:.0f}" width="28" height="{base-y+10:.0f}" fill="{col}"/>')
    return "".join(out)


def tall_trees(cw, ch, seed, col, n=7, base=2000):
    rnd = random.Random(seed); out = []
    for i in range(n):
        x = cw * (i + 0.5) / n + rnd.uniform(-80, 80); h = rnd.uniform(1100, 1500); w = rnd.uniform(28, 46)
        out.append(f'<path d="M{x-w:.0f},{base} L{x-w*0.5:.0f},{base-h:.0f} L{x+w*0.5:.0f},{base-h:.0f} L{x+w:.0f},{base} Z" fill="{col}"/>')
        for k in range(4):
            yy = base - h + k * 120; rr = rnd.uniform(110, 200)
            out.append(f'<ellipse cx="{x + rnd.uniform(-60,60):.0f}" cy="{yy:.0f}" rx="{rr:.0f}" ry="{rr*0.55:.0f}" fill="{col}"/>')
    return "".join(out)


def water(cw=2600, ch=2600, y0=1500, col1="#3e7a84", col2="#18404a", moonx=None):
    refl = ""
    if moonx:
        refl = "".join(f'<rect x="{moonx-160+((i*37)%120)}" y="{y0+30+i*38}" width="{200-i*6}" height="8" rx="4" fill="#ffe7b0" opacity="{0.55-i*0.02:.2f}"/>' for i in range(20))
    return (f'<defs><linearGradient id="wa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col1}"/><stop offset="1" stop-color="{col2}"/></linearGradient></defs>'
            f'<rect x="0" y="{y0}" width="{cw}" height="{ch-y0}" fill="url(#wa)"/>{refl}')


FAR_TREES = static("ft", treeline(2800, 2600, 3, 1480, 320, "#21515a"), d=3.2, cw=2800, ch=2600)
MID_TREES = static("mt", treeline(2600, 2600, 5, 1560, 420, "#163a42"), d=2.0, cw=2600, ch=2600)
WATER = static("water", water(moonx=1650), d=2.4, cw=2600, ch=2600)
TALL = static("tall", tall_trees(2400, 2600, 9, "#123038"), d=1.8, cw=2400, ch=2600)


def banyan(cx=800, base=2050, col="#0a1c22", s=1.0):
    rnd = random.Random(12)
    roots = "".join(f'<path d="M{cx+rnd.uniform(-420,420)*s:.0f},{base-1100*s:.0f} q{rnd.uniform(-30,30):.0f},{500*s:.0f} {rnd.uniform(-40,40):.0f},{1100*s:.0f}" stroke="{col}" stroke-width="{rnd.uniform(6,14):.0f}" fill="none"/>' for _ in range(26))
    canopy = "".join(f'<ellipse cx="{cx+rnd.uniform(-650,650)*s:.0f}" cy="{base-1250*s+rnd.uniform(-260,180)*s:.0f}" rx="{rnd.uniform(220,380)*s:.0f}" ry="{rnd.uniform(140,230)*s:.0f}" fill="{col}"/>' for _ in range(16))
    return (f'<path d="M{cx-150*s},{base} C{cx-110*s},{base-500*s} {cx-90*s},{base-900*s} {cx-260*s},{base-1150*s} L{cx+260*s},{base-1150*s} C{cx+90*s},{base-900*s} {cx+110*s},{base-500*s} {cx+150*s},{base} Z" fill="{col}"/>'
            + roots + canopy + f'<path d="M{cx-150*s},{base} C{cx-110*s},{base-500*s} {cx-90*s},{base-900*s} {cx-260*s},{base-1150*s}" stroke="#9fd0d0" stroke-width="5" fill="none" opacity=".35"/>')


BANYAN = static("banyan", banyan(), d=1.3, cw=1600, ch=2400)
BANK = static("bank", '<path d="M0,2000 C400,1950 900,2060 1600,1990 L1600,2400 L0,2400 Z" fill="#0b1a1e"/>', d=1.2, cw=1600, ch=2400)


# ---------------------------------------------------------------- aset dinamis
def ghost(x, y, h, t, op=0.85, face=1):
    """Sosok perempuan bergaun putih panjang, rambut hitam panjang menutupi wajah, melayang (tanpa kaki, tanpa wajah, tanpa darah)."""
    u = h / 7.5; bob = math.sin(t * 1.4) * u * 0.25; y = y + bob
    hem = "".join(f'L{x - 1.9*u + i*0.38*u:.1f},{y + math.sin(t*4 + i*1.3)*u*0.22:.1f} ' for i in range(11))
    hair = math.sin(t * 2.2) * u * 0.12
    return (U.glow(x, y - 3.5 * u, 4.5 * u, "#cfe6ea", 0.22 * op, "gh")
            + f'<g opacity="{op:.2f}">'
            f'<path d="M{x-0.75*u:.1f},{y-5.9*u:.1f} C{x-1.2*u:.1f},{y-4*u:.1f} {x-1.7*u:.1f},{y-2*u:.1f} {x-1.9*u:.1f},{y:.1f} {hem}'
            f'C{x+1.7*u:.1f},{y-2*u:.1f} {x+1.2*u:.1f},{y-4*u:.1f} {x+0.75*u:.1f},{y-5.9*u:.1f} Z" fill="#dfe8ea"/>'
            f'<path d="M{x-0.75*u:.1f},{y-5.9*u:.1f} C{x-1.2*u:.1f},{y-4*u:.1f} {x-1.7*u:.1f},{y-2*u:.1f} {x-1.9*u:.1f},{y:.1f}" stroke="#ffffff" stroke-width="{u*0.08:.1f}" fill="none" opacity=".6"/>'
            f'<path d="M{x-0.7*u:.1f},{y-5.8*u:.1f} L{x-0.95*u:.1f},{y-3.2*u:.1f}" stroke="#c6d3d6" stroke-width="{u*0.42:.1f}" stroke-linecap="round"/>'
            f'<path d="M{x+0.7*u:.1f},{y-5.8*u:.1f} L{x+0.95*u:.1f},{y-3.2*u:.1f}" stroke="#c6d3d6" stroke-width="{u*0.42:.1f}" stroke-linecap="round"/>'
            f'<ellipse cx="{x:.1f}" cy="{y-6.7*u:.1f}" rx="{u*0.55:.1f}" ry="{u*0.68:.1f}" fill="#0a0c10"/>'
            f'<path d="M{x-0.6*u:.1f},{y-7.1*u:.1f} C{x-1.0*u+hair*0.3:.1f},{y-5*u:.1f} {x-0.9*u+hair:.1f},{y-3.5*u:.1f} {x-0.5*u+hair*1.4:.1f},{y-2.6*u:.1f} '
            f'L{x+0.5*u+hair*1.4:.1f},{y-2.7*u:.1f} C{x+0.9*u+hair:.1f},{y-3.5*u:.1f} {x+1.0*u+hair*0.3:.1f},{y-5*u:.1f} {x+0.6*u:.1f},{y-7.1*u:.1f} Z" fill="#07080b"/>'
            f'</g>')


def torch(x, y, t, s=1.0, seed=0):
    f = 1 + 0.15 * math.sin(t * 17 + seed) + 0.1 * math.sin(t * 29 + seed * 2)
    return (U.glow(x, y - 30 * s, 240 * s * f, "#ffb04a", 0.55, f"tg{seed}")
            + f'<rect x="{x-5*s:.1f}" y="{y:.1f}" width="{10*s:.1f}" height="{120*s:.1f}" fill="#2a1a0e"/>'
            f'<path d="M{x-16*s:.1f},{y:.1f} Q{x-8*s:.1f},{y-60*s*f:.1f} {x+math.sin(t*9+seed)*8*s:.1f},{y-90*s*f:.1f} Q{x+10*s:.1f},{y-50*s*f:.1f} {x+16*s:.1f},{y:.1f} Z" fill="#ffb347"/>'
            f'<path d="M{x-7*s:.1f},{y:.1f} Q{x-3*s:.1f},{y-35*s*f:.1f} {x:.1f},{y-50*s*f:.1f} Q{x+4*s:.1f},{y-30*s*f:.1f} {x+7*s:.1f},{y:.1f} Z" fill="#fff0c0"/>')


def boat(x, y, s, t, crew=3, seed=0, turn=0.0, torches=True):
    rock = math.sin(t * 1.6 + seed) * 2.0
    out = [f'<g transform="translate({x:.1f},{y:.1f}) rotate({rock:.2f}) scale({s:.3f})">']
    for i in range(crew):
        fx = -260 + i * 220
        out.append(U.stander(fx, -30, 300, t, phase=i * 1.3 + seed, facing=1 if turn <= 0.5 else -1, coat=["#3a2a1e", "#2a3230", "#4a2c22"][i % 3], rim="#ffc070", rim_k=0.7, scarf="#8a6a2a"))
        if torches and i % 2 == 0:
            out.append(torch(fx + 70, -230, t, 1.0, seed=i + seed))
    out.append('<path d="M-480,-40 L480,-40 Q440,40 300,60 L-320,60 Q-460,40 -480,-40 Z" fill="#2a1a10"/>'
               '<path d="M-480,-40 L480,-40" stroke="#ffc070" stroke-width="6" opacity=".55"/>'
               f'<path d="M-300,40 L-560,{90+math.sin(t*3)*15:.0f}" stroke="#2a1a10" stroke-width="10"/>')
    out.append('</g>')
    out.append("".join(f'<ellipse cx="{x:.0f}" cy="{y+70*s+i*26*s:.0f}" rx="{(520+i*90+((t*80+i*40)%90))*s:.0f}" ry="{8*s:.0f}" fill="none" stroke="#9fd0d0" stroke-width="3" opacity="{0.35-i*0.07:.2f}"/>' for i in range(4)))
    return "".join(out)


def ripples(t, y0=1550, cw=2600, n=30, seed=3, op=0.35):
    rnd = random.Random(seed); out = []
    for i in range(n):
        x = (rnd.uniform(0, cw) - t * rnd.uniform(20, 60)) % cw; y = y0 + rnd.uniform(0, 900); w = rnd.uniform(60, 220)
        out.append(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x+w:.0f}" y2="{y:.0f}" stroke="#bfe0e0" stroke-width="3" opacity="{op*rnd.uniform(.3,1):.2f}"/>')
    return "".join(out)


def river_map(t, prog):
    k = ease(prog)
    return (f'<g transform="translate(800,1200) scale(0.78) translate(-800,-1200)">'
            f'<rect x="150" y="450" width="1300" height="1500" rx="30" fill="#b9a67a"/><rect x="150" y="450" width="1300" height="1500" rx="30" fill="none" stroke="#7a5a30" stroke-width="12"/>'
            f'<path d="M180,1500 C500,1460 700,1300 800,1200" stroke="#3f6e7a" stroke-width="{70*k+1:.0f}" fill="none" stroke-linecap="round"/>'
            f'<path d="M800,1200 C900,1000 1150,800 1420,700" stroke="#3f6e7a" stroke-width="{50*k+1:.0f}" fill="none" stroke-linecap="round"/>'
            f'<path d="M800,1200 C1000,1300 1200,1500 1420,1600" stroke="#3f6e7a" stroke-width="{60*k+1:.0f}" fill="none" stroke-linecap="round"/>'
            f'<circle cx="800" cy="1200" r="{30+8*math.sin(t*4):.0f}" fill="#8a1c14" opacity="{k:.2f}"/>'
            f'<text x="800" y="1120" text-anchor="middle" font-family="{U.FONT}" font-weight="900" font-size="72" fill="#3a2010" opacity="{k:.2f}">PONTIANAK</text>'
            f'<text x="1180" y="760" text-anchor="middle" font-family="{U.FONT}" font-weight="800" font-size="48" fill="#2a2a20" opacity="{k:.2f}" transform="rotate(-18 1180 760)">S. LANDAK</text>'
            f'<text x="420" y="1430" text-anchor="middle" font-family="{U.FONT}" font-weight="800" font-size="48" fill="#2a2a20" opacity="{k:.2f}" transform="rotate(-6 420 1430)">S. KAPUAS</text>'
            f'<text x="1180" y="1640" text-anchor="middle" font-family="{U.FONT}" font-weight="800" font-size="44" fill="#2a2a20" opacity="{k:.2f}" transform="rotate(20 1180 1640)">KAPUAS</text></g>')


def cannon(x, y, s, t, fire_t=None, flip=1):
    out = [f'<g transform="translate({x:.1f},{y:.1f}) scale({s*flip:.3f},{s:.3f})">',
           '<rect x="-220" y="-20" width="300" height="70" rx="12" fill="#3a2414"/><circle cx="-150" cy="60" r="55" fill="#2a1a10"/><circle cx="20" cy="60" r="55" fill="#2a1a10"/>',
           '<g transform="rotate(-14)"><rect x="-260" y="-80" width="520" height="90" rx="40" fill="#8a6a3a"/><rect x="230" y="-92" width="60" height="114" rx="14" fill="#6a4a24"/>'
           '<rect x="-260" y="-80" width="520" height="22" rx="10" fill="#e0b870" opacity=".55"/></g></g>']
    return "".join(out)


def muzzle(x, y, t, ft, s=1.0, seed=0):
    dt = t - ft
    if dt < 0 or dt > 2.5: return ""
    out = []
    if dt < 0.25:
        out.append(U.glow(x, y, 380 * s * (1 - dt * 2), "#fff0b0", 0.9, f"mz{seed}"))
    rnd = random.Random(seed)
    for i in range(16):
        a = rnd.uniform(-0.5, 0.5); v = rnd.uniform(250, 700)
        px = x + math.cos(a) * v * min(dt, 1.2) * s * 1.2; py = y + math.sin(a) * v * min(dt, 1.2) * s * 0.6 - dt * 60
        r = (60 + dt * 160) * s * rnd.uniform(.6, 1.2)
        out.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{r:.0f}" fill="#b9b2a6" opacity="{max(0, .55 - dt*0.22):.2f}"/>')
    return "".join(out)


def palace(t):
    win = lambda x, y: f'<rect x="{x}" y="{y}" width="46" height="60" fill="#ffd28a" opacity="{0.85+0.1*math.sin(t*5+x)}"/>'
    return ('<g>'
            # Istana (kayu, panggung, atap limas) kiri
            '<rect x="180" y="1500" width="620" height="260" fill="#3a2a1a"/><path d="M140,1510 L490,1300 L840,1510 Z" fill="#241810"/>'
            + "".join(win(230 + i * 110, 1580) for i in range(5)) +
            '<rect x="180" y="1760" width="620" height="40" fill="#1a120a"/>' + "".join(f'<rect x="{200+i*100}" y="1800" width="18" height="120" fill="#1a120a"/>' for i in range(7))
            # Masjid atap tumpang kanan
            + '<rect x="980" y="1560" width="420" height="240" fill="#2e2418"/>'
            '<path d="M940,1570 L1190,1470 L1440,1570 Z" fill="#1e160e"/><path d="M1010,1480 L1190,1400 L1370,1480 Z" fill="#1e160e"/><path d="M1080,1405 L1190,1340 L1300,1405 Z" fill="#1e160e"/>'
            '<rect x="1180" y="1300" width="20" height="45" fill="#1e160e"/>'
            + "".join(win(1010 + i * 90, 1640) for i in range(4)) + '</g>')


def scroll(t):
    lines = "".join(f'<rect x="{430+((i*53)%60)}" y="{820+i*70}" width="{640-((i*97)%200)}" height="14" rx="7" fill="#4a3018" opacity=".55"/>' for i in range(12))
    return (U.glow(800, 1150, 800, "#ffcf7a", 0.5, "sg")
            + '<rect x="360" y="700" width="880" height="1000" fill="#d8c08a"/><rect x="330" y="660" width="940" height="60" rx="30" fill="#8a6a3a"/><rect x="330" y="1680" width="940" height="60" rx="30" fill="#8a6a3a"/>'
            + lines + f'<text x="800" y="1600" text-anchor="middle" font-family="DejaVu Serif" font-weight="700" font-size="64" fill="#5a2010" opacity=".75">pohon tinggi · pintu anak</text>')


def pirate_boat(x, y, s, t, seed=0):
    out = [f'<g transform="translate({x:.1f},{y:.1f}) rotate({math.sin(t*1.3+seed)*2:.2f}) scale({s:.3f})">']
    for i in range(3):
        out.append(U.stander(-220 + i * 200, -30, 300, t, phase=i + seed, facing=-1, coat="#0a0d10", rim="#ff9a50", rim_k=0.55, scarf="#5a1a14"))
    out.append(torch(150, -230, t, 1.0, seed=seed + 5))
    out.append('<path d="M-450,-40 L450,-40 Q410,40 280,60 L-300,60 Q-430,40 -450,-40 Z" fill="#120c08"/>'
               '<path d="M-20,-40 L-20,-640" stroke="#120c08" stroke-width="16"/><path d="M-10,-620 Q260,-420 -10,-140 Z" fill="#2a1a14"/></g>')
    return "".join(out)


KARBIT_X = [(330, 1760), (800, 1735), (1270, 1710)]


def karbit_bank(t, lt):
    """Tepi Kapuas: meriam karbit (batang kayu besar berikat rotan) mengarah ke sungai, warga berdiri di antaranya."""
    out = ['<path d="M0,1780 L1600,1740 L1600,2400 L0,2400 Z" fill="#1c1610"/>']
    for i, (x, y) in enumerate(KARBIT_X):
        out.append(f'<g transform="translate({x},{y}) rotate(-22)"><rect x="-210" y="-48" width="420" height="96" rx="44" fill="#6a4624"/>'
                   + "".join(f'<rect x="{-190+k*72}" y="-50" width="14" height="100" fill="#2a1a0c"/>' for k in range(6))
                   + '<ellipse cx="205" cy="0" rx="16" ry="44" fill="#120c06"/></g>'
                   + f'<rect x="{x-60}" y="{y+30}" width="20" height="90" fill="#2a1a0c"/><rect x="{x+60}" y="{y+20}" width="20" height="90" fill="#2a1a0c"/>')
    for i in range(6):
        out.append(U.stander(120 + i * 270 + (60 if i % 2 else 0), 2000, 220, t, phase=i * 0.9, facing=1 if i % 2 else -1, coat=["#2a2228", "#3a2a1e", "#22303a"][i % 3], rim="#ffb060", rim_k=0.7, scarf="#8a2a1a"))
    return "".join(out)


# ---------------------------------------------------------------- shot
def main(t):
    name, t0, t1 = U.shot_at(SHOTS, t, DUR); lt = t - t0; L = t1 - t0
    hx, hy, hr = handheld(t, amp=7, seed=2)
    post = dict(bloom=0.5, vignette=True, sat=1.05, bright=1.18)
    ui = ""
    ff = lambda s, n=24: dyn(U.fireflies(t, s, n), d=0.9, cw=1600, ch=2400, blur=1.2)
    fog = lambda y=1700, op=.3: dyn(U.fog(t, y=y, op=op, col="#a8c8c8", speed=50), d=1.4, cw=2600, ch=2600)
    if name in ("tree_night", "tree_loop"):
        cam = dict(x=keys(lt, [(0, -160), (L, 120)]) + hx, y=keys(lt, [(0, 0), (L, 120)]) + hy, z=keys(lt, [(0, 0.05), (L, 0.4)]), roll=hr - 2)
        layers = [SKY, FAR_TREES, WATER, BANYAN, dyn(ghost(980, 1880, 380, t, op=0.55), d=1.3, cw=1600, ch=2400, blur=1.5), BANK,
                  fog(1900, .35), ff(1), dyn(U.fireflies(t, 2, 8), d=0.5, blur=5)]
        post["rays"] = (W * 0.7, 380, 0.3, (255, 226, 170))
        if name == "tree_night":
            ui += U.kinetic("KOTA BERNAMA HANTU?", t, 0.0, y=400, size=70, col=GOLD, flicker=True)
    elif name == "river_wide":
        cam = dict(x=keys(lt, [(0, 260), (L, -160)]) + hx, y=keys(lt, [(0, -200), (L, -80)]) + hy, z=keys(lt, [(0, 0.1), (L, 0.3)]), roll=hr + 2)
        layers = [SKY, FAR_TREES, WATER, dyn(ripples(t), d=2.4, cw=2600, ch=2600), MID_TREES, TALL, fog(1650, .35), ff(3, 30)]
        post["rays"] = (W * 0.7, 380, 0.25, (255, 226, 170))
    elif name == "map":
        cam = dict(x=keys(lt, [(0, 120), (L, -100)]) + hx * .5, y=keys(lt, [(0, 100), (L, -40)]) + hy * .5, z=keys(lt, [(0, 0.0), (L, 0.18)]), roll=hr + 3)
        layers = [static("desk", '<rect width="2000" height="2800" fill="#2e2218"/>' + U.glow(1000, 1300, 1000, "#ffcf7a", .45, "dg"), d=1.4, cw=2000, ch=2800),
                  dyn(river_map(t, min(1, lt / 1.6)), d=1.0, cw=1600, ch=2400), dyn(U.fireflies(t, 4, 14, col="#ffe2a8", op=.5), d=0.7, blur=3)]
        ui += U.kinetic("KALIMANTAN BARAT", t, 4.49, y=300, size=58, col=GOLD)
    elif name in ("boats", "boats_close", "boat_turn"):
        close = name != "boats"
        cam = dict(x=keys(lt, [(0, -220), (L, 160)]) + hx, y=keys(lt, [(0, 80 if close else -100), (L, 140 if close else -40)]) + hy,
                   z=keys(lt, [(0, 0.3 if close else 0.05), (L, 0.5 if close else 0.25)]), roll=hr)
        bx = 700 + lt * (40 if close else 70)
        layers = [SKY, FAR_TREES, WATER, dyn(ripples(t, y0=1600), d=2.4, cw=2600, ch=2600), MID_TREES]
        if not close:
            layers.append(dyn(boat(1700 + lt * 60, 1720, 0.45, t, crew=3, seed=5), d=2.0, cw=2600, ch=2600))
        layers += [dyn(boat(bx, 1900 if close else 1820, 1.25 if close else 0.85, t, crew=3, seed=1, turn=1.0 if name == "boat_turn" else 0.0), d=1.0, cw=1600, ch=2400),
                   fog(1800, .28), ff(5, 20)]
        post["bloom"] = 0.7
        if name == "boats":
            ui += U.kinetic("1771", t, 8.19, y=330, size=120, col=GOLD)
    elif name == "jungle_pov":
        cam = dict(x=keys(lt, [(0, -300), (L, 220)]) + hx * 1.3, y=keys(lt, [(0, 0), (L, -60)]) + hy * 1.3, z=keys(lt, [(0, 0.15), (L, 0.45)]), roll=hr * 1.5)
        layers = [SKY, FAR_TREES, MID_TREES, TALL, WATER, dyn(ripples(t, y0=1700), d=2.4, cw=2600, ch=2600),
                  fog(1600, .45), dyn(torch(1250, 2050, t, 2.2, seed=3), d=0.6, cw=1600, ch=2400, blur=2.5), ff(6, 18)]
        post["bloom"] = 0.7
    elif name == "tree_close":
        cam = dict(x=keys(lt, [(0, 100), (L, -40)]) + hx, y=keys(lt, [(0, -200), (L, -120)]) + hy, z=keys(lt, [(0, 0.3), (L, 0.6)]), roll=hr - 3)
        op = 0.0 if lt < 0.3 else min(0.75, (lt - 0.3) * 0.8)
        layers = [SKY, FAR_TREES, BANYAN, dyn(ghost(700, 1500, 300, t, op=op), d=1.3, cw=1600, ch=2400, blur=2.5), fog(1500, .45), ff(7, 10)]
        post["sat"] = 0.9
    elif name == "ghost":
        cam = dict(x=hx * .6, y=hy * .6 + keys(lt, [(0, -60), (L, -100)]), z=keys(lt, [(0, 0.25), (L, 0.45)]), roll=hr * .5)
        layers = [SKY, FAR_TREES, BANYAN, fog(1800, .5), dyn(ghost(800, 1470, 500, t, op=0.92), d=1.0, cw=1600, ch=2400),
                  dyn(U.fog(t, y=2050, op=.55, col="#cfe0e0", speed=30, gid="g2"), d=0.8, cw=2600, ch=2600)]
        post["tint"] = (150, 30, 30, 0.10); post["sat"] = 0.85
        if lt < 0.12: post["flash"] = 0.3
    elif name == "ghost_far":
        cam = dict(x=keys(lt, [(0, 140), (L, -140)]) + hx, y=keys(lt, [(0, -80), (L, 0)]) + hy, z=keys(lt, [(0, 0.2), (L, 0.05)]), roll=hr + 2)
        op = max(0.0, 0.8 - lt * 0.35)
        layers = [SKY, FAR_TREES, MID_TREES, TALL, dyn(ghost(900 + lt * 30, 1780, 300, t, op=op), d=1.5, cw=1600, ch=2400, blur=1.2),
                  fog(1750, .45), ff(8, 22), dyn('<path d="M0,2400 L0,1700 Q300,1900 200,2400 Z M1600,2400 L1600,1650 Q1300,1950 1400,2400 Z" fill="#06100f"/>', d=0.55, cw=1600, ch=2400, blur=3)]
    elif name == "moon_tree":
        cam = dict(x=keys(lt, [(0, -100), (L, 140)]) + hx, y=keys(lt, [(0, -400), (L, -150)]) + hy, z=keys(lt, [(0, 0.0), (L, 0.3)]), roll=hr)
        layers = [SKY, FAR_TREES, WATER, BANYAN, BANK, fog(1900, .4), ff(9, 30)]
        post["rays"] = (W * 0.7, 380, 0.35, (255, 226, 170))
    elif name in ("cannon_load", "cannon_fire"):
        sx = sy = sr = 0.0
        for ft in FIRE:
            a, b, c = shake(t, ft, dur=0.6, amp=34); sx += a; sy += b; sr += c
        cam = dict(x=keys(lt, [(0, -60), (L, 80)]) + hx + sx, y=keys(lt, [(0, 120), (L, 60)]) + hy + sy, z=keys(lt, [(0, 0.15 if name == "cannon_load" else 0.25), (L, 0.4)]), roll=hr + sr)
        men = (U.stander(400, 1900, 320, t, phase=0.3, facing=1, coat="#3a2a1e", rim="#ffc070", rim_k=0.8, scarf="#7a1c14")
               + U.stander(1130, 1910, 330, t, phase=1.1, facing=-1, coat="#2a3230", rim="#ffc070", rim_k=0.8, scarf="#8a6a2a"))
        mz = "".join(muzzle(890, 1740, t, ft, 0.9, seed=i) for i, ft in enumerate(FIRE))
        layers = [SKY, FAR_TREES, MID_TREES, BANK, dyn(cannon(700, 1850, 0.7, t) + men + torch(520, 1660, t, 1.1, seed=2), d=1.0, cw=1600, ch=2400),
                  dyn(mz, d=1.0, cw=1600, ch=2400, blur=2), fog(1900, .3), ff(10, 12)]
        post["bloom"] = 0.8
        for ft in FIRE:
            if 0 <= t - ft < 0.15: post["flash"] = 0.4 * (1 - (t - ft) / 0.15)
    elif name == "ball_arc":
        k = min(1.0, lt / (LAND - 31.758))
        bx = 300 + 1000 * k; by = 900 - math.sin(k * math.pi) * 420 + k * 700
        sx, sy, sr = shake(t, LAND, dur=0.5, amp=24)
        cam = dict(x=keys(lt, [(0, -150), (L, 150)]) + hx + sx, y=keys(lt, [(0, -250), (L, -100)]) + hy + sy, z=keys(lt, [(0, 0.05), (L, 0.2)]), roll=hr + sr)
        ball = (f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="26" fill="#1a1410"/><path d="M{bx:.0f},{by:.0f} L{bx-160:.0f},{by+40-k*120:.0f}" stroke="#ffd28a" stroke-width="8" opacity=".5"/>' if t < LAND else "")
        dust = muzzle(1300, 1600, t, LAND, 1.4, seed=9)
        layers = [SKY, FAR_TREES, MID_TREES, TALL, dyn(ball + dust, d=1.0, cw=1600, ch=2400, blur=1.0), fog(1700, .35)]
    elif name == "palace":
        cam = dict(x=keys(lt, [(0, -120), (L, 120)]) + hx, y=keys(lt, [(0, 60), (L, 0)]) + hy, z=keys(lt, [(0, 0.1), (L, 0.32)]), roll=hr - 1)
        layers = [SKY_DUSK, static("ftd", treeline(2800, 2600, 3, 1480, 320, "#2a2a30"), d=3.2, cw=2800, ch=2600),
                  static("wd", water(y0=1820, col1="#8a6a5a", col2="#2a2a34", moonx=None), d=1.0, cw=1600, ch=2400),
                  dyn(palace(t), d=1.0, cw=1600, ch=2400), dyn(ripples(t, y0=1850, cw=1600, n=20, op=.3), d=1.0, cw=1600, ch=2400), ff(11, 14)]
        post["rays"] = (W * 0.3, 360, 0.3, (255, 210, 150))
        ui += U.kinetic("KESULTANAN PONTIANAK", t, 33.26, y=330, size=62, col=GOLD)
    elif name == "scroll":
        cam = dict(x=keys(lt, [(0, 100), (L, -100)]) + hx * .7, y=keys(lt, [(0, 120), (L, -80)]) + hy * .7, z=keys(lt, [(0, 0.05), (L, 0.3)]), roll=hr + 4)
        layers = [static("desk2", '<rect width="2000" height="2800" fill="#2a1e14"/>', d=1.4, cw=2000, ch=2800),
                  dyn(scroll(t), d=1.0, cw=1600, ch=2400), dyn(torch(1380, 1900, t, 1.8, seed=4), d=0.75, cw=1600, ch=2400, blur=2),
                  dyn(U.fireflies(t, 12, 16, col="#ffe2a8", op=.5), d=0.7, blur=3)]
        ui += U.kinetic("VERSI SEJARAWAN", t, 34.89, y=330, size=62, col=GOLD)
    elif name == "punti":
        cam = dict(x=keys(lt, [(0, -200), (L, 200)]) + hx, y=keys(lt, [(0, -450), (L, -150)]) + hy, z=keys(lt, [(0, 0.0), (L, 0.25)]), roll=hr - 2)
        layers = [SKY, FAR_TREES, TALL, static("tall2", tall_trees(1800, 2400, 21, "#081a1e", n=4, base=2300), d=1.1, cw=1800, ch=2400), fog(1700, .4), ff(13, 26)]
        post["rays"] = (W * 0.7, 360, 0.3, (255, 226, 170))
    elif name == "pirates":
        cam = dict(x=keys(lt, [(0, 200), (L, -160)]) + hx, y=keys(lt, [(0, 40), (L, 100)]) + hy, z=keys(lt, [(0, 0.15), (L, 0.4)]), roll=hr + 2)
        layers = [SKY, FAR_TREES, WATER, dyn(ripples(t, y0=1600), d=2.4, cw=2600, ch=2600), MID_TREES,
                  dyn(pirate_boat(1100 - lt * 90, 1880, 1.0, t, seed=3), d=1.0, cw=1600, ch=2400), fog(1850, .4), ff(14, 10)]
        post["sat"] = 0.9; post["tint"] = (150, 30, 30, 0.08)
    elif name in ("karbit", "karbit_close"):
        sx = sy = sr = 0.0
        for ft in KARBIT:
            a, b, c = shake(t, ft, dur=0.5, amp=26); sx += a; sy += b; sr += c
        close = name == "karbit_close"
        cam = dict(x=keys(lt, [(0, -180), (L, 160)]) + hx + sx, y=keys(lt, [(0, 120 if close else 0), (L, 160 if close else 60)]) + hy + sy,
                   z=keys(lt, [(0, 0.3 if close else 0.0), (L, 0.45 if close else 0.2)]), roll=hr + sr)
        mz = "".join(muzzle(KARBIT_X[i % 3][0] + 190, KARBIT_X[i % 3][1] - 80, t, ft, 1.1, seed=20 + i) for i, ft in enumerate(KARBIT))
        layers = [SKY, FAR_TREES, WATER, dyn(ripples(t, y0=1550), d=2.4, cw=2600, ch=2600), dyn(karbit_bank(t, lt), d=1.0, cw=1600, ch=2400),
                  dyn(mz, d=1.0, cw=1600, ch=2400, blur=2), dyn(U.fireflies(t, 15, 30, col="#ffb060"), d=0.8, blur=1.5)]
        post["bloom"] = 0.8
        for ft in KARBIT:
            if 0 <= t - ft < 0.18: post["flash"] = 0.5 * (1 - (t - ft) / 0.18)
        if not close:
            ui += U.kinetic("MERIAM KARBIT · TEPI KAPUAS", t, 41.07, y=330, size=54, col=GOLD)
    else:  # question — perahu berobor menghadap hutan; sosok putih samar di kejauhan
        cam = dict(x=keys(lt, [(0, 120), (L, -100)]) + hx, y=keys(lt, [(0, -40), (L, 60)]) + hy, z=keys(lt, [(0, 0.1), (L, 0.32)]), roll=hr)
        layers = [SKY, FAR_TREES, WATER, dyn(ripples(t, y0=1600), d=2.4, cw=2600, ch=2600), MID_TREES,
                  dyn(ghost(1500, 1560, 220, t, op=0.45), d=2.0, cw=2600, ch=2600, blur=2),
                  dyn(boat(700, 1880, 0.95, t, crew=3, seed=2, turn=0.0), d=1.0, cw=1600, ch=2400), fog(1800, .35), ff(16, 20)]
        post["bloom"] = 0.7
    ui += U.subtitle(t, CUES) + U.watermark()
    return dict(shot=name, layers=layers, cam=cam, post=post, ui=ui, bg=(8, 14, 18))


if __name__ == "__main__":
    me = os.path.abspath(__file__)
    if sys.argv[1] == "still":
        for a in sys.argv[2:]:
            P.still(main, float(a), f"/home/claude/work24/s2_{float(a):05.1f}.png")
    elif sys.argv[1] == "render":
        P.render(me, "main", DUR, sys.argv[2], workers=2)
