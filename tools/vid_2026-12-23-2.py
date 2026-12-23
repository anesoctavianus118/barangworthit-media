#!/usr/bin/env python3
"""barangworthit 2026-12-23-2 — "Sayur cepat layu di kulkas" (2.5D, panggung.py). 18,8 dtk, 17 shot.
Tokoh: Rani (cerita.person, BUKAN Bimo). Narator Nika (suara mulai +0,35).
Pakai: python3 tools/vid_2026-12-23-2.py out.mp4 [workers] | --still T f.png | --audio | --mix video_bisu.mp4 final.mp4"""
import math, sys, os, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "bimo", "tools"))
import cerita as C
import panggung as P
from panggung import static, dyn, keys, handheld, shake, squash, ease, ease_out
from bimo_set import uap, debu, motes, tanaman, garis_cepat, INK

DUR = 18.8
OFF = 0.35
ALIGN = [[0.0, 2.4], [3.01, 5.35], [5.62, 6.76], [7.22, 10.02], [10.28, 11.56], [12.08, 13.29], [13.72, 15.24], [15.75, 17.9]]
SPEAK = [(a + OFF, b + OFF) for a, b in ALIGN]
NASKAH = json.load(open(os.path.join(ROOT, "naskah", "2026-12-23-2.json")))
# segmen bicara (waktu wav) per chunk — dipecah di jeda dalam kalimat (silencedetect −32 dB d=0,06)
SEG = {0: [("Baru beli sayur,", 0.0, 1.14), ("dua hari udah layu?", 1.38, 2.40)],
       3: [("bungkus", 7.22, 8.10), ("pakai tisu", 8.48, 9.50), ("dapur,", 9.61, 9.93)]}
SUBS = []   # (teks tampil, tampil_a, tampil_b, [(subteks, bicara_a, bicara_b)])
for i, (txt, (sa, sb)) in enumerate(zip(NASKAH["chunks"], SPEAK)):
    end = SPEAK[i + 1][0] - 0.05 if i + 1 < len(SPEAK) else DUR
    segs = [(st, a + OFF, b + OFF) for st, a, b in SEG.get(i, [(txt, sa - OFF, sb - OFF)])]
    assert " ".join(x[0] for x in segs) == txt
    if i == 0:   # tampil sebagai 2 baris-potongan terpisah
        SUBS.append((segs[0][0], max(0.0, segs[0][1] - 0.06), segs[1][1] - 0.05, [segs[0]]))
        SUBS.append((segs[1][0], segs[1][1] - 0.05, end, [segs[1]]))
    else:
        SUBS.append((txt, max(0.0, sa - 0.06), end, segs))
CHUNKS = [(s_[0], s_[1], s_[2], s_[3][0][1], s_[3][-1][2]) for s_ in SUBS]


def subtitle(t, y=1640):
    """Sama gaya C.subtitle, tetapi waktu sorot kata dihitung per segmen bicara."""
    for text, a, b, segs in SUBS:
        if a <= t < b:
            times = []
            for st, sa, sb in segs:
                times += C.word_times(st, sa, sb + 0.15)[1]
            words = text.split()
            idx = max((i for i, tt in enumerate(times) if tt <= t), default=0)
            rows = C._wrap(words)
            sc = 0.9 + 0.1 * C.ease_back(C.prog(t, a, .25))
            op = C.ease_out(C.prog(t, a, .12)) * (1 - C.prog(t, b - 0.08, .08))
            out = f'<g opacity="{op:.3f}" transform="translate(540,{y}) scale({sc:.3f}) translate(-540,{-y})">'
            k = 0
            for r, row in enumerate(rows):
                yy = y + r * 84 - (len(rows) - 1) * 42
                spans = []
                for w in row:
                    spans.append(f'<tspan fill="{C.ORANGE if k == idx else C.WHITE}">{C.esc(w)}</tspan>'); k += 1
                out += (f'<text x="540" y="{yy}" xml:space="preserve" text-anchor="middle" font-family="Inter" font-weight="800" font-size="70" '
                        f'stroke="#0a0a12" stroke-width="12" stroke-linejoin="round" paint-order="stroke">{" ".join(spans)}</text>')
            return out + "</g>"
    return ""

SHOTS = [(0.00, "kulkas_banting"), (1.30, "daun_hidung"), (2.75, "tanya_whip"), (3.36, "flashback_keran"),
         (4.60, "lempar_kulkas"), (5.15, "dalam_kulkas"), (5.97, "tepok_tangan"), (7.11, "tisu_robek"),
         (7.57, "ots_bedong"), (8.40, "topdown_lipat"), (9.35, "sawi_bobo"), (10.37, "wadah_klik"),
         (11.91, "waktu_berlalu"), (12.43, "cuci_wajan"), (14.07, "split_bukti"), (15.85, "cta_pilih"),
         (17.35, "cta_tunjuk")]

SKIN, SKIN_D = "#f1c19a", "#d99f78"
RANI = dict(hair_style="long", shirt="#ff8a5c", pants="#34507e", eyes=1.25)


def shot_at(t):
    cur = SHOTS[0]
    for s in SHOTS:
        if t >= s[0]:
            cur = s
    i = SHOTS.index(cur)
    return cur[1], cur[0], (SHOTS[i + 1][0] if i + 1 < len(SHOTS) else DUR)


def seed_of(name):
    return sum(map(ord, name)) % 50


def OFS(svg):
    return '<g transform="translate(260,240)">' + svg + '</g>'


def lerp_col(a, b, k):
    k = max(0.0, min(1.0, k))
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(x + (y - x) * k):02x}" for x, y in zip(ca, cb))


# ------------------------------------------------------------------ tokoh
def ik(side, x, y, tx, ty, s=1.0):
    """Sudut lengan (a1, a2) person() agar tangan mencapai (tx, ty) layar; siku ke arah luar."""
    sx, sy = side * 58, -452
    dx, dy = (tx - x) / s - sx, (ty - y) / s - sy
    d = max(8.0, min(218.0, math.hypot(dx, dy)))
    phi = math.atan2(dx, dy)
    ca = (112 ** 2 + d ** 2 - 108 ** 2) / (2 * 112 * d)
    al = math.acos(max(-1.0, min(1.0, ca)))
    a1 = phi - side * al
    ex, ey = sx + 112 * math.sin(a1), sy + 112 * math.cos(a1)
    hx, hy = sx + d * math.sin(phi), sy + d * math.cos(phi)
    af = math.atan2(hx - ex, hy - ey)
    return math.degrees(a1), math.degrees(af - a1)


def blink(t):
    return 1.0 if (t % 3.1) < 0.1 else 0.0


def rani(x, y, t, s=1.0, sq=(1.0, 1.0), rot=0.0, L=None, R=None, **pose):
    """Rani + napas. L/R = titik tangan (layar) -> IK."""
    if L is not None:
        pose["la"] = ik(-1, x, y, L[0], L[1], s)
    if R is not None:
        pose["ra"] = ik(1, x, y, R[0], R[1], s)
    pose.setdefault("blink", blink(t)); pose.setdefault("talk", 0.0)
    by = 1 + 0.014 * math.sin(t * 2.6)
    svg, hands = C.person(x, y, s=s, **pose, **RANI)
    return (f'<g transform="translate({x},{y}) rotate({rot:.2f}) scale({sq[0]:.3f},{sq[1] * by:.3f}) translate({-x},{-y})">{svg}</g>'), hands


