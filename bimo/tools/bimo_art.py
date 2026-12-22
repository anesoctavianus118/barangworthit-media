"""Aset visual seri BIMO (2D vektor, palet cerah). Dipakai bersama tools/cerita.py.
bed, phone_small, notif, confetti, monster (tagihan), COIN, poof, bank_app, tumbleweed,
low_table, noodle_cup, space, rocket_bimo."""
import math, random
from cerita import W, H, STAGE_Y, FLOOR_Y, ease_out, ease_back, ease_io, prog, lerp, at, pop_scale, esc, person

INK = "#0a0a12"

def bed(x, y):
    """Kasur kos: rangka kayu, kasur, bantal, selimut. (x, y) = pojok kiri bawah kaki kasur."""
    return (f'<rect x="{x}" y="{y-120}" width="760" height="120" rx="14" fill="#7a4a2e" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="{x-14}" y="{y-260}" width="40" height="270" rx="10" fill="#6a3f26" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="{x+10}" y="{y-190}" width="740" height="90" rx="30" fill="#f3efe6" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="{x+34}" y="{y-238}" width="170" height="70" rx="30" fill="#ffffff" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M{x+330} {y-196} Q{x+560} {y-230} {x+750} {y-180} L{x+750} {y-100} L{x+330} {y-100} Z" fill="#ff7aa8" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M{x+380} {y-170} l40 30 M{x+470} {y-180} l40 30 M{x+560} {y-178} l40 30 M{x+650} {y-170} l40 30" stroke="#fff" stroke-width="6" opacity=".6"/>')

def phone_small(x, y, rot=0):
    return at(x, y, 1.0, f'<rect x="-34" y="-58" width="68" height="116" rx="12" fill="{INK}"/><rect x="-27" y="-48" width="54" height="92" rx="6" fill="#58a6ff"/>', rot)

def notif(x, y, t, start, head, body, col, end=None):
    """Kartu notifikasi HP yang meluncur turun."""
    if t < start or (end and t > end + 0.3): return ""
    k = ease_back(prog(t, start, 0.35))
    op = 1 - (prog(t, end, 0.3) if end else 0)
    yy = y - 80 * (1 - k)
    return (f'<g opacity="{op:.3f}" transform="translate({x},{yy:.1f}) scale({0.6 + 0.4 * k:.3f})">'
            f'<rect x="-330" y="-80" width="660" height="160" rx="34" fill="#ffffff" stroke="{INK}" stroke-width="8"/>'
            f'<rect x="-300" y="-50" width="100" height="100" rx="24" fill="{col}"/>'
            f'<text x="-250" y="22" text-anchor="middle" font-family="Anton" font-size="62" fill="#fff">Rp</text>'
            f'<text x="-176" y="-10" font-family="Inter" font-weight="800" font-size="34" fill="#5b6275">{esc(head)}</text>'
            f'<text x="-176" y="44" font-family="Inter" font-weight="900" font-size="{44 if len(body) < 16 else 34}" fill="{INK}">{esc(body)}</text></g>')

def confetti(t, start):
    if t < start: return ""
    r = random.Random(7); out = []
    for i in range(46):
        x0 = r.uniform(40, 1040); spd = r.uniform(380, 640); ph = r.uniform(0, 6.28)
        y = -40 + (t - start) * spd - r.uniform(0, 500)
        if -60 < y < H:
            x = x0 + 40 * math.sin(t * 3 + ph)
            col = r.choice(["#ffd34d", "#3fbf5a", "#ff6b9a", "#5cc8ff", "#ffffff"])
            if i % 3 == 0:  # uang kertas
                out.append(f'<g transform="translate({x:.1f},{y:.1f}) rotate({(t*200+i*37)%360:.1f})"><rect x="-34" y="-17" width="68" height="34" rx="4" fill="#8fd18f" stroke="#2f8a3a" stroke-width="4"/><circle r="8" fill="#2f8a3a"/></g>')
            else:
                out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="16" height="26" fill="{col}" transform="rotate({(t*300+i*53)%360:.1f} {x:.1f} {y:.1f})"/>')
    return "".join(out)

