"""Demo gaya 2.5D The Unanswered — Dyatlov (13 dtk, 4 shot). Mesin: bimo/tools/panggung.py."""
import sys, math, random
sys.path.insert(0, "/home/claude/barangworthit-media/bimo/tools")
import panggung as P
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/tools")
import humanoid as Hm
from panggung import static, dyn, keys, handheld, shake, ease, W, H

DUR = 13.0
SHOTS = [(0.0, "wide"), (3.4, "tent"), (6.9, "steps"), (10.2, "rip")]

# ---------------------------------------------------------------- aset
def sky(cw=2400, ch=3200):
    rnd = random.Random(4)
    stars = "".join(f'<circle cx="{rnd.uniform(0,cw):.0f}" cy="{rnd.uniform(0,ch*0.6):.0f}" r="{rnd.uniform(1,3.2):.1f}" fill="#dfe8ff" opacity="{rnd.uniform(.3,.9):.2f}"/>' for _ in range(260))
    return (f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050a18"/>'
            f'<stop offset=".6" stop-color="#0e1c33"/><stop offset="1" stop-color="#1f3350"/></linearGradient>'
            f'<radialGradient id="m" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff6dc"/><stop offset=".6" stop-color="#f3d9a0"/>'
            f'<stop offset="1" stop-color="#f3d9a0" stop-opacity="0"/></radialGradient></defs>'
            f'<rect width="{cw}" height="{ch}" fill="url(#g)"/>{stars}'
            f'<circle cx="{cw*0.68}" cy="{ch*0.33}" r="260" fill="url(#m)" opacity=".55"/>'
            f'<circle cx="{cw*0.68}" cy="{ch*0.33}" r="95" fill="#fbf1d6"/>')

def ridge(cw, ch, seed, base, amp, col, peaks=9):
    rnd = random.Random(seed); pts = [(0, ch)]
    for i in range(peaks + 1):
        x = cw * i / peaks; y = base - rnd.uniform(0.2, 1.0) * amp
        pts.append((x, y))
    pts.append((cw, ch))
    d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts) + " Z"
    snow = "M" + " L".join(f"{x:.0f},{y+18:.0f}" for x, y in pts[1:-1])
    return f'<path d="{d}" fill="{col}"/><path d="{snow}" stroke="#c9d6e8" stroke-width="10" fill="none" opacity=".55"/>'

def slope(cw=2000, ch=2600):
    return (f'<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7d8fa8"/>'
            f'<stop offset="1" stop-color="#2c3a52"/></linearGradient></defs>'
            f'<path d="M0,{ch*0.60} C{cw*0.3},{ch*0.55} {cw*0.7},{ch*0.64} {cw},{ch*0.57} L{cw},{ch} L0,{ch} Z" fill="url(#s)"/>')

def tent(cx, cy, flap):
    # tenda kanvas, sisi kanan robek & berkibar, cahaya lentera amber dari dalam
    f = 40 * flap
    return (f'<defs><radialGradient id="lamp" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffd28a" stop-opacity=".95"/>'
            f'<stop offset="1" stop-color="#ff9a3c" stop-opacity="0"/></radialGradient></defs>'
            f'<ellipse cx="{cx+60}" cy="{cy+10}" rx="420" ry="230" fill="url(#lamp)" opacity=".55"/>'
            f'<path d="M{cx-360},{cy+120} L{cx-40},{cy-170} L{cx+330},{cy+120} Z" fill="#5a4b36"/>'
            f'<path d="M{cx-40},{cy-170} L{cx+330},{cy+120} L{cx+120},{cy+120} Z" fill="#43382a"/>'
            f'<path d="M{cx+70},{cy-60} L{cx+150+f},{cy+10} L{cx+95},{cy+40} L{cx+190+f*1.4},{cy+95} L{cx+120},{cy+118}" fill="#ffcf7a" opacity=".9"/>'
            f'<path d="M{cx+70},{cy-60} Q{cx+180+f*1.8},{cy-10} {cx+230+f*2.2},{cy+70}" stroke="#2b241a" stroke-width="9" fill="none"/>'
            f'<ellipse cx="{cx}" cy="{cy+125}" rx="430" ry="36" fill="#9fb1c8" opacity=".7"/>')

