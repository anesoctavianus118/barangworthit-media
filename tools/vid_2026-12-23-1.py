#!/usr/bin/env python3
"""barangworthit 2026-12-23-1 — "Kamar kos terasa sempit" (2.5D, panggung.py, tokoh Sasa, narator Nika).
16,2 dtk, 15 shot (shotlist sinematografer), kamera selalu bergerak.
Pakai: python3 tools/vid_2026-12-23-1.py out.mp4 [workers] | --still T f.png | --audio | --mix video_bisu.mp4 final.mp4"""
import math, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "bimo", "tools"))
import cerita as C
from bimo_set import kamar_dinding, lantai, kasur, lampu_gantung, tanaman, debu, puing, motes, garis_cepat, INK, grad
import panggung as P
from panggung import static, dyn, keys, handheld, shake, squash, ease, ease_out

ID = "2026-12-23-1"
NASKAH = json.load(open(os.path.join(ROOT, "naskah", ID + ".json")))
OFF = 0.35
ALIGN = [[0.0, 1.86], [2.56, 4.9], [5.07, 7.0], [7.45, 9.22], [9.32, 11.22], [11.75, 13.32], [13.81, 15.31]]
SPEAK = [(a + OFF, b + OFF) for a, b in ALIGN]
DUR = 16.2
CHUNKS = []
for i, (txt, (sa, sb)) in enumerate(zip(NASKAH["chunks"], SPEAK)):
    end = SPEAK[i + 1][0] - 0.06 if i + 1 < len(SPEAK) else DUR - 0.25
    CHUNKS.append((txt, max(0.0, sa - 0.06), end, sa, sb))

SASA = dict(hair_style="long", shirt="#ff7a59", pants="#34507e", eyes=1.3)
SHOTS = [(0.0, "pintu_mentok"), (0.90, "kardus_runtuh"), (2.21, "lantai_penuh"), (3.10, "tersandung"),
         (4.05, "indikator_lantai"), (5.42, "dorong_koper"), (6.30, "pov_kolong"), (7.80, "gantungan_pop"),
         (8.62, "ots_baju"), (9.67, "angkat_cermin"), (10.40, "cermin_cu"), (11.57, "keluar_cermin"),
         (12.10, "split_bukti"), (13.67, "jempol_cu"), (15.00, "kartu_akhir")]

POST_MASALAH = dict(bloom=0.25, tint=(110, 140, 210, 0.22), sat=0.78, bright=0.94, rays=(200, 600, 0.22, (140, 170, 255)))
POST_TRIK = dict(bloom=0.4, tint=(255, 205, 150, 0.12), sat=1.05, rays=(660, 400, 0.30, (255, 220, 160)))
POST_HASIL = dict(bloom=0.55, tint=(255, 225, 180, 0.10), sat=1.12, bright=1.06, rays=(660, 400, 0.40, (255, 235, 190)))


def shot_at(t):
    cur = SHOTS[0]
    for s in SHOTS:
        if t >= s[0]:
            cur = s
    i = SHOTS.index(cur)
    end = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else DUR
    return cur[1], cur[0], end


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def blink(t, off=0.0):
    return 1.0 if ((t + off) % 2.9) < 0.1 else 0.0


def sasa(x, y, t, s=1.0, sq=(1.0, 1.0), rot=0.0, extra="", **pose):
    pose.setdefault("blink", blink(t)); pose.setdefault("talk", 0.0)
    by = 1 + 0.014 * math.sin(t * 2.6)
    svg, hands = C.person(x, y, s=s, **pose, **SASA)
    return (f'<g transform="translate({x},{y}) rotate({rot:.2f}) scale({sq[0]:.3f},{sq[1] * by:.3f}) translate({-x},{-y})">{svg}{extra}</g>'), hands


def koper_tidur(x, y, s=0.62, dark=0.0):
    """Koper rebah di lantai (x = ujung kiri, y = lantai)."""
    return koper(x, y - 105 * s, 90, s, dark=dark)


def head_y(y, s=1.0, bob=0.0):
    return y + s * (-600 + bob)


def jatuh(t, t0, y0, y1, g=5200.0, e=0.32):
    """Posisi y benda jatuh bebas dari y0 ke lantai y1 dengan mantul (gravitasi)."""
    if t <= t0:
        return y0, False
    h = y1 - y0; tt = t - t0
    tf = math.sqrt(2 * h / g)
    if tt < tf:
        return y0 + 0.5 * g * tt * tt, False
    tt -= tf; v = g * tf * e
    while v > 60:
        tb = 2 * v / g
        if tt < tb:
            return y1 - (v * tt - 0.5 * g * tt * tt), True
        tt -= tb; v *= e
    return y1, True


# ================================================================== ASET BARU (gaya bimo_set: outline tebal #0a0a12)
def koper(x, y, rot=0.0, s=1.0, col="#3a7bd5", dark=0.0):
    """Koper berdiri; (x,y) = tengah bawah (roda di lantai)."""
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s:.3f})">'
            f'<rect x="-40" y="-330" width="80" height="60" rx="14" fill="none" stroke="{INK}" stroke-width="14"/>'
            f'<rect x="-40" y="-330" width="80" height="60" rx="14" fill="none" stroke="#9aa6bf" stroke-width="7"/>'
            f'<rect x="-105" y="-285" width="210" height="265" rx="20" fill="{col}" stroke="{INK}" stroke-width="8"/>'
            f'<rect x="-105" y="-285" width="210" height="60" rx="20" fill="#ffffff" opacity=".12"/>'
            + "".join(f'<line x1="{xx}" y1="-270" x2="{xx}" y2="-35" stroke="#24589f" stroke-width="8" stroke-linecap="round"/>' for xx in (-55, 0, 55)) +
            f'<rect x="-105" y="-140" width="210" height="16" fill="#ffd34d" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="-70" cy="-10" r="17" fill="#2a2a35" stroke="{INK}" stroke-width="5"/><circle cx="70" cy="-10" r="17" fill="#2a2a35" stroke="{INK}" stroke-width="5"/>'
            + (f'<rect x="-110" y="-335" width="220" height="345" fill="#05060c" opacity="{dark:.2f}"/>' if dark > 0 else "") + '</g>')


def kardus(x, y, rot=0.0, s=1.0, label="", sq=(1.0, 1.0), dark=0.0):
    """Kardus cokelat (lakban + flap); (x,y) = tengah bawah."""
    lab = (f'<text x="0" y="-52" text-anchor="middle" font-family="Anton" font-size="34" fill="#5a3a1e">{label}</text>' if label else
           '<path d="M-60 -62 l0 -26 l12 0 M-60 -75 l12 0 M60 -62 l0 -26 M48 -88 l24 0" stroke="#5a3a1e" stroke-width="5" fill="none" opacity=".7"/>')
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s * sq[0]:.3f},{s * sq[1]:.3f})">'
            f'<path d="M-110 -170 L-140 -205 L-20 -205 L0 -170 Z" fill="#b97f48" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M110 -170 L140 -205 L20 -205 L0 -170 Z" fill="#b97f48" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
            f'<rect x="-110" y="-170" width="220" height="170" rx="6" fill="#c8915a" stroke="{INK}" stroke-width="7"/>'
            f'<rect x="-110" y="-170" width="220" height="40" fill="#000" opacity=".08"/>'
            f'<rect x="-18" y="-170" width="36" height="110" fill="#e8c48a" stroke="{INK}" stroke-width="4" opacity=".95"/>{lab}'
            + (f'<rect x="-115" y="-210" width="230" height="215" fill="#05060c" opacity="{dark:.2f}"/>' if dark > 0 else "") + '</g>')


