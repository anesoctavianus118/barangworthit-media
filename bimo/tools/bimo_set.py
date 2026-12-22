"""Set 2.5D seri Bimo (lapisan berkedalaman untuk panggung.py). Semua fungsi mengembalikan isi SVG
untuk kanvas lapisan; titik tengah kanvas = tengah layar pada kamera netral.
Kanvas standar 1600x2400 (CX=800, CY=1200). Lantai/kaki tokoh: y=1710 (= layar 1470)."""
import math, random

INK = "#0a0a12"
CX, CY = 800, 1200
FEET = 1710


def grad(id_, stops, x1=0, y1=0, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def rgrad(id_, stops, cx=0.5, cy=0.5, r=0.5):
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>'


# ------------------------------------------------------------------ KAMAR KOS (malam)
def kamar_dinding(w=2600, h=3400, mood="night"):
    """Dinding belakang + jendela kota malam + rak + poster + lampu gantung. Pakai d≈2.0.
    Garis dinding/lantai di y = h/2 + 370*... (layar y 1330 pada d=2 netral)."""
    cx, cy = w / 2, h / 2
    base = cy + 370                     # tepi bawah dinding (layar 1330)
    wall1, wall2 = ("#2a2f5c", "#1a1d3d") if mood == "night" else ("#f0e2c8", "#d9c4a0")
    r = random.Random(4)
    city = []
    for i in range(14):
        bx = cx - 560 + i * 62; bh = r.randint(140, 330)
        city.append(f'<rect x="{bx}" y="{cy - 120 - bh + 330}" width="58" height="{bh}" fill="#141634"/>')
        for wy in range(int(cy - 120 - bh + 350), int(cy + 210), 34):
            for wx in (bx + 10, bx + 32):
                if r.random() < 0.38:
                    city.append(f'<rect x="{wx}" y="{wy}" width="12" height="16" fill="#ffd77a" opacity="{r.uniform(.5, 1):.2f}"/>')
    wx0, wy0, ww, wh = cx - 600, cy - 420, 520, 660
    return (f'<defs>{grad("wl", [(0, wall1, 1), (1, wall2, 1)])}{grad("sky", [(0, "#0b1033", 1), (1, "#3b2a6b", 1)])}'
            f'{rgrad("lampg", [(0, "#ffe6a8", .55), (1, "#ffe6a8", 0)])}</defs>'
            f'<rect width="{w}" height="{h}" fill="url(#wl)"/>'
            # garis-garis wallpaper halus
            + "".join(f'<rect x="{x}" y="0" width="6" height="{base}" fill="#ffffff" opacity=".025"/>' for x in range(0, w, 90)) +
            # jendela
            f'<rect x="{wx0 - 18}" y="{wy0 - 18}" width="{ww + 36}" height="{wh + 36}" rx="10" fill="#4b3a2a" stroke="{INK}" stroke-width="8"/>'
            f'<rect x="{wx0}" y="{wy0}" width="{ww}" height="{wh}" fill="url(#sky)"/>'
            f'<circle cx="{wx0 + 390}" cy="{wy0 + 130}" r="58" fill="#fff6d8"/><circle cx="{wx0 + 390}" cy="{wy0 + 130}" r="110" fill="#fff6d8" opacity=".12"/>'
            f'<g clip-path="none">{"".join(city)}</g>'
            f'<rect x="{wx0 + ww / 2 - 7}" y="{wy0}" width="14" height="{wh}" fill="#4b3a2a"/><rect x="{wx0}" y="{wy0 + wh / 2 - 7}" width="{ww}" height="14" fill="#4b3a2a"/>'
            f'<path d="M{wx0 - 60} {wy0 - 40} Q{wx0 + 40} {wy0 + 300} {wx0 - 20} {wy0 + wh + 60} L{wx0 - 110} {wy0 + wh + 60} L{wx0 - 110} {wy0 - 40} Z" fill="#b5476a" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M{wx0 + ww + 60} {wy0 - 40} Q{wx0 + ww - 40} {wy0 + 300} {wx0 + ww + 20} {wy0 + wh + 60} L{wx0 + ww + 110} {wy0 + wh + 60} L{wx0 + ww + 110} {wy0 - 40} Z" fill="#b5476a" stroke="{INK}" stroke-width="7"/>'
            # poster & rak
            f'<g transform="translate({cx + 260},{cy - 380}) rotate(3)"><rect x="0" y="0" width="230" height="310" fill="#ffcf4a" stroke="{INK}" stroke-width="7"/>'
            f'<circle cx="115" cy="120" r="70" fill="#ff6b6b"/><text x="115" y="262" text-anchor="middle" font-family="Anton" font-size="46" fill="{INK}">SEMANGAT!</text></g>'
            f'<rect x="{cx + 220}" y="{cy + 40}" width="380" height="22" fill="#6e4429" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="{cx + 250}" y="{cy - 40}" width="40" height="80" fill="#e5484d" stroke="{INK}" stroke-width="5"/><rect x="{cx + 296}" y="{cy - 60}" width="36" height="100" fill="#5cc8ff" stroke="{INK}" stroke-width="5"/>'
            f'<rect x="{cx + 338}" y="{cy - 30}" width="44" height="70" fill="#3fbf5a" stroke="{INK}" stroke-width="5"/><circle cx="{cx + 520}" cy="{cy + 4}" r="34" fill="#c8955c" stroke="{INK}" stroke-width="5"/>'
            # jam dinding
            f'<circle cx="{cx - 860}" cy="{cy - 260}" r="70" fill="#fff" stroke="{INK}" stroke-width="8"/><line x1="{cx - 860}" y1="{cy - 260}" x2="{cx - 860}" y2="{cy - 312}" stroke="{INK}" stroke-width="7"/><line x1="{cx - 860}" y1="{cy - 260}" x2="{cx - 828}" y2="{cy - 248}" stroke="{INK}" stroke-width="7"/>'
            # bayangan sudut ruangan & pancaran lampu
            f'<ellipse cx="{cx + 60}" cy="{cy - 80}" rx="720" ry="620" fill="url(#lampg)"/>'
            f'<rect x="0" y="{base - 30}" width="{w}" height="40" fill="#11132b"/>'
            f'<rect x="0" y="{base}" width="{w}" height="{h - base}" fill="#2b1d16"/>')


def lantai(w=2200, h=2600, col1="#8a5a3c", col2="#6e4429", vp=None):
    """Lantai papan kayu berperspektif (d=1). Tepi atas lantai di layar y≈1330 (kanvas: h/2+370)."""
    cx, cy = w / 2, h / 2
    top = cy + 370
    vx, vy = vp or (cx, top - 900)
    out = [f'<rect x="0" y="{top}" width="{w}" height="{h - top}" fill="{col1}"/>']
    for i in range(-14, 15):
        x0 = cx + i * 150
        # garis papan menuju titik hilang
        x1 = vx + (x0 - vx) * 1.0; y1 = top
        x2 = vx + (x0 - vx) * ((h - vy) / (top - vy)); y2 = h
        out.append(f'<line x1="{x1:.0f}" y1="{y1}" x2="{x2:.0f}" y2="{y2}" stroke="{col2}" stroke-width="6"/>')
    yy = top
    k = 30
    while yy < h:
        out.append(f'<line x1="0" y1="{yy:.0f}" x2="{w}" y2="{yy:.0f}" stroke="{col2}" stroke-width="4" opacity=".5"/>')
        k *= 1.35; yy += k
    out.append(f'<rect x="0" y="{top - 14}" width="{w}" height="26" fill="#efe6d6" stroke="{INK}" stroke-width="5"/>')
    out.append(f'<rect x="0" y="{top}" width="{w}" height="{h - top}" fill="url(#shadeF)"/>')
    return (f'<defs>{grad("shadeF", [(0, "#000", .35), (0.35, "#000", 0), (1, "#000", .25)])}</defs>' + "".join(out))


def kasur(x, y, w=900):
    """Kasur dengan perspektif ringan; (x,y)=kiri-bawah kaki kasur."""
    return (f'<path d="M{x} {y - 120} L{x + w} {y - 120} L{x + w - 40} {y - 230} L{x + 40} {y - 230} Z" fill="#6a3f26" stroke="{INK}" stroke-width="7"/>'
            f'<rect x="{x}" y="{y - 120}" width="{w}" height="120" rx="12" fill="#7a4a2e" stroke="{INK}" stroke-width="7"/>'
            f'<rect x="{x - 20}" y="{y - 330}" width="46" height="340" rx="12" fill="#5d371f" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M{x + 30} {y - 215} L{x + w - 10} {y - 215} L{x + w - 50} {y - 280} L{x + 60} {y - 280} Z" fill="#f3efe6" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="{x + 40}" y="{y - 215}" width="{w - 60}" height="95" rx="28" fill="#f3efe6" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="{x + 70}" y="{y - 300}" width="200" height="90" rx="36" fill="#ffffff" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M{x + 360} {y - 222} Q{x + 620} {y - 300} {x + w - 10} {y - 230} L{x + w - 10} {y - 110} L{x + 360} {y - 110} Z" fill="#ff7aa8" stroke="{INK}" stroke-width="6"/>'
            + "".join(f'<path d="M{x + 400 + i * 95} {y - 200} l40 34" stroke="#fff" stroke-width="7" opacity=".55"/>' for i in range(5)))


def lampu_gantung(x, y, glow=1.0):
    return (f'<line x1="{x}" y1="{y - 900}" x2="{x}" y2="{y}" stroke="{INK}" stroke-width="6"/>'
            f'<circle cx="{x}" cy="{y + 40}" r="{160 * glow:.0f}" fill="#ffe6a8" opacity="{.18 * glow:.2f}"/>'
            f'<path d="M{x - 90} {y + 40} L{x - 40} {y - 10} L{x + 40} {y - 10} L{x + 90} {y + 40} Z" fill="#2a2a35" stroke="{INK}" stroke-width="6"/>'
            f'<ellipse cx="{x}" cy="{y + 44}" rx="46" ry="14" fill="#fff3c4" opacity="{glow:.2f}"/>')


def tanaman(x, y, s=1.0):
    """Pot tanaman — enak dipakai sebagai lapisan depan (d 0.5–0.65, blur)."""
    leaves = "".join(f'<path d="M0 0 Q{70 * math.cos(a):.0f} {-160 + 40 * math.sin(a * 2):.0f} {150 * math.cos(a):.0f} {-280 * abs(math.sin(a)) - 60:.0f} Q{40 * math.cos(a):.0f} {-120:.0f} 0 0" fill="{c}" stroke="{INK}" stroke-width="6"/>'
                     for a, c in [(0.3, "#2f9e5a"), (1.2, "#3fbf5a"), (2.0, "#2f9e5a"), (2.7, "#46c96b"), (1.6, "#2a8a4e"), (0.9, "#46c96b")])
    return (f'<g transform="translate({x},{y}) scale({s})">{leaves}'
            f'<path d="M-110 0 L110 0 L80 200 L-80 200 Z" fill="#d9774a" stroke="{INK}" stroke-width="7"/>'
            f'<rect x="-125" y="-20" width="250" height="44" rx="10" fill="#e98a5c" stroke="{INK}" stroke-width="7"/></g>')


def kursi_depan(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-150" y="-520" width="300" height="360" rx="40" fill="#3a6fd8" stroke="{INK}" stroke-width="8"/>'
            f'<rect x="-190" y="-170" width="380" height="90" rx="30" fill="#2f5bb8" stroke="{INK}" stroke-width="8"/>'
            f'<rect x="-20" y="-80" width="40" height="220" fill="#333" stroke="{INK}" stroke-width="6"/></g>')


# ------------------------------------------------------------------ HP CLOSE-UP
def tangan_hp(screen_svg, glow=1.0):
    """Tangan memegang HP besar untuk close-up (pusat HP di (800,1150)). screen_svg digambar di area layar
    (x -230..230, y -420..420 relatif pusat)."""
    return (f'<g transform="translate(800,1150)">'
            f'<ellipse cx="0" cy="0" rx="520" ry="700" fill="#6fa8ff" opacity="{.10 * glow:.2f}"/>'
            f'<rect x="-262" y="-470" width="524" height="940" rx="70" fill="{INK}"/>'
            f'<rect x="-236" y="-440" width="472" height="880" rx="48" fill="#101426"/>'
            f'<g>{screen_svg}</g>'
            f'<rect x="-60" y="-452" width="120" height="22" rx="11" fill="#000"/>'
            # jari & telapak (kulit Bimo)
            f'<path d="M-330 380 Q-300 160 -262 120 L-262 470 Q-300 560 -330 640 Z" fill="#e7b58c" stroke="{INK}" stroke-width="8"/>'
            f'<path d="M262 40 Q320 30 330 80 Q336 120 262 130 Z" fill="#e7b58c" stroke="{INK}" stroke-width="8"/>'
            f'<path d="M262 160 Q330 150 340 200 Q344 240 262 250 Z" fill="#e7b58c" stroke="{INK}" stroke-width="8"/>'
            f'<path d="M262 280 Q322 272 330 316 Q334 352 262 360 Z" fill="#e7b58c" stroke="{INK}" stroke-width="8"/>'
            f'<path d="M-340 900 Q-360 520 -250 430 Q-80 520 120 470 Q260 440 300 520 Q330 700 240 900 Z" fill="#e7b58c" stroke="{INK}" stroke-width="8"/>'
            f'<path d="M-120 470 Q-40 400 40 430" fill="none" stroke="#c9946d" stroke-width="8"/></g>')


def layar_notif(t, start, head, body, col="#2fbf71", wall="#1f2a55"):
    """Isi layar HP: wallpaper + jam + notifikasi yang meluncur (relatif pusat HP)."""
    k = max(0.0, min(1.0, (t - start) / 0.3))
    kk = 1 - (1 - k) ** 3
    ny = -520 + kk * 300
    notif = "" if t < start else (
        f'<g transform="translate(0,{ny:.1f})"><rect x="-215" y="-70" width="430" height="140" rx="30" fill="#ffffff"/>'
        f'<rect x="-195" y="-48" width="92" height="92" rx="22" fill="{col}"/><text x="-149" y="16" text-anchor="middle" font-family="Anton" font-size="52" fill="#fff">Rp</text>'
        f'<text x="-88" y="-12" font-family="Inter" font-weight="800" font-size="28" fill="#5b6275">{head}</text>'
        f'<text x="-88" y="40" font-family="Inter" font-weight="900" font-size="{40 if len(body) < 14 else 30}" fill="{INK}">{body}</text></g>')
    return (f'<rect x="-236" y="-440" width="472" height="880" rx="48" fill="{wall}"/>'
            f'<circle cx="120" cy="200" r="260" fill="#7b5cff" opacity=".35"/><circle cx="-140" cy="-120" r="200" fill="#2fd4a7" opacity=".25"/>'
            f'<text x="0" y="-250" text-anchor="middle" font-family="Inter" font-weight="300" font-size="120" fill="#fff">23:59</text>'
            f'<text x="0" y="-195" text-anchor="middle" font-family="Inter" font-weight="600" font-size="30" fill="#dfe5ff">Selasa, 25 Desember</text>'
            f'<clipPath id="scr"><rect x="-236" y="-440" width="472" height="880" rx="48"/></clipPath><g clip-path="url(#scr)">{notif}</g>')


def layar_bank(t, start):
    sh = 6 * math.sin(t * 40) * max(0.0, 1 - (t - start) / 0.6) if t >= start else 0
    return (f'<g transform="translate({sh:.1f},0)"><rect x="-236" y="-440" width="472" height="880" rx="48" fill="#f4f6fb"/>'
            f'<rect x="-236" y="-440" width="472" height="150" rx="48" fill="#1f5eff"/><rect x="-236" y="-340" width="472" height="50" fill="#1f5eff"/>'
            f'<text x="0" y="-350" text-anchor="middle" font-family="Inter" font-weight="900" font-size="42" fill="#fff">m-Banking</text>'
            f'<text x="0" y="-180" text-anchor="middle" font-family="Inter" font-weight="700" font-size="34" fill="#5b6275">Saldo kamu</text>'
            f'<text x="0" y="-70" text-anchor="middle" font-family="Anton" font-size="118" fill="#e5484d">Rp12.500</text>'
            f'<text x="0" y="0" text-anchor="middle" font-family="Inter" font-weight="700" font-size="28" fill="#8a91a3">dari Rp4.500.000</text>'
            + "".join(f'<rect x="-190" y="{60 + i * 90}" width="380" height="66" rx="14" fill="#e9ecf4"/>'
                      f'<text x="-170" y="{102 + i * 90}" font-family="Inter" font-weight="700" font-size="26" fill="#5b6275">{n}</text>'
                      f'<text x="170" y="{102 + i * 90}" text-anchor="end" font-family="Inter" font-weight="800" font-size="26" fill="#e5484d">{v}</text>'
                      for i, (n, v) in enumerate([("Listrik", "-450rb"), ("Kos", "-1,5jt"), ("Cicilan", "-1,2jt"), ("Utang temen", "-1,3jt")])) +
            '</g>')


# ------------------------------------------------------------------ PARTIKEL
def koin(x, y, rot=0, s=1.0):
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s:.2f},{s * abs(math.cos(math.radians(rot * 2))) * 0.7 + s * 0.3:.2f})">'
            f'<circle r="30" fill="#ffcf3f" stroke="#b8860b" stroke-width="6"/><text x="0" y="11" text-anchor="middle" font-family="Anton" font-size="28" fill="#9a6b00">Rp</text></g>')


