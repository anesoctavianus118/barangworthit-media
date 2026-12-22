#!/usr/bin/env python3
"""Mesin video gaya "cerita 2D" barangworthit (1080x1920, 30 fps).

Ciri: ruangan malam 2D (dinding biru tua, jendela & bulan, lampu gantung dengan sorot cahaya),
tokoh kepala bulat hitam dengan ekspresi, judul besar Anton kuning di atas, dan subtitle
per kata: satu potongan kalimat tampil, kata yang sedang "dibaca" menyala oranye.

Pakai sebagai modul:
    from cerita import *
    SUBS = [("Tiap mau berangkat,", 0.3, 2.2), ...]          # potongan subtitle + waktunya
    def scene(t): return svg_isi                              # tokoh & properti pada detik t
    render(scene, durasi, SUBS, titles, "out.mp4")
Lihat contoh_cerita.py untuk contoh lengkap.
"""
import math, subprocess, sys

W, H, FPS = 1080, 1920, 30
FLOOR_Y = 1330            # batas dinding/lantai (belakang)
STAGE_Y = 1470            # kaki tokoh berdiri di sini
YELLOW, ORANGE, WHITE = "#ffd34d", "#ffa13d", "#ffffff"

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_io(t): t = clamp(t); return 3 * t * t - 2 * t * t * t
def ease_back(t, s=1.8): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def prog(t, a, d): return clamp((t - a) / d)
def lerp(a, b, k): return a + (b - a) * k
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def rad(d): return math.radians(d)

DEFS = '''<defs>
<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#141b44"/><stop offset="1" stop-color="#2b377a"/></linearGradient>
<linearGradient id="wallm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fb7e8"/><stop offset="1" stop-color="#c9dcf2"/></linearGradient>
<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#161c40"/><stop offset="1" stop-color="#0b0f26"/></linearGradient>
<linearGradient id="floorm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7f8fb4"/><stop offset="1" stop-color="#5d6a8c"/></linearGradient>
<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe7a3" stop-opacity=".42"/><stop offset="1" stop-color="#ffe7a3" stop-opacity="0.03"/></linearGradient>
<radialGradient id="pool" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffe7a3" stop-opacity=".28"/><stop offset="1" stop-color="#ffe7a3" stop-opacity="0"/></radialGradient>
<radialGradient id="vig" cx=".5" cy=".46" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".65"/></radialGradient>
<radialGradient id="halo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffd34d" stop-opacity=".55"/><stop offset="1" stop-color="#ffd34d" stop-opacity="0"/></radialGradient>
<linearGradient id="capfade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></linearGradient>
</defs>'''

# ---------------------------------------------------------------- ruangan
def room(t, morning=0.0, lamp_on=1.0, door=0.0, clock=None, rain=0.0, tiles=False, poster=True):
    """Latar ruangan. morning 0..1 = malam→pagi, door 0..1 = pintu muncul, clock = jam (desimal) atau None.
    rain 0..1 = hujan di jendela (musim hujan), tiles=True = dinding keramik dapur/kamar mandi,
    poster=False = tanpa bingkai poster (mis. kalau ada kulkas/lemari di kanan).
    Contoh: room(t, rain=1, tiles=True)"""
    s = [f'<rect width="{W}" height="{H}" fill="url(#wall)"/>']
    if tiles:  # keramik setengah dinding bawah
        ty = 1010
        s.append(f'<rect x="0" y="{ty}" width="{W}" height="{FLOOR_Y-ty}" fill="#3c4c94" opacity=".55"/>')
        for i in range(0, W, 90):
            s.append(f'<line x1="{i}" y1="{ty}" x2="{i}" y2="{FLOOR_Y}" stroke="#0d1230" stroke-opacity=".5" stroke-width="3"/>')
        for j in range(ty, FLOOR_Y, 80):
            s.append(f'<line x1="0" y1="{j}" x2="{W}" y2="{j}" stroke="#0d1230" stroke-opacity=".5" stroke-width="3"/>')
    if morning > 0:
        s.append(f'<rect width="{W}" height="{H}" fill="url(#wallm)" opacity="{morning*0.55:.3f}"/>')
    # list dinding
    s.append(f'<rect x="0" y="{FLOOR_Y-18}" width="{W}" height="18" fill="#10163a"/>')
    s.append(f'<rect x="0" y="{FLOOR_Y}" width="{W}" height="{H-FLOOR_Y}" fill="url(#floor)"/>')
    if morning > 0:
        s.append(f'<rect x="0" y="{FLOOR_Y}" width="{W}" height="{H-FLOOR_Y}" fill="url(#floorm)" opacity="{morning*0.45:.3f}"/>')
    # papan lantai
    for i in range(1, 6):
        y = FLOOR_Y + i * i * 22
        s.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#000" stroke-opacity=".18" stroke-width="3"/>')
    # jendela
    wx, wy, ww, wh = 90, 700, 250, 300
    sky = "#26336e" if morning < .5 else "#9ccaf5"
    s.append(f'<rect x="{wx-14}" y="{wy-14}" width="{ww+28}" height="{wh+28}" rx="8" fill="#0d1230"/>')
    s.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="#22306a"/>')
    if morning > 0:
        s.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="#a9d4ff" opacity="{morning:.3f}"/>')
    if morning < 1:
        s.append(f'<circle cx="{wx+75}" cy="{wy+80}" r="34" fill="#f4f1e0" opacity="{1-morning:.3f}"/>')
        for i, (sx, sy) in enumerate([(170, 60), (210, 150), (60, 200), (190, 240)]):
            tw = 0.5 + 0.5 * math.sin(t * 3 + i * 1.7)
            s.append(f'<circle cx="{wx+sx}" cy="{wy+sy}" r="{2.5+tw*1.5:.1f}" fill="#fff" opacity="{(1-morning)*(.4+.6*tw):.2f}"/>')
    if morning > 0:
        sy = wy + 210 - 120 * morning
        s.append(f'<circle cx="{wx+175}" cy="{sy:.1f}" r="40" fill="#ffd36b" opacity="{morning:.3f}"/>')
    if rain > 0:  # garis hujan miring + awan gelap di jendela
        s.append(f'<ellipse cx="{wx+90}" cy="{wy+40}" rx="110" ry="46" fill="#3b4677" opacity="{rain*.9:.2f}"/><ellipse cx="{wx+190}" cy="{wy+55}" rx="90" ry="38" fill="#323d6b" opacity="{rain*.9:.2f}"/>')
        for i in range(18):
            rx = wx + 8 + (i * 53) % (ww - 20)
            ry = wy + 70 + ((i * 71 + t * 900) % (wh - 80))
            s.append(f'<line x1="{rx:.1f}" y1="{ry:.1f}" x2="{rx-10:.1f}" y2="{ry+34:.1f}" stroke="#bfe3ff" stroke-width="3" opacity="{rain*.75:.2f}" stroke-linecap="round"/>')
    s.append(f'<rect x="{wx+ww/2-6}" y="{wy}" width="12" height="{wh}" fill="#0d1230"/>')
    s.append(f'<rect x="{wx}" y="{wy+wh/2-6}" width="{ww}" height="12" fill="#0d1230"/>')
    # sinar pagi masuk lewat jendela
    if morning > 0:
        s.append(f'<polygon points="{wx},{wy} {wx+ww},{wy} {wx+ww+330},{FLOOR_Y+260} {wx+90},{FLOOR_Y+260}" fill="#fff6c9" opacity="{morning*0.22:.3f}"/>')
    # bingkai poster kanan
    if poster: s.append('<rect x="760" y="730" width="170" height="120" rx="6" fill="#0d1230"/><rect x="774" y="744" width="142" height="92" fill="#33418a"/>'
             '<path d="M806 812 L835 776 L860 802 L876 786 L900 812 Z" fill="#4e60b5"/><circle cx="890" cy="766" r="9" fill="#6f80d0"/>')
    # jam dinding
    if clock is not None:
        cx, cy = 845, 640
        s.append(f'<circle cx="{cx}" cy="{cy}" r="58" fill="#0d1230"/><circle cx="{cx}" cy="{cy}" r="48" fill="#e9ecf7"/>')
        for k in range(12):
            a = rad(k * 30)
            s.append(f'<line x1="{cx+38*math.sin(a):.1f}" y1="{cy-38*math.cos(a):.1f}" x2="{cx+44*math.sin(a):.1f}" y2="{cy-44*math.cos(a):.1f}" stroke="#2b377a" stroke-width="4"/>')
        ah, am = rad((clock % 12) * 30), rad((clock % 1) * 360)
        s.append(f'<line x1="{cx}" y1="{cy}" x2="{cx+24*math.sin(ah):.1f}" y2="{cy-24*math.cos(ah):.1f}" stroke="#111" stroke-width="7" stroke-linecap="round"/>')
        s.append(f'<line x1="{cx}" y1="{cy}" x2="{cx+38*math.sin(am):.1f}" y2="{cy-38*math.cos(am):.1f}" stroke="#e5484d" stroke-width="4" stroke-linecap="round"/>')
        s.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="#111"/>')
    # pintu
    if door > 0:
        k = ease_out(door)
        dx = lerp(80, 0, k)
        s.append(f'<g opacity="{k:.3f}" transform="translate({dx:.1f},0)">'
                 f'<rect x="808" y="{FLOOR_Y-470}" width="230" height="470" fill="#0d1230"/>'
                 f'<rect x="822" y="{FLOOR_Y-456}" width="202" height="456" fill="#5a3b2a"/>'
                 f'<rect x="846" y="{FLOOR_Y-430}" width="154" height="170" rx="6" fill="#4a3022"/>'
                 f'<rect x="846" y="{FLOOR_Y-230}" width="154" height="190" rx="6" fill="#4a3022"/>'
                 f'<circle cx="842" cy="{FLOOR_Y-235}" r="11" fill="#e8c060"/></g>')
    # lampu gantung + sorot cahaya
    lx, ly = 540, 600
    sway = 6 * math.sin(t * 1.3)
    on = lamp_on * (0.93 + 0.07 * math.sin(t * 13) * math.sin(t * 7.1))
    s.append(f'<line x1="{lx}" y1="0" x2="{lx+sway:.1f}" y2="{ly-40}" stroke="#0a0e24" stroke-width="5"/>')
    if on > 0.02:
        s.append(f'<polygon points="{lx+sway-62:.1f},{ly} {lx+sway+62:.1f},{ly} {lx+330},{STAGE_Y+30} {lx-330},{STAGE_Y+30}" fill="url(#cone)" opacity="{on:.3f}"/>')
        s.append(f'<ellipse cx="{lx}" cy="{STAGE_Y+10}" rx="380" ry="90" fill="url(#pool)" opacity="{on:.3f}"/>')
        for i in range(14):  # debu melayang di sorot cahaya
            ph = i * 2.399
            px = lx + math.sin(ph * 3.1 + t * 0.35) * (80 + 18 * i)
            py = ly + 80 + ((i * 97 + t * 28) % 760)
            spread = (py - ly) / (STAGE_Y - ly) * 300 + 50
            if abs(px - lx) < spread:
                s.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{2+(i%3)}" fill="#fff3c4" opacity="{on*0.45:.2f}"/>')
    s.append(f'<path d="M{lx+sway-62:.1f} {ly} L{lx+sway-26:.1f} {ly-44} L{lx+sway+26:.1f} {ly-44} L{lx+sway+62:.1f} {ly} Z" fill="#0d1230"/>')
    s.append(f'<ellipse cx="{lx+sway:.1f}" cy="{ly+4}" rx="22" ry="10" fill="#fff0b8" opacity="{max(on,0.15):.3f}"/>')
    return "".join(s)

