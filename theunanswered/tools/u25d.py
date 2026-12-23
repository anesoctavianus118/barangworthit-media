"""Pustaka bersama aset 2.5D The Unanswered (dipakai modul praproduksi 24 Des dst.).
Mesin: bimo/tools/panggung.py. Figur: tools/humanoid.py. Gaya acuan: tools/contoh_25d_dyatlov.py.
Isi: langit, punggung gunung, awan, kabut, salju/hujan/kunang partikel, pesawat, teks kinetik, subtitle kata kunci,
watermark, tabel shot (shot_at), figur berdiri (stander)."""
import sys, math, random
sys.path.insert(0, "/home/claude/barangworthit-media/bimo/tools")
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/tools")
from panggung import ease
import humanoid as Hm

FONT = "Montserrat, 'DejaVu Sans', sans-serif"


def sky(cw=2400, ch=3200, top="#0a1830", mid="#1d3a5c", bot="#4a6a8c", moon=(0.68, 0.30), stars=200, seed=4, moon_r=95):
    rnd = random.Random(seed)
    st = "".join(f'<circle cx="{rnd.uniform(0,cw):.0f}" cy="{rnd.uniform(0,ch*0.55):.0f}" r="{rnd.uniform(1,3):.1f}" fill="#e6eeff" opacity="{rnd.uniform(.3,.9):.2f}"/>' for _ in range(stars))
    mo = ""
    if moon:
        mx, my = cw * moon[0], ch * moon[1]
        mo = (f'<circle cx="{mx}" cy="{my}" r="{moon_r*3}" fill="url(#m)" opacity=".6"/>'
              f'<circle cx="{mx}" cy="{my}" r="{moon_r}" fill="#fbf1d6"/>')
    return (f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset=".55" stop-color="{mid}"/><stop offset="1" stop-color="{bot}"/></linearGradient>'
            f'<radialGradient id="m" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff2d0"/><stop offset=".5" stop-color="#f3d9a0" stop-opacity=".6"/>'
            f'<stop offset="1" stop-color="#f3d9a0" stop-opacity="0"/></radialGradient></defs>'
            f'<rect width="{cw}" height="{ch}" fill="url(#g)"/>{st}{mo}')


def ridge(cw, ch, seed, base, amp, col, peaks=9, snow=True, snowcol="#d5e0ee"):
    rnd = random.Random(seed); pts = [(0, ch)]
    for i in range(peaks + 1):
        hgt = rnd.uniform(0.7, 1.0) if i % 2 else rnd.uniform(0.05, 0.4)
        pts.append((cw * i / peaks + rnd.uniform(-0.15, 0.15) * cw / peaks, base - hgt * amp))
    pts.append((cw, ch))
    d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts) + " Z"
    s = ""
    if snow:
        # salju menempel di sepertiga atas tiap lereng (mengikuti garis punggung), + garis terang di punggung
        for (x1, y1), (x2, y2) in zip(pts[1:-2], pts[2:-1]):
            hi, lo = ((x1, y1), (x2, y2)) if y1 < y2 else ((x2, y2), (x1, y1))
            k = 0.38
            mx, my = hi[0] + (lo[0] - hi[0]) * k, hi[1] + (lo[1] - hi[1]) * k
            jag = (mx + hi[0]) / 2, my + 40
            s += (f'<path d="M{hi[0]:.0f},{hi[1]:.0f} L{mx:.0f},{my:.0f} L{jag[0]:.0f},{jag[1]:.0f} L{hi[0]+(mx-hi[0])*0.2:.0f},{my+70:.0f} Z" fill="{snowcol}" opacity=".55"/>')
        line = "M" + " L".join(f"{x:.0f},{y+6:.0f}" for x, y in pts[1:-1])
        s += f'<path d="{line}" stroke="{snowcol}" stroke-width="9" fill="none" opacity=".7" stroke-linejoin="round"/>'
    return f'<path d="{d}" fill="{col}"/>{s}'


def clouds(t, cw=2600, ch=2600, y=1200, n=7, op=0.5, col="#c4d2e4", speed=40, seed=3, ry=160):
    rnd = random.Random(seed); out = []
    for i in range(n):
        x0 = rnd.uniform(0, cw); w = rnd.uniform(400, 900); yy = y + rnd.uniform(-200, 200)
        x = (x0 + t * speed * rnd.uniform(0.6, 1.4)) % (cw + 1000) - 500
        out.append(f'<ellipse cx="{x:.0f}" cy="{yy:.0f}" rx="{w:.0f}" ry="{ry*rnd.uniform(.7,1.3):.0f}" fill="url(#cl)"/>')
    return (f'<defs><radialGradient id="cl" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs>' + "".join(out))