def uang(x, y, rot, s=1.0):
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s:.2f})"><rect x="-60" y="-30" width="120" height="60" rx="6" fill="#8fd18f" stroke="#2f8a3a" stroke-width="5"/>'
            f'<circle r="16" fill="none" stroke="#2f8a3a" stroke-width="5"/><text x="-44" y="-8" font-family="Anton" font-size="18" fill="#2f8a3a">100</text></g>')


def hujan_uang(t, start, n=40, seed=1, area=(0, 1600), y0=-300, spd=(650, 1100), s=1.0):
    if t < start:
        return ""
    r = random.Random(seed); out = []
    for i in range(n):
        x0 = r.uniform(*area); v = r.uniform(*spd); ph = r.uniform(0, 6.28); delay = r.uniform(0, 0.8)
        tt = t - start - delay
        if tt < 0:
            continue
        y = y0 + tt * v
        if y > 2500:
            continue
        x = x0 + 60 * math.sin(tt * 3 + ph)
        if i % 3 == 0:
            out.append(koin(x, y, (tt * 400 + i * 40) % 360, s))
        elif i % 3 == 1:
            out.append(uang(x, y, (tt * 160 + i * 53) % 360, s))
        else:
            col = r.choice(["#ffd34d", "#ff6b9a", "#5cc8ff", "#ffffff", "#3fbf5a"])
            out.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{18 * s:.0f}" height="{30 * s:.0f}" fill="{col}" transform="rotate({(tt * 500 + i * 37) % 360:.0f} {x:.0f} {y:.0f})"/>')
    return "".join(out)