# ------------------------------------------------------------------ aset baru
def sawi(x, y, s=1.0, layu=0.0, basah=0.0, mata=None, zzz=0.0, t=0.0, rot=0.0, flex=0.0, peek=0.0):
    """Sawi/pakcoy: (x,y) = pangkal batang. layu 0..1 daun melorot satu per satu + warna kusam.
    mata: None|'tidur'|'buka'|'lemas'. flex = 2 daun ditekuk seperti lengan (pamer otot)."""
    col = lerp_col("#3fbf4a", "#a8a94a", layu); dark = lerp_col("#2a8f37", "#7b7a33", layu)
    bend = 34 * C.ease_back(min(1.0, layu * 1.2))
    out = [f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s:.3f})">']
    out.append(f'<ellipse cx="0" cy="6" rx="62" ry="12" fill="#000" opacity=".18"/>')
    spec = [(0, 228, 74, 0), (-18, 206, 66, 1), (18, 206, 66, 2), (-40, 176, 60, 3), (40, 176, 60, 4)]
    leaves = []
    for ang, Ln, wd, order in spec:
        side = 1 if ang >= 0 else -1
        if ang == 0:
            side = 1
        li = max(0.0, min(1.0, layu * 1.6 - order * 0.15))
        a = ang + side * (52 if ang == 0 else 70) * C.ease_back(li)
        if flex > 0 and abs(ang) == 40:
            a = ang + side * 25 * flex
        if peek and order == 4:
            a += 30 * peek
        Ln *= 1 - 0.1 * layu
        w = wd * (1 - 0.15 * layu)
        blade = (f'M0 -36 C{-w:.0f} {-Ln * .35:.0f} {-w * .95:.0f} {-Ln * .95:.0f} 0 {-Ln:.0f} '
                 f'C{w * .95:.0f} {-Ln * .95:.0f} {w:.0f} {-Ln * .35:.0f} 0 -36 Z')
        g = (f'<g transform="translate({bend:.1f},-118) rotate({a:.1f})">'
             f'<path d="M-9 30 L-6 {-Ln * .7:.0f} L6 {-Ln * .7:.0f} L9 30 Z" fill="#eef6dc" stroke="{INK}" stroke-width="5"/>'
             f'<path d="{blade}" fill="{col}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
             f'<path d="M0 -40 Q{w * .3:.0f} {-Ln * .55:.0f} 0 {-Ln * .88:.0f}" stroke="#eaf6d2" stroke-width="7" fill="none" stroke-linecap="round"/>'
             f'<path d="M{-w * .45:.0f} {-Ln * .45:.0f} Q{-w * .2:.0f} {-Ln * .6:.0f} {-w * .5:.0f} {-Ln * .75:.0f}" stroke="{dark}" stroke-width="4" fill="none" opacity=".6"/>')
        if layu > 0.5:
            g += f'<circle cx="{w * .3:.0f}" cy="{-Ln * .6:.0f}" r="9" fill="#8a7a2a" opacity="{(layu - .5) * 1.2:.2f}"/>'
        if basah > 0:
            g += f'<ellipse cx="{-w * .3:.0f}" cy="{-Ln * .5:.0f}" rx="7" ry="11" fill="#fff" opacity=".7"/>'
        g += '</g>'
        leaves.append((order, g))
    for _, g in sorted(leaves, key=lambda z: -z[0] if z[0] else 99):
        out.append(g)
    # batang putih
    out.append(f'<path d="M-34 0 Q-40 -60 {-46 + bend:.1f} -122 L{46 + bend:.1f} -122 Q40 -60 34 0 Q0 10 -34 0 Z" fill="#f3f8e6" stroke="{INK}" stroke-width="6"/>')
    out.append(f'<path d="M-12 -6 Q-14 -60 {-14 + bend:.1f} -110 M14 -6 Q14 -60 {16 + bend:.1f} -110" stroke="#cfe3b0" stroke-width="5" fill="none"/>')
    if basah > 0:
        for k, dx in enumerate((-80, 6, 86)):
            ph = (t * 1.5 + k * 0.37) % 1
            out.append(f'<path transform="translate({dx + bend},{-150 + ph * 190:.0f})" d="M0 -16 Q12 2 0 10 Q-12 2 0 -16 Z" fill="#8fd3ff" stroke="{INK}" stroke-width="3" opacity="{basah * (1 - ph):.2f}"/>')
    if mata:
        fy, fx = -168, bend
        if mata == "tidur":
            out.append(f'<path d="M{fx - 34} {fy} q12 12 24 0 M{fx + 10} {fy} q12 12 24 0" stroke="{INK}" stroke-width="6" fill="none" stroke-linecap="round"/>'
                       f'<ellipse cx="{fx - 36}" cy="{fy + 18}" rx="10" ry="6" fill="#ff8a8a" opacity=".6"/><ellipse cx="{fx + 36}" cy="{fy + 18}" rx="10" ry="6" fill="#ff8a8a" opacity=".6"/>'
                       f'<path d="M{fx - 8} {fy + 24} q8 6 16 0" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
        elif mata == "buka":
            eh = max(0.1, 1 - blink(t + 1.3))
            out.append(f'<ellipse cx="{fx - 20}" cy="{fy}" rx="9" ry="{12 * eh:.1f}" fill="{INK}"/><ellipse cx="{fx + 20}" cy="{fy}" rx="9" ry="{12 * eh:.1f}" fill="{INK}"/>'
                       f'<path d="M{fx - 12} {fy + 20} q12 12 24 0" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
        elif mata == "lemas":
            out.append(f'<path d="M{fx - 30} {fy - 6} l14 12 M{fx - 30} {fy + 6} l14 -12 M{fx + 16} {fy - 6} l14 12 M{fx + 16} {fy + 6} l14 -12" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
                       f'<path d="M{fx - 12} {fy + 28} q12 -10 24 0" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
    if zzz > 0:
        for k in range(3):
            ph = (t * 0.8 + k / 3) % 1
            out.append(f'<text x="{bend + 70 + 30 * k + 20 * ph:.0f}" y="{-250 - 90 * ph:.0f}" font-family="Anton" font-size="{40 + 14 * k}" fill="#fff" '
                       f'stroke="{INK}" stroke-width="6" paint-order="stroke" opacity="{zzz * (1 - ph) :.2f}">z</text>')
    return "".join(out) + "</g>"


def cipratan(x, y, t, start, n=18, spread=360, seed=3, col="#bfe6ff", dur=0.9):
    """Tetes air kecil memercik (balistik + gravitasi)."""
    import random
    k = t - start
    if k < 0 or k > dur:
        return ""
    r = random.Random(seed); o = []
    for i in range(n):
        vx = r.uniform(-1, 1) * spread * 1.6; vy = -r.uniform(300, 900)
        px = x + vx * k; py = y + vy * k + 1800 * k * k
        rr = r.uniform(6, 13)
        o.append(f'<path transform="translate({px:.0f},{py:.0f}) rotate({math.degrees(math.atan2(vy + 3600 * k, vx)) - 90:.0f}) scale({rr / 12:.2f})" '
                 f'd="M0 -18 Q14 2 0 12 Q-14 2 0 -18 Z" fill="{col}" stroke="{INK}" stroke-width="3" opacity="{1 - k / dur:.2f}"/>')
    return "".join(o)


def daun(x, y, rot, s=1.0, col="#a8a94a"):
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s:.3f})">'
            f'<path d="M0 22 C-16 8 -16 -16 0 -26 C16 -16 16 8 0 22 Z" fill="{col}" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M0 20 L0 -20" stroke="#eaf6d2" stroke-width="3"/></g>')


def meja(sink_x=770, top=1236):
    """Meja dapur (koordinat layar) + bak cuci."""
    return (f'<rect x="-60" y="{top + 30}" width="1200" height="420" fill="#8a5a3c" stroke="{INK}" stroke-width="7"/>'
            f'<rect x="-60" y="{top + 30}" width="1200" height="40" fill="#000" opacity=".15"/>'
            + "".join(f'<rect x="{x0}" y="{top + 90}" width="250" height="320" rx="12" fill="none" stroke="#6e4429" stroke-width="7"/>'
                      f'<rect x="{x0 + 200}" y="{top + 140}" width="14" height="70" rx="7" fill="#e8c060" stroke="{INK}" stroke-width="3"/>' for x0 in (-20, 290, 600, 910))
            + f'<rect x="-60" y="{top}" width="1200" height="34" rx="6" fill="#b07a52" stroke="{INK}" stroke-width="7"/>'
            f'<ellipse cx="{sink_x}" cy="{top + 15}" rx="135" ry="14" fill="#8a96ad" stroke="{INK}" stroke-width="5"/>'
            f'<ellipse cx="{sink_x}" cy="{top + 18}" rx="110" ry="8" fill="#5f6a80"/>')


