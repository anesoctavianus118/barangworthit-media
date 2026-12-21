"""Aset visual 'Misteri Mary Celeste' — ilustrasi 2D gelap gaya graphic novel (SVG -> PNG).
Semua aset digambar sendiri (orisinal)."""
import math, os, random, subprocess

OUT = "layers"; os.makedirs(OUT, exist_ok=True)
W, H = 1296, 2304          # 1.2x dari 1080x1920 untuk ruang zoom/pan
NAVY = "#0B1626"; DEEP = "#04080E"; FOG = "#8C97A6"; GOLD = "#B89B5E"; MOON = "#DCE3EA"; INK = "#02050A"
rnd = random.Random(7)

DEFS = f'''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#03070D"/><stop offset="0.55" stop-color="#0B1830"/><stop offset="1" stop-color="#16243A"/></linearGradient>
<radialGradient id="halo" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#E8EEF5" stop-opacity="0.55"/><stop offset="0.35" stop-color="#9FB2C8" stop-opacity="0.18"/><stop offset="1" stop-color="#0B1626" stop-opacity="0"/></radialGradient>
<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E1C2E"/><stop offset="1" stop-color="#02060B"/></linearGradient>
<linearGradient id="refl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#DCE3EA" stop-opacity="0.55"/><stop offset="1" stop-color="#DCE3EA" stop-opacity="0"/></linearGradient>
<linearGradient id="sail" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5E6B7C"/><stop offset="0.6" stop-color="#3A4556"/><stop offset="1" stop-color="#1C2533"/></linearGradient>
<linearGradient id="hull" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B2433"/><stop offset="1" stop-color="#05080E"/></linearGradient>
<linearGradient id="parch" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#13233A"/><stop offset="1" stop-color="#07101D"/></linearGradient>
<linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2A2A2E"/><stop offset="1" stop-color="#0A0B0F"/></linearGradient>
<radialGradient id="lamp" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#E9C77A" stop-opacity="0.6"/><stop offset="1" stop-color="#E9C77A" stop-opacity="0"/></radialGradient>
<radialGradient id="spot" cx="0.5" cy="0.35" r="0.65"><stop offset="0" stop-color="#2A3B55" stop-opacity="1"/><stop offset="1" stop-color="#03060B" stop-opacity="1"/></radialGradient>
<pattern id="hatch" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><line x1="0" y1="0" x2="0" y2="9" stroke="#000" stroke-width="2.2" stroke-opacity="0.55"/></pattern>
<pattern id="hatchL" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-30)"><line x1="0" y1="0" x2="0" y2="7" stroke="#C9D3DE" stroke-width="1" stroke-opacity="0.25"/></pattern>
</defs>'''


def svg(body, w=W, h=H):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{DEFS}{body}</svg>'


def save(name, body, w=W, h=H):
    p = os.path.join(OUT, name)
    open(p + ".svg", "w").write(svg(body, w, h))
    subprocess.run(["rsvg-convert", p + ".svg", "-o", p + ".png"], check=True)


def waves(y0, y1, n, col, amp, seed, stroke=None, sw=2):
    r = random.Random(seed); s = []
    for i in range(n):
        y = y0 + (y1 - y0) * (i / max(1, n - 1)) ** 1.6
        a = amp * (0.4 + (y - y0) / (y1 - y0 + 1))
        d = f"M -50 {y:.0f}"
        x = -50
        while x < W + 60:
            w = r.uniform(60, 140) * (0.6 + (y - y0) / (y1 - y0 + 1))
            d += f" q {w/2:.0f} {-a*r.uniform(0.5,1.2):.0f} {w:.0f} 0"
            x += w
        d += f" L {W+60} {y+40:.0f} L -50 {y+40:.0f} Z"
        s.append(f'<path d="{d}" fill="{col}" opacity="0.9"/>')
        if stroke:
            s.append(f'<path d="{d.split(" L ")[0]}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-opacity="{0.25 + 0.3*r.random():.2f}"/>')
    return "".join(s)