def debu(x, y, t, start, n=26, spread=520, seed=2, col="#d9cbb5", up=1.0):
    """Ledakan debu/asap saat benturan (lingkaran mengembang memudar)."""
    k = t - start
    if k < 0 or k > 1.6:
        return ""
    r = random.Random(seed); out = []
    for i in range(n):
        a = r.uniform(math.pi * 0.95, math.pi * 2.05) if up else r.uniform(0, 2 * math.pi)
        sp = r.uniform(0.4, 1.0) * spread
        d = sp * (1 - math.exp(-k * 3.2))
        rr = r.uniform(40, 110) * (1 + k * 1.2)
        op = max(0.0, 0.85 * (1 - k / 1.6))
        out.append(f'<circle cx="{x + math.cos(a) * d:.0f}" cy="{y + math.sin(a) * d * 0.55 - k * 60:.0f}" r="{rr:.0f}" fill="{col}" opacity="{op:.2f}"/>')
    return "".join(out)


def puing(x, y, t, start, n=14, seed=5, col="#7a4a2e"):
    k = t - start
    if k < 0 or k > 1.4:
        return ""
    r = random.Random(seed); out = []
    for i in range(n):
        vx = r.uniform(-700, 700); vy = r.uniform(-1100, -400)
        px = x + vx * k; py = y + vy * k + 2200 * k * k
        if py > y + 40:
            py = y + 40
        out.append(f'<rect x="{px:.0f}" y="{py:.0f}" width="{r.randint(14, 34)}" height="{r.randint(10, 24)}" fill="{col}" stroke="{INK}" stroke-width="3" transform="rotate({k * r.uniform(300, 900):.0f} {px:.0f} {py:.0f})"/>')
    return "".join(out)