def pintu(x, y, k=0.0, wobble=0.0):
    """Pintu kayu 420x880 berdiri di lantai (bidang tokoh); engsel kiri; k 0..1 = membuka ke arah kamera."""
    a = math.radians(clamp(k + wobble, 0, 1) * 78)
    x0, top = x - 210, y - 880
    xr = x0 + 420 * math.cos(a); ex = 60 * math.sin(a)
    leaf = (f'<path d="M{x0} {top} L{xr:.1f} {top - ex:.1f} L{xr:.1f} {y + ex * 0.6:.1f} L{x0} {y} Z" fill="#b07a4f" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="M{x0 + (xr - x0) * 0.15:.1f} {top + 70 - ex * 0.15:.1f} L{x0 + (xr - x0) * 0.85:.1f} {top + 70 - ex * 0.85:.1f} L{x0 + (xr - x0) * 0.85:.1f} {top + 400 - ex * 0.5:.1f} L{x0 + (xr - x0) * 0.15:.1f} {top + 400 - ex * 0.1:.1f} Z" fill="#9a6640" stroke="{INK}" stroke-width="5" opacity=".9"/>'
            f'<path d="M{x0 + (xr - x0) * 0.15:.1f} {top + 470:.1f} L{x0 + (xr - x0) * 0.85:.1f} {top + 470 + ex * 0.2:.1f} L{x0 + (xr - x0) * 0.85:.1f} {top + 800 + ex * 0.4:.1f} L{x0 + (xr - x0) * 0.15:.1f} {top + 800:.1f} Z" fill="#9a6640" stroke="{INK}" stroke-width="5" opacity=".9"/>'
            f'<circle cx="{x0 + (xr - x0) * 0.9:.1f}" cy="{top + 450:.1f}" r="16" fill="#ffd34d" stroke="{INK}" stroke-width="5"/>')
    return (f'<rect x="{x0 - 26}" y="{top - 26}" width="472" height="{906}" rx="8" fill="#6e4429" stroke="{INK}" stroke-width="8"/>'
            f'<defs>{grad("lorong", [(0, "#ffe6a8", 1), (1, "#c79a5a", 1)])}</defs>'
            f'<rect x="{x0}" y="{top}" width="420" height="880" fill="url(#lorong)"/>'
            f'<rect x="{x0}" y="{top}" width="420" height="880" fill="#000" opacity="{0.15 + 0.5 * (1 - k):.2f}"/>' + leaf)


def gantungan(x, y, k=1.0):
    """Gantungan balik pintu: batang + 4 kait. (x,y) = tengah batang. Kembalikan svg; kait di x±(45,135), y+40."""
    if k <= 0.01:
        return ""
    hooks = "".join(f'<path d="M{ox} 0 L{ox} 36 Q{ox} 58 {ox + 20} 50" stroke="#dfe6f3" stroke-width="10" fill="none" stroke-linecap="round"/>'
                    f'<path d="M{ox} 0 L{ox} 36 Q{ox} 58 {ox + 20} 50" stroke="{INK}" stroke-width="3" fill="none" opacity=".5"/>' for ox in (-135, -45, 45, 135))
    return (f'<g transform="translate({x},{y}) scale({k:.3f})">'
            f'<path d="M-170 -60 L-170 -10 M170 -60 L170 -10" stroke="#9aa6bf" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="M-170 -60 Q-170 -84 -150 -84 M170 -60 Q170 -84 150 -84" stroke="#9aa6bf" stroke-width="12" fill="none" stroke-linecap="round"/>'
            f'<rect x="-180" y="-14" width="360" height="22" rx="11" fill="#cfd6e6" stroke="{INK}" stroke-width="6"/>{hooks}</g>')


KAIT = [(-135, 120), (-45, 120), (45, 120), (135, 120)]   # posisi baju tergantung relatif tengah batang


def baju(x, y, col, rot=0.0, s=1.0):
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s:.3f})">{C.tshirt(col)}</g>'


def cermin(x, y, k=1.0, inner="", kilau=-1.0, uid="c", w=380, h=760):
    """Cermin besar berdiri/ditempel: (x,y) tengah, bingkai w x h. inner = svg isi pantulan (relatif tengah)."""
    if k <= 0.01:
        return ""
    gw, gh = w / 2 - 22, h / 2 - 22
    shine = ""
    if 0 <= kilau <= 1:
        sx = -w + 2.2 * w * kilau
        shine = f'<path d="M{sx:.0f} {-gh} L{sx + 90:.0f} {-gh} L{sx - 160:.0f} {gh} L{sx - 250:.0f} {gh} Z" fill="#ffffff" opacity=".55"/>'
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.3f})">'
            f'<defs>{grad("kaca" + uid, [(0, "#d9f1fb", 1), (1, "#86b6d6", 1)], 0, 0, 1, 1)}<clipPath id="clip{uid}"><rect x="{-gw}" y="{-gh}" width="{2 * gw}" height="{2 * gh}" rx="12"/></clipPath></defs>'
            f'<rect x="{-w / 2 + 14}" y="{-h / 2 + 22}" width="{w}" height="{h}" rx="26" fill="#000" opacity=".25"/>'
            f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="26" fill="#e9d2a6" stroke="{INK}" stroke-width="9"/>'
            f'<rect x="{-gw}" y="{-gh}" width="{2 * gw}" height="{2 * gh}" rx="12" fill="url(#kaca{uid})"/>'
            f'<g clip-path="url(#clip{uid})">{inner}<path d="M{-gw + 30} {-gh + 40} L{-gw + 90} {-gh + 40} L{-gw + 20} {-gh + 190} Z" fill="#fff" opacity=".35"/>{shine}</g>'
            f'<rect x="{-gw}" y="{-gh}" width="{2 * gw}" height="{2 * gh}" rx="12" fill="none" stroke="{INK}" stroke-width="5"/></g>')


def pantulan(t, gw=168, gh=358, blink_off=0.0, sasa_on=True, mood="happy"):
    """Isi cermin: kamar dicerminkan dan tampak DUA KALI lebih dalam (lantai jauh, lantai kosong)."""
    hor = 40
    lines = "".join(f'<line x1="{i * 18}" y1="{hor}" x2="{i * 90}" y2="{gh}" stroke="#6e4429" stroke-width="4" opacity=".6"/>' for i in range(-6, 7))
    s = (f'<g opacity=".72"><rect x="{-gw}" y="{-gh}" width="{2 * gw}" height="{gh + hor}" fill="#3a4170"/>'
         f'<rect x="-60" y="-200" width="110" height="150" fill="#1b2350" stroke="#4b3a2a" stroke-width="6"/><circle cx="20" cy="-170" r="14" fill="#fff6d8"/>'
         f'<rect x="{-gw}" y="{hor}" width="{2 * gw}" height="{gh - hor}" fill="#9a6a48"/>{lines}'
         f'<rect x="70" y="-60" width="80" height="100" fill="#7a4a2e" stroke="{INK}" stroke-width="3"/>'
         f'<ellipse cx="0" cy="{hor - 120}" rx="160" ry="120" fill="#ffe6a8" opacity=".25"/></g>')
    if sasa_on:
        svg, _ = C.person(0, gh - 10, s=0.5, flip=True, mood=mood, blink=blink(t, blink_off), la=(-30, 20), ra=(30, -20), **SASA)
        s += f'<g opacity=".85">{svg}</g>'
    return s


def kasur_kolong(x, y, w=820, inside="", dark_k=0.0):
    """Kasur berkolong (dipan tinggi). (x,y) = kiri-bawah kaki kasur di lantai; kolong gelap tinggi 210."""
    top = y - 210
    return (f'<rect x="{x + 20}" y="{top}" width="{w - 40}" height="210" fill="#1b1b24" opacity=".85"/>'
            f'<rect x="{x + 20}" y="{top}" width="{w - 40}" height="60" fill="#000" opacity=".5"/>'
            f'<g>{inside}</g>'
            f'<rect x="{x + 20}" y="{top}" width="{w - 40}" height="210" fill="#000" opacity="{dark_k:.2f}"/>'
            f'<rect x="{x}" y="{top - 6}" width="34" height="216" rx="6" fill="#5d371f" stroke="{INK}" stroke-width="7"/>'
            f'<rect x="{x + w - 34}" y="{top - 6}" width="34" height="216" rx="6" fill="#5d371f" stroke="{INK}" stroke-width="7"/>'
            + kasur(x, top, w))