def keran(x, y, on=0.0, t=0.0, drop_y=None, top=1236):
    """Keran: kaki di meja (x, top), mulut keran di (x-110, y)."""
    nx = x - 110
    p = f'M{x} {top} L{x} {y - 70} Q{x} {y - 120} {x - 50} {y - 120} L{nx} {y - 120} L{nx} {y}'
    s = [f'<path d="{p}" stroke="{INK}" stroke-width="46" fill="none" stroke-linejoin="round"/>',
         f'<path d="{p}" stroke="#c5cee0" stroke-width="32" fill="none" stroke-linejoin="round"/>',
         f'<path d="M{x - 6} {top - 10} L{x - 6} {y - 80}" stroke="#fff" stroke-width="6" opacity=".7"/>',
         f'<rect x="{x - 14}" y="{y - 175}" width="28" height="50" rx="8" fill="#e5484d" stroke="{INK}" stroke-width="5"/>',
         f'<rect x="{x - 30}" y="{top - 14}" width="60" height="18" rx="6" fill="#9aa6bf" stroke="{INK}" stroke-width="5"/>']
    if on > 0.02:
        w = 26 * on
        pts = []
        for i in range(0, 13):
            yy = y + (top + 14 - y) * i / 12
            pts.append((nx - w / 2 + 4 * math.sin(t * 30 + i * 1.3), yy))
        back = [(nx + w / 2 + 4 * math.sin(t * 33 + i * 1.1), y + (top + 14 - y) * i / 12) for i in range(12, -1, -1)]
        d = "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts + back) + " Z"
        s.append(f'<path d="{d}" fill="#bfe6ff" opacity=".85" stroke="#7fc0ec" stroke-width="3"/>')
        s.append(f'<ellipse cx="{nx}" cy="{top + 14}" rx="{40 * on:.0f}" ry="9" fill="#e6f6ff" opacity=".8"/>')
    if drop_y is not None:
        s.append(f'<path transform="translate({nx},{drop_y:.1f})" d="M0 -18 Q14 2 0 12 Q-14 2 0 -18 Z" fill="#8fd3ff" stroke="{INK}" stroke-width="4"/>')
    return "".join(s)


def tisu_gulung(x, y, spin=0.0, juntai=0.0, s=1.0):
    o = [f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.3f})">']
    if juntai > 1:
        sw = 10 * math.sin(spin * 0.01)
        o.append(f'<path d="M-100 40 L100 40 L{100 + sw:.1f} {40 + juntai:.0f} L{-100 + sw:.1f} {40 + juntai:.0f} Z" fill="#fbfbf3" stroke="{INK}" stroke-width="6"/>')
        yy = 150
        while yy < juntai:
            o.append(f'<line x1="-96" y1="{40 + yy}" x2="96" y2="{40 + yy}" stroke="#b9b9ad" stroke-width="4" stroke-dasharray="10 8"/>')
            yy += 120
        for i in range(int(juntai / 40)):
            o.append(f'<circle cx="{-70 + (i * 53) % 140}" cy="{70 + i * 40}" r="4" fill="#d7d7cb"/>')
    o.append(f'<rect x="-110" y="-62" width="220" height="124" rx="22" fill="#fbfbf3" stroke="{INK}" stroke-width="7"/>')
    for k in range(4):
        yy = -50 + ((k * 31 + spin * 0.35) % 100)
        o.append(f'<line x1="-96" y1="{yy:.0f}" x2="96" y2="{yy:.0f}" stroke="#d2d2c6" stroke-width="5"/>')
    o.append(f'<ellipse cx="110" cy="0" rx="24" ry="62" fill="#efefe4" stroke="{INK}" stroke-width="6"/>'
             f'<ellipse cx="110" cy="0" rx="10" ry="24" fill="#c9965f" stroke="{INK}" stroke-width="4"/>')
    return "".join(o) + "</g>"


def bedong(x, y, k1, k2, k3, isi="", sc=1.0, persp=1.0):
    """Lembar tisu dapur + 3 lipatan (kiri, kanan, bawah) yang menutup isi (koordinat lokal, pusat 0,0)."""
    def flap(col):
        return f'<path d="M0 -190 L200 -140 L200 150 L0 190 Z" fill="{col}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>' \
               f'<circle cx="60" cy="-40" r="5" fill="#d7d7cb"/><circle cx="120" cy="40" r="5" fill="#d7d7cb"/><circle cx="70" cy="110" r="5" fill="#d7d7cb"/>'
    o = [f'<g transform="translate({x:.1f},{y:.1f}) scale({sc:.3f},{sc * persp:.3f})">',
         f'<rect x="-210" y="-200" width="420" height="400" rx="10" fill="#fbfbf3" stroke="{INK}" stroke-width="6"/>']
    for i in range(16):
        o.append(f'<circle cx="{-170 + (i * 97) % 340}" cy="{-160 + (i * 61) % 320}" r="5" fill="#dcdcd0"/>')
    o.append(isi)
    for k, hx, sgn in ((k1, -210, 1), (k2, 210, -1)):
        sxv = sgn * (-1 + 2 * ease(k))
        col = "#efefe4" if ease(k) > 0.5 else "#fbfbf3"
        if abs(sxv) > 0.03:
            o.append(f'<g transform="translate({hx},0) scale({sxv:.3f},1)">{flap(col)}</g>')
    syv = -1 + 2 * ease(k3)
    if abs(syv) > 0.03:
        o.append(f'<g transform="translate(0,200) scale(1,{syv:.3f})"><path d="M-210 0 L210 0 L170 -200 L-170 -200 Z" fill="{"#efefe4" if ease(k3) > .5 else "#fbfbf3"}" '
                 f'stroke="{INK}" stroke-width="6" stroke-linejoin="round"/></g>')
    return "".join(o) + "</g>"


def bundel(x, y, s=1.0, rot=0.0):
    """Sawi terbungkus tisu (hasil bedong) untuk dimasukkan ke wadah."""
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s:.3f})">'
            + sawi(0, 40, 0.7, mata="tidur") +
            f'<path d="M-80 -30 L80 -30 L70 60 Q0 80 -70 60 Z" fill="#fbfbf3" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M-80 -30 L0 40 L80 -30" fill="none" stroke="#cfcfc3" stroke-width="5"/></g>')


def wadah(x, y, tutup=1.0, isi="", sq=(1.0, 1.0), lid_jump=0.0):
    w, h = 360, 220
    lid_y = -150 * (1 - tutup) - lid_jump
    lid_r = 14 * (1 - tutup)
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({sq[0]:.3f},{sq[1]:.3f})">'
            f'<rect x="{-w / 2}" y="{-h}" width="{w}" height="{h}" rx="26" fill="#ffffff" opacity=".3"/>'
            f'{isi}'
            f'<rect x="{-w / 2}" y="{-h}" width="{w}" height="{h}" rx="26" fill="#d9f0ff" fill-opacity=".35" stroke="{INK}" stroke-width="8"/>'
            f'<rect x="{-w / 2 + 8}" y="{-h + 8}" width="{w - 16}" height="{h - 16}" rx="20" fill="none" stroke="#8fd3ff" stroke-width="6"/>'
            f'<path d="M{-w / 2 + 30} {-h + 30} L{-w / 2 + 30} {-40}" stroke="#fff" stroke-width="10" stroke-linecap="round" opacity=".8"/>'
            f'<g transform="translate(0,{lid_y:.1f}) rotate({lid_r:.1f})">'
            f'<rect x="{-w / 2 - 16}" y="{-h - 30}" width="{w + 32}" height="42" rx="14" fill="#4e9dff" stroke="{INK}" stroke-width="7"/>'
            f'<rect x="{-w / 2 - 26}" y="{-h - 20}" width="22" height="34" rx="6" fill="#3a7de0" stroke="{INK}" stroke-width="5"/>'
            f'<rect x="{w / 2 + 4}" y="{-h - 20}" width="22" height="34" rx="6" fill="#3a7de0" stroke="{INK}" stroke-width="5"/></g></g>')