def motes(t, cx=800, cy=900, n=40, seed=9, w=700, h=900):
    """Debu melayang di berkas cahaya."""
    r = random.Random(seed); out = []
    for i in range(n):
        x = cx + r.uniform(-w / 2, w / 2) + 30 * math.sin(t * 0.6 + i)
        y = cy + ((r.uniform(-h / 2, h / 2) + t * r.uniform(8, 25)) % h) - h / 2
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(2, 5):.1f}" fill="#fff8dc" opacity="{.25 + .35 * abs(math.sin(t + i)):.2f}"/>')
    return "".join(out)


def asap_besar(t, start, cx, cy, n=18, seed=7, col="#e9ecf7", grow=1.0, rise=0.0):
    k = t - start
    if k < 0:
        return ""
    r = random.Random(seed); out = []
    for i in range(n):
        a = r.uniform(0, 2 * math.pi); d = r.uniform(0, 420) * (1 - math.exp(-k * 2.5)) * grow
        rr = r.uniform(120, 260) * (0.4 + min(1.0, k * 1.8)) * grow
        out.append(f'<circle cx="{cx + math.cos(a) * d:.0f}" cy="{cy + math.sin(a) * d * 0.6 - k * rise:.0f}" r="{rr:.0f}" fill="{col}" opacity="{max(0, .9 - k * 0.35):.2f}"/>')
    return "".join(out)