def monster(x, y, t, start, label, col, size=1.0, munch=False, drop=False, drop_dur=0.35):
    """Monster tagihan: kertas tagihan bermata galak, bergigi, bertangan."""
    if t < start: return ""
    if drop:
        k = prog(t, start, drop_dur); yy = lerp(-400, y, k * k); sc = size
    else:
        yy = y; sc = ease_back(prog(t, start, 0.4)) * size
    wob = 4 * math.sin(t * 7 + x)
    bounce = 8 * math.sin(t * 9 + y)
    mouth = 20 + (26 * abs(math.sin(t * 22)) if munch else 6 * abs(math.sin(t * 6)))
    lab_fs = min(34, int(250 / (0.66 * len(label))))
    lw = max(140, int(len(label) * lab_fs * 0.66) + 26)
    body = (f'<path d="M-95 -120 L65 -120 L95 -90 L95 110 Q70 92 48 112 Q24 92 0 112 Q-24 92 -48 112 Q-70 92 -95 110 Z" fill="{col}" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="M65 -120 L65 -90 L95 -90" fill="#fff" stroke="{INK}" stroke-width="6" opacity=".7"/>'
            f'<rect x="{-lw/2:.0f}" y="-104" width="{lw}" height="40" rx="8" fill="#fff" stroke="{INK}" stroke-width="5"/>'
            f'<text x="0" y="-74" text-anchor="middle" font-family="Inter" font-weight="900" font-size="{lab_fs}" fill="{INK}">{esc(label)}</text>'
            f'<line x1="-60" y1="-48" x2="-18" y2="-30" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
            f'<line x1="60" y1="-48" x2="18" y2="-30" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
            f'<circle cx="-36" cy="-14" r="15" fill="#fff" stroke="{INK}" stroke-width="5"/><circle cx="-33" cy="-12" r="6" fill="{INK}"/>'
            f'<circle cx="36" cy="-14" r="15" fill="#fff" stroke="{INK}" stroke-width="5"/><circle cx="33" cy="-12" r="6" fill="{INK}"/>'
            f'<rect x="-46" y="16" width="92" height="{mouth:.1f}" rx="10" fill="#5a1020" stroke="{INK}" stroke-width="6"/>'
            + "".join(f'<path d="M{-40+i*16} 16 l8 14 l8 -14 Z" fill="#fff"/>' for i in range(5)) +
            f'<path d="M-95 10 q-50 -10 -60 -50" stroke="{INK}" stroke-width="10" fill="none" stroke-linecap="round"/>'
            f'<path d="M95 10 q50 -10 60 -50" stroke="{INK}" stroke-width="10" fill="none" stroke-linecap="round"/>'
            f'<text x="0" y="90" text-anchor="middle" font-family="Anton" font-size="30" fill="{INK}" opacity=".55">Rp Rp Rp</text>')
    return at(x, yy + bounce, sc, body, wob)

COIN = (f'<circle r="26" fill="#ffcf3f" stroke="#b8860b" stroke-width="6"/>'
        f'<text x="0" y="10" text-anchor="middle" font-family="Anton" font-size="26" fill="#9a6b00">Rp</text>')

def poof(x, y, t, start, size=1.0):
    k = prog(t, start, 0.5)
    if k <= 0 or k >= 1: return ""
    out = []
    for i in range(8):
        a = i * math.pi / 4
        d = 40 + 120 * ease_out(k)
        out.append(f'<circle cx="{x + d*math.cos(a)*size:.1f}" cy="{y + d*math.sin(a)*size:.1f}" r="{(46 - 30*k)*size:.1f}" fill="#e9ecf7" opacity="{1-k:.2f}"/>')
    return "".join(out)

def bank_app(x, y, t, start, size=1.0):
    """Layar m-banking besar: saldo hampir habis."""
    if t < start: return ""
    k = ease_back(prog(t, start, 0.4)) * size
    shake = 6 * math.sin(t * 40) * (1 - prog(t, start + 0.4, 0.6))
    return (f'<g transform="translate({x + shake:.1f},{y}) scale({k:.3f})">'
            f'<rect x="-210" y="-330" width="420" height="660" rx="48" fill="{INK}"/>'
            f'<rect x="-188" y="-300" width="376" height="600" rx="30" fill="#f4f6fb"/>'
            f'<rect x="-188" y="-300" width="376" height="120" rx="30" fill="#1f5eff"/>'
            f'<text x="0" y="-226" text-anchor="middle" font-family="Inter" font-weight="900" font-size="38" fill="#fff">m-Banking</text>'
            f'<text x="0" y="-110" text-anchor="middle" font-family="Inter" font-weight="700" font-size="32" fill="#5b6275">Saldo kamu</text>'
            f'<text x="0" y="-30" text-anchor="middle" font-family="Anton" font-size="92" fill="#e5484d">Rp12.500</text>'
            f'<text x="0" y="40" text-anchor="middle" font-family="Inter" font-weight="700" font-size="26" fill="#8a91a3">dari Rp4.500.000</text>'
            f'<rect x="-150" y="90" width="300" height="70" rx="35" fill="#d7dbe6"/>'
            f'<text x="0" y="137" text-anchor="middle" font-family="Inter" font-weight="800" font-size="30" fill="#8a91a3">Transfer</text>'
            f'<text x="0" y="230" text-anchor="middle" font-family="Inter" font-weight="800" font-size="28" fill="#8a91a3">(bercanda, saldo kurang)</text></g>')