# ---------------------------------------------------------------- tokoh
def siluet(x, y=STAGE_Y, s=1.0, shirt="#2fd4a7", cap="#2fd4a7", la=(8, 10), ra=(-8, -10), ll=4, rl=-4,
           look=0.0, mood="normal", blink=0.0, tilt=0.0, bob=0.0, flip=False):
    """Tokoh kepala bulat. la/ra = (sudut lengan atas, tekukan siku) derajat; 0 = lurus ke bawah,
    + = ke kanan layar. ll/rl = sudut kaki. look -1..1 arah mata. mood: normal|worried|happy|shock|think.
    Mengembalikan (svg, {"L": (x,y), "R": (x,y)}) posisi tangan di layar."""
    f = -1 if flip else 1
    hipY, shY, headY, r = -250 + bob, -470 + bob, -572 + bob, 80
    hands, g = {}, []
    def P(px, py): return (x + f * px * s, y + py * s)
    # kaki
    for hx, a in ((-26, ll), (26, rl)):
        ex, ey = hx + 250 * math.sin(rad(a)), hipY + 250 * math.cos(rad(a))
        g.append(f'<line x1="{hx}" y1="{hipY}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="#0a0a12" stroke-width="24" stroke-linecap="round"/>')
        g.append(f'<ellipse cx="{ex+10:.1f}" cy="{ey+4:.1f}" rx="26" ry="13" fill="#0a0a12"/>')
    # celana pendek & badan
    g.append(f'<path d="M-54 {hipY-20} L54 {hipY-20} L58 {hipY+40} L6 {hipY+40} L0 {hipY+10} L-6 {hipY+40} L-58 {hipY+40} Z" fill="#1d2340"/>')
    g.append(f'<rect x="-62" y="{shY}" width="124" height="{hipY-shY+8}" rx="34" fill="{shirt}"/>')
    g.append(f'<rect x="-62" y="{hipY-40}" width="124" height="30" fill="#000" opacity=".12"/>')
    g.append(f'<rect x="-14" y="{shY-26}" width="28" height="34" fill="#0a0a12"/>')
    # lengan
    for side, (a1, a2), key in ((-1, la, "L"), (1, ra, "R")):
        sx, sy = side * 56, shY + 30
        ex, ey = sx + 118 * math.sin(rad(a1)), sy + 118 * math.cos(rad(a1))
        hx, hy = ex + 112 * math.sin(rad(a1 + a2)), ey + 112 * math.cos(rad(a1 + a2))
        g.append(f'<line x1="{ex:.1f}" y1="{ey:.1f}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="#0a0a12" stroke-width="20" stroke-linecap="round"/>')
        g.append(f'<line x1="{sx}" y1="{sy}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{shirt}" stroke-width="34" stroke-linecap="round"/>')
        g.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="15" fill="#0a0a12"/>')
        hands[key if not flip else ("R" if key == "L" else "L")] = P(hx, hy)
    # kepala
    lx = look * 20
    h = [f'<circle cx="0" cy="0" r="{r}" fill="#0a0a12"/>']
    if cap:
        h.append(f'<path d="M-78 -18 Q-80 -92 0 -94 Q80 -92 78 -18 Z" fill="{cap}"/><rect x="-82" y="-26" width="164" height="18" rx="9" fill="{cap}"/>'
                 f'<rect x="-82" y="-26" width="164" height="18" rx="9" fill="#000" opacity=".18"/><circle cx="0" cy="-96" r="12" fill="{cap}"/>')
    ey, eh = 14, max(0.08, 1 - blink)
    if mood == "happy":
        for ex in (-28, 28):
            h.append(f'<path d="M{ex+lx-15} {ey+6} Q{ex+lx} {ey-14} {ex+lx+15} {ey+6}" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/>')
        h.append(f'<path d="M{lx-20} 42 Q{lx} 62 {lx+20} 42" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/>')
    else:
        big = 1.25 if mood == "shock" else 1.0
        for ex in (-28, 28):
            h.append(f'<ellipse cx="{ex+lx:.1f}" cy="{ey}" rx="{16*big:.1f}" ry="{20*big*eh:.1f}" fill="#fff"/>')
            if eh > 0.3:
                pr = 6 if mood == "shock" else 9
                h.append(f'<circle cx="{ex+lx*1.35:.1f}" cy="{ey+3}" r="{pr}" fill="#0a0a12"/>')
        if mood == "worried":
            h.append(f'<line x1="{lx-46}" y1="{ey-22}" x2="{lx-14}" y2="{ey-32}" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
                     f'<line x1="{lx+46}" y1="{ey-22}" x2="{lx+14}" y2="{ey-32}" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
                     f'<path d="M{lx-16} 52 Q{lx-8} 44 {lx} 52 Q{lx+8} 60 {lx+16} 52" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/>')
        elif mood == "shock":
            h.append(f'<ellipse cx="{lx}" cy="52" rx="10" ry="13" fill="#fff"/>'
                     f'<line x1="{lx-48}" y1="{ey-36}" x2="{lx-14}" y2="{ey-38}" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
                     f'<line x1="{lx+48}" y1="{ey-36}" x2="{lx+14}" y2="{ey-38}" stroke="#fff" stroke-width="6" stroke-linecap="round"/>')
        elif mood == "think":
            h.append(f'<line x1="{lx-44}" y1="{ey-26}" x2="{lx-14}" y2="{ey-26}" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
                     f'<line x1="{lx+44}" y1="{ey-34}" x2="{lx+14}" y2="{ey-24}" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
                     f'<line x1="{lx-10}" y1="50" x2="{lx+14}" y2="46" stroke="#fff" stroke-width="5" stroke-linecap="round"/>')
        else:
            h.append(f'<path d="M{lx-14} 46 Q{lx} 54 {lx+14} 46" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/>')
    g.append(f'<g transform="translate(0,{headY-8}) rotate({tilt:.2f}) scale(1.14)">{"".join(h)}</g>')
    sx = f * s
    svg = f'<ellipse cx="{x:.1f}" cy="{y+6:.1f}" rx="{120*s:.1f}" ry="{20*s:.1f}" fill="#000" opacity=".35"/>' \
          f'<g transform="translate({x:.1f},{y:.1f}) scale({sx:.3f},{s:.3f})">{"".join(g)}</g>'
    return svg, hands