def hiker(x, y, s, t, ph):
    # siluet manusia berjalan menjauh (rig sederhana: badan, kepala, lengan & kaki berayun)
    sw = math.sin(t * 5.2 + ph)
    leg = 22 * sw; arm = 16 * sw
    c = "#0a0f1a"
    return (f'<g transform="translate({x},{y}) scale({s})">'
            f'<line x1="0" y1="-60" x2="{-10+leg}" y2="0" stroke="{c}" stroke-width="14" stroke-linecap="round"/>'
            f'<line x1="0" y1="-60" x2="{10-leg}" y2="0" stroke="{c}" stroke-width="14" stroke-linecap="round"/>'
            f'<rect x="-17" y="-130" width="34" height="76" rx="14" fill="{c}"/>'
            f'<line x1="-12" y1="-118" x2="{-24-arm}" y2="-70" stroke="{c}" stroke-width="11" stroke-linecap="round"/>'
            f'<line x1="12" y1="-118" x2="{24+arm}" y2="-70" stroke="{c}" stroke-width="11" stroke-linecap="round"/>'
            f'<circle cx="0" cy="-148" r="17" fill="{c}"/></g>')

def footprints(cw, ch):
    out = []
    for i in range(26):
        k = i / 25
        x = cw * 0.30 + math.sin(k * 3.1) * 120 + (i % 2) * 34
        y = ch * 0.62 + k * ch * 0.34
        s = 0.5 + k * 1.3
        out.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{14*s:.0f}" ry="{24*s:.0f}" fill="#3b4b63" opacity=".8"/>')
    return "".join(out)

def snow_layer(t, seed, n, size, speed, cw=1600, ch=2400, op=0.8):
    rnd = random.Random(seed); out = []
    for _ in range(n):
        x0 = rnd.uniform(0, cw); y0 = rnd.uniform(0, ch); ph = rnd.uniform(0, 6.28)
        y = (y0 + t * speed) % ch; x = (x0 + math.sin(t * 0.9 + ph) * 40 + t * speed * 0.25) % cw
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{size*rnd.uniform(.6,1.3):.1f}" fill="#eef3ff" opacity="{op*rnd.uniform(.4,1):.2f}"/>')
    return "".join(out)

def fog(t, cw=2600, ch=2400, y=1400, op=0.35):
    x = (t * 60) % 600
    return (f'<defs><radialGradient id="f" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#b8c7dc" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="#b8c7dc" stop-opacity="0"/></radialGradient></defs>'
            + "".join(f'<ellipse cx="{i*700 - x:.0f}" cy="{y + (i%2)*120}" rx="700" ry="180" fill="url(#f)"/>' for i in range(6)))

SKY = static("sky", sky(), d=6.0, cw=2400, ch=3200)
FAR = static("far", ridge(2600, 2600, 2, 1350, 650, "#1a2840"), d=4.0, cw=2600, ch=2600)
MID = static("mid", ridge(2400, 2600, 7, 1600, 480, "#2a3b56", 6), d=2.6, cw=2400, ch=2600)
SLOPE = static("slope", slope(), d=1.4, cw=2000, ch=2600)
PRINTS = static("prints", footprints(2000, 2600), d=1.4, cw=2000, ch=2600)

# ---------------------------------------------------------------- UI teks kinetik
FONT = "Montserrat, 'DejaVu Sans', sans-serif"
def kinetic(text, t, t0, y=1500, size=86, col="#f3e6c4", flicker=False, track=True):
    k = max(0.0, min(1.0, (t - t0) / 0.6))
    if k <= 0:
        return ""
    op = k
    if flicker and (int(t * 30) % 7 in (0, 3)) and t - t0 < 1.4:
        op *= 0.25
    sp = (1 - ease(k)) * 22 if track else 0
    sc = 0.9 + 0.1 * ease(k)
    return (f'<g transform="translate(540,{y}) scale({sc:.3f})"><text x="0" y="0" text-anchor="middle" font-family="{FONT}" font-weight="800" '
            f'font-size="{size}" letter-spacing="{sp:.1f}" fill="{col}" opacity="{op:.2f}" stroke="#05080f" stroke-width="6" paint-order="stroke">{text}</text></g>')

def watermark():
    return f'<text x="44" y="96" font-family="{FONT}" font-weight="700" font-size="30" fill="#c9a961" opacity=".75" letter-spacing="3">U?  THE UNANSWERED</text>'

# ---------------------------------------------------------------- shot
def shot_at(t):
    cur = SHOTS[0]
    for s in SHOTS:
        if t >= s[0]:
            cur = s
    i = SHOTS.index(cur)
    end = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else DUR
    return cur[1], cur[0], end