def uap(x, y, t, n=4):
    return "".join(f'<path d="M{x - 45 + i * 30} {y} q{18 * math.sin(t * 3 + i):.1f} -40 0 -80 q{-18 * math.sin(t * 3 + i):.1f} -40 0 -80" stroke="#fff" stroke-width="10" fill="none" '
                   f'opacity="{.3 + .25 * math.sin(t * 2.2 + i):.2f}" stroke-linecap="round" transform="translate(0,{-((t * 40 + i * 30) % 40):.0f})"/>' for i in range(n))


def rumput_kering(x, y, rot, s=1.0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s})"><circle r="90" fill="none" stroke="#a07a3a" stroke-width="10"/>'
            + "".join(f'<path d="M0 0 q{45 * math.cos(i):.0f} {-60 * math.sin(i):.0f} {86 * math.cos(i * 1.7):.0f} {86 * math.sin(i * 1.7):.0f}" stroke="#8a6630" stroke-width="7" fill="none"/>' for i in range(11)) + '</g>')


# ------------------------------------------------------------------ ATAP KOTA (peluncuran roket)
def langit_malam(w=2600, h=3600, seed=3):
    r = random.Random(seed)
    stars = "".join(f'<circle cx="{r.uniform(0, w):.0f}" cy="{r.uniform(0, h * 0.7):.0f}" r="{r.uniform(1.5, 4.5):.1f}" fill="#fff" opacity="{r.uniform(.3, 1):.2f}"/>' for _ in range(220))
    return (f'<defs>{grad("ln", [(0, "#070923", 1), (0.6, "#1c1a4a", 1), (1, "#5b2f6b", 1)])}</defs><rect width="{w}" height="{h}" fill="url(#ln)"/>{stars}'
            f'<circle cx="{w * 0.72:.0f}" cy="{h * 0.22:.0f}" r="90" fill="#fff6d8"/><circle cx="{w * 0.72:.0f}" cy="{h * 0.22:.0f}" r="190" fill="#fff6d8" opacity=".1"/>')