def person(x, y=STAGE_Y, s=1.0, shirt="#2fd4a7", la=(8, 10), ra=(-8, -10), ll=4, rl=-4,
           look=0.0, mood="normal", blink=0.0, tilt=0.0, bob=0.0, flip=False,
           skin="#f1c19a", hair="#3a2416", hair_style="long", pants="#34507e", shoes="#2a2a35", talk=0.0,
           shorts=False, eyes=1.0, slim=1.0, shadow=True):
    """Tokoh manusia 2D (talk 0..1 = mulut terbuka saat bicara; pakai talk_amount() untuk lip-sync kasar) (kulit, rambut, wajah ekspresif). Parameter pose sama dengan siluet().
    hair_style: long (rambut sebahu, perempuan) | short (pendek, laki-laki) | messy (berantakan, jabrik).
    mood: normal|worried|happy|shock|think|blank|angry|sad|despair. shorts=True celana pendek (betis kulit),
    eyes = skala mata (1.3 = mata besar kartun), slim = lebar badan (0.85 = kurus).
    Mengembalikan (svg, {"L": (x,y), "R": (x,y)}) posisi tangan di layar."""
    f = -1 if flip else 1
    hipY, shY, headY = -255 + bob, -478 + bob, -600 + bob
    skin_d = "#d99f78"
    hands, g = {}, []
    def P(px, py): return (x + f * px * s, y + py * s)
    # rambut belakang (panjang)
    hb = ""
    if hair_style == "long":
        hb = f'<path d="M-82 -20 Q-96 70 -70 118 Q-20 132 0 120 Q20 132 70 118 Q96 70 82 -20 Q60 -104 0 -106 Q-60 -104 -82 -20 Z" fill="{hair}"/>'
    # kaki (celana panjang + sepatu)
    for hx, a in ((-28, ll), (28, rl)):
        kx, ky = hx + 125 * math.sin(rad(a)), hipY + 125 * math.cos(rad(a))
        ex, ey = hx + 245 * math.sin(rad(a)), hipY + 245 * math.cos(rad(a))
        if shorts:
            g.append(f'<line x1="{kx:.1f}" y1="{ky:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{skin}" stroke-width="26" stroke-linecap="round"/>')
            g.append(f'<line x1="{hx}" y1="{hipY}" x2="{hx+105*math.sin(rad(a)):.1f}" y2="{hipY+105*math.cos(rad(a)):.1f}" stroke="{pants}" stroke-width="52" stroke-linecap="butt"/>')
        else:
            g.append(f'<line x1="{hx}" y1="{hipY}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{pants}" stroke-width="44" stroke-linecap="round"/>')
            g.append(f'<line x1="{kx:.1f}" y1="{ky:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="#000" stroke-opacity=".10" stroke-width="44"/>')
        g.append(f'<path d="M{ex-22:.1f} {ey+2:.1f} Q{ex-22:.1f} {ey-16:.1f} {ex:.1f} {ey-16:.1f} L{ex+18:.1f} {ey-14:.1f} Q{ex+46:.1f} {ey-6:.1f} {ex+46:.1f} {ey+10:.1f} L{ex-22:.1f} {ey+12:.1f} Z" fill="{shoes}"/>')
        g.append(f'<rect x="{ex-24:.1f}" y="{ey+8:.1f}" width="72" height="7" rx="3" fill="#fff" opacity=".85"/>')
    # badan: kaos dengan bahu membulat + pinggang
    g.append(f'<g transform="scale({slim:.3f},1)">')
    g.append(f'<path d="M-70 {shY+26} Q-70 {shY} -40 {shY-6} L40 {shY-6} Q70 {shY} 70 {shY+26} L62 {hipY+8} Q0 {hipY+22} -62 {hipY+8} Z" fill="{shirt}"/>')
    g.append(f'<path d="M-62 {hipY-24} Q0 {hipY-8} 62 {hipY-24} L62 {hipY+8} Q0 {hipY+22} -62 {hipY+8} Z" fill="#000" opacity=".10"/>')
    g.append(f'<path d="M-24 {shY-6} Q0 {shY+22} 24 {shY-6} Z" fill="{skin}"/>')  # kerah V
    g.append(f'<rect x="-17" y="{shY-40}" width="34" height="42" rx="10" fill="{skin_d}"/>')  # leher
    g.append('</g>')
    # lengan: lengan baju pendek, lengan bawah kulit, tangan
    for side, (a1, a2), key in ((-1, la, "L"), (1, ra, "R")):
        sx, sy = side * 58 * slim, shY + 26
        ex, ey = sx + 112 * math.sin(rad(a1)), sy + 112 * math.cos(rad(a1))
        hx, hy = ex + 108 * math.sin(rad(a1 + a2)), ey + 108 * math.cos(rad(a1 + a2))
        mx, my = sx + 62 * math.sin(rad(a1)), sy + 62 * math.cos(rad(a1))
        g.append(f'<line x1="{sx}" y1="{sy}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{skin}" stroke-width="28" stroke-linecap="round"/>')
        g.append(f'<line x1="{ex:.1f}" y1="{ey:.1f}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="{skin}" stroke-width="25" stroke-linecap="round"/>')
        g.append(f'<line x1="{sx}" y1="{sy}" x2="{mx:.1f}" y2="{my:.1f}" stroke="{shirt}" stroke-width="40" stroke-linecap="round"/>')
        g.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="18" fill="{skin}"/><circle cx="{hx:.1f}" cy="{hy:.1f}" r="18" fill="none" stroke="{skin_d}" stroke-width="3"/>')
        hands[key if not flip else ("R" if key == "L" else "L")] = P(hx, hy)
    # kepala
    lx = look * 16
    h = [hb]
    h.append(f'<ellipse cx="{-76+lx*0.3:.1f}" cy="8" rx="14" ry="20" fill="{skin_d}"/><ellipse cx="{76+lx*0.3:.1f}" cy="8" rx="14" ry="20" fill="{skin_d}"/>')
    h.append(f'<ellipse cx="0" cy="0" rx="76" ry="86" fill="{skin}"/>')
    # rambut depan
    if hair_style == "long":
        h.append(f'<path d="M-80 4 Q-86 -92 0 -96 Q86 -92 80 4 Q70 -40 40 -52 Q{10+lx} -30 -10 -58 Q-50 -40 -80 4 Z" fill="{hair}"/>')
    elif hair_style == "messy":
        h.append(f'<path d="M-80 0 Q-92 -70 -60 -96 L-74 -122 L-34 -108 L-30 -140 L2 -112 L20 -146 L38 -108 L74 -128 L64 -92 Q92 -64 80 -4 Q70 -46 44 -56 L30 -40 L16 -60 Q-6 -44 -24 -62 L-38 -44 Q-62 -50 -80 0 Z" fill="{hair}"/>'
                 f'<path d="M-22 -60 L-6 -30 L4 -58 Z" fill="{hair}"/>')
    else:
        h.append(f'<path d="M-78 -6 Q-84 -98 4 -98 Q84 -94 78 -10 Q66 -50 30 -56 Q0 -44 -26 -60 Q-60 -46 -78 -6 Z" fill="{hair}"/>'
                 f'<path d="M-20 -96 Q10 -118 34 -96 Z" fill="{hair}"/>')
    ey, eh = 6, max(0.08, 1 - blink)
    # pipi merona
    h.append(f'<ellipse cx="{-42+lx:.1f}" cy="34" rx="15" ry="9" fill="#ff8a8a" opacity=".35"/><ellipse cx="{42+lx:.1f}" cy="34" rx="15" ry="9" fill="#ff8a8a" opacity=".35"/>')
    brow = {"normal": (0, 0), "worried": (-12, 2), "shock": (-14, -10), "think": (-2, -2), "happy": (-6, -4),
            "blank": (0, 0), "angry": (10, -8), "sad": (-14, 4), "despair": (-16, 4)}[mood]
    for side in (-1, 1):
        bx = side * 30 + lx
        inner, outer = brow
        if mood == "think" and side > 0: inner, outer = -12, -6
        xi, xo = bx - side * 16, bx + side * 16
        h.append(f'<path d="M{xo:.1f} {ey-28+outer} Q{bx:.1f} {ey-36+(inner+outer)/2:.1f} {xi:.1f} {ey-28+inner}" stroke="{hair}" stroke-width="7" fill="none" stroke-linecap="round"/>')
    if mood == "happy":
        for side in (-1, 1):
            bx = side * 30 + lx
            h.append(f'<path d="M{bx-13:.1f} {ey+4} Q{bx:.1f} {ey-12} {bx+13:.1f} {ey+4}" stroke="#2b1a10" stroke-width="6" fill="none" stroke-linecap="round"/>')
        h.append(f'<path d="M{lx-26:.1f} 40 Q{lx:.1f} 70 {lx+26:.1f} 40 Z" fill="#7a2e2e"/><path d="M{lx-18:.1f} 44 Q{lx:.1f} 52 {lx+18:.1f} 44 L{lx+16:.1f} 48 Q{lx:.1f} 55 {lx-16:.1f} 48 Z" fill="#fff"/>')
    else:
        big = (1.3 if mood in ("shock", "despair") else 1.0) * eyes
        for side in (-1, 1):
            bx = side * 30 + lx
            if mood == "blank":  # tatapan kosong: titik kecil
                h.append(f'<circle cx="{bx:.1f}" cy="{ey}" r="{4*eyes:.1f}" fill="#2b1a10"/>'); continue
            h.append(f'<ellipse cx="{bx:.1f}" cy="{ey}" rx="{13*big:.1f}" ry="{16*big*eh:.1f}" fill="#fff"/>')
            if eh > 0.3:
                pr = (6 if mood in ("shock", "despair") else 10) * (eyes ** 0.5)
                h.append(f'<circle cx="{bx+lx*0.35:.1f}" cy="{ey+2}" r="{pr}" fill="#3a2416"/><circle cx="{bx+lx*0.35+3:.1f}" cy="{ey-2}" r="3" fill="#fff"/>')
            else:
                h.append(f'<line x1="{bx-12:.1f}" y1="{ey}" x2="{bx+12:.1f}" y2="{ey}" stroke="#2b1a10" stroke-width="5" stroke-linecap="round"/>')
        if mood == "worried":
            h.append(f'<path d="M{lx-14:.1f} 50 Q{lx:.1f} 40 {lx+14:.1f} 50" stroke="#7a2e2e" stroke-width="6" fill="none" stroke-linecap="round"/>')
        elif mood == "shock":
            h.append(f'<ellipse cx="{lx:.1f}" cy="50" rx="11" ry="15" fill="#7a2e2e"/>')
        elif mood == "think":
            h.append(f'<path d="M{lx-12:.1f} 48 L{lx+14:.1f} 44" stroke="#7a2e2e" stroke-width="6" stroke-linecap="round"/>')
        elif mood == "blank":
            h.append(f'<line x1="{lx-10:.1f}" y1="48" x2="{lx+10:.1f}" y2="48" stroke="#7a2e2e" stroke-width="5" stroke-linecap="round"/>')
        elif mood == "angry":
            h.append(f'<rect x="{lx-20:.1f}" y="40" width="40" height="16" rx="5" fill="#fff" stroke="#7a2e2e" stroke-width="5"/>'
                     f'<line x1="{lx-20:.1f}" y1="48" x2="{lx+20:.1f}" y2="48" stroke="#7a2e2e" stroke-width="3"/>')
        elif mood in ("sad", "despair"):
            h.append(f'<path d="M{lx-18:.1f} 54 Q{lx:.1f} 36 {lx+18:.1f} 54" stroke="#7a2e2e" stroke-width="6" fill="none" stroke-linecap="round"/>')
            for side in (-1, 1):  # air mata
                bx = side * 30 + lx
                h.append(f'<path d="M{bx+side*4:.1f} {ey+16} q{side*6:.1f} 26 0 {44 if mood == "despair" else 24}" stroke="#7fc8ff" stroke-width="{9 if mood == "despair" else 6}" fill="none" stroke-linecap="round" opacity=".9"/>')
        else:
            h.append(f'<path d="M{lx-16:.1f} 42 Q{lx:.1f} 54 {lx+16:.1f} 42" stroke="#7a2e2e" stroke-width="6" fill="none" stroke-linecap="round"/>')
    if talk > 0.05:  # mulut bicara
        h.append(f'<ellipse cx="{lx:.1f}" cy="47" rx="{11+3*talk:.1f}" ry="{3+11*talk:.1f}" fill="#6b2323"/>'
                 f'<ellipse cx="{lx:.1f}" cy="{50+6*talk:.1f}" rx="{6+2*talk:.1f}" ry="{2+3*talk:.1f}" fill="#e27a7a"/>')
    h.append(f'<path d="M{lx+2:.1f} 14 Q{lx+8:.1f} 26 {lx-2:.1f} 28" stroke="{skin_d}" stroke-width="5" fill="none" stroke-linecap="round"/>')  # hidung
    g.append(f'<g transform="translate(0,{headY}) rotate({tilt:.2f})">{"".join(h)}</g>')
    sx = f * s
    svg = (f'<ellipse cx="{x:.1f}" cy="{y+12:.1f}" rx="{125*s:.1f}" ry="{20*s:.1f}" fill="#000" opacity=".35"/>' if shadow else "") + \
          f'<g transform="translate({x:.1f},{y:.1f}) scale({sx:.3f},{s:.3f})">{"".join(g)}</g>'
    return svg, hands