def ship(cx, base, s=1.0, sails=True, torn=True, lantern=False, tilt=0):
    """Brigantine semi-realistis, siluet gelap dengan rim light bulan dari kanan atas."""
    g = [f'<g transform="translate({cx} {base}) rotate({tilt}) scale({s})">']
    # lambung
    g.append('<path d="M -300 -40 L 330 -40 Q 360 -40 380 -70 L 400 -95 L 330 -60 L -320 -60 Q -340 -55 -330 -40 Z" fill="#141C28"/>')
    g.append('<path d="M -320 -40 L 340 -40 Q 320 40 250 70 L -250 70 Q -310 40 -320 -40 Z" fill="url(#hull)" stroke="#2C3A4F" stroke-width="3"/>')
    g.append('<path d="M -320 -40 L 340 -40 Q 320 40 250 70 L -250 70 Q -310 40 -320 -40 Z" fill="url(#hatch)" opacity="0.7"/>')
    g.append('<path d="M -310 -28 L 335 -28" stroke="#B89B5E" stroke-width="3" stroke-opacity="0.45"/>')
    g.append('<path d="M 340 -40 Q 322 38 252 70" stroke="#DCE3EA" stroke-width="3" stroke-opacity="0.35" fill="none"/>')
    # cucur (bowsprit)
    g.append('<line x1="330" y1="-60" x2="560" y2="-150" stroke="#1A2230" stroke-width="10"/>')
    # tiang
    for mx, top in ((110, -700), (-130, -760)):
        g.append(f'<line x1="{mx}" y1="-40" x2="{mx}" y2="{top}" stroke="#151D2A" stroke-width="14"/>')
        g.append(f'<line x1="{mx+5}" y1="-40" x2="{mx+5}" y2="{top}" stroke="#DCE3EA" stroke-width="2" stroke-opacity="0.3"/>')
    # tali temali
    for (x1, y1, x2, y2) in [(110, -700, 560, -150), (110, -700, 330, -45), (110, -700, -60, -45), (-130, -760, 110, -700),
                             (-130, -760, -320, -45), (-130, -760, 60, -45), (110, -540, -130, -600)]:
        g.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#3B4A60" stroke-width="2" stroke-opacity="0.8"/>')
    if sails:
        # layar persegi tiang depan (sebagian tergulung/robek)
        for i, (w, y0, h) in enumerate([(230, -660, 110), (260, -530, 120), (290, -390, 150)]):
            if i == 1 and torn:
                g.append(f'<path d="M {110-w/2} {y0} L {110+w/2} {y0} L {110+w/2-10} {y0+h*0.6} L {110+20} {y0+h*0.45} L {110-10} {y0+h*0.75} L {110-w/2+15} {y0+h*0.5} Z" fill="url(#sail)" opacity="0.9"/>')
            else:
                g.append(f'<path d="M {110-w/2} {y0} Q 110 {y0+h*0.25} {110+w/2} {y0} L {110+w/2-8} {y0+h} Q 110 {y0+h*1.12} {110-w/2+8} {y0+h} Z" fill="url(#sail)" opacity="0.92"/>')
            g.append(f'<path d="M {110-w/2} {y0} L {110+w/2} {y0}" stroke="#1A2230" stroke-width="8"/>')
        # layar haluan (jib) robek
        g.append('<path d="M 400 -170 L 150 -620 L 230 -170 Z" fill="url(#sail)" opacity="0.75"/>')
        g.append('<path d="M 300 -360 L 330 -330 L 290 -300" stroke="#03060B" stroke-width="5" fill="none"/>')
        # layar utama (gaff)
        g.append('<path d="M -125 -700 L -360 -560 L -380 -90 L -130 -110 Z" fill="url(#sail)" opacity="0.85"/>')
        g.append('<path d="M -125 -700 L -360 -560 L -380 -90 L -130 -110 Z" fill="url(#hatchL)"/>')
        g.append('<line x1="-125" y1="-700" x2="-370" y2="-555" stroke="#1A2230" stroke-width="7"/>')
    if lantern:
        g.append('<circle cx="350" cy="-90" r="120" fill="url(#lamp)"/><circle cx="350" cy="-90" r="10" fill="#F3D58A"/>')
    g.append('</g>')
    return "".join(g)


def stars(n, seed, ymax):
    r = random.Random(seed)
    return "".join(f'<circle cx="{r.uniform(0,W):.0f}" cy="{r.uniform(0,ymax):.0f}" r="{r.uniform(0.6,2.0):.1f}" fill="#DCE3EA" opacity="{r.uniform(0.15,0.6):.2f}"/>' for _ in range(n))