def wajan(x, y, t):
    fl = "".join(f'<path transform="translate({x - 60 + i * 60},{y + 52}) scale(1,{0.8 + 0.3 * abs(math.sin(t * 17 + i * 2)):.2f})" d="M0 0 Q-16 -10 0 -44 Q16 -10 0 0 Z" fill="#5cc8ff" stroke="#2a6fd8" stroke-width="3"/>' for i in range(3))
    return (f'<rect x="{x - 160}" y="{y + 50}" width="320" height="34" rx="10" fill="#3b3f52" stroke="{INK}" stroke-width="6"/>' + fl +
            f'<path d="M{x + 130} {y - 6} L{x + 300} {y - 40}" stroke="{INK}" stroke-width="30" stroke-linecap="round"/>'
            f'<path d="M{x + 130} {y - 6} L{x + 300} {y - 40}" stroke="#6e4429" stroke-width="18" stroke-linecap="round"/>'
            f'<path d="M{x - 160} {y - 10} Q{x} {y + 80} {x + 160} {y - 10} Z" fill="#2a2a35" stroke="{INK}" stroke-width="7"/>'
            f'<ellipse cx="{x}" cy="{y - 10}" rx="160" ry="30" fill="#3a3a48" stroke="{INK}" stroke-width="7"/>')


def ikon_keran(s=0.5):
    return (f'<g transform="scale({s})"><path d="M60 80 L60 -40 Q60 -80 20 -80 L-50 -80 L-50 -20" stroke="{INK}" stroke-width="40" fill="none"/>'
            f'<path d="M60 80 L60 -40 Q60 -80 20 -80 L-50 -80 L-50 -20" stroke="#c5cee0" stroke-width="26" fill="none"/>'
            f'<rect x="-64" y="0" width="28" height="100" rx="10" fill="#8fd3ff"/></g>')


def ikon_wadah(s=0.5):
    return (f'<g transform="scale({s})"><rect x="-110" y="-30" width="220" height="130" rx="20" fill="#d9f0ff" stroke="{INK}" stroke-width="10"/>'
            f'<rect x="-124" y="-62" width="248" height="34" rx="12" fill="#4e9dff" stroke="{INK}" stroke-width="9"/>'
            f'<path d="M-50 60 Q0 -10 50 60" fill="#3fbf4a" stroke="{INK}" stroke-width="7"/></g>')


def papan(x, y, ikon, lines, sc=1.0, rot=0.0):
    if sc <= 0.01:
        return ""
    ic = ikon_keran(0.62) if ikon == "keran" else ikon_wadah(0.62)
    txt = "".join(f'<text x="0" y="{70 + i * 84}" text-anchor="middle" font-family="Anton" font-size="82" fill="{INK}">{C.esc(l)}</text>' for i, l in enumerate(lines))
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.2f}) scale({sc:.3f})">'
            f'<rect x="-238" y="-185" width="476" height="385" rx="30" fill="#ffffff" stroke="{INK}" stroke-width="9"/>'
            f'<g transform="translate(0,-95)">{ic}</g>{txt}</g>')


def cap_x(x, y, sc):
    if sc <= 0.01:
        return ""
    return (f'<g transform="translate({x},{y}) rotate(-10) scale({sc:.3f})"><circle r="84" fill="none" stroke="{INK}" stroke-width="40"/>'
            f'<circle r="84" fill="none" stroke="#e5484d" stroke-width="26"/>'
            f'<path d="M-46 -46 L46 46 M46 -46 L-46 46" stroke="{INK}" stroke-width="42" stroke-linecap="round"/>'
            f'<path d="M-46 -46 L46 46 M46 -46 L-46 46" stroke="#e5484d" stroke-width="28" stroke-linecap="round"/></g>')


def dapur_svg(morning=0.0):
    lemari = ('<g>' + "".join(
        f'<rect x="{x0}" y="560" width="160" height="250" rx="10" fill="#6e4a8a" stroke="{INK}" stroke-width="7"/>'
        f'<rect x="{x0 + 120}" y="660" width="12" height="60" rx="6" fill="#e8c060"/>' for x0 in (700, 870)) +
        '<rect x="690" y="540" width="350" height="26" rx="6" fill="#5a3a72" stroke="#0a0a12" stroke-width="6"/>'
        '<rect x="420" y="880" width="220" height="16" rx="6" fill="#6a4630" stroke="#0a0a12" stroke-width="5"/>'
        '<rect x="440" y="820" width="40" height="60" rx="8" fill="#e5484d" stroke="#0a0a12" stroke-width="4"/>'
        '<rect x="494" y="800" width="44" height="80" rx="8" fill="#ffd34d" stroke="#0a0a12" stroke-width="4"/>'
        '<circle cx="590" cy="852" r="28" fill="#3fbf5a" stroke="#0a0a12" stroke-width="4"/></g>')
    return ('<g transform="translate(800,1570) scale(1.5) translate(-540,-1330)">' + C.DEFS +
            C.room(0, morning=morning, tiles=True, poster=False) + lemari + '</g>')


DAPUR = dapur_svg(0.0)
DAPUR_PAGI = dapur_svg(1.0)


def L_dapur(blur=8.0, d=2.0, alpha=1.0, pagi=False):
    return static("dapur_pagi" if pagi else "dapur", DAPUR_PAGI if pagi else DAPUR, d, 1600, 2400, blur=blur, alpha=alpha)


def FG_POT(x, blur=14.0, d=0.55):
    return static(f"pot{x}", OFS(tanaman(x, 1900, 1.3)), d, 1600, 2400, blur=blur)


KULKAS_DALAM = ('<rect width="1600" height="2400" fill="#dbe8f8"/>'
                '<path d="M0 0 L260 300 L260 2100 L0 2400 Z" fill="#c3d3ea"/><path d="M1600 0 L1340 300 L1340 2100 L1600 2400 Z" fill="#c3d3ea"/>'
                '<rect x="260" y="300" width="1080" height="1800" fill="#eaf3ff"/>'
                + "".join(f'<path d="M0 {y} L1600 {y} L1600 {y + 46} L0 {y + 46} Z" fill="#b8c7dd" stroke="#0a0a12" stroke-width="6" opacity=".95"/>' for y in (560, 1560)) +
                '<rect x="700" y="300" width="200" height="40" rx="12" fill="#fff6c9"/><ellipse cx="800" cy="340" rx="300" ry="120" fill="#fff6c9" opacity=".35"/>')

PAPAN_KAYU = ('<rect width="1600" height="2400" fill="#b07a52"/>'
              + "".join(f'<path d="M0 {y} Q400 {y + 30 * math.sin(y)} 800 {y} T1600 {y}" stroke="#8a5a3c" stroke-width="{6 + (y % 3) * 3}" fill="none" opacity=".7"/>' for y in range(40, 2400, 90))
              + '<ellipse cx="420" cy="700" rx="60" ry="26" fill="none" stroke="#7a4a2e" stroke-width="6"/>'
              '<ellipse cx="1240" cy="1900" rx="50" ry="22" fill="none" stroke="#7a4a2e" stroke-width="6"/>')


# ------------------------------------------------------------------ UI
def wm():
    return ('<text x="40" y="74" font-family="Inter" font-weight="800" font-size="36" fill="#fff" stroke="#0a0a12" stroke-width="6" '
            'paint-order="stroke" opacity=".9">@barangworthit.id</text>')


TITLES = [(NASKAH["titles"][0][0], NASKAH["titles"][0][1], 0.35, 2.6),
          (NASKAH["titles"][1][0], NASKAH["titles"][1][1], 3.36, 5.6),
          (NASKAH["titles"][2][0], NASKAH["titles"][2][1], 7.40, 10.25),
          (NASKAH["titles"][3][0], NASKAH["titles"][3][1], 17.40, None)]


WIPES = [(3.36, "#ffd34d"), (7.11, "#ff8a5c"), (12.43, "#ffd34d")]   # sapuan warna pengganti kilat


def sapuan(t):
    """Pita warna miring menyapu layar kiri->kanan selama 0,3 dtk di sekitar potongan (bukan kilat putih)."""
    for c, col in WIPES:
        k = (t - (c - 0.15)) / 0.3   # 0,3 dtk, pita ±1100 px: tidak pernah menutup layar penuh
        if 0 <= k <= 1:
            cx = -1000 + k * 3080
            return (f'<polygon points="{cx - 400:.0f},-50 {cx + 700:.0f},-50 {cx + 500:.0f},1970 {cx - 600:.0f},1970" fill="{col}" opacity=".72"/>'
                    f'<polygon points="{cx + 700:.0f},-50 {cx + 760:.0f},-50 {cx + 560:.0f},1970 {cx + 500:.0f},1970" fill="#0a0a12" opacity=".5"/>')
    return ""