def baju_lantai(x, y, n=3, seed=0):
    cols = ["#e07ab8", "#5cc8ff", "#ffd34d", "#3fbf5a"]
    out = ""
    for i in range(n):
        out += baju(x + i * 90 - 90, y - 18 + (i % 2) * 10, cols[(i + seed) % 4], rot=-70 + i * 55, s=0.85)
    out += (f'<path d="M{x + 160} {y} q0 -40 40 -40 l40 6 q30 6 30 34 z" fill="#e9e9e9" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M{x + 230} {y + 6} q6 -36 44 -32 l36 10 q24 8 20 30 z" fill="#e9e9e9" stroke="{INK}" stroke-width="5"/>')
    return out


def dinding_samping(k, w=1600, pw=380):
    """Dua panel dinding gelap di tepi kiri/kanan; k>0 bergeser ke dalam (menjepit), k<0 keluar (lega)."""
    dx = 60 * k
    panel = (f'<rect x="0" y="0" width="{pw}" height="2400" fill="#1a1d3d"/>'
             f'<rect x="{pw - 26}" y="0" width="26" height="2400" fill="#0a0a12" opacity=".6"/>'
             + "".join(f'<rect x="{xx}" y="0" width="6" height="2400" fill="#fff" opacity=".04"/>' for xx in range(20, pw - 30, 70)))
    return (f'<g transform="translate({-pw + 150 + dx:.1f},0)">{panel}</g>'
            f'<g transform="translate({w + pw - 150 - dx:.1f},0) scale(-1,1)">{panel}</g>')


def bookmark(x, y, k, t):
    if k <= 0.01:
        return ""
    wob = 6 * math.sin(t * 7)
    return (f'<g transform="translate({x},{y}) rotate({wob:.1f}) scale({k:.3f})"><circle r="110" fill="#ffd34d" stroke="{INK}" stroke-width="9"/>'
            f'<path d="M-42 -62 L42 -62 L42 66 L0 34 L-42 66 Z" fill="#fff" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/></g>')


def indikator(x, y, pct, col, label="SISA LANTAI", k=1.0):
    if k <= 0.01:
        return ""
    w = 330
    return (f'<g transform="translate({x},{y}) scale({k:.3f})"><rect x="{-w / 2 - 20}" y="-70" width="{w + 40}" height="150" rx="24" fill="#0d1230" stroke="{col}" stroke-width="7" opacity=".95"/>'
            f'<text x="0" y="-22" text-anchor="middle" font-family="Inter" font-weight="800" font-size="30" fill="#fff">{label}</text>'
            f'<rect x="{-w / 2}" y="2" width="{w}" height="46" rx="23" fill="#2a2f5c"/>'
            f'<rect x="{-w / 2}" y="2" width="{max(46, w * pct / 100):.0f}" height="46" rx="23" fill="{col}"/>'
            f'<text x="0" y="38" text-anchor="middle" font-family="Anton" font-size="40" fill="#fff" stroke="{INK}" stroke-width="6" paint-order="stroke">{"HABIS!" if pct < 8 else "SEMPIT"}</text></g>')


def lingkaran_merah(t, cx, cy, rx, ry):
    op = 0.5 + 0.5 * math.sin(t * 18)
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="#e5484d" stroke-width="14" stroke-dasharray="40 18" opacity="{op:.2f}"/>'


def mini_kamar(t, lega):
    """Isi kartu split_vs (relatif tengah kartu, area x ±225, y -260..190)."""
    s = (f'<clipPath id="mk{int(lega)}"><rect x="-225" y="-262" width="450" height="455" rx="20"/></clipPath><g clip-path="url(#mk{int(lega)})">'
         f'<rect x="-225" y="-262" width="450" height="320" fill="#2a2f5c"/><rect x="-225" y="58" width="450" height="140" fill="#8a5a3c"/>'
         f'<rect x="-225" y="52" width="450" height="10" fill="#efe6d6"/>'
         f'<rect x="-190" y="-150" width="110" height="208" fill="#6e4429" stroke="{INK}" stroke-width="4"/><rect x="-182" y="-142" width="94" height="200" fill="#b07a4f" stroke="{INK}" stroke-width="3"/>'
         f'<rect x="40" y="-10" width="185" height="58" fill="#7a4a2e" stroke="{INK}" stroke-width="4"/><rect x="40" y="-34" width="185" height="28" rx="10" fill="#f3efe6" stroke="{INK}" stroke-width="3"/>'
         f'<rect x="44" y="48" width="181" height="20" fill="#1b1b24"/>')
    if not lega:
        s += (koper(-40, 90, 0, 0.32) + kardus(110, 100, 4, 0.36) + kardus(170, 100, -3, 0.36) + kardus(140, 40, 8, 0.33)
              + baju(-140, 110, "#5cc8ff", 30, 0.45) + baju(-80, 140, "#e07ab8", -40, 0.45) + baju(20, 150, "#ffd34d", 70, 0.45))
        svg, _ = C.person(-120, 100, s=0.26, mood="despair", la=(-30, 40), ra=(30, -40), blink=blink(t), **SASA)
        s += svg
    else:
        s += (gantungan(-135, -100, 0.28) + baju(-172, -60, "#5cc8ff", 0, 0.35) + baju(-135, -60, "#e07ab8", 0, 0.35) + baju(-98, -60, "#ffd34d", 0, 0.35)
              + cermin(-10, -100, 0.28, pantulan(t, sasa_on=False), uid="mini"))
        kk = ease((t - 12.3) / 0.5)
        svg, _ = C.person(0, 0, s=0.24, mood="happy", la=(-150, -10), ra=(150, 10), ll=-30, rl=30, blink=0, shadow=False, **SASA)
        s += f'<g transform="translate({-30 + 30 * kk:.0f},150) rotate(-90)">{svg}</g>'
        s += C.sparkle(60, -40, t, 12.6, 22) + C.sparkle(-200, 120, t, 12.9, 18)
    s += '</g>'
    return s


def mini_panels(k):
    """Panel dinding samping kartu (menjepit k>0 / lega k<0)."""
    dx = 40 * k
    return (f'<rect x="{-225 - 40 + dx:.0f}" y="-262" width="80" height="455" fill="#141734"/>'
            f'<rect x="{225 - 40 - dx:.0f}" y="-262" width="80" height="455" fill="#141734"/>')


# ================================================================== lapisan kamar
WALL = kamar_dinding()
FLOOR = lantai()
LAMP = lampu_gantung(920, 640)


def room(blur_wall=6.0, blur_floor=0.0, lamp=True):
    L = [static("wall", WALL, 2.0, 2600, 3400, blur=blur_wall),
         static("floor", FLOOR, 1.0, 2200, 2600, blur=blur_floor)]
    if lamp:
        L.append(static("lamp", LAMP, 1.5, 1600, 2400, blur=blur_wall * 0.6))
    return L


def fg_plant(x=150, y=2050, d=0.55, blur=14, s=1.3):
    return static(f"plant{x}", tanaman(x, y, s), d, 1600, 2400, blur=blur)


def wobble_rot(t, t0, amp=2.0):
    return amp * math.sin((t - t0) * 30) * math.exp(-max(0.0, t - t0) * 3)