def snow(t, seed, n, size, speed, cw=1600, ch=2400, op=0.8, wind=0.25, col="#eef3ff"):
    rnd = random.Random(seed); out = []
    for _ in range(n):
        x0 = rnd.uniform(0, cw); y0 = rnd.uniform(0, ch); ph = rnd.uniform(0, 6.28)
        y = (y0 + t * speed) % ch; x = (x0 + math.sin(t * 0.9 + ph) * 40 + t * speed * wind) % cw
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{size*rnd.uniform(.6,1.3):.1f}" fill="{col}" opacity="{op*rnd.uniform(.4,1):.2f}"/>')
    return "".join(out)


def streaks(t, seed, n, speed, cw=1600, ch=2400, op=0.35, length=260, col="#dfe8f5", angle=0.0):
    """Garis angin/hujan cepat (angin kencang horizontal bila angle=0, hujan bila angle≈1.3)."""
    rnd = random.Random(seed); out = []
    ca, sa = math.cos(angle), math.sin(angle)
    for _ in range(n):
        x0 = rnd.uniform(0, cw); y0 = rnd.uniform(0, ch); L = length * rnd.uniform(.5, 1.2); v = speed * rnd.uniform(.7, 1.3)
        x = (x0 - t * v * ca) % cw; y = (y0 + t * v * sa) % ch
        out.append(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x+L*ca:.0f}" y2="{y-L*sa:.0f}" stroke="{col}" stroke-width="{rnd.uniform(2,5):.1f}" stroke-linecap="round" opacity="{op*rnd.uniform(.4,1):.2f}"/>')
    return "".join(out)


def fireflies(t, seed, n, cw=1600, ch=2400, col="#ffd98a", op=0.9):
    rnd = random.Random(seed); out = []
    for _ in range(n):
        x0 = rnd.uniform(0, cw); y0 = rnd.uniform(0, ch); ph = rnd.uniform(0, 6.28); sp = rnd.uniform(.4, 1.1)
        x = x0 + math.sin(t * sp + ph) * 70; y = y0 + math.cos(t * sp * 0.8 + ph) * 50
        a = op * (0.5 + 0.5 * math.sin(t * 3 * sp + ph))
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="14" fill="{col}" opacity="{a*0.25:.2f}"/><circle cx="{x:.0f}" cy="{y:.0f}" r="4" fill="#fff3c8" opacity="{a:.2f}"/>')
    return "".join(out)


def fog(t, cw=2600, ch=2400, y=1400, op=0.35, col="#b8c7dc", speed=60, gid="f"):
    x = (t * speed) % 700
    return (f'<defs><radialGradient id="{gid}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs>'
            + "".join(f'<ellipse cx="{i*700 - x:.0f}" cy="{y + (i%2)*120}" rx="720" ry="190" fill="url(#{gid})"/>' for i in range(6)))


def glow(cx, cy, r, col="#ffcf7a", op=0.7, gid="gl"):
    return (f'<defs><radialGradient id="{gid}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs>'
            f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="url(#{gid})"/>')


def plane(x, y, s, t, rot=0.0, lit=True, col="#121a28"):
    """Avro Lancastrian (4 mesin baling-baling, ekor ganda) tampak samping 3/4, baling-baling berputar (cakram blur),
    jendela kabin menyala amber, lampu navigasi berkedip."""
    blink = 1.0 if int(t * 1.6) % 2 == 0 else 0.15
    pa = (t * 47) % 360
    props = ""
    for ex, ey, sc in ((-70, -10, 1.0), (60, -2, 0.85)):
        props += (f'<ellipse cx="{ex+120}" cy="{ey+6}" rx="10" ry="62" fill="#9fb0c6" opacity=".22" transform="rotate(0 {ex+120} {ey+6})"/>'
                  f'<line x1="{ex+120}" y1="{ey+6-58*sc*math.cos(math.radians(pa)):.1f}" x2="{ex+120}" y2="{ey+6+58*sc*math.cos(math.radians(pa)):.1f}" stroke="#0a0f18" stroke-width="5" opacity=".7"/>')
    wins = "".join(f'<rect x="{-150+i*36}" y="-22" width="16" height="11" rx="3" fill="#ffd28a" opacity="{0.95 if lit else 0.2}"/>' for i in range(7))
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.2f}) scale({s:.3f})">'
            + (glow(-40, -15, 260, "#ffcf7a", 0.25, "pglow") if lit else "")
            + f'<path d="M-330,-10 C-300,-40 160,-46 250,-22 C290,-12 300,6 250,12 C140,26 -280,20 -330,6 Z" fill="{col}"/>'
            f'<path d="M-300,-12 L-350,-120 L-318,-120 L-262,-14 Z" fill="{col}"/>'
            f'<path d="M-290,-6 L-330,-96 L-306,-96 L-258,-6 Z" fill="#0b111c"/>'
            f'<path d="M-60,2 L-170,110 L-120,112 L40,8 Z" fill="#0d1420"/>'
            f'<path d="M-40,-8 L120,-4 L60,-40 Z" fill="#0d1420" opacity=".8"/>'
            f'<rect x="20" y="-6" width="104" height="26" rx="12" fill="{col}"/><rect x="-110" y="-16" width="104" height="26" rx="12" fill="{col}"/>'
            f'{props}{wins}'
            f'<path d="M200,-24 Q232,-30 252,-14 L214,-12 Z" fill="#ffd28a" opacity="{0.8 if lit else 0.2}"/>'
            f'<path d="M-330,-8 C-300,-38 160,-44 250,-20" stroke="#ffd9a0" stroke-width="3" fill="none" opacity=".45"/>'
            f'<circle cx="-170" cy="110" r="7" fill="#ff5a4a" opacity="{blink:.2f}"/><circle cx="-350" cy="-120" r="6" fill="#fff" opacity="{blink:.2f}"/>'
            f'</g>')