def talk_amount(t, windows, rate=11.0):
    """Gerak mulut kasar: 0..1 selama t berada di salah satu (mulai, selesai)."""
    for a, b in windows:
        if a <= t <= b:
            return max(0.0, 0.55 + 0.45 * math.sin(t * rate) * math.sin(t * rate * 0.53 + 1.3))
    return 0.0

def walk(t, speed=2.2, amp=22):
    """Pose jalan: (ll, rl, la, ra, bob)."""
    p = math.sin(t * speed * math.pi)
    return amp * p, -amp * p, (-amp * p * 0.8, 12), (amp * p * 0.8, -12), -abs(math.cos(t * speed * math.pi)) * 8

# ---------------------------------------------------------------- properti & efek
def pop_scale(t, start, dur=0.35): return ease_back(prog(t, start, dur)) if t >= start else 0.0

def at(x, y, sc, inner, rot=0):
    if sc <= 0.001: return ""
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({sc:.3f})">{inner}</g>'

def qmark(x, y, t, start):
    sc = pop_scale(t, start)
    wob = 8 * math.sin((t - start) * 6)
    return at(x, y - 20 * ease_out(prog(t, start, .6)), sc,
              '<text x="0" y="0" text-anchor="middle" font-family="Anton" font-size="110" fill="#ffd34d" stroke="#0a0a12" stroke-width="8" paint-order="stroke">?</text>', wob)