# ================================================================== UI
def ui_title(t):
    out = ""
    t1 = NASKAH["titles"]
    if 0.5 <= t < 2.85:
        out += C.title(t, t1[0][0], t1[0][1], 0.5, 2.7, y=190)
    if 2.91 <= t < 5.38:
        out += C.title(t, t1[1][0], t1[1][1], 2.91, 5.2, y=190)
    if 5.42 <= t < 14.1:
        a = ease_out((t - 5.42) / 0.3) * (1 - ease_out((t - 13.85) / 0.25))
        out += (f'<g opacity="{a:.2f}"><text x="540" y="190" text-anchor="middle" font-family="Inter" font-weight="800" font-size="40" letter-spacing="6" fill="#e9ecff">TRIKNYA</text>')
        labs = [("KOLONG", 5.42, 220), ("PINTU", 7.80, 540), ("CERMIN", 9.67, 860)]
        for txt, ts, x in labs:
            on = t >= ts
            k = C.pop_scale(t, ts) if on else 1.0
            sc = 0.92 + 0.08 * k if on else 0.92
            col = "#ffd34d" if on else "#7c829e"
            out += (f'<g transform="translate({x},300) scale({sc:.3f})"><text x="0" y="0" text-anchor="middle" font-family="Anton" font-size="96" fill="{col}" '
                    f'stroke="#0a0a12" stroke-width="10" paint-order="stroke">{txt}</text></g>')
        out += '</g>'
    if t >= 14.16:
        out += C.title(t, "SAVE & FOLLOW", ["@BARANGWORTHIT.ID"], 14.16, None, y=190)
    return out


WIPES = [(2.21, "#ffd34d", 1), (3.10, "#ff7a59", -1), (4.05, "#2fd4a7", 1), (6.30, "#ffd34d", -1), (8.62, "#ff7a59", 1),
         (9.67, "#2fd4a7", -1), (12.10, "#ffd34d", 1), (13.67, "#ff7a59", -1), (15.00, "#2fd4a7", 1)]


def wipe(t, half=0.19):
    """Sapuan pita warna miring (transisi cepat ala TikTok) yang berpusat di titik ganti shot."""
    for c, col, dirn in WIPES:
        if c - half <= t < c + half:
            p = (t - (c - half)) / (2 * half)
            wband, skew = 1250, 420
            x0 = -wband - skew + (1080 + wband + 2 * skew) * p
            if dirn < 0:
                x0 = 1080 - x0 - wband
            pts = f"{x0 + skew:.0f},-20 {x0 + skew + wband:.0f},-20 {x0 + wband:.0f},1940 {x0:.0f},1940"
            return (f'<polygon points="{pts}" fill="{col}"/>'
                    f'<polygon points="{pts}" fill="none" stroke="#0a0a12" stroke-width="18"/>')
    return ""


def gc(t, k):
    """garis_cepat yang dipotong di bawah area judul (tidak menimpa judul)."""
    return (f'<clipPath id="gcc"><rect x="0" y="480" width="1080" height="1440"/></clipPath>'
            f'<g clip-path="url(#gcc)">{garis_cepat(t, k=k)}</g>')


def sub(t):
    """Subtitle tanpa redup antarkalimat: tiap chunk tampil sampai chunk berikut mulai (hanya fade-in 0,12)."""
    for i, c in enumerate(CHUNKS):
        nxt = CHUNKS[i + 1][1] if i + 1 < len(CHUNKS) else None
        if c[1] <= t < (nxt if nxt else c[2]):
            end = c[2] if nxt is None else 1e9
            return C.subtitle(t, [(c[0], c[1], end, c[3], c[4])], y=1640)
    return ""


def wm():
    return ('<text x="40" y="74" font-family="Inter" font-weight="800" font-size="36" fill="#fff" opacity=".85" '
            'stroke="#0a0a12" stroke-width="5" paint-order="stroke">@barangworthit.id</text>')