def ui(t, extra=""):
    extra = sapuan(t) + extra
    top = "".join(C.title(t, s, big, a, e, y=230) for s, big, a, e in TITLES)
    return extra + top + subtitle(t, y=1640) + wm()


FLASH_CUT = {"split_bukti": 0.25, "cta_tunjuk": 0.22}          # kilat lembut hanya di 2 potongan penting
WHIP_IN = {"daun_hidung": -480, "tisu_robek": 480, "wadah_klik": -480, "cta_pilih": -520}   # whip pan masuk pengganti kilat
MASALAH = dict(tint=(150, 190, 255, 0.18), sat=0.85, bloom=0.4)
FLASH = dict(tint=(255, 190, 120, 0.35), sat=0.55, bright=1.04, bloom=0.4)
TRIK = dict(tint=(255, 220, 170, 0.08), sat=1.08, bloom=0.4)


def camk(lt, pts):
    """pts = [(lt, (x,y,z,zoom,roll)), ...]"""
    return keys(lt, pts)


# ------------------------------------------------------------------ shot
def S(t):
    name, a, b = shot_at(t)
    lt = t - a
    amp = 6
    hx, hy, hr = handheld(t, amp, seed=seed_of(name))
    Ls = []
    post = dict(TRIK)
    extra = ""
    sh = (0.0, 0.0, 0.0)

    if name == "kulkas_banting":
        post = dict(MASALAH, rays=(780, 1000, 0.35, (170, 210, 255)), bloom=0.5)
        ly = keys(lt, [(0.35, 0.0), (1.1, 1.0)])
        ok = 0.6 + 0.4 * ease_out(lt / 0.25)
        Ls.append(L_dapur(6))
        Ls.append(dyn(OFS(C.fridge(760, open_k=ok, glow=1, inside=sawi(10, -92, 0.85, layu=ly, mata="lemas" if ly > 0.6 else None, t=t))), 1.0))
        k = C.prog(t, 0.25, 0.65)
        mood = "shock" if t >= 0.9 else "normal"
        pose = dict(L=(330, 870), R=(430, 870)) if t >= 0.9 else dict(la=(-8, 10), ra=(8, -10))
        sq = squash(t, 0.9, 0.12)
        svg, _ = rani(380, 1470, t, sq=sq, mood=mood, look=1 if t < 0.9 else 0, **pose)
        Ls.append(dyn(OFS(svg + C.sweat(450, 800, t, 0.95)), 1.0))
        Ls.append(dyn(OFS(uap(780, 1040 - 60 * k, t, 5)), 0.75, blur=3))
        Ls.append(FG_POT(120))
        x, y, z, zm, r = camk(lt, [(0, (140, -60, 0.10, 1, 2)), (0.75, (90, -60, 0.14, 1, 0)), (0.85, (60, -60, 0.30, 1, -1)), (1.30, (60, -60, 0.26, 1, -1))])
        sh = shake(t, 0.85, 0.25, 10)

    elif name in ("daun_hidung", "tanya_whip"):
        post = dict(MASALAH, rays=(950, 700, 0.30, (170, 210, 255)))
        whip = name == "tanya_whip"
        Ls.append(L_dapur(14 if whip else 12))
        Ls.append(dyn(OFS(C.fridge(760, 1, 1, sawi(10, -92, 0.85, layu=1, mata="lemas", t=t))), 1.25, blur=6 if whip else 5))
        nose = (383, 893)
        if not whip:
            if t < 1.95:
                lx_, ly_, k = C.fly(t, 1.35, 0.6, (760, 1060), nose, h=-60)
                lx_ += 40 * math.sin(lt * 14) * (1 - k)
                leaf = daun(lx_, ly_, 200 * (1 - k) + 25 * math.sin(lt * 10), 1.0 if k < 1 else 0.8)
                R = None
            elif t < 2.35:
                leaf = daun(nose[0], nose[1], 0, 0.8)
                R = keys(t, [(2.0, (520, 1100)), (2.3, (402, 902))])
            else:
                hp = keys(t, [(2.35, (402, 902)), (2.6, (560, 820))])
                leaf = daun(hp[0] + 6, hp[1] - 22, -30, 0.8)
                R = hp
            mood = "shock" if t < 2.40 else "despair"
            pose = dict(L=(300, 1000)) if t >= 2.35 else dict(la=(-30, 40))
            svg, _ = rani(380, 1470, t, mood=mood, R=R, **pose) if R else rani(380, 1470, t, mood=mood, ra=(30, -40), **pose)
            Ls.append(dyn(OFS(svg + leaf + C.sweat(445, 790, t, 2.0)), 1.0))
            x, y, z, zm, r = camk(lt, [(0, (-160, -60, 0.32, 1, 1)), (1.45, (-180, -60, 0.48, 1, -1))])
            amp = 4
        else:
            hp = (560 + 6 * math.sin(lt * 9), 820)
            svg, _ = rani(380, 1470, t, mood="think", look=1, R=hp, L=(330, 1180))
            Ls.append(dyn(OFS(svg + daun(hp[0] + 6, hp[1] - 22, -30 + 15 * math.sin(lt * 8), 0.8) + C.qmark(380, 650, t, 2.80)), 1.0))
            Ls.append(FG_POT(1400, 16))
            x, y, z, zm, r = camk(lt, [(0, (-180, -60, 0.50, 1, 0)), (0.35, (-190, -60, 0.52, 1, -1)), (0.61, (-1100, -60, 0.52, 1, -8))])
            if t >= 3.12:
                extra = garis_cepat(t, k=C.prog(t, 3.12, .2))

    elif name == "flashback_keran":
        post = dict(FLASH, rays=(60, 610, 0.25, (255, 210, 150)))
        on = C.prog(t, 3.65, .15)
        Ls.append(L_dapur(8))
        hand = (735 + 10 * math.sin(lt * 12), 1185)
        svg, hands = rani(590, 1470, t, mood="happy", R=hand, L=(470, 1150), sq=(1, 1 + 0.02 * math.sin(lt * 12)))
        sw = sawi(hand[0], hand[1], 0.85, layu=0, basah=1, t=t, rot=-75 + 8 * math.sin(lt * 12))
        Ls.append(dyn(OFS(svg + meja(770) + keran(880, 1110, on, t) + sw), 1.05))
        Ls.append(dyn(OFS("".join(cipratan(770, 1240, t, 3.7 + 0.18 * j, 10, 300, seed=j) for j in range(5))), 0.6, blur=5))
        x, y, z, zm, r = camk(lt, [(0, (520, -40, 0.05, 1, 4)), (0.25, (40, -40, 0.08, 1, 2)), (1.24, (40, -40, 0.18, 1, 0))])
        extra = cap_x(905, 640, 0.75 * C.pop_scale(t, 3.40))

    elif name == "lempar_kulkas":
        post = dict(FLASH, rays=(60, 610, 0.2, (255, 210, 150)))
        Ls.append(L_dapur(7))
        Ls.append(dyn(OFS(C.fridge(800, open_k=1 - C.prog(t, 4.95, .15), glow=.8)), 1.0))
        svg, _ = rani(300, 1470, t, mood="happy", R=keys(t, [(4.6, (250, 1150)), (4.68, (480, 1020))]), L=(200, 1200))
        fx_, fy_, k = C.fly(t, 4.62, 0.33, (420, 1050), (800, 1250), h=220)
        flying = sawi(fx_, fy_, 0.6, basah=1, t=t, rot=k * 420, peek=math.sin(lt * 20) if k > 0.8 else 0) if t < 4.98 else ""
        Ls.append(dyn(OFS(svg + flying), 1.0))
        Ls.append(FG_POT(100))
        x, y, z, zm, r = camk(lt, [(0, (-120, -40, 0.05, 1, 2)), (0.40, (160, -40, 0.12, 1, -2)), (0.55, (260, -20, 0.60, 1, -4))])
        sh = shake(t, 5.08, 0.1, 10)

    elif name == "dalam_kulkas":
        post = dict(tint=(120, 170, 255, 0.3), sat=0.55, bright=0.8, rays=(540, 300, 0.4, (200, 225, 255)), bloom=0.4,
                    flash=keys(t, [(5.89, 0.0), (5.93, 0.4), (5.97, 0.0)]))
        Ls.append(static("kulkas_dalam", KULKAS_DALAM, 1.6, 1600, 2400, blur=3))
        ly = 0.55 + 0.45 * C.ease_back(C.prog(t, 5.70, .15))
        Ls.append(dyn(OFS(sawi(540, 1330, 1.9, layu=ly, basah=1, mata="lemas", t=t) + C.stink(560, 860, t, 5.25, col="#9fd9a0")), 1.0))
        drops = "".join(f'<path transform="translate({200 + i * 230},{(i * 400 + lt * 1400) % 2400:.0f}) scale(2.2)" d="M0 -18 Q14 2 0 12 Q-14 2 0 -18 Z" fill="#bfe6ff" opacity=".8"/>' for i in range(6))
        Ls.append(dyn(drops, 0.55, blur=8))
        x, y, z, zm, r = camk(lt, [(0, (0, -20, 0.0, 1, -4)), (0.82, (30, 10, 0.12, 1, 2))])
        amp = 4

    elif name == "tepok_tangan":
        post = dict(TRIK, rays=(540, 235, 0.25, (255, 225, 170)))
        Ls.append(L_dapur(9))
        dy_ = keys(lt, [(0.1, 1240), (0.33, 1240), (0.6, 1120)])
        R = (735, 1060)
        Lh = keys(lt, [(0.0, (560, 1150)), (0.08, (722, 1068)), (0.25, (560, 1180)), (1.2, (540, 1180))])
        mood = "angry" if lt < 0.6 else "think"
        svg, _ = rani(620, 1470, t, mood=mood, R=R if lt < 0.7 else (700, 1180), L=Lh, look=1)
        Ls.append(dyn(OFS(svg + meja(770) + keran(880, 1110, 0.0, t, drop_y=dy_ if lt < 0.62 else None)
                          + (C.sparkle(725, 1060, t, 6.05, 40) if lt < 0.4 else "")), 1.04))
        Ls.append(static("tisu_fg", OFS(tisu_gulung(180, 1230)), 0.6, blur=12))
        x, y, z, zm, r = camk(lt, [(0, (60, 60, 0.22, 1, 3)), (1.14, (-20, 60, 0.30, 1, 0))])
        sh = shake(t, 6.05, 0.3, 14)

    elif name == "tisu_robek":
        post = dict(TRIK, rays=(540, 235, 0.3, (255, 225, 170)), bloom=0.5)
        rf = ease((lt - 0.15) / 0.2)
        Ls.append(L_dapur(16))
        mood = "think" if lt < 0.29 else "happy"
        svg, _ = rani(380, 1470, t, mood=mood, R=(560, 1150 + 20 * math.sin(lt * 25)), L=(300, 1180))
        Ls.append(dyn(OFS(svg + C.sparkle(475, 700, t, 7.40, 34)), 1.0, blur=5 * (1 - rf)))
        Ls.append(dyn(OFS(tisu_gulung(640, 1100, spin=lt * 2400, juntai=500 * ease_out(lt / 0.4))), 0.75, blur=6 * rf))
        x, y, z, zm, r = camk(lt, [(0, (0, -20, 0.20, 1, 2)), (0.46, (-40, -20, 0.28, 1, 0))])

    elif name == "ots_bedong":
        post = dict(TRIK, rays=(540, 235, 0.3, (255, 225, 170)))
        k1 = C.prog(t, 7.70, .3)
        Ls.append(L_dapur(14))
        bd = bedong(560, 1180, k1, 0, 0, isi=sawi(0, 150, 1.25, mata="buka", t=t), sc=0.9, persp=0.6)
        Ls.append(dyn(OFS(meja(1500) + bd), 1.0))
        hand = keys(t, [(7.57, (330, 1200)), (7.70, (370, 1180)), (8.0, (520, 1180)), (8.4, (480, 1200))])
        arm = (f'<path d="M140 1560 L{hand[0]:.0f} {hand[1]:.0f}" stroke="{INK}" stroke-width="66" stroke-linecap="round"/>'
               f'<path d="M140 1560 L{hand[0]:.0f} {hand[1]:.0f}" stroke="{SKIN}" stroke-width="54" stroke-linecap="round"/>'
               f'<circle cx="{hand[0]:.0f}" cy="{hand[1]:.0f}" r="40" fill="{SKIN}" stroke="{INK}" stroke-width="6"/>'
               f'<ellipse cx="80" cy="1640" rx="300" ry="170" fill="#ff8a5c" stroke="{INK}" stroke-width="8"/>')
        Ls.append(dyn(OFS(arm), 0.6, blur=12))
        x, y, z, zm, r = camk(lt, [(0, (80, 200, 0.30, 1, -3)), (0.83, (20, 200, 0.38, 1, -1))])

    elif name == "topdown_lipat":
        post = dict(TRIK, rays=(900, 200, 0.2, (255, 230, 180)))
        k2, k3 = C.prog(t, 8.45, .3), C.prog(t, 9.10, .3)
        Ls.append(static("kayu", PAPAN_KAYU, 1.6, 1600, 2400, blur=4))
        Ls.append(dyn(OFS(bedong(540, 1000, 1, k2, k3, isi=sawi(0, 150, 1.3, mata="tidur", t=t), sc=1.15)), 1.0))
        # tangan mengikuti lipatan
        if t < 9.0:
            hp = keys(t, [(8.40, (900, 980)), (8.45, (870, 980)), (8.75, (560, 980)), (9.0, (760, 1100))])
        else:
            hp = keys(t, [(9.0, (760, 1300)), (9.10, (560, 1300)), (9.40, (560, 1040))])
        hands = (f'<path d="M1180 {hp[1] + 200:.0f} L{hp[0]:.0f} {hp[1]:.0f}" stroke="{INK}" stroke-width="70" stroke-linecap="round"/>'
                 f'<path d="M1180 {hp[1] + 200:.0f} L{hp[0]:.0f} {hp[1]:.0f}" stroke="{SKIN}" stroke-width="58" stroke-linecap="round"/>'
                 f'<circle cx="{hp[0]:.0f}" cy="{hp[1]:.0f}" r="44" fill="{SKIN}" stroke="{INK}" stroke-width="6"/>'
                 f'<path d="M-100 820 L250 900" stroke="{INK}" stroke-width="70" stroke-linecap="round"/><path d="M-100 820 L250 900" stroke="{SKIN}" stroke-width="58" stroke-linecap="round"/>'
                 f'<circle cx="250" cy="900" r="44" fill="{SKIN}" stroke="{INK}" stroke-width="6"/>')
        Ls.append(dyn(OFS(hands), 0.85, blur=1))
        Ls.append(static("wadah_fg", OFS(wadah(900, 1560, 0)), 0.55, blur=12))
        x, y, z, zm, r = camk(lt, [(0, (0, 0, 0.10, 1, 0)), (0.95, (-30, 20, 0.22, 1, 8))])

    elif name == "sawi_bobo":
        post = dict(TRIK, rays=(540, 235, 0.3, (255, 225, 170)), bloom=0.45)
        rf = ease((t - 9.95) / 0.3)
        Ls.append(L_dapur(16, d=2.4))
        svg, _ = rani(720, 1470, t, mood="happy", L=(640, 1180), R=(800, 1180), tilt=6 * math.sin(lt * 2))
        Ls.append(dyn(OFS(svg), 1.5, blur=8 * (1 - rf) + 1))
        peek = keys(t, [(9.85, 0), (9.95, 1), (10.10, 1), (10.2, 0)])
        bd = bedong(540, 1130, 1, 1, 1, isi=sawi(0, 150, 1.3, mata="tidur", zzz=C.prog(t, 9.8, .5), t=t, peek=peek), sc=0.75)
        Ls.append(dyn(OFS(meja(1500, top=1290) + bd), 1.0, blur=6 * rf))
        Ls.append(static("tisu_fg2", OFS(tisu_gulung(980, 1500, 0, 120)), 0.6, blur=14))
        x, y, z, zm, r = camk(lt, [(0, (40, -40, 0.15, 1, 1)), (1.02, (-40, -40, 0.25, 1, -1))])

    elif name == "wadah_klik":
        post = dict(TRIK, rays=(540, 235, 0.3, (255, 225, 170)), bloom=0.6 if t > 11.65 else 0.4)
        Ls.append(L_dapur(10))
        bx, by_, k = C.fly(t, 10.40, 0.30, (560, 1120), (660, 1160), h=180)
        tut = keys(t, [(10.9, 0.0), (11.1, 1.0)])
        jump = 40 * max(0.0, math.sin(min(1.0, C.prog(t, 11.18, 0.15)) * math.pi))
        sq = squash(t, 11.1, 0.12) if t < 11.4 else squash(t, 11.4, 0.12)
        press = t >= 10.9
        hand_R = keys(t, [(10.37, (560, 1120)), (10.7, (660, 1100)), (10.9, (600, 960)), (11.1, (600, 1000)), (11.4, (720, 1000)), (11.6, (700, 1000))])
        hand_L = keys(t, [(10.9, (300, 1180)), (11.25, (300, 1180)), (11.4, (700, 990)), (11.6, (720, 1000))])
        svg, _ = rani(430, 1470, t, mood="happy" if t < 11.3 else "angry" if t < 11.5 else "happy", R=hand_R, L=hand_L)
        inb = bundel((bx if t < 10.70 else 660) - 660, (by_ if t < 10.70 else 1165) - 1250, 0.9)
        w = wadah(660, 1250, tut, isi=inb, sq=sq, lid_jump=jump)
        Ls.append(dyn(OFS(svg + meja(1500) + w + C.sparkle(800, 1010, t, 11.70, 44) + C.sparkle(520, 1060, t, 11.76, 30)), 0.92))
        Ls.append(FG_POT(1450))
        x, y, z, zm, r = camk(lt, [(0, (0, -120, 0.15, 1, 1.5)), (0.40, (30, -60, 0.22, 1, 0)), (1.35, (60, -40, 0.32, 1, -1)), (1.54, (960, -40, 0.32, 1, 6))])
        s1, s2 = shake(t, 11.10, .15, 6), shake(t, 11.40, .15, 6)
        sh = (s1[0] + s2[0], s1[1] + s2[1], s1[2] + s2[2])

    elif name == "waktu_berlalu":
        ap = ease(C.prog(t, 11.95, 0.45))   # satu crossfade malam->pagi, tanpa kedip/modulasi bright
        post = dict(TRIK, rays=(52, 610, 0.3 * ap + 0.01, (255, 230, 170)))
        Ls.append(L_dapur(5))
        Ls.append(L_dapur(5, alpha=ap, pagi=True))
        svg, _ = rani(380, 1470, t, mood="normal", look=-1 + 2 * ap)
        Ls.append(dyn(OFS(C.fridge(760, 0) + svg), 1.0))
        Ls.append(FG_POT(1450))
        x, y, z, zm, r = camk(lt, [(0, (-700, -30, 0.02, 1, -5)), (0.18, (0, -30, 0.04, 1, 0)), (0.52, (0, -30, 0.08, 1, 0))])

    elif name == "cuci_wajan":
        post = dict(TRIK, rays=(540, 235, 0.3, (255, 225, 170)), bloom=0.6)
        on = 1.0 if t < 12.85 else max(0.0, 1 - (t - 12.85) / 0.1)
        Ls.append(L_dapur(8))
        fx_, fy_, k = C.fly(t, 12.85, 0.25, (590, 1150), (900, 1200), h=200)
        if t < 12.85:
            sw = sawi(590, 1150, 0.55, rot=-70, basah=0.6, t=t)
        elif t < 13.10:
            sw = sawi(fx_, fy_, 0.55, rot=-70 + 360 * k, basah=0.6, t=t)
        else:
            sw = sawi(900, 1215, 0.5, rot=-80, layu=0, t=t, mata="buka")
        mood = "normal" if t < 12.9 else "happy"
        svg, _ = rani(400, 1470, t, mood=mood, R=(585, 1150) if t < 12.85 else (520, 1080), L=(280, 1180))
        Ls.append(dyn(OFS(svg + meja(600) + keran(710, 1080, on, t) + wajan(900, 1220, t) + sw), 1.03))
        Ls.append(dyn(OFS(uap(900, 1130, t, 5) + cipratan(900, 1190, t, 13.10, 14, 260, seed=9, col="#ffe9a8")), 0.6, blur=6))
        x, y, z, zm, r = camk(lt, [(0, (-80, -40, 0.12, 1, -1)), (0.70, (140, -40, 0.24, 1, 2)), (1.40, (160, -40, 0.26, 1, 1)), (1.64, (1100, -40, 0.26, 1, 7))])
        sh = shake(t, 13.10, .25, 8)

    elif name == "split_bukti":
        post = dict(TRIK, rays=(900, 200, 0.2, (255, 230, 180)), bloom=0.5)
        Ls.append(L_dapur(18))
        sql = squash(t, 14.6, 0.2)
        left = sawi(0, 160, 1.15, layu=1, basah=1, mata="lemas", t=t) + C.stink(0, -55, t, 14.3)
        right = (f'<g transform="translate(0,160) scale({sql[0]:.3f},{sql[1]:.3f}) translate(0,-160)">' + sawi(0, 160, 1.15, flex=C.prog(t, 14.6, .3), mata="buka", t=t) + '</g>'
                 + C.sparkle(130, -150, t, 14.6) + C.sparkle(-120, -60, t, 14.75, 22) + C.check(140, 110, t, 15.0, 52))
        sv = C.split_vs(t, 14.07, left, right, "SALAH", "BENAR")
        sv = sv.replace('<rect x="-130" y="200" width="260" height="56" rx="28"', '<rect x="-150" y="178" width="300" height="84" rx="40"')
        sv = sv.replace('<text x="0" y="240" text-anchor="middle" font-family="Anton" font-size="40"', '<text x="0" y="246" text-anchor="middle" font-family="Anton" font-size="62"')
        Ls.append(dyn(OFS(sv), 1.0))
        Ls.append(dyn(OFS(motes(t, 540, 960, 30, 3, 1000, 1500)), 0.6, blur=6))
        x, y, z, zm, r = camk(lt, [(0, (-20, 0, 0.00, 1, 0.8)), (1.50, (20, 0, 0.07, 1, -0.8)), (1.78, (1000, 0, 0.07, 1, 6))])
        sh = shake(t, 14.20, .3, 12)
        lk = ease_out(C.prog(t, 14.25, .3))
        if lk > 0:
            def lab(x0, l1, l2, col):
                return (f'<g opacity="{lk:.2f}"><text x="{x0}" y="560" text-anchor="middle" font-family="Anton" font-size="76" fill="{col}" stroke="{INK}" stroke-width="10" paint-order="stroke">{l1}</text>'
                        f'<text x="{x0}" y="645" text-anchor="middle" font-family="Anton" font-size="76" fill="{col}" stroke="{INK}" stroke-width="10" paint-order="stroke">{l2}</text></g>')
            extra = lab(290, "LANGSUNG", "DICUCI", "#ff6b6b") + lab(790, "BUNGKUS", "+ WADAH", "#3fe0b0")

    elif name in ("cta_pilih", "cta_tunjuk"):
        post = dict(TRIK, rays=(540, 235, 0.3 if name == "cta_pilih" else 0.35, (255, 225, 170)), bloom=0.45)
        tunjuk = name == "cta_tunjuk"
        Ls.append(L_dapur(10 if not tunjuk else 14))
        if not tunjuk:
            look = keys(lt, [(0.3, -1), (0.8, -1), (1.0, 1)])
            R = keys(lt, [(0.0, (640, 1180)), (0.8, (640, 1180)), (1.0, (760, 1000))])
            Lh = keys(lt, [(0.0, (440, 1180)), (0.3, (320, 1000)), (0.8, (320, 1000)), (1.0, (440, 1180))])
            svg, hands = rani(540, 1470, t, mood="think", look=look, R=R, L=Lh, tilt=-4 * look)
            sh_ = sawi(408, 1008, 0.42, mata="buka", t=t, rot=10 * look)
        else:
            svg, hands = rani(540, 1470, t, mood="happy", R=(660 + 6 * math.sin(lt * 9), 930), L=(440, 1180))
            sh_ = sawi(408, 1008, 0.42, mata="tidur" if 18.3 <= t < 18.45 else "buka", t=t, rot=6 * math.sin(lt * 3))
        Ls.append(dyn(OFS(svg + sh_), 1.0))
        rot = 3 * math.sin(t * 6) if tunjuk else 0
        pb = papan(232, 1040, "keran", ["TIM CUCI", "DULU"], C.pop_scale(t, 16.20) * 0.62, rot) + \
             papan(848, 1040, "wadah", ["TIM LANGSUNG", "SIMPAN"], C.pop_scale(t, 16.60) * 0.62, -rot)
        Ls.append(dyn(OFS(pb), 0.95, blur=1 if not tunjuk else 1 + 3 * C.prog(t, 17.6, 1.0)))
        Ls.append(FG_POT(80, 14 if not tunjuk else 16))
        Ls.append(dyn(OFS(motes(t, 540, 900, 24, 5, 1000, 1200)), 0.7, blur=3))
        if not tunjuk:
            x, y, z, zm, r = camk(lt, [(0, (0, -40, 0.05, 1, -1.5)), (0.15, (-30, -40, 0.05, 1, -1.5)), (0.9, (-30, -40, 0.10, 1, -1.5)), (1.50, (30, -40, 0.15, 1, 1.5))])
        else:
            x, y, z, zm, r = camk(lt, [(0, (0, -60, 0.15, 1, 0)), (1.45, (0, -70, 0.14, 1, -1))])
    else:
        raise ValueError(name)

    hx, hy, hr = handheld(t, amp, seed=seed_of(name))
    if name in FLASH_CUT and lt < 0.25:   # kilat putih singkat = 'hit' potongan shot
        post["flash"] = max(post.get("flash", 0.0), FLASH_CUT[name] * (1 - lt / 0.25))
    if name in WHIP_IN:
        x += WHIP_IN[name] * (1 - ease_out(lt / 0.22))
    cam = dict(x=x + hx + sh[0], y=y + hy + sh[1], z=z, zoom=zm, roll=r + hr + sh[2])
    return dict(shot=name, layers=Ls, cam=cam, post=post, ui=ui(t, extra), bg=(20, 24, 50))