def sweat(x, y, t, start):
    k = prog(t, start, .9)
    if k <= 0 or k >= 1: return ""
    return f'<path transform="translate({x},{y+60*k:.1f})" d="M0 -22 Q16 2 0 12 Q-16 2 0 -22 Z" fill="#8fd3ff" opacity="{1-k:.2f}"/>'

def sparkle(x, y, t, start, size=30):
    sc = pop_scale(t, start) * (0.8 + 0.2 * math.sin((t - start) * 8))
    d = f"M0 {-size} Q{size*.18} {-size*.18} {size} 0 Q{size*.18} {size*.18} 0 {size} Q{-size*.18} {size*.18} {-size} 0 Q{-size*.18} {-size*.18} 0 {-size} Z"
    return at(x, y, sc, f'<path d="{d}" fill="#fff3b0"/>', (t - start) * 40)

def check(x, y, t, start, r=46):
    sc = pop_scale(t, start)
    return at(x, y, sc, f'<circle r="{r}" fill="#2fd4a7"/><path d="M{-r*.45:.1f} 0 L{-r*.1:.1f} {r*.35:.1f} L{r*.5:.1f} {-r*.35:.1f}" stroke="#fff" stroke-width="{r*.2:.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')

KEYS = ('<g><circle cx="0" cy="0" r="16" fill="none" stroke="#ffd34d" stroke-width="7"/>'
        '<path d="M12 8 L44 30 M32 22 L38 14 M40 27 L46 20" stroke="#ffd34d" stroke-width="7" stroke-linecap="round"/>'
        '<path d="M-6 14 L-14 50 M-14 50 L-6 48" stroke="#cfd6e6" stroke-width="7" stroke-linecap="round" fill="none"/></g>')
WALLET = '<g><rect x="-34" y="-22" width="68" height="46" rx="8" fill="#8a5a3c"/><rect x="6" y="-8" width="30" height="18" rx="6" fill="#6b4329"/><circle cx="24" cy="1" r="4" fill="#e8c060"/></g>'
PHONE = '<g><rect x="-20" y="-36" width="40" height="72" rx="8" fill="#0a0a12"/><rect x="-15" y="-28" width="30" height="54" rx="4" fill="#4e7dff"/></g>'
def bowl(x, y, glow=0.0):
    s = ""
    if glow > 0: s += f'<ellipse cx="{x}" cy="{y-10}" rx="{150*glow:.1f}" ry="{70*glow:.1f}" fill="url(#halo)"/>'
    return s + (f'<path d="M{x-80} {y-28} Q{x} {y+40} {x+80} {y-28} Z" fill="#c98a4b"/>'
                f'<ellipse cx="{x}" cy="{y-28}" rx="80" ry="16" fill="#8a5a2c"/><ellipse cx="{x}" cy="{y-30}" rx="70" ry="11" fill="#6e4520"/>')
def shelf(x, y):
    return (f'<rect x="{x-110}" y="{y}" width="220" height="22" rx="6" fill="#6a4630"/>'
            f'<rect x="{x-96}" y="{y+22}" width="16" height="{FLOOR_Y-y-22}" fill="#4f3322"/><rect x="{x+80}" y="{y+22}" width="16" height="{FLOOR_Y-y-22}" fill="#4f3322"/>')

def stink(x, y, t, start, end=None, col="#9be36b"):
    """Ikon bau: 3 garis bergelombang hijau naik dari (x,y). Contoh: stink(600, 900, t, 1.2, 6.0)"""
    if t < start or (end is not None and t > end + 0.3): return ""
    a = ease_out(prog(t, start, .4)) * (1 - (prog(t, end, .3) if end is not None else 0))
    out = f'<g opacity="{a:.3f}">'
    for i in range(3):
        dx = (i - 1) * 46
        ph = (t - start) * 3 + i
        rise = ((t - start) * 60 + i * 30) % 60
        d = f"M{x+dx:.1f} {y-rise:.1f}"
        for k in range(1, 5):
            d += f" Q{x+dx+ (20 if k%2 else -20)*math.cos(ph):.1f} {y-rise-k*30+15:.1f} {x+dx:.1f} {y-rise-k*30:.1f}"
        out += f'<path d="{d}" stroke="{col}" stroke-width="9" fill="none" stroke-linecap="round"/>'
    return out + "</g>"