def tumbleweed(t, a, b):
    """Rumput kering menggelinding: hening absurd."""
    if not (a <= t <= b): return ""
    k = (t - a) / (b - a)
    x = lerp(-120, 1200, k); y = STAGE_Y - 40 - 40 * abs(math.sin(k * 18))
    rot = k * 1400
    s = '<circle r="60" fill="none" stroke="#a07a3a" stroke-width="8"/>' + "".join(
        f'<path d="M0 0 q{30*math.cos(i):.0f} {-40*math.sin(i):.0f} {58*math.cos(i*1.7):.0f} {58*math.sin(i*1.7):.0f}" stroke="#8a6630" stroke-width="5" fill="none"/>' for i in range(9))
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f})">{s}</g>'

def low_table(x, y):
    return (f'<rect x="{x-330}" y="{y}" width="660" height="40" rx="12" fill="#8b5a36" stroke="{INK}" stroke-width="7"/>'
            f'<rect x="{x-300}" y="{y+40}" width="600" height="300" fill="#6e4429" stroke="{INK}" stroke-width="7"/>'
            f'<rect x="{x-300}" y="{y+40}" width="600" height="40" fill="#000" opacity=".18"/>')

def noodle_cup(x, y, t):
    steam = "".join(f'<path d="M{x-30+i*30} {y-140} q{14*math.sin(t*3+i):.1f} -30 0 -60 q{-14*math.sin(t*3+i):.1f} -30 0 -60" stroke="#fff" stroke-width="8" fill="none" opacity="{0.35+0.2*math.sin(t*2+i):.2f}" stroke-linecap="round"/>' for i in range(3))
    return (steam +
            f'<path d="M{x-70} {y-130} L{x+70} {y-130} L{x+52} {y} L{x-52} {y} Z" fill="#fff" stroke="{INK}" stroke-width="7"/>'
            f'<rect x="{x-62}" y="{y-96}" width="124" height="44" fill="#e5484d"/>'
            f'<text x="{x}" y="{y-62}" text-anchor="middle" font-family="Anton" font-size="34" fill="#fff">MIE</text>'
            f'<line x1="{x+20}" y1="{y-130}" x2="{x+95}" y2="{y-250}" stroke="#d9a35b" stroke-width="9" stroke-linecap="round"/>'
            f'<line x1="{x+36}" y1="{y-130}" x2="{x+120}" y2="{y-240}" stroke="#d9a35b" stroke-width="9" stroke-linecap="round"/>')

def space(t):
    r = random.Random(3)
    stars = "".join(f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(0, H):.0f}" r="{r.uniform(1.5, 4):.1f}" fill="#fff" opacity="{0.4 + 0.6*abs(math.sin(t*2 + i)):.2f}"/>' for i in range(120))
    return (f'<rect width="{W}" height="{H}" fill="#0b0d2a"/>{stars}'
            f'<circle cx="160" cy="1700" r="420" fill="#2d7dd2"/><path d="M-100 1500 q160 -80 260 30 q90 90 230 20 q60 120 -80 240 L-100 1900 Z" fill="#3fbf5a"/>'
            f'<circle cx="880" cy="720" r="110" fill="#ff9f43"/><ellipse cx="880" cy="720" rx="185" ry="32" fill="none" stroke="#ffd34d" stroke-width="10" transform="rotate(-18 880 720)"/>')

def rocket_bimo(t, start, look, small=False):
    """Bimo kabur ke luar angkasa naik roket kardus."""
    k = t - start
    x = lerp(300, 640, min(1, k / 3.0)); y = lerp(1500, 1200, min(1, k / 3.0)) + 14 * math.sin(t * 4)
    flame = 40 + 25 * abs(math.sin(t * 30))
    svg, _ = person(0, 0, s=0.55, la=(-150, -10), ra=(150, 10), mood="despair" if not small else "happy", talk=0, shadow=False, **look)
    box = (f'<g transform="translate({x:.1f},{y:.1f}) rotate(-25)">'
           f'<path d="M-60 40 L60 40 L40 {40+flame:.0f} L0 {60+flame:.0f} L-40 {40+flame:.0f} Z" fill="#ff9f43"/>'
           f'<path d="M-40 40 L40 40 L20 {40+flame*0.6:.0f} L-20 {40+flame*0.6:.0f} Z" fill="#ffd34d"/>'
           f'{svg}'
           f'<rect x="-110" y="-150" width="220" height="190" rx="10" fill="#c8955c" stroke="{INK}" stroke-width="7"/>'
           f'<text x="0" y="-70" text-anchor="middle" font-family="Anton" font-size="34" fill="{INK}">KE PLANET</text>'
           f'<text x="0" y="-28" text-anchor="middle" font-family="Anton" font-size="34" fill="{INK}">MANA AJA</text></g>')
    return box