# ================================================================== SHOT
def S(t):
    name, a, b = shot_at(t)
    out = dict(shot=name, layers=[], cam=dict(), post=dict(), bg=(18, 18, 30))
    amp = 4 if name in ("split_bukti", "jempol_cu") else 7
    hx, hy, hr = handheld(t, amp, seed=sum(map(ord, name)) % 50)
    L = out["layers"]
    ui_extra = ""

    def cam(x, y, z, zoom=1.0, roll=0.0, sh=(0, 0, 0)):
        out["cam"] = dict(x=x + hx + sh[0], y=y + hy + sh[1], z=z, zoom=zoom, roll=roll + hr + sh[2])

    def sh_sum(*ss):
        return tuple(sum(v) for v in zip(*ss)) if ss else (0, 0, 0)

    if name == "pintu_mentok":
        L += room(blur_wall=7)
        k = keys(t, [(0.1, 0.0), (0.5, 0.6)])
        wob = 0.03 * math.sin((t - 0.55) * 40) * math.exp(-(t - 0.55) * 6) if t > 0.55 else 0
        rot = keys(t, [(0, 0), (0.6, -8), (0.75, 6), (0.9, -4)])
        tower = (kardus(1150, 1710, rot * 0.3) + kardus(1160, 1540, rot * 0.6 + 2) + kardus(1140, 1370, rot - 3, label="BUKU"))
        mood = "worried" if t < 0.6 else "shock"
        sq = (0.94, 1.07) if 0.55 <= t < 0.7 else (1, 1)
        sv, _ = sasa(520, 1710, t, tilt=-12, mood=mood, la=(-40, 20), ra=(60, -50), sq=sq, rot=-4)
        L.append(dyn(pintu(380, 1710, k, wob) + koper(720, 1710, wobble_rot(t, 0.55, 3)) + tower, 1.0))
        L.append(dyn(sv + C.sweat(600, 1060, t, 0.62), 1.0))
        L.append(dyn(koper(1250, 1950, -6, 1.2, col="#2f66b8"), 0.55, blur=12))
        cam(keys(t, [(0, -150), (0.9, -110)]), keys(t, [(0, 70), (0.9, 90)]), keys(t, [(0, 0.08), (0.9, 0.18)]),
            roll=keys(t, [(0, 3), (0.9, 1)]), sh=shake(t, 0.55, 0.2, 10))
        out["post"] = dict(POST_MASALAH)

    elif name == "kardus_runtuh":
        L += room(blur_wall=12)
        L.append(dyn(dinding_samping(ease((t - 1.3) / 0.6)), 1.3, blur=4))
        boxes = ""
        # dua kardus mendarat di lantai kiri-kanan, satu di kepala (topi)
        for i, (x0, y0, x1, y1, r1) in enumerate([(1150, 1540, 780, 1710, -14), (1160, 1370, 360, 1710, 18)]):
            ta = 0.90 + i * 0.08
            if t < ta + 0.3:
                px, py, kk = C.fly(t, ta, 0.30, (x0, y0), (x1, y1), h=140)
                boxes += kardus(px, py, r1 * kk + (t - ta) * 200 * (1 - kk))
            else:
                yb, _ = jatuh(t, ta + 0.3, y1 - 60, y1, e=0.3)
                boxes += kardus(x1, yb, r1)
        hat_t = 1.18
        tilt = keys(t, [(0.9, -12), (1.1, 8), (1.4, -4)])
        bob = 30 * math.exp(-max(0, t - hat_t) * 6) * abs(math.sin((t - hat_t) * 14)) if t > hat_t else 0
        sv, _ = sasa(560, 1710, t, mood="shock", tilt=tilt, la=(-150, -30), ra=(150, 30), bob=bob, sq=squash(t, hat_t, 0.16))
        hy_ = head_y(1710, 1, bob) - 82
        if t < hat_t:
            px, py, kk = C.fly(t, 0.90, hat_t - 0.90, (1140, 1200), (560, hy_), h=200)
            hat = kardus(px, py, 360 * kk * 0.5 + 12, 0.85)
        else:
            hat = kardus(560 + tilt * 2, hy_, 12 + tilt * 0.5, 0.85, sq=squash(t, hat_t, 0.25))
        L.append(dyn(boxes + koper(1000, 1710, wobble_rot(t, 0.95, 4)), 1.0))
        L.append(dyn(sv + hat + debu(560, 1690, t, 0.95, n=22, spread=600) + C.sweat(650, 1060, t, 1.5) + C.sweat(470, 1040, t, 1.7), 1.0))
        if t < 1.2:
            px, py, _ = C.fly(t, 0.90, 0.30, (1500, 700), (100, 2300), h=0)
            L.append(dyn(kardus(px, py, (t - 0.9) * 600, 1.3), 0.6, blur=14))
        sh = sh_sum(shake(t, 0.9, 0.45, 26), shake(t, 1.40, 0.3, 8))
        cam(keys(t, [(0.9, -190), (2.21, -160)]), keys(t, [(0.9, -40), (1.25, -60), (2.21, -50)]),
            keys(t, [(0.9, 0.42), (1.25, 0.30), (2.21, 0.36)]), zoom=keys(t, [(0.9, 1.12), (1.25, 1.0)]),
            roll=keys(t, [(0.9, -4), (2.21, 2)]), sh=sh)
        out["post"] = dict(POST_MASALAH, flash=0.25 * max(0.0, 1 - (t - 0.9) / 0.12))
        if t < 1.2:
            ui_extra += gc(t, k=1 - (t - 0.9) / 0.3)

    elif name == "lantai_penuh":
        L += room(blur_wall=5)
        L.append(dyn(kasur_kolong(700, 1800, 820), 1.08, blur=2))
        L.append(dyn(dinding_samping(1.0), 1.3, blur=3))
        vib = 2 * math.sin(t * 30) * math.exp(-(t - 2.21) * 3)
        stuff = (koper(820, 1710, vib) + kardus(1050, 1720, -6 + vib) + kardus(1250, 1725, 10 - vib) + kardus(1150, 1555, 4 + vib, label="BUKU")
                 + kardus(380, 1720, 18) + baju_lantai(640, 1770))
        hat = kardus(560, head_y(1710) - 82, 12, 0.85)
        sv, _ = sasa(560, 1710, t, mood="despair", la=(-30, 40), ra=(30, -40), extra=hat)
        L.append(dyn(stuff, 1.0))
        L.append(dyn(sv + C.qmark(700, 980, t, 2.35), 1.0))
        L.append(static("fgbaju", baju(150, 2150, "#5cc8ff", 30, 2.2) + baju(330, 2250, "#e07ab8", -20, 2.0), 0.55, blur=16))
        cam(keys(t, [(2.21, -120), (3.1, -80)]), keys(t, [(2.21, -40), (3.1, 40)]), keys(t, [(2.21, 0.30), (2.50, -0.08), (3.1, -0.12)]),
            roll=keys(t, [(2.21, 2), (3.1, -1)]))
        out["post"] = dict(POST_MASALAH)

    elif name == "tersandung":
        L += room(blur_wall=18)
        ll = keys(t, [(3.1, 4), (3.2, -20), (3.5, -8)])
        tilt = keys(t, [(3.2, 0), (3.35, 10), (3.7, 4)])
        sv, _ = sasa(620, 1710, t, ll=ll, rl=10, tilt=tilt, mood="shock", la=(-60, 20), ra=(70, -20), rot=keys(t, [(3.2, 0), (3.35, 6), (3.8, 0)]))
        krot = keys(t, [(3.2, 0), (3.3, 14), (3.6, 0)])
        kx = keys(t, [(3.2, 690), (3.4, 740)])
        L.append(dyn(baju_lantai(420, 1760, 2, 1) + kardus(kx, 1712, krot, 0.75), 1.0))
        L.append(dyn(sv + kardus(1000, 1712, -4) + koper(1220, 1712, 2), 1.0))
        L.append(dyn(kardus(1300, 2050, 8, 1.6), 0.6, blur=12))
        cam(keys(t, [(3.1, -200), (4.05, -150)]), keys(t, [(3.1, 410), (4.05, 400)]), keys(t, [(3.1, 0.65), (4.05, 0.69)]),
            roll=keys(t, [(3.1, -5), (3.25, 3), (4.05, -2)]), sh=shake(t, 3.2, 0.25, 12))
        out["post"] = dict(POST_MASALAH, rays=(200, 600, 0.15, (140, 170, 255)))

    elif name == "indikator_lantai":
        L += room(blur_wall=9)
        L.append(dyn(kasur_kolong(700, 1800, 820), 1.08, blur=2))
        L.append(dyn(koper(820, 1710) + kardus(1050, 1720, -6) + kardus(1250, 1725, 10) + kardus(1150, 1555, 4, label="BUKU")
                     + baju_lantai(980, 1790, 3, 2) + lingkaran_merah(t, 1040, 1640, 330, 190), 1.0))
        mood = "despair" if t < 4.6 else "angry"
        hat = kardus(620, head_y(1710) - 82, 12 + 4 * math.sin(t * 8), 0.85)
        sv, _ = sasa(620, 1710, t, mood=mood, la=(-60, -30) if t >= 4.6 else (-30, 40), ra=(60, 30) if t >= 4.6 else (30, -40),
                     sq=squash(t, 4.6, 0.12), extra=hat)
        L.append(dyn(sv, 1.0))
        L.append(dyn(baju(160, 2100, "#3fbf5a", 20, 2.0) + baju(320, 2200, "#ffd34d", -30, 1.8), 0.72, blur=keys(t, [(4.05, 1), (4.6, 12)])))
        cam(keys(t, [(4.05, -60), (5.42, -40)]), keys(t, [(4.05, 60), (5.42, 20)]), keys(t, [(4.05, 0.05), (5.42, 0.14)]),
            roll=keys(t, [(4.05, 0), (5.42, -2)]))
        out["post"] = dict(POST_MASALAH, tint=(255, 80, 80, 0.2 * max(0.0, 1 - abs(t - 4.1) / 0.2)) if abs(t - 4.1) < 0.2 else POST_MASALAH["tint"])
        pct = keys(t, [(4.05, 30), (4.40, 0)])
        ui_extra += indikator(850, 640, pct, "#e5484d", k=C.pop_scale(t, 4.05))

    elif name == "dorong_koper":
        L += room(blur_wall=8)
        kx = keys(t, [(5.5, 760), (6.2, 1080)])
        dk = clamp((kx - 820) / 260) * 0.75
        inside = koper_tidur(kx, 1790, 0.62, dark=dk)
        L.append(dyn(kasur_kolong(700, 1800, 820, inside), 1.04, blur=1.5))
        sv, _ = sasa(640 + (kx - 760) * 0.25, 1710, t, bob=80, la=(70, 0), ra=(70, 10), mood="think" if t < 5.9 else "happy", ll=-25, rl=25)
        L.append(dyn(kardus(1150, 1735, 3) + kardus(1300, 1745, -5) + kardus(1220, 1575, 6, label="BUKU"), 1.0))
        L.append(dyn(sv, 1.0))
        L.append(dyn(f'<rect x="1480" y="1150" width="70" height="1300" rx="16" fill="#5d371f" stroke="{INK}" stroke-width="10"/>', 0.55, blur=14))
        cam(keys(t, [(5.42, 320), (5.57, 0), (6.30, -40)]), keys(t, [(5.42, 210), (6.30, 225)]), keys(t, [(5.42, 0.15), (6.30, 0.22)]),
            roll=keys(t, [(5.42, -8), (5.57, 2), (6.30, 0)]))
        out["post"] = dict(POST_TRIK, rays=(660, 400, keys(t, [(5.42, 0.0), (5.62, 0.30)]), (255, 220, 160)))
        if t < 5.57:
            ui_extra += gc(t, k=0.6)

    elif name == "pov_kolong":
        L += room(blur_wall=12)
        sv, hands = sasa(900, 1710, t, s=0.92, bob=60, mood="happy", la=(-60, -40),
                         ra=(keys(t, [(6.3, 40), (6.4, 160), (6.55, 40), (6.6, 40), (6.7, 160), (6.85, 40), (6.9, 40), (7.0, 160), (7.15, 60)]), -20),
                         rl=keys(t, [(7.05, 0), (7.15, -40), (7.3, 0)]),
                         blink=blink(t))
        L.append(dyn(kardus(1250, 1725, -5) + kardus(450, 1725, 8), 1.0, blur=keys(t, [(6.3, 0.5), (6.5, 4), (7.2, 4), (7.4, 0.5)])))
        L.append(dyn(sv, 1.0, blur=keys(t, [(6.3, 0.5), (6.5, 4), (7.2, 4), (7.4, 0.5)])))
        boxes = ""
        for i, ta in enumerate((6.30, 6.60, 6.90)):
            if t >= ta:
                if i < 2 or t < 6.95:
                    px, py, kk = C.fly(t, ta, 0.28, (1060, 1560), (560 + i * 260, 1480), h=90)
                    if kk < 1:
                        boxes += kardus(px, py, kk * 200, 0.6 + 0.6 * kk, dark=0.6 * kk)
                else:
                    # nyangkut di bibir kolong, ditendang masuk
                    push = ease((t - 7.15) / 0.15)
                    if push < 1:
                        boxes += kardus(800, 1450 + 40 * push, 8 * math.sin(t * 30) * (1 - push), 1.2, dark=0.3 + 0.6 * push)
        L.append(dyn(boxes, 0.75, blur=2))
        # bingkai kolong (layar): dasar kasur di atas, lantai kolong di bawah; menutup jadi persegi gelap 7,55–7,80
        cl = ease((t - 7.55) / 0.25)
        ty = 470 + 330 * cl + 10 * math.sin(t * 2); by_ = 1480 - 330 * cl
        ui_extra += (f'<defs><filter id="fb" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter>'
                     f'<linearGradient id="kg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a1d14"/><stop offset="1" stop-color="#0c0a10"/></linearGradient></defs>'
                     f'<g filter="url(#fb)"><rect x="-60" y="-60" width="1200" height="{ty + 60:.0f}" fill="#120e16"/>'
                     f'<rect x="-60" y="{ty - 40:.0f}" width="1200" height="50" fill="#3a2a1e"/>'
                     f'<rect x="-60" y="{by_:.0f}" width="1200" height="{2000 - by_:.0f}" fill="url(#kg)"/>'
                     f'<rect x="-60" y="-60" width="{90 + 400 * cl:.0f}" height="2100" fill="#120e16"/><rect x="{1030 - 400 * cl:.0f}" y="-60" width="500" height="2100" fill="#120e16"/></g>'
                     f'<rect width="1080" height="1920" fill="#0c0a10" opacity="{cl * 0.85:.2f}"/>')
        L.append(dyn(C.check(1100, 1120, t, 7.2, 60), 0.6))
        cam(keys(t, [(6.30, 0), (7.20, 30), (7.80, 0)]), keys(t, [(6.30, 140), (7.80, 120)]),
            keys(t, [(6.30, 0.30), (7.20, 0.40), (7.55, 0.40), (7.80, 0.55)]), roll=keys(t, [(6.30, 0), (6.95, -3), (7.80, 0)]))
        out["post"] = dict(POST_TRIK, bloom=0.5)

    elif name == "gantungan_pop":
        L += room(blur_wall=10)
        gk = C.pop_scale(t, 7.8)
        hang = ""
        cols = ["#5cc8ff", "#e07ab8", "#ffd34d"]
        if t >= 8.2:
            px, py, kk = C.fly(t, 8.20, 0.30, (700, 1700), (1000 + KAIT[0][0], 1080 + KAIT[0][1]), h=260)
            hang += baju(px, py, cols[0], (1 - kk) * 300 + 8 * math.sin((t - 8.5) * 12) * math.exp(-max(0, t - 8.5) * 4))
        sv, _ = sasa(780, 1710, t, mood="happy", ra=(125, -35), la=(-30, 30), sq=squash(t, 7.85, 0.1))
        L.append(dyn(pintu(1000, 1710, 0) + gantungan(1000, 1080, gk) + hang, 1.0))
        L.append(dyn(sv + C.sparkle(1180, 1020, t, 7.85, 34), 1.0))
        if 8.25 <= t < 8.5:
            px, py, _ = C.fly(t, 8.25, 0.2, (1480, 1790), (1250, 960), h=0)
            L.append(dyn(baju(px, py, "#3fbf5a", (t - 8.25) * 900, 2.2), 0.6, blur=12))
        cam(keys(t, [(7.80, 120), (8.62, 60)]), keys(t, [(7.80, -60), (8.62, -30)]), keys(t, [(7.80, 0.20), (8.62, 0.28)]),
            roll=keys(t, [(7.80, 3), (8.62, 0)]))
        out["post"] = dict(POST_TRIK)

    elif name == "ots_baju":
        L += room(blur_wall=14)
        cols = ["#5cc8ff", "#e07ab8", "#ffd34d"]
        hang = baju(1000 + KAIT[0][0], 1080 + KAIT[0][1], cols[0], 3 * math.sin(t * 4))
        if t >= 8.65:
            px, py, kk = C.fly(t, 8.65, 0.30, (600, 1500), (1000 + KAIT[1][0], 1080 + KAIT[1][1]), h=220)
            hang += baju(px, py, cols[1], (1 - kk) * 280 + 6 * math.sin((t - 8.95) * 12) * math.exp(-max(0, t - 8.95) * 4))
        if t >= 9.05:
            if t < 9.25:
                px, py, kk = C.fly(t, 9.05, 0.2, (600, 1500), (1250, 1300), h=200)
            else:
                px, py, kk = C.fly(t, 9.25, 0.15, (1250, 1300), (1000 + KAIT[2][0], 1080 + KAIT[2][1]), h=-60)
            hang += baju(px, py, cols[2], (1 - kk) * 200)
        L.append(dyn(pintu(1000, 1710, 0) + gantungan(1000, 1080, 1) + hang + C.sparkle(1000, 1050, t, 9.4, 46) + C.sparkle(1130, 1160, t, 9.45, 30), 1.0))
        sv, _ = sasa(520, 1760, t, s=1.1, flip=True, mood="happy", la=(keys(t, [(8.62, -160), (8.75, -90), (9.0, -160), (9.15, -90)]), -60), ra=(40, -30))
        L.append(dyn(sv, 0.72, blur=8))
        cam(keys(t, [(8.62, 80), (9.67, 20)]), keys(t, [(8.62, -40), (9.67, -20)]), keys(t, [(8.62, 0.0), (9.67, 0.10)]),
            roll=keys(t, [(8.62, -2), (9.67, 1)]))
        out["post"] = dict(POST_TRIK, flash=0.18 * max(0.0, 1 - (t - 9.4) / 0.12) if t >= 9.4 else 0)

    elif name == "angkat_cermin":
        L += room(blur_wall=6)
        my = keys(t, [(9.67, 1450), (9.90, 1350)])
        mk = keys(t, [(9.67, 0.9), (9.9, 1.0)])
        sq = squash(t, 9.9, 0.08)
        sv, _ = sasa(620, 1710, t, la=(-165, -10), ra=(110, -30), mood="think", bob=keys(t, [(9.67, 20), (9.9, 0)]))
        L.append(dyn(f'<g transform="translate(1000,{my}) scale({sq[0]:.3f},{sq[1]:.3f}) translate(-1000,{-my})">{cermin(1000, my, mk, pantulan(t), uid="a")}</g>', 1.0))
        L.append(dyn(sv, 1.0))
        L.append(fg_plant())
        cam(keys(t, [(9.67, -120), (10.40, 40)]), keys(t, [(9.67, -40), (10.40, -60)]), keys(t, [(9.67, 0.10), (10.40, 0.18)]),
            roll=keys(t, [(9.67, -3), (10.40, 1)]), sh=shake(t, 9.9, 0.25, 10))
        out["post"] = dict(POST_TRIK)

    elif name == "cermin_cu":
        L += room(blur_wall=keys(t, [(10.4, 6), (11.0, 16)]))
        kil = (t - 10.5) / 0.3 if 10.5 <= t <= 10.8 else -1
        L.append(dyn(cermin(1000, 1350, 1, _pantulan_kedip(t), kilau=kil, uid="b"), 1.0))
        sv, _ = sasa(620, 1710, t, mood="happy", blink=1.0 if 11.0 <= t < 11.1 else 0.0, la=(-30, 30), ra=(-60, -100))
        L.append(dyn(sv, 1.0, blur=keys(t, [(10.4, 0.5), (10.7, 6)])))
        L.append(dyn(motes(t, 800, 1100, 24), 0.6, blur=3))
        cam(keys(t, [(10.40, 80), (11.25, 140), (11.57, 200)]), keys(t, [(10.40, -60), (11.25, -80), (11.57, 150)]),
            keys(t, [(10.40, 0.30), (11.25, 0.42), (11.57, 0.88)]), roll=keys(t, [(10.40, 0), (11.25, -2), (11.57, 6)]))
        out["post"] = dict(POST_TRIK, bloom=0.6 if 10.5 <= t <= 10.85 else 0.4, rays=(660, 400, 0.35, (255, 220, 160)),
                           flash=clamp((t - 11.35) / 0.22) * 0.8)
        if t > 11.25:
            ui_extra += gc(t, k=0.8)

    elif name == "keluar_cermin":
        L += room(blur_wall=5)
        L.append(dyn(dinding_samping(-ease((t - 11.6) / 0.4)), 1.3, blur=3))
        L.append(dyn(kasur_kolong(860, 1800, 680, kardus(1050, 1795, 0, 0.6, dark=0.7) + koper_tidur(1250, 1790, 0.6, dark=0.7)), 1.04, blur=1))
        hang = gantungan(380, 1080, 1) + "".join(baju(380 + KAIT[i][0], 1080 + KAIT[i][1], c, 0) for i, c in enumerate(["#5cc8ff", "#e07ab8", "#ffd34d"]))
        L.append(dyn(pintu(380, 1710, 0) + hang, 1.0))
        flip = int((t - 11.57) / 0.25) % 2 == 1
        sv, _ = sasa(800, 1710, t, la=(-150, -60), ra=(150, -60), mood="happy", flip=flip, sq=squash(t, 11.6, 0.12))
        L.append(dyn(sv + C.sparkle(600, 1300, t, 11.7, 30) + C.sparkle(1000, 1250, t, 11.8, 26), 1.0))
        L.append(dyn(motes(t, 800, 1100, 24), 0.6, blur=4))
        cam(keys(t, [(11.57, -30), (12.10, 20)]), keys(t, [(11.57, -30), (12.10, -20)]), keys(t, [(11.57, 0.35), (12.10, 0.05)]),
            roll=keys(t, [(11.57, 4), (12.10, 0)]))
        out["post"] = dict(POST_HASIL, flash=keys(t, [(11.57, 0.6), (11.72, 0.0)]))

    elif name == "split_bukti":
        L += room(blur_wall=16, blur_floor=12)
        L.append(dyn(kasur_kolong(860, 1800, 680), 1.04, blur=12))
        pct = keys(t, [(12.6, 8), (13.2, 100)])
        kk = ease((t - 12.3) / 0.5)
        left = (f'<g filter="none">{mini_kamar(t, False)}{mini_panels(1.0)}</g><rect x="-225" y="-262" width="450" height="455" rx="20" fill="#304070" opacity=".25"/>'
                + _mini_bar(100, "#e5484d", "LANTAI PENUH"))
        right = mini_kamar(t, True) + mini_panels(-kk) + _mini_bar(pct, "#2fd4a7", "LANTAI LEGA") + C.check(170, -120, t, 13.2, 40)
        L.append(dyn(f'<g transform="translate(260,240)">{C.split_vs(t, 12.10, left, right)}</g>', 1.0))
        L.append(dyn(motes(t, 800, 1100, 24), 0.6, blur=6))
        cam(keys(t, [(12.10, -40), (13.67, 40)]) + 12 * math.sin(t * 5), keys(t, [(12.10, 20), (13.67, -20)]),
            keys(t, [(12.10, -0.04), (13.67, 0.12)]), roll=keys(t, [(12.10, -1.5), (13.67, 1.5)]))
        out["post"] = dict(POST_HASIL)

    elif name == "jempol_cu":
        L += room(blur_wall=14)
        L[-1]["blur"] = 8
        sv, hands = sasa(800, 1710, t, mood="happy", ra=(150, -20), la=(-20, 20), blink=1.0 if 14.40 <= t < 14.5 else blink(t),
                         sq=squash(t, 14.16, 0.1))
        hx_, hy_ = hands["R"]
        thumb = (f'<g transform="translate({hx_:.0f},{hy_ - 10:.0f})"><rect x="-10" y="-60" width="22" height="50" rx="11" fill="#f1c19a" stroke="#d99f78" stroke-width="3"/>'
                 f'<circle cx="0" cy="0" r="26" fill="#f1c19a" stroke="#d99f78" stroke-width="3"/></g>')
        L.append(dyn(sv + thumb + C.sparkle(hx_ + 50, hy_ - 70, t, 14.2, 26), 1.0))
        L.append(fg_plant(blur=16))
        cam(0, keys(t, [(13.67, -60), (14.16, -70), (15.00, -60)]), keys(t, [(13.67, 0.38), (14.16, 0.38), (14.28, 0.48), (15.00, 0.44)]),
            zoom=keys(t, [(14.16, 1.0), (14.28, 1.06), (15.00, 1.0)]), roll=keys(t, [(13.67, -1), (15.00, 1)]))
        out["post"] = dict(POST_HASIL, bloom=0.6)
        ui_extra += bookmark(870, 1180, C.pop_scale(t, 14.9) if t < 15 else 1.0, t)
        if 14.16 <= t < 14.30:
            ui_extra += gc(t, k=0.5)

    elif name == "kartu_akhir":
        L += room(blur_wall=8)
        peek = keys(t, [(15.2, 0), (15.45, 40), (15.6, 0)])
        L.append(dyn(kasur_kolong(700, 1800, 820, kardus(800 - peek, 1795, -4, 0.6, dark=0.3) + koper_tidur(1100, 1790, 0.6, dark=0.7)), 1.04, blur=3))
        sv, _ = sasa(560, 1710, t, mood="happy", la=(-60, 40), ra=(-150, -20), rl=keys(t, [(15.5, -4), (15.6, 25), (15.8, -4)]))
        L.append(dyn(sv + C.sparkle(460, 1000, t, 15.65, 24), 1.0))
        L.append(dyn(f'<rect x="1430" y="1500" width="80" height="1100" rx="16" fill="#5d371f" stroke="{INK}" stroke-width="10"/>', 0.55, blur=14))
        cam(keys(t, [(15.00, -60), (16.20, 0)]), keys(t, [(15.00, -20), (16.20, -40)]), keys(t, [(15.00, 0.0), (16.20, 0.14)]),
            roll=keys(t, [(15.00, -2), (16.20, 1)]), sh=shake(t, 15.6, 0.15, 5))
        out["post"] = dict(POST_HASIL)
        ui_extra += bookmark(870, 1180, 1.0, t)

    out["ui"] = ui_title(t) + ui_extra + wipe(t) + sub(t) + wm()
    return out