# ------------------------------------------------------------------ audio
SFX_PLAN = [  # (jenis tools/sfx.py, waktu video, volume, keterangan) — semua sintetis; whoosh potong shot halus 0,3–0,5
    ("sadtrombone_pendek", 0.95, 0.35, "punchline: Rani syok lihat sawi layu"),
    ("whoosh", 1.27, 0.4, "ganti shot -> daun_hidung (whip masuk)"),
    ("pop", 2.00, 0.7, "daun menempel di hidung"),
    ("pop", 2.78, 0.5, "ganti shot -> tanya_whip, tanda tanya muncul"),
    ("whoosh", 3.08, 0.5, "whip pan ke flashback (ganti shot 3,36)"),
    ("whoosh", 4.58, 0.4, "ganti shot -> lempar_kulkas, sawi dilempar"),
    ("whoosh", 5.12, 0.35, "crash zoom ganti shot -> dalam_kulkas"),
    ("whoosh", 5.89, 0.35, "keluar flashback (ganti shot 5,97)"),
    ("knock1", 6.02, 0.7, "tepok tangan sendiri 'eits'"),
    ("whoosh", 7.08, 0.35, "ganti shot -> tisu_robek (whip masuk)"),
    ("ding", 7.40, 0.6, "trik: ide tisu dapur"),
    ("whoosh", 7.55, 0.3, "ganti shot -> ots_bedong"),
    ("whoosh", 8.38, 0.3, "ganti shot -> topdown_lipat"),
    ("whoosh", 9.33, 0.3, "ganti shot -> sawi_bobo"),
    ("whoosh", 10.34, 0.35, "ganti shot -> wadah_klik (whip masuk)"),
    ("tick", 11.10, 1.0, "tutup wadah klik"),
    ("whoosh", 11.74, 0.4, "whip kanan (ganti shot 11,91 -> waktu_berlalu)"),
    ("whoosh", 12.40, 0.3, "ganti shot -> cuci_wajan"),
    ("whoosh", 13.84, 0.45, "whip ke split bukti (ganti shot 14,07)"),
    ("ding", 15.00, 0.6, "hasil: centang hijau"),
    ("whoosh", 15.64, 0.35, "whip keluar split (ganti shot 15,85 -> cta_pilih)"),
    ("pop", 16.20, 0.5, "papan TIM CUCI DULU muncul"),
    ("whoosh", 17.32, 0.3, "ganti shot -> cta_tunjuk"),
    ("ding", 18.30, 0.5, "penutup (sawi bahu mengedip)"),
]