def build():
    # ---------- A/K: langit + laut (lapisan parallax) ----------
    save("sky", f'<rect width="{W}" height="{H}" fill="url(#sky)"/>{stars(160, 1, 1100)}'
                f'<circle cx="880" cy="520" r="420" fill="url(#halo)"/><circle cx="880" cy="520" r="78" fill="{MOON}"/>'
                f'<circle cx="905" cy="500" r="78" fill="#C9D3DE" opacity="0.25"/>'
                f'<path d="M -50 610 q 300 -60 600 -10 q 300 40 800 -30 L 1400 700 L -50 700 Z" fill="#0B1626" opacity="0.55"/>')
    save("sea_far", f'<rect y="1250" width="{W}" height="{H-1250}" fill="url(#sea)"/>'
                    f'<path d="M 840 1250 L 920 1250 L 1060 2304 L 700 2304 Z" fill="url(#refl)" opacity="0.5"/>'
                    + waves(1250, 1700, 14, "#0A1524", 14, 3, "#DCE3EA", 2))
    save("sea_near", waves(1700, 2304, 10, "#050B14", 40, 5, "#9FB2C8", 3) + f'<rect y="2100" width="{W}" height="204" fill="#02050A"/>')
    save("ship_far", ship(640, 1300, 0.55, lantern=False))
    save("ship_near", ship(600, 1420, 1.0))
    # ---------- C: peta rute ----------
    land = "#1A2C45"
    m = [f'<rect width="{W}" height="{H}" fill="url(#parch)"/>']
    for i in range(0, W, 108):
        m.append(f'<line x1="{i}" y1="0" x2="{i}" y2="{H}" stroke="{GOLD}" stroke-opacity="0.12" stroke-width="2"/>')
    for j in range(0, H, 108):
        m.append(f'<line x1="0" y1="{j}" x2="{W}" y2="{j}" stroke="{GOLD}" stroke-opacity="0.12" stroke-width="2"/>')
    # daratan stilisasi (Amerika Utara di kiri, Eropa/Afrika di kanan)
    m.append(f'<path d="M -20 500 L 180 560 L 250 760 L 220 900 L 300 1000 L 260 1200 L 140 1350 L 100 1600 L -20 1700 Z" fill="{land}" stroke="{GOLD}" stroke-opacity="0.6" stroke-width="3"/>')
    m.append(f'<path d="M 1316 420 L 1100 470 L 1040 640 L 1080 760 L 980 900 L 1010 1050 L 1120 1120 L 1060 1300 L 1000 1500 L 1080 1750 L 1316 1800 Z" fill="{land}" stroke="{GOLD}" stroke-opacity="0.6" stroke-width="3"/>')
    m.append(f'<path d="M 1060 1000 Q 1150 980 1250 1010 L 1316 1000" stroke="{GOLD}" stroke-opacity="0.5" stroke-width="3" fill="none"/>')
    for (x, y) in [(720, 1180), (745, 1200), (770, 1175), (800, 1220), (690, 1210)]:
        m.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{GOLD}" opacity="0.8"/>')
    # mawar angin
    m.append(f'<g transform="translate(330 1900)" stroke="{GOLD}" stroke-opacity="0.6" fill="none" stroke-width="2"><circle r="110"/><circle r="70"/>'
             + "".join(f'<path d="M 0 0 L {math.cos(a)*150:.0f} {math.sin(a)*150:.0f}"/>' for a in [i * math.pi / 4 for i in range(8)]) + '</g>')
    m.append(f'<rect width="{W}" height="{H}" fill="url(#hatch)" opacity="0.18"/>')
    save("map", "".join(m))
    # ---------- D: siluet 10 orang (generik) ----------
    p = [f'<rect width="{W}" height="{H}" fill="url(#spot)"/>']
    xs = [150 + i * 112 for i in range(10)]
    for i, x in enumerate(xs):
        h = 300 if i not in (1, 2) else (270 if i == 1 else 150)
        top = 1450 - h
        p.append(f'<g fill="#03060B" stroke="{GOLD}" stroke-opacity="0.55" stroke-width="3">'
                 f'<circle cx="{x}" cy="{top+h*0.1:.0f}" r="{h*0.09:.0f}"/>'
                 f'<path d="M {x-h*0.13:.0f} {top+h*0.22:.0f} L {x+h*0.13:.0f} {top+h*0.22:.0f} L {x+h*0.15:.0f} {top+h*0.62:.0f} L {x+h*0.08:.0f} {top+h:.0f} L {x-h*0.08:.0f} {top+h:.0f} L {x-h*0.15:.0f} {top+h*0.62:.0f} Z"/></g>')
        if i == 0:  # topi kapten
            p.append(f'<rect x="{x-30}" y="{top-14}" width="60" height="20" rx="4" fill="#03060B" stroke="{GOLD}" stroke-opacity="0.7" stroke-width="3"/>')
    p.append(f'<rect y="1450" width="{W}" height="20" fill="{GOLD}" opacity="0.25"/>')
    save("people", "".join(p))
    # ---------- F: geladak kosong ----------
    d = [f'<rect width="{W}" height="{H}" fill="#060B13"/>',
         f'<rect width="{W}" height="900" fill="url(#sky)"/>{stars(60, 9, 700)}',
         f'<circle cx="300" cy="380" r="300" fill="url(#halo)"/><circle cx="300" cy="380" r="55" fill="{MOON}"/>']
    vx, vy = 648, 820
    d.append(f'<polygon points="-400,2304 1700,2304 {vx+140},{vy} {vx-140},{vy}" fill="url(#wood)"/>')
    for i in range(-12, 13):
        d.append(f'<line x1="{vx + i*12}" y1="{vy}" x2="{vx + i*170}" y2="2304" stroke="#000" stroke-opacity="0.6" stroke-width="3"/>')
    for k in range(1, 14):
        y = vy + (2304 - vy) * (k / 14) ** 2
        d.append(f'<line x1="0" y1="{y:.0f}" x2="{W}" y2="{y:.0f}" stroke="#000" stroke-opacity="0.25" stroke-width="2"/>')
    d.append(f'<polygon points="-400,2304 1700,2304 {vx+140},{vy} {vx-140},{vy}" fill="url(#hatch)" opacity="0.35"/>')
    # pagar sisi kapal
    d.append('<polygon points="0,700 0,2304 -60,2304" fill="#0B121C"/><polygon points="0,700 130,880 130,2304 0,2304" fill="#0E1621"/>')
    d.append('<polygon points="1296,700 1296,2304 1360,2304" fill="#0B121C"/><polygon points="1296,700 1166,880 1166,2304 1296,2304" fill="#0E1621"/>')
    # tiang besar & tali gulung, palka terbuka
    d.append(f'<rect x="{vx-40}" y="200" width="80" height="1100" fill="#0B1019"/><rect x="{vx+20}" y="200" width="8" height="1100" fill="{MOON}" opacity="0.25"/>')
    d.append(f'<ellipse cx="420" cy="1700" rx="150" ry="55" fill="none" stroke="#5E5240" stroke-width="16"/><ellipse cx="420" cy="1690" rx="105" ry="38" fill="none" stroke="#4A4032" stroke-width="14"/>')
    d.append(f'<polygon points="760,1500 1010,1500 1060,1700 720,1700" fill="#010204" stroke="{GOLD}" stroke-opacity="0.35" stroke-width="4"/>')
    # dewi-dewi sekoci kosong + garis putus sekoci yang hilang
    d.append(f'<path d="M 1130 900 q 90 0 90 110" stroke="#2D3A4E" stroke-width="14" fill="none"/><path d="M 1130 1250 q 90 0 90 110" stroke="#2D3A4E" stroke-width="14" fill="none"/>')
    d.append(f'<path d="M 1180 1010 q -70 175 0 350" stroke="{GOLD}" stroke-width="5" stroke-dasharray="14 12" fill="none" opacity="0.8"/>')
    d.append(f'<line x1="1220" y1="1010" x2="1200" y2="1090" stroke="#3B4A60" stroke-width="3"/><line x1="1220" y1="1360" x2="1205" y2="1430" stroke="#3B4A60" stroke-width="3"/>')
    save("deck", "".join(d))
    # ---------- G: ruang muatan dengan persediaan ----------
    g = [f'<rect width="{W}" height="{H}" fill="#05080D"/>', f'<circle cx="650" cy="700" r="700" fill="url(#lamp)" opacity="0.5"/>']
    g.append('<path d="M 600 420 L 700 420 L 690 540 L 610 540 Z" fill="#2A2418" stroke="#B89B5E" stroke-width="4"/><circle cx="650" cy="480" r="22" fill="#F3D58A"/>')
    def barrel(x, y, s=1.0, hi=False, empty=False):
        col = "#2B2014" if not hi else "#3A2C18"
        st = GOLD if hi else "#4A3A26"
        o = f'<g transform="translate({x} {y}) scale({s})"><ellipse cx="0" cy="0" rx="95" ry="130" fill="{col}" stroke="{st}" stroke-width="5"/>'
        for k in (-80, -30, 30, 80):
            o += f'<path d="M -{95*math.sqrt(1-(k/130)**2):.0f} {k} Q 0 {k+12} {95*math.sqrt(1-(k/130)**2):.0f} {k}" stroke="{st}" stroke-width="7" fill="none" opacity="0.8"/>'
        o += f'<ellipse cx="0" cy="0" rx="95" ry="130" fill="url(#hatch)" opacity="0.5"/>'
        if empty:
            o += f'<text x="0" y="14" font-family="Montserrat" font-weight="900" font-size="46" fill="{GOLD}" text-anchor="middle">0</text>'
        return o + '</g>'
    for r_ in range(3):
        for c in range(6):
            g.append(barrel(170 + c * 200, 1150 + r_ * 270, 0.95))
    # peti makanan
    for i, (x, y) in enumerate([(180, 1900), (420, 1940), (700, 1900), (980, 1950)]):
        g.append(f'<rect x="{x}" y="{y}" width="220" height="170" fill="#22190F" stroke="#5E4A2C" stroke-width="5"/><line x1="{x}" y1="{y}" x2="{x+220}" y2="{y+170}" stroke="#5E4A2C" stroke-width="5"/>'
                 f'<rect x="{x}" y="{y}" width="220" height="170" fill="url(#hatch)" opacity="0.5"/>')
    save("hold", "".join(g))
    # barel: 9 kosong disorot
    b = [f'<rect width="{W}" height="{H}" fill="#04070C"/>', f'<circle cx="650" cy="1150" r="800" fill="url(#lamp)" opacity="0.28"/>']
    idx = 0
    for r_ in range(5):
        for c in range(6):
            hi = (r_, c) in [(1, 1), (1, 4), (2, 0), (2, 2), (2, 5), (3, 1), (3, 3), (4, 4), (4, 0)]
            b.append(barrel(165 + c * 194, 640 + r_ * 300, 0.85, hi=hi, empty=hi))
    save("barrels", "".join(b))
    # ---------- H: papan log (slate) ----------
    s_ = [f'<rect width="{W}" height="{H}" fill="#05080D"/>', f'<circle cx="650" cy="1050" r="650" fill="url(#lamp)" opacity="0.35"/>']
    s_.append('<g transform="translate(648 1080) rotate(-6)">'
              '<rect x="-430" y="-560" width="860" height="1120" rx="20" fill="#5A3E22" stroke="#2A1A0C" stroke-width="10"/>'
              '<rect x="-380" y="-510" width="760" height="1020" fill="#1C2128"/>'
              '<rect x="-380" y="-510" width="760" height="1020" fill="url(#hatchL)" opacity="0.6"/>')
    for k in range(8):
        s_.append(f'<line x1="-380" y1="{-380 + k*120}" x2="380" y2="{-380 + k*120}" stroke="#C9D3DE" stroke-opacity="0.25" stroke-width="3"/>')
    s_.append('<line x1="-200" y1="-510" x2="-200" y2="510" stroke="#C9D3DE" stroke-opacity="0.25" stroke-width="3"/>')
    for k in range(5):  # coretan kapur tak terbaca
        y = -440 + k * 120
        s_.append(f'<path d="M -340 {y} q 30 -20 60 0 q 30 20 60 -5 M -150 {y} q 60 -25 120 0 q 60 20 150 -10 q 50 -10 120 5" stroke="#DCE3EA" stroke-opacity="0.45" stroke-width="5" fill="none"/>')
    s_.append(f'<text x="-300" y="300" font-family="Montserrat" font-weight="700" font-style="italic" font-size="96" fill="#E6ECF2" opacity="0.92">25 Nov.</text>'
              f'<path d="M -310 330 L 120 320" stroke="{GOLD}" stroke-width="6" opacity="0.8"/></g>')
    save("slate", "".join(s_))
    # ---------- J: teori — uap alkohol ----------
    t = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>{stars(80, 12, 900)}']
    save("theory_bg", "".join(t))
    print("aset selesai")


if __name__ == "__main__":
    build()