def _pantulan_kedip(t):
    # bayangan mengedip duluan (10,85) sebelum Sasa asli (11,00)
    gw, gh = 168, 358
    inner = pantulan(t, sasa_on=False)
    svg, _ = C.person(0, gh - 10, s=0.5, flip=True, mood="happy", blink=1.0 if 10.85 <= t < 10.95 else 0.0, la=(30, 30), ra=(60, -100), **SASA)
    return inner + f'<g opacity=".88">{svg}</g>'


def _mini_bar(pct, col, label):
    w = 300
    return (f'<g transform="translate(0,-222)"><rect x="{-w / 2 - 12}" y="-26" width="{w + 24}" height="52" rx="26" fill="#0d1230" stroke="{col}" stroke-width="5"/>'
            f'<rect x="{-w / 2}" y="-16" width="{max(32, w * pct / 100):.0f}" height="32" rx="16" fill="{col}"/>'
            f'<text x="0" y="12" text-anchor="middle" font-family="Anton" font-size="30" fill="#fff" stroke="{INK}" stroke-width="5" paint-order="stroke">{label}</text></g>')


# ================================================================== AUDIO
SFX_PLAN = [  # (jenis, waktu_video, gain, potong_dtk) — 20 efek, semua sintetis tools/sfx.py (tanpa sampel berlisensi)
    ("knock", 0.55, 0.6, 0.15),        # pintu mentok koper "duk"
    ("bruk", 0.90, 0.8, None),         # kardus runtuh
    ("boing", 1.18, 0.5, None),        # kardus mendarat di kepala
    ("whoosh", 2.21, 0.4, None),       # wipe -> lantai penuh
    ("whoosh", 3.10, 0.35, None),      # wipe -> insert kaki
    ("tss", 3.30, 0.5, None),          # punchline tersandung
    ("whoosh", 4.05, 0.35, None),      # wipe -> indikator
    ("whoosh", 5.42, 0.5, None),       # whip pan -> trik KOLONG
    ("whoosh", 6.30, 0.35, None),      # wipe -> POV kolong
    ("ding", 7.22, 0.6, None),         # centang kolong
    ("pop", 7.80, 0.6, None),          # gantungan muncul (PINTU)
    ("whoosh", 8.62, 0.35, None),      # wipe -> OTS baju
    ("whoosh", 9.67, 0.35, None),      # wipe -> CERMIN
    ("whoosh", 11.40, 0.5, None),      # zoom tembus cermin
    ("whoosh", 12.10, 0.3, None),      # wipe -> split bukti
    ("ding", 13.20, 0.6, None),        # bukti lega + centang
    ("whoosh", 13.67, 0.3, None),      # wipe -> jempol
    ("pop", 14.16, 0.5, None),         # judul SAVE & FOLLOW
    ("whoosh", 15.00, 0.3, None),      # wipe -> kartu akhir
    ("sting", 15.70, 0.45, None),      # sting akhir
]