def stander(x, y, h, t, phase=0.0, facing=1, coat="#141a26", rim="#ffcf7a", rim_k=0.5, turn=0.0, scarf="#5a2a22"):
    """Figur berdiri (napas, bobot bergeser, lengan menggantung, mantel & syal tertiup angin) — humanoid.walker(stand=True)."""
    sway = math.sin(t * 1.3 + phase) * h * 0.006
    svg = Hm.walker(0, 0, h, t, phase=phase, facing=facing, coat=coat, rim=rim, rim_k=rim_k, stand=True, scarf=scarf)
    br = 1 + 0.010 * math.sin(t * 2.2 + phase)
    return f'<g transform="translate({x+sway:.1f},{y:.1f}) rotate({turn:.2f}) scale(1,{br:.4f})">{svg}</g>'


# ---------------------------------------------------------------- UI
def kinetic(text, t, t0, y=1500, size=86, col="#f3e6c4", flicker=False, track=True, t1=None, x=540, weight=800, anchor="middle"):
    k = max(0.0, min(1.0, (t - t0) / 0.45))
    if k <= 0 or (t1 is not None and t > t1 + 0.3):
        return ""
    op = k
    if t1 is not None and t > t1:
        op *= max(0.0, 1 - (t - t1) / 0.3)
    if flicker and (int(t * 30) % 7 in (0, 3)) and t - t0 < 1.2:
        op *= 0.25
    sp = (1 - ease(k)) * 22 if track else 0
    sc = 0.88 + 0.12 * ease(k)
    return (f'<g transform="translate({x},{y}) scale({sc:.3f})"><text x="0" y="0" text-anchor="{anchor}" font-family="{FONT}" font-weight="{weight}" '
            f'font-size="{size}" letter-spacing="{sp:.1f}" fill="{col}" opacity="{op:.2f}" stroke="#05080f" stroke-width="{max(5,size*0.09):.0f}" paint-order="stroke">{text}</text></g>')


def subtitle(t, cues, y=1640, size=64):
    """Subtitle kata kunci: cues = [(t0, t1, "TEKS", warna_opsional)], potongan 2–4 kata, putih tebal + outline gelap."""
    out = ""
    for c in cues:
        t0, t1, txt = c[0], c[1], c[2]
        col = c[3] if len(c) > 3 else "#ffffff"
        if t0 <= t < t1:
            size_ = min(size, int(940 / (0.72 * max(1, len(txt)))))
            k = ease(min(1.0, (t - t0) / 0.12))
            sc = 1.08 - 0.08 * k
            out += (f'<g transform="translate(540,{y}) scale({sc:.3f})"><text x="0" y="0" text-anchor="middle" font-family="{FONT}" font-weight="900" '
                    f'font-size="{size_}" fill="{col}" stroke="#05080f" stroke-width="11" paint-order="stroke">{txt}</text></g>')
    return out


def watermark():
    return (f'<text x="44" y="96" font-family="{FONT}" font-weight="800" font-size="30" fill="#c9a961" opacity=".8" letter-spacing="3">'
            f'<tspan fill="#ffffff">U</tspan>?  THE UNANSWERED</text>')


def shot_at(shots, t, dur):
    i = 0
    for j, s in enumerate(shots):
        if t >= s[0]:
            i = j
    end = shots[i + 1][0] if i + 1 < len(shots) else dur
    return shots[i][1], shots[i][0], end