def kota_jauh(w=2600, h=3000, seed=8, base=None):
    r = random.Random(seed); out = []
    base = base or h * 0.62
    x = 0
    while x < w:
        bw = r.randint(90, 200); bh = r.randint(250, 760)
        out.append(f'<rect x="{x}" y="{base - bh}" width="{bw}" height="{bh + 900}" fill="#151735"/>')
        for wy in range(int(base - bh + 24), int(base + 200), 42):
            for wx in range(x + 14, x + bw - 20, 34):
                if r.random() < 0.33:
                    out.append(f'<rect x="{wx}" y="{wy}" width="14" height="20" fill="#ffd77a" opacity="{r.uniform(.4, 1):.2f}"/>')
        x += bw + r.randint(6, 30)
    return "".join(out)


def atap(w=2400, h=2600):
    top = h / 2 + 420
    return (f'<rect x="0" y="{top}" width="{w}" height="{h - top}" fill="#3b3f52"/>'
            f'<rect x="0" y="{top - 30}" width="{w}" height="40" fill="#555a70" stroke="{INK}" stroke-width="6"/>'
            f'<g transform="translate({w * 0.15:.0f},{top - 30})"><rect x="-120" y="-340" width="240" height="300" rx="20" fill="#8a91a3" stroke="{INK}" stroke-width="7"/>'
            f'<rect x="-100" y="-40" width="20" height="40" fill="#555"/><rect x="80" y="-40" width="20" height="40" fill="#555"/>'
            f'<text x="0" y="-170" text-anchor="middle" font-family="Anton" font-size="40" fill="#5b6275">AIR</text></g>'
            f'<g transform="translate({w * 0.86:.0f},{top - 30})"><line x1="0" y1="0" x2="0" y2="-500" stroke="{INK}" stroke-width="10"/>'
            f'<line x1="-90" y1="-420" x2="90" y2="-420" stroke="{INK}" stroke-width="8"/><line x1="-60" y1="-470" x2="60" y2="-470" stroke="{INK}" stroke-width="8"/>'
            f'<circle cx="0" cy="-505" r="12" fill="#ff4d4d"/></g>'
            + "".join(f'<path d="M{x} {top - 20} l70 0 l-10 -60 l-50 0 Z" fill="#c8955c" stroke="{INK}" stroke-width="5" transform="rotate(4 {x} {top})"/>' for x in (w * 0.33, w * 0.38)))