def audio_plan():
    return dict(dur=DUR, voice=f"suara/{ID}.wav", voice_offset=OFF, music_gain=0.16,
                sfx=[dict(nama=n, t=t, gain=g, potong=c) for n, t, g, c in SFX_PLAN])


def mix(video_in, video_out):
    import subprocess, numpy as np
    from scipy.io import wavfile
    from scipy.signal import butter, lfilter
    import sfx as SFX
    SR = 44100; N = int(DUR * SR)
    wd = os.path.dirname(os.path.abspath(video_out))
    mus = os.path.join(wd, "musik.wav")
    env = dict(os.environ, BPM="86", SEED="1223")
    subprocess.run([sys.executable, os.path.join(HERE, "make_music.py"), str(DUR), mus, ""], check=True, env=env)

    def load(p):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
        return np.frombuffer(raw, np.float32).astype(np.float64)
    v = load(os.path.join(ROOT, "suara", ID + ".wav"))
    b, a_ = butter(2, 80 / (SR / 2), "high"); v = lfilter(b, a_, v)
    # kompresor ringan
    envv = np.convolve(np.abs(v), np.ones(441) / 441, mode="same"); thr = np.percentile(envv, 90) * 0.6
    gain = np.where(envv > thr, (thr / (envv + 1e-9)) ** 0.35, 1.0); v = v * gain
    v = v / (np.sqrt(np.mean(v[np.abs(v) > 1e-3] ** 2)) + 1e-9) * 10 ** (-18 / 20)
    voice = np.zeros(N); s0 = int(OFF * SR); n = min(len(v), N - s0); voice[s0:s0 + n] = v[:n]
    fx = np.zeros(N)
    for nm, t, g, cut in SFX_PLAN:
        if True:
            x = SFX.make(nm, SR)
            if cut:
                x = x[:int(cut * SR)].copy(); f = int(0.01 * SR); x[-f:] *= np.linspace(1, 0, f)
            s = int(t * SR); e = min(N, s + len(x)); fx[s:e] += 0.8 * g * x[:e - s]
    m = load(mus)[:N]; m = np.pad(m, (0, N - len(m)))
    venv = np.convolve(np.abs(voice), np.ones(int(0.2 * SR)) / int(0.2 * SR), mode="same")
    side = 1 - 0.35 * np.clip(venv / (venv.max() + 1e-9) * 4, 0, 1)
    mixd = voice + fx + 0.16 * (m / (np.abs(m).max() + 1e-9)) * side * 1.0
    mixd /= max(1.0, np.abs(mixd).max() / 0.95)
    raw = os.path.join(wd, "mix_raw.wav"); wavfile.write(raw, SR, (mixd * 32767).astype(np.int16))
    LIM = "alimiter=limit=0.72:attack=3:release=60:level=false"
    # loudnorm 2 lintasan (linear) agar tepat −14 LUFS pada klip pendek
    tgt = -14.0; boost = 0.0
    for _ in range(3):   # loudnorm TP −2 + limiter akhir; target dikoreksi sampai hasil akhir ≈ −14 LUFS
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", LIM + f",loudnorm=I={tgt:.2f}:TP=-2.0:LRA=11:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        mj = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
        ln = LIM + (f",loudnorm=I={tgt:.2f}:TP=-2.0:LRA=11:measured_I={mj['input_i']}:measured_TP={mj['input_tp']}:measured_LRA={mj['input_lra']}:"
                    f"measured_thresh={mj['input_thresh']}:offset={mj['target_offset']}:linear=true")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video_in, "-i", raw, "-map", "0:v", "-map", "1:a",
                        "-af", ln + f",volume={boost:.2f}dB,alimiter=limit=0.79:attack=1:release=50:level=false", "-ar", "44100", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", "-movflags", "+faststart", video_out], check=True)
        e = subprocess.run(["ffmpeg", "-hide_banner", "-i", video_out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        e = e[e.rfind("Summary:"):]
        I = float(e.split("I:")[1].split("LUFS")[0]); tp = float(e.split("Peak:")[1].split("dBFS")[0])
        print(f"  boost {boost:.2f} dB -> I {I} LUFS, true peak {tp} dBFS")
        if abs(I + 14) <= 0.3 and tp <= -1.0:
            break
        boost = min(3.0, boost + (-14 - I) * 1.1)
    json.dump(dict(audio_plan(), music="musik.wav (make_music.py BPM 86 SEED 1223)", master=f"alimiter 0.72 -> loudnorm I=-14 TP=-2 (2 lintasan) -> volume {boost:+.2f} dB -> alimiter 0.79; hasil I {I} LUFS, true peak {tp} dBFS",
                   sampel_berlisensi="tidak ada (semua SFX sintetis tools/sfx.py)"),
              open(os.path.join(wd, "audio.json"), "w"), indent=1, ensure_ascii=False)
    print("ok", video_out)


if __name__ == "__main__":
    if sys.argv[1] == "--still":
        P.still(S, float(sys.argv[2]), sys.argv[3])
    elif sys.argv[1] == "--audio":
        print(json.dumps(audio_plan(), indent=1))
    elif sys.argv[1] == "--mix":
        mix(sys.argv[2], sys.argv[3])
    else:
        P.render(os.path.abspath(__file__), "S", DUR, sys.argv[1], workers=int(sys.argv[2]) if len(sys.argv) > 2 else 1)