def fridge(x, open_k=0.0, glow=0.0, inside=""):
    """Kulkas 2 pintu di lantai (x = tengah). open_k 0..1 pintu bawah terbuka (berayun ke kanan),
    glow = cahaya dalam kulkas, inside = svg isi rak (koordinat relatif: rak di y -330, -210, -90 dari lantai).
    Contoh: fridge(800, open_k=prog(t, 2, .5), inside=at(0, -340, 1, BOX))"""
    y = FLOOR_Y + 40
    w, h = 300, 720
    s = [f'<g transform="translate({x:.1f},{y})">']
    s.append(f'<rect x="{-w/2}" y="{-h}" width="{w}" height="{h}" rx="22" fill="#dfe6f3"/>')
    s.append(f'<rect x="{-w/2}" y="{-h}" width="{w}" height="{h}" rx="22" fill="none" stroke="#0a0a12" stroke-width="8"/>')
    s.append(f'<line x1="{-w/2}" y1="{-h+230}" x2="{w/2}" y2="{-h+230}" stroke="#0a0a12" stroke-width="6"/>')
    s.append(f'<rect x="{-w/2+24}" y="{-h+60}" width="12" height="110" rx="6" fill="#9aa6bf"/>')
    # ruang dalam (terlihat saat pintu terbuka)
    if open_k > 0:
        s.append(f'<rect x="{-w/2+12}" y="{-h+242}" width="{w-24}" height="{h-254}" rx="10" fill="#f6fbff"/>')
        if glow > 0: s.append(f'<rect x="{-w/2+12}" y="{-h+242}" width="{w-24}" height="{h-254}" rx="10" fill="#fff6c9" opacity="{glow*.5:.2f}"/>')
        for ry in (-330, -210, -90):
            s.append(f'<rect x="{-w/2+12}" y="{ry}" width="{w-24}" height="8" fill="#b8c7dd"/>')
        s.append(inside)
        dw = (w - 4) * math.cos(rad(80 * open_k))  # pintu berayun
        s.append(f'<path d="M{w/2} {-h+234} L{w/2+dw*0.35:.1f} {-h+250} L{w/2+dw*0.35:.1f} {-8} L{w/2} 0 Z" fill="#c9d2e4" stroke="#0a0a12" stroke-width="6"/>')
    else:
        s.append(f'<rect x="{-w/2+24}" y="{-h+270}" width="12" height="150" rx="6" fill="#9aa6bf"/>')
    return "".join(s) + "</g>"

def tshirt(col="#e07ab8", dirty=0.0):
    """Ikon kaos kecil (pusat 0,0, ±70px) untuk jemuran/cucian. dirty 0..1 = noda lembap gelap."""
    s = f'<path d="M-30 -60 L-70 -40 L-56 -6 L-40 -14 L-40 60 L40 60 L40 -14 L56 -6 L70 -40 L30 -60 Q0 -40 -30 -60 Z" fill="{col}" stroke="#0a0a12" stroke-width="6" stroke-linejoin="round"/>'
    if dirty > 0:
        s += f'<ellipse cx="-8" cy="20" rx="26" ry="20" fill="#3b3550" opacity="{dirty*.45:.2f}"/><ellipse cx="18" cy="-6" rx="14" ry="10" fill="#3b3550" opacity="{dirty*.35:.2f}"/>'
    return s

def rack(x, y=FLOOR_Y + 40, w=420, h=560, items=()):
    """Jemuran lipat di lantai; items = [(svg_kaos, offset_x)] digantung pada palang atas."""
    s = [f'<g transform="translate({x:.1f},{y})">']
    s.append(f'<line x1="{-w/2}" y1="0" x2="{-w/2+40}" y2="{-h}" stroke="#c0c8d8" stroke-width="12" stroke-linecap="round"/>')
    s.append(f'<line x1="{w/2}" y1="0" x2="{w/2-40}" y2="{-h}" stroke="#c0c8d8" stroke-width="12" stroke-linecap="round"/>')
    s.append(f'<line x1="{-w/2+40}" y1="{-h}" x2="{w/2-40}" y2="{-h}" stroke="#dfe6f3" stroke-width="12" stroke-linecap="round"/>')
    s.append(f'<line x1="{-w/2+20}" y1="{-h/2}" x2="{w/2-20}" y2="{-h/2}" stroke="#aab3c6" stroke-width="8" stroke-linecap="round"/>')
    for svg, ox in items:
        s.append(f'<path d="M{ox} {-h} l0 14" stroke="#0a0a12" stroke-width="4"/><g transform="translate({ox},{-h+76})">{svg}</g>')
    return "".join(s) + "</g>"

def split_vs(t, start, left_svg, right_svg, lab_l="SEBELUM", lab_r="SESUDAH"):
    """Layar dibagi sebelum–sesudah: dua kartu bergeser masuk dari kiri & kanan (y 700..1250).
    left_svg/right_svg digambar relatif ke tengah kartu (0,0)."""
    k = ease_out(prog(t, start, .45))
    if k <= 0: return ""
    out = ""
    for i, (svg, lab, col) in enumerate(((left_svg, lab_l, "#e5484d"), (right_svg, lab_r, "#2fd4a7"))):
        cx = (290 if i == 0 else 790) + (1 - k) * (-600 if i == 0 else 600)
        out += (f'<g transform="translate({cx:.1f},980)"><rect x="-235" y="-270" width="470" height="540" rx="28" fill="#0d1230" stroke="{col}" stroke-width="10"/>'
                f'{svg}<rect x="-130" y="200" width="260" height="56" rx="28" fill="{col}"/>'
                f'<text x="0" y="240" text-anchor="middle" font-family="Anton" font-size="40" fill="#0a0a12">{lab}</text></g>')
    return out

def fan(x, t, on=1.0, y=FLOOR_Y + 40, face=1):
    """Kipas angin berdiri (baling-baling berputar bila on>0, garis angin ke arah face=1 kanan / -1 kiri)."""
    hy = -430
    s = [f'<g transform="translate({x:.1f},{y})">']
    s.append(f'<ellipse cx="0" cy="-6" rx="80" ry="18" fill="#cfd6e6"/><rect x="-9" y="{hy}" width="18" height="{-hy-6}" fill="#cfd6e6"/>')
    s.append(f'<circle cx="0" cy="{hy}" r="96" fill="#0d1230" opacity=".35"/><circle cx="0" cy="{hy}" r="96" fill="none" stroke="#e9ecf7" stroke-width="8"/>')
    ang = (t * 1500 * on) % 360
    for k in range(3):
        s.append(f'<ellipse cx="0" cy="-48" rx="26" ry="46" fill="#7fc8ff" transform="translate(0,{hy}) rotate({ang+k*120:.1f})"/>')
    s.append(f'<circle cx="0" cy="{hy}" r="16" fill="#e9ecf7"/>')
    if on > 0:
        for i in range(4):
            ph = ((t * 1.6 + i * .25) % 1)
            wx = face * (120 + ph * 300)
            yy = hy - 60 + i * 40
            s.append(f'<path d="M{wx:.1f} {yy} q{face*40} -18 {face*80} 0 t{face*80} 0" stroke="#ffffff" stroke-width="6" fill="none" stroke-linecap="round" opacity="{on*(1-ph)*.8:.2f}"/>')
    return "".join(s) + "</g>"

def fly(t, start, dur, p0, p1, h=160):
    """Posisi benda yang dilempar melengkung dari p0 ke p1."""
    k = ease_io(prog(t, start, dur))
    return lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k) - h * 4 * k * (1 - k), k