def roket_kardus(flame_t, look_svg, tilt=0.0):
    """Roket kardus berisi Bimo (look_svg = svg Bimo kecil, sudah diposisikan relatif (0,0) kotak)."""
    fl = 60 + 40 * abs(math.sin(flame_t * 31))
    return (f'<g transform="rotate({tilt:.1f})">'
            f'<path d="M-80 40 L80 40 L50 {40 + fl:.0f} L0 {80 + fl:.0f} L-50 {40 + fl:.0f} Z" fill="#ff9f43"/>'
            f'<path d="M-50 40 L50 40 L25 {40 + fl * .6:.0f} L-25 {40 + fl * .6:.0f} Z" fill="#ffe680"/>'
            f'{look_svg}'
            f'<rect x="-150" y="-200" width="300" height="240" rx="12" fill="#c8955c" stroke="{INK}" stroke-width="8"/>'
            f'<path d="M-150 -200 L-110 -250 L110 -250 L150 -200" fill="#b98550" stroke="{INK}" stroke-width="7"/>'
            f'<text x="0" y="-100" text-anchor="middle" font-family="Anton" font-size="46" fill="{INK}">KE PLANET</text>'
            f'<text x="0" y="-44" text-anchor="middle" font-family="Anton" font-size="46" fill="{INK}">MANA AJA</text>'
            f'<path d="M-150 -10 L-210 50 L-150 40 Z M150 -10 L210 50 L150 40 Z" fill="#e5484d" stroke="{INK}" stroke-width="6"/></g>')


def planet(w=2600, h=3400):
    return (f'<circle cx="{w * 0.62:.0f}" cy="{h * 0.36:.0f}" r="260" fill="#ff9f43"/><circle cx="{w * 0.62 - 60:.0f}" cy="{h * 0.36 - 70:.0f}" r="70" fill="#ffb86b"/>'
            f'<ellipse cx="{w * 0.62:.0f}" cy="{h * 0.36:.0f}" rx="430" ry="70" fill="none" stroke="#ffd34d" stroke-width="18" transform="rotate(-18 {w * 0.62:.0f} {h * 0.36:.0f})"/>'
            f'<circle cx="{w * 0.2:.0f}" cy="{h * 0.85:.0f}" r="900" fill="#2d7dd2"/><path d="M{w * 0.05:.0f} {h * 0.7:.0f} q260 -120 420 40 q150 150 380 30 q100 200 -130 390 L{w * 0.0:.0f} {h:.0f} Z" fill="#3fbf5a"/>')


def garis_cepat(t, n=36, seed=4, k=1.0):
    """Garis kecepatan radial (UI layar) untuk crash zoom."""
    r = random.Random(seed + int(t * 15)); out = []
    for i in range(n):
        a = r.uniform(0, 2 * math.pi); r0 = r.uniform(430, 620); r1 = r0 + r.uniform(300, 700)
        out.append(f'<line x1="{540 + math.cos(a) * r0:.0f}" y1="{960 + math.sin(a) * r0 * 1.5:.0f}" x2="{540 + math.cos(a) * r1:.0f}" y2="{960 + math.sin(a) * r1 * 1.5:.0f}" '
                   f'stroke="#fff" stroke-width="{r.uniform(4, 12):.0f}" opacity="{.55 * k:.2f}" stroke-linecap="round"/>')
    return "".join(out)