def main(t):
    name, t0, t1 = shot_at(t); lt = t - t0
    hx, hy, hr = handheld(t, amp=5, seed=1)
    post = dict(bloom=0.45, vignette=True, sat=1.05)
    ui = watermark()
    layers = [SKY, FAR, MID]
    if name == "wide":
        cam = dict(x=keys(lt, [(0, -120), (3.4, 40)]) + hx, y=keys(lt, [(0, -420), (3.4, -260)]) + hy, z=keys(lt, [(0, 0.0), (3.4, 0.35)]), roll=hr)
        layers += [SLOPE, dyn(fog(t, y=1300), d=1.8, cw=2600, ch=2400), dyn(snow_layer(t, 1, 140, 4, 120), d=1.1), dyn(snow_layer(t, 2, 40, 9, 260, op=.6), d=0.6, blur=3.5)]
        post["rays"] = (W * 0.72, 520, 0.30, (255, 226, 170))
        ui += kinetic("FEBRUARI 1959", t, 0.5, y=1450, size=92, flicker=True)
        ui += kinetic("PEGUNUNGAN URAL", t, 1.4, y=1550, size=46, col="#c9a961")
    elif name == "tent":
        flap = math.sin(t * 9) * 0.5 + math.sin(t * 13.7) * 0.3
        cam = dict(x=keys(lt, [(0, 160), (3.5, 60)]) + hx * 1.6, y=keys(lt, [(0, 60), (3.5, 180)]) + hy * 1.6, z=keys(lt, [(0, 0.15), (3.5, 0.62)]), roll=hr * 1.5)
        layers += [SLOPE, dyn(tent(1000, 1640, flap), d=1.25, cw=2000, ch=2600),
                   dyn(fog(t, y=1500, op=.28), d=1.0, cw=2600, ch=2400),
                   dyn(snow_layer(t, 3, 150, 4, 150), d=0.95), dyn(snow_layer(t, 4, 45, 10, 300, op=.55), d=0.55, blur=4)]
        post["bloom"] = 0.7
        ui += kinetic("TENDANYA DIROBEK…", t, 3.9, y=1760, size=84)
        ui += kinetic("DARI DALAM.", t, 5.0, y=1870, size=96, col="#ffcf7a", flicker=True)
    elif name == "steps":
        cam = dict(x=keys(lt, [(0, -80), (3.3, 120)]) + hx, y=keys(lt, [(0, 120), (3.3, 300)]) + hy, z=keys(lt, [(0, 0.2), (3.3, 0.5)]), roll=hr - 1.2)
        walkers = "".join(Hm.walker(620 + i * 170 + lt * 60, 1980 - i * 60, 330 - i * 55, t, phase=i * 1.7, facing=1, rim="#ffd9a0", rim_k=0.55, panic=0.75) for i in reversed(range(4)))
        layers += [SLOPE, PRINTS, dyn(walkers, d=1.5, cw=2000, ch=2600, blur=0.8),
                   dyn(fog(t, y=1900, op=.45), d=1.3, cw=2600, ch=2600),
                   dyn(snow_layer(t, 5, 160, 4, 170), d=0.9), dyn(snow_layer(t, 6, 40, 11, 320, op=.5), d=0.5, blur=5)]
        post["sat"] = 0.9
        ui += kinetic("TANPA SEPATU.", t, 7.3, y=760, size=90)
        ui += kinetic("SEKITAR −30°C.", t, 8.3, y=860, size=58, col="#c9d6e8")
    else:  # rip — close-up robekan, guncang + kilat + aksen merah
        sx, sy, sr = shake(t, 10.25, dur=0.6, amp=30)
        flap = math.sin(t * 11) * 0.8
        cam = dict(x=200 + sx + hx, y=330 + sy + hy, z=keys(lt, [(0, 0.55), (2.8, 0.78)]), roll=sr + hr)
        layers = [SKY, MID, SLOPE, dyn(tent(1000, 1640, flap), d=1.25, cw=2000, ch=2600),
                  dyn(snow_layer(t, 7, 120, 5, 200), d=0.85), dyn(snow_layer(t, 8, 30, 12, 360, op=.5), d=0.5, blur=6)]
        post["flash"] = max(0.0, 0.55 - (t - 10.2) * 2.2) if t < 10.45 else 0.0
        post["tint"] = (150, 30, 30, min(0.18, (t - 10.2) * 0.08))
        ui += kinetic("9 PENDAKI.", t, 10.6, y=1420, size=104, col="#f3e6c4")
        ui += kinetic("TAK ADA YANG KEMBALI.", t, 11.4, y=1540, size=60, col="#e06a5a", flicker=True)
    return dict(shot=name, layers=layers, cam=cam, post=post, ui=ui, bg=(8, 12, 24))