# ---------------------------------------------------------------- properti tambahan (upgrade 22 Des)
def desk(x, open_k=0.0, inside="", top=""):
    """Meja kecil dengan laci di lantai (x = tengah). open_k 0..1 laci tertarik keluar,
    inside = svg isi laci (relatif: tengah laci di (0,-330)), top = svg di atas meja (relatif, permukaan y=-400)."""
    y = FLOOR_Y + 40
    k = ease_out(open_k)
    s = [f'<g transform="translate({x:.1f},{y})">']
    s.append('<rect x="-200" y="-400" width="400" height="34" rx="8" fill="#a8744c"/><rect x="-200" y="-372" width="400" height="8" fill="#000" opacity=".2"/>')
    s.append('<rect x="-180" y="-366" width="26" height="366" fill="#7d5235"/><rect x="154" y="-366" width="26" height="366" fill="#7d5235"/>')
    s.append('<rect x="-154" y="-366" width="308" height="120" fill="#5e3d27"/>')
    if k > 0:
        dh = 110 * k
        s.append(f'<path d="M-150 -366 L150 -366 L{150+24*k:.1f} {-366+dh:.1f} L{-150-24*k:.1f} {-366+dh:.1f} Z" fill="#2a1a10"/>')
        s.append(f'<g transform="translate(0,{dh*0.55:.1f})">{inside}</g>')
    fy = -356 + 110 * k
    sc = 1 + 0.08 * k
    s.append(f'<g transform="translate(0,{fy:.1f}) scale({sc:.3f})"><rect x="-150" y="0" width="300" height="100" rx="8" fill="#c08a5e" stroke="#0a0a12" stroke-width="6"/>'
             '<rect x="-40" y="40" width="80" height="16" rx="8" fill="#3a2416"/></g>')
    s.append(top)
    return "".join(s) + "</g>"

def tangle(cx, cy, k=1.0, w=260, h=120, cols=("#f4f4f4", "#1a1a22", "#ff7a59"), t=0.0, seed=1):
    """Kabel kusut: beberapa garis kusut bergelombang. k 0..1 seberapa kusut/panjang."""
    out = ""
    for j, col in enumerate(cols):
        n = int(12 + 90 * clamp(k))
        pts = []
        for i in range(n):
            u = i / 6.0 + seed * 1.3 + j * 2.1
            px = cx + w * 0.5 * math.sin(1.7 * u + j) * math.cos(0.61 * u) + 3 * math.sin(t * 4 + i)
            py = cy + h * 0.5 * math.sin(2.3 * u + j * 0.7) * math.cos(0.37 * u)
            pts.append(f"{px:.1f},{py:.1f}")
        out += f'<polyline points="{" ".join(pts)}" fill="none" stroke="#0a0a12" stroke-width="13" stroke-linejoin="round" stroke-linecap="round"/>'
        out += f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>'
    return out

def coil(cx, cy, k=1.0, col="#f4f4f4", r=70, plug=True):
    """Kabel tergulung rapi (spiral lingkaran), digambar bertahap k 0..1."""
    n = int(8 + 120 * clamp(k))
    pts = []
    for i in range(n):
        a = i / 120 * 4 * 2 * math.pi
        rr = r * (1 - 0.06 * math.sin(a * 0.5)) - i * 0.06
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * 0.8 * math.sin(a):.1f}")
    out = f'<polyline points="{" ".join(pts)}" fill="none" stroke="#0a0a12" stroke-width="14" stroke-linecap="round"/>'
    out += f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="8" stroke-linecap="round"/>'
    if plug and k > 0.95:
        out += f'<rect x="{cx+r-8}" y="{cy-20}" width="34" height="40" rx="6" fill="{col}" stroke="#0a0a12" stroke-width="5"/>'
    return out

CLIP = ('<g><path d="M-38 -10 L38 -10 L30 34 L-30 34 Z" fill="#15151c" stroke="#0a0a12" stroke-width="4"/>'
        '<path d="M-24 -10 L-30 -52 L-8 -52 L-12 -10" fill="none" stroke="#cfd6e6" stroke-width="7" stroke-linejoin="round"/>'
        '<path d="M24 -10 L30 -52 L8 -52 L12 -10" fill="none" stroke="#cfd6e6" stroke-width="7" stroke-linejoin="round"/></g>')

def tube(label="", w=230, h=86):
    """Tabung karton (tisu bekas) berbaring, pusat (0,0)."""
    return (f'<rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="10" fill="#c9965f" stroke="#0a0a12" stroke-width="6"/>'
            f'<path d="M{-w/2+30} {-h/2} L{-w/2+70} {h/2} M{-w/2+90} {-h/2} L{-w/2+130} {h/2} M{-w/2+150} {-h/2} L{-w/2+190} {h/2}" stroke="#a87a48" stroke-width="5"/>'
            f'<ellipse cx="{w/2}" cy="0" rx="18" ry="{h/2}" fill="#5a3b22" stroke="#0a0a12" stroke-width="6"/>'
            + (f'<text x="-10" y="12" text-anchor="middle" font-family="Anton" font-size="36" fill="#0a0a12">{esc(label)}</text>' if label else ""))

def basket(x, y, fill_k=0.0, w=240, h=150):
    """Keranjang anyaman (pusat bawah di x,y). fill_k 0..1 tumpukan barang di dalamnya."""
    s = [f'<g transform="translate({x:.1f},{y:.1f})">']
    s.append(f'<path d="M{-w/2-20} {-h} Q0 {-h-120} {w/2+20} {-h}" stroke="#8a5a2c" stroke-width="14" fill="none"/>')
    if fill_k > 0:
        mh = 70 * clamp(fill_k)
        s.append(f'<path d="M{-w/2+10} {-h+10} Q-40 {-h-mh} 10 {-h-mh*0.7:.1f} Q60 {-h-mh*1.1:.1f} {w/2-10} {-h+10} Z" fill="#e07ab8"/>'
                 f'<circle cx="-30" cy="{-h-mh*0.5:.1f}" r="{20*clamp(fill_k*2):.1f}" fill="#4e7dff"/><rect x="20" y="{-h-mh*0.8:.1f}" width="50" height="{30*clamp(fill_k*1.5):.1f}" fill="#ffd34d"/>')
    s.append(f'<path d="M{-w/2-20} {-h} L{w/2+20} {-h} L{w/2-10} 0 L{-w/2+10} 0 Z" fill="#c98a4b" stroke="#0a0a12" stroke-width="7" stroke-linejoin="round"/>')
    for i in range(1, 4):
        yy = -h + i * h / 4
        s.append(f'<line x1="{-w/2-20+i*8}" y1="{yy}" x2="{w/2+20-i*8}" y2="{yy}" stroke="#8a5a2c" stroke-width="5"/>')
    for i in range(-3, 4):
        s.append(f'<line x1="{i*w/7}" y1="{-h}" x2="{i*w/8}" y2="0" stroke="#8a5a2c" stroke-width="4"/>')
    return "".join(s) + "</g>"

def sofa(x, y=FLOOR_Y + 60, col="#c0504d", w=440):
    """Sofa 2 dudukan (pusat bawah di x,y)."""
    return (f'<g transform="translate({x:.1f},{y})"><rect x="{-w/2}" y="-250" width="{w}" height="150" rx="40" fill="{col}"/>'
            f'<rect x="{-w/2-30}" y="-170" width="70" height="150" rx="30" fill="{col}"/><rect x="{w/2-40}" y="-170" width="70" height="150" rx="30" fill="{col}"/>'
            f'<rect x="{-w/2+30}" y="-130" width="{w-60}" height="80" rx="20" fill="{col}"/><rect x="{-w/2+30}" y="-130" width="{w-60}" height="80" rx="20" fill="#000" opacity=".12"/>'
            f'<rect x="{-w/2}" y="-40" width="20" height="40" fill="#3a2416"/><rect x="{w/2-20}" y="-40" width="20" height="40" fill="#3a2416"/></g>')