def make_sfx(k, SR):
    import numpy as np
    import sfx as SFX
    if k == "knock1":   # satu ketukan (tepokan)
        return SFX.make("knock", SR)[:int(0.16 * SR)]
    if k == "sadtrombone_pendek":   # 2 nada pertama "wah-wah" + fade
        x = SFX.make("sadtrombone", SR)[:int(0.70 * SR)].copy()
        f = int(0.08 * SR); x[-f:] *= np.linspace(1, 0, f)
        return x
    return SFX.make(k, SR)



def audio_plan():
    return dict(dur=DUR, voice="suara/2026-12-23-2.wav", voice_offset=OFF, music_gain=0.16,
                music="tools/make_music.py (BPM 100, SEED 1223) orisinal",
                sfx=[dict(jenis=k, t=tt, gain=g, ket=ket) for k, tt, g, ket in SFX_PLAN],
                foley_rekaman=[], shots=[dict(t=a, nama=n) for a, n in SHOTS])


def mix(video_in, out):
    import numpy as np
    from scipy.io import wavfile
    import sfx as SFX
    SR = 44100
    N = int(DUR * SR)
    tmp = os.path.dirname(os.path.abspath(out))
    mus = os.path.join(tmp, "musik.wav")
    env = dict(os.environ, BPM="100", SEED="1223")
    subprocess.run([sys.executable, os.path.join(HERE, "make_music.py"), str(DUR), mus], check=True, env=env)

    def load(path, af=None):
        cmd = ["ffmpeg", "-v", "error", "-i", path] + (["-af", af] if af else []) + ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
        return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.float32).astype(np.float64)
    v = load(os.path.join(ROOT, "suara", "2026-12-23-2.wav"),
             "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2")
    voice = np.zeros(N); s = int(OFF * SR); e = min(N, s + len(v)); voice[s:e] = v[:e - s]
    voice /= np.abs(voice).max() + 1e-9; voice *= 0.8
    m = load(mus)[:N]; m = np.pad(m, (0, N - len(m))); m /= np.abs(m).max() + 1e-9
    fx = np.zeros(N)
    for k, tt, g, _ in SFX_PLAN:
        x = make_sfx(k, SR)
        i0 = int(tt * SR); j = min(N, i0 + len(x)); fx[i0:j] += 0.9 * g * x[:j - i0]
    mixd = voice + 0.16 * m + fx
    mixd /= max(1.0, np.abs(mixd).max() / 0.95)
    wav = os.path.join(tmp, "campur.wav")
    wavfile.write(wav, SR, (mixd * 32767).astype(np.int16))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video_in, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-maxrate", "14M", "-bufsize", "28M", "-threads", "1",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                    "-movflags", "+faststart", "-t", str(DUR), out], check=True)
    json.dump(audio_plan(), open(os.path.join(tmp, "audio.json"), "w"), indent=1, ensure_ascii=False)
    print("ok", out)


if __name__ == "__main__":
    if sys.argv[1] == "--still":
        P.still(S, float(sys.argv[2]), sys.argv[3])
    elif sys.argv[1] == "--audio":
        print(json.dumps(audio_plan(), indent=1, ensure_ascii=False))
    elif sys.argv[1] == "--mix":
        mix(sys.argv[2], sys.argv[3])
    else:
        w = int(sys.argv[2]) if len(sys.argv) > 2 else 1
        P.render(os.path.abspath(__file__), "S", DUR, sys.argv[1], workers=w)