def timer(x, y, t, start, secs, urgent=False, sc=1.0):
    """Badge hitung mundur bulat (mis. 05:00). secs = sisa detik yang ditampilkan."""
    k = pop_scale(t, start) * sc
    if k <= 0: return ""
    secs = max(0, int(secs))
    col = "#e5484d" if urgent else "#2fd4a7"
    pulse = 1 + (0.06 * math.sin(t * 10) if urgent else 0)
    return at(x, y, k * pulse, f'<circle r="92" fill="#0d1230" stroke="{col}" stroke-width="12"/>'
              f'<rect x="-16" y="-120" width="32" height="26" rx="6" fill="{col}"/>'
              f'<text x="0" y="22" text-anchor="middle" font-family="Anton" font-size="64" fill="#ffffff">{secs//60:02d}:{secs%60:02d}</text>')

def bubble(x, y, t, start, text, end=None, w=430):
    """Gelembung chat (pesan masuk) yang muncul memantul."""
    k = pop_scale(t, start) * (1 - (prog(t, end, .25) if end else 0))
    if k <= 0.01: return ""
    return at(x, y, k, f'<rect x="{-w/2}" y="-60" width="{w}" height="120" rx="34" fill="#ffffff" stroke="#0a0a12" stroke-width="6"/>'
              f'<path d="M{-w/2+50} 56 L{-w/2+30} 100 L{-w/2+100} 58" fill="#ffffff" stroke="#0a0a12" stroke-width="6" stroke-linejoin="round"/>'
              f'<rect x="{-w/2+44}" y="50" width="64" height="12" fill="#ffffff"/>'
              f'<text x="0" y="16" text-anchor="middle" font-family="Inter" font-weight="800" font-size="40" fill="#0a0a12">{esc(text)}</text>')

# ---------------------------------------------------------------- judul & subtitle
def title(t, small, big, start, end=None, y=250):
    """Judul atas: baris kecil putih + 1–2 baris besar Anton kuning."""
    a = ease_out(prog(t, start, .45)) * (1 - (ease_out(prog(t, end, .3)) if end else 0))
    if a <= 0.01: return ""
    sc = 0.9 + 0.1 * ease_back(prog(t, start, .5))
    out = f'<g opacity="{a:.3f}" transform="translate(540,{y}) scale({sc:.3f}) translate(-540,{-y})">'
    out += f'<text x="540" y="{y}" text-anchor="middle" font-family="Inter" font-weight="800" font-size="40" letter-spacing="6" fill="#e9ecff">{esc(small)}</text>'
    for i, line in enumerate(big):
        fs = min(122, int(900 / (0.47 * max(len(l) for l in big))))
        out += (f'<text x="540" y="{y+126+i*130}" text-anchor="middle" font-family="Anton" font-size="{fs}" fill="{YELLOW}" '
                f'stroke="#0a0a12" stroke-width="10" paint-order="stroke">{esc(line)}</text>')
    return out + "</g>"

def _wrap(words, n=20):
    rows, cur = [], []
    for w in words:
        if cur and len(" ".join(cur + [w])) > n: rows.append(cur); cur = [w]
        else: cur.append(w)
    rows.append(cur); return rows

def word_times(text, start, end):
    """Waktu mulai tiap kata (dibagi menurut panjang kata)."""
    words = text.split()
    wts = [len(w) + 2 for w in words]
    span = (end - start - 0.15)
    out, acc = [], start
    for w in wts:
        out.append(acc); acc += span * w / sum(wts)
    return words, out

def subtitle(t, chunks, y=1640):
    """chunks: [(teks, mulai, selesai)]. Kata aktif menyala oranye (dan sedikit membesar)."""
    for c in chunks:
        text, a, b = c[:3]
        if a <= t < b:
            # 5 kolom = (teks, tampil_mulai, tampil_selesai, bicara_mulai, bicara_selesai) dari suara narator
            words, times = word_times(text, c[3], c[4] + 0.15) if len(c) == 5 else word_times(text, a, b)
            idx = max((i for i, tt in enumerate(times) if tt <= t), default=0)
            rows = _wrap(words)
            sc = 0.9 + 0.1 * ease_back(prog(t, a, .25))
            op = ease_out(prog(t, a, .12)) * (1 - prog(t, b - 0.08, .08))
            out = f'<g opacity="{op:.3f}" transform="translate(540,{y}) scale({sc:.3f}) translate(-540,{-y})">'
            k = 0
            for r, row in enumerate(rows):
                yy = y + r * 84 - (len(rows) - 1) * 42
                spans = []
                for w in row:
                    col = ORANGE if k == idx else WHITE
                    spans.append(f'<tspan fill="{col}">{esc(w)}</tspan>')
                    k += 1
                out += (f'<text x="540" y="{yy}" xml:space="preserve" text-anchor="middle" font-family="Inter" font-weight="800" font-size="70" '
                        f'stroke="#0a0a12" stroke-width="12" stroke-linejoin="round" paint-order="stroke">{" ".join(spans)}</text>')
            return out + "</g>"
    return ""

# ---------------------------------------------------------------- render
def punch(t, moments, amount=0.12, cx=540, cy=1050):
    """Kamera 'punch-in': zoom cepat lalu kembali pelan di detik-detik penting (kaget, kata kunci).
    Mengembalikan (skala, cx, cy) untuk parameter camera di render()."""
    z = 0.0
    for m in moments:
        if t >= m:
            d = t - m
            z = max(z, (ease_out(d / 0.12) if d < 0.12 else math.exp(-(d - 0.12) * 2.2)) * amount)
    return 1.0 + z, cx, cy

def compose(scene, t, chunks, titles, dips=(), camera=None):
    body = scene(t)
    if camera:
        z, cx, cy = camera(t)
        if abs(z - 1) > 1e-3:
            body = f'<g transform="translate({cx},{cy}) scale({z:.4f}) translate({-cx},{-cy})">{body}</g>'
    else:
        z = 1.02 + 0.02 * math.sin(t * 0.4)  # gerak kamera halus default
        body = f'<g transform="translate(540,1050) scale({z:.4f}) translate(-540,-1050)">{body}</g>'
    top = "".join(title(t, *tt) for tt in titles)
    dip = 0.0
    for d in dips:
        dip = max(dip, 1 - abs(t - d) / 0.18) if abs(t - d) < 0.18 else dip
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{DEFS}{body}'
            f'<rect width="{W}" height="{H}" fill="url(#vig)"/>'
            f'<rect x="0" y="{H-520}" width="{W}" height="520" fill="url(#capfade)"/>{top}'
            f'<text x="60" y="110" font-family="Inter" font-weight="700" font-size="34" fill="#ffffff" opacity=".75">@barangworthit.id</text>'
            f'{subtitle(t, chunks)}'
            + (f'<rect width="{W}" height="{H}" fill="#000" opacity="{dip:.3f}"/>' if dip > 0 else "") + '</svg>')

def still(scene, t, chunks, titles, out_png, dips=(), camera=None):
    svg = compose(scene, t, chunks, titles, dips, camera)
    subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), "-o", out_png], input=svg.encode(), check=True)

def render(scene, dur, chunks, titles, out, dips=(), camera=None):
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "png", "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), out],
                          stdin=subprocess.PIPE)
    n = int(round(dur * FPS))
    for i in range(n):
        svg = compose(scene, i / FPS, chunks, titles, dips, camera)
        png = subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), "-f", "png"], input=svg.encode(), capture_output=True, check=True).stdout
        ff.stdin.write(png)
    ff.stdin.close(); ff.wait()
    if ff.returncode != 0: sys.exit("ffmpeg gagal")
