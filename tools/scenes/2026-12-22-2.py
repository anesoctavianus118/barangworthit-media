#!/usr/bin/env python3
"""barangworthit 2026-12-22 video 2: Tamu dadakan, rumah berantakan (naskah 2026-12-22-2)."""
import sys, json, math
sys.path.insert(0, "/home/claude/barangworthit-media/tools")
from cerita import *

OFF = 0.35
TXT = json.load(open("/home/claude/barangworthit-media/naskah/2026-12-22-2.json"))["chunks"]
SPEAK = [[0.0, 1.92], [2.25, 4.46], [4.75, 5.9], [6.04, 8.38], [8.55, 11.83], [11.97, 14.8], [15.08, 16.99], [17.31, 18.41]]
SPEAK = [(a + OFF, b + OFF) for a, b in SPEAK]
DUR = round(SPEAK[-1][1] + 1.2, 2)
CHUNKS = []
for i, (txt, (sa, sb)) in enumerate(zip(TXT, SPEAK)):
    end = SPEAK[i + 1][0] - 0.06 if i + 1 < len(SPEAK) else DUR - 0.5
    CHUNKS.append((txt, sa - 0.06, end, sa, sb))

def wt(i, word):
    words, times = word_times(TXT[i], CHUNKS[i][3], CHUNKS[i][4] + 0.15)
    return times[[w.strip(",.!?:").lower() for w in words].index(word)]

S = [c[3] for c in CHUNKS]
T_SAMPAI = wt(0, "sampai")
T_KERANJANG = wt(2, "keranjang")
T_PINTU = wt(4, "pintu")
T_RUANG = wt(4, "ruang")
T_JENDELA = wt(5, "jendela")
T_RAPI = wt(6, "rapi")
B1, B2, B3, B4, B5 = S[1] - 0.15, S[2] - 0.15, S[4] - 0.15, S[5] - 0.15, S[6] - 0.15
T_KNOCK = S[6] + 0.1
TITLES = [
    ("TAMU DADAKAN", ["5 MENIT", "LAGI SAMPAI?"], 0.1, B1 - 0.05),
    ("TENANG", ["JANGAN", "PANIK"], B1, B2 - 0.05),
    ("TRIKNYA", ["SATU", "KERANJANG"], B2, B3 - 0.05),
    ("YANG DILIHAT DULUAN", ["PINTU &", "RUANG TAMU"], B3, B4 - 0.05),
    ("TERAKHIR", ["BUKA", "JENDELA"], B4, B5 - 0.05),
    ("SAVE & FOLLOW", ["@BARANGWORTHIT.ID"], S[7] - 0.1, None),
]
MOMENTS = [0.35, T_SAMPAI, T_KERANJANG, T_PINTU, T_JENDELA, T_KNOCK + 0.3]
def camera(t): return punch(t, MOMENTS, 0.10, 540, 1050)
def blink(t): return 1.0 if (t % 3.1) < 0.12 else 0.0

SOCK = '<path d="M-14 -40 L14 -40 L14 10 L40 22 Q48 40 30 44 L-6 36 Q-16 30 -14 14 Z" fill="#ffffff" stroke="#0a0a12" stroke-width="5"/>'
BALL = '<circle r="34" fill="#ffd34d" stroke="#0a0a12" stroke-width="5"/><path d="M-34 0 Q0 -20 34 0" stroke="#e5484d" stroke-width="6" fill="none"/>'
CUP = '<path d="M-26 -30 L26 -30 L20 30 L-20 30 Z" fill="#7fc8ff" stroke="#0a0a12" stroke-width="5"/><path d="M26 -16 Q46 -10 24 12" stroke="#0a0a12" stroke-width="5" fill="none"/>'
BOOK = '<rect x="-44" y="-14" width="88" height="28" rx="4" fill="#2fd4a7" stroke="#0a0a12" stroke-width="5"/><rect x="-40" y="-6" width="80" height="6" fill="#fff"/>'
SHIRT = '<g transform="scale(.6)">' + tshirt("#e07ab8") + '</g>'
ITEMS = [(SOCK, 150, FLOOR_Y + 90, -20), (BALL, 640, FLOOR_Y + 70, 0), (CUP, 960, FLOOR_Y + 110, 15),
         (BOOK, 500, FLOOR_Y + 120, -10), (SHIRT, 800, FLOOR_Y + 130, 25)]
BASKET = (560, FLOOR_Y + 120)
T_ITEM = [S[3] + 0.1 + i * 0.42 for i in range(len(ITEMS))]

def clock_secs(t): return 300 * (1 - t / (DUR - 1.2)) if t < DUR - 1.2 else 0

def scene(t):
    out = []
    if t < B2:  # 1 & 2: pesan masuk, panik → tenang
        out.append(room(t))
        out.append(sofa(800))
        for svg, x, y, r in ITEMS:
            out.append(at(x, y, 1.25, svg, r))
        calm = t >= B1
        shock = T_SAMPAI - 0.05 <= t < B1
        if not calm:
            svg, hands = person(330, la=(-62, -112) if shock else (8, 10), ra=(62, 112) if shock else (-20, -150),
                                look=0.6, mood="shock" if shock else "normal", blink=blink(t), tilt=-6 if shock else 0, shirt="#2fd4a7")
            out.append(svg)
            if not shock:
                hx, hy = hands["R"]
                out.append(at(hx, hy - 20, 0.9, PHONE))
            out.append(sweat(400, 800, t, T_SAMPAI + 0.2))
        else:
            br = 0.5 + 0.5 * math.sin((t - B1) * 3)
            for i in range(3):
                k = ((t - B1) * 0.6 + i / 3) % 1
                out.append(f'<circle cx="330" cy="900" r="{120+260*k:.1f}" fill="none" stroke="#7fc8ff" stroke-width="8" opacity="{(1-k)*.5:.2f}"/>')
            svg, _ = person(330, la=(-25, 70), ra=(25, -70), look=0, mood="happy" if t > S[1] + 1.0 else "normal", blink=1.0 if t < S[1] + 1.0 else blink(t), bob=-4 * br, shirt="#2fd4a7")
            out.append(svg)
        out.append(bubble(600, 640, t, 0.45, "5 menit lagi sampai!", end=B1))
        out.append(timer(900, 760, t, 0.9, clock_secs(t), urgent=not calm, sc=0.8))
    elif t < B3:  # 3: satu keranjang, semua masuk
        out.append(room(t))
        out.append(sofa(800))
        n_in = sum(1 for ti in T_ITEM if t >= ti + 0.45)
        bk = pop_scale(t, T_KERANJANG - 0.05)
        out.append(at(BASKET[0], BASKET[1], bk, basket(0, 0, n_in / len(ITEMS))))
        if bk > 0 and t < T_KERANJANG + 0.8:
            out.append(f'<ellipse cx="{BASKET[0]}" cy="{BASKET[1]-90}" rx="{200*bk:.1f}" ry="{110*bk:.1f}" fill="url(#halo)"/>')
        throw = max([math.exp(-((t - ti) / 0.18) ** 2) for ti in T_ITEM] + [0])
        svg, hands = person(250, la=(8, 10), ra=(30 + 80 * throw, -40 + 30 * throw), look=0.8, mood="happy" if n_in >= 3 else "normal", blink=blink(t), shirt="#2fd4a7")
        out.append(svg)
        for (svg_i, x, y, r), ti in zip(ITEMS, T_ITEM):
            if t < ti:
                out.append(at(x, y, 1.25, svg_i, r))
            elif t < ti + 0.45:
                fx, fy, k = fly(t, ti, 0.45, (x, y), (BASKET[0], BASKET[1] - 150), 260)
                out.append(at(fx, fy, 1.0 - 0.3 * k, svg_i, r + k * 360))
        out.append(check(BASKET[0] + 150, BASKET[1] - 260, t, T_ITEM[-1] + 0.5, 40))
        out.append(timer(900, 760, t, 0, clock_secs(t), sc=0.8))
    elif t < B4:  # 4: pintu & ruang tamu
        out.append(room(t, door=1.0, poster=False))
        out.append(sofa(400))
        out.append('<rect x="560" y="1330" width="200" height="16" rx="8" fill="#c0504d" opacity=".0"/>')
        wipe = math.sin(t * 9)
        svg, _ = person(700, s=0.9, la=(8, 10), ra=(110 + 25 * wipe, -30), look=-0.4, mood="happy", blink=blink(t), shirt="#2fd4a7")
        out.append(svg)
        out += [check(920, 760, t, T_PINTU, 44), sparkle(860, 1000, t, T_PINTU + 0.1), sparkle(980, 1150, t, T_PINTU + 0.3, 22),
                check(400, 1000, t, T_RUANG + 0.2, 44), sparkle(300, 1110, t, T_RUANG + 0.3, 24)]
    elif t < B5:  # 5: buka jendela
        mk = ease_io(prog(t, T_JENDELA - 0.1, 1.0))
        out.append(room(t, morning=mk, lamp_on=1 - 0.6 * mk, door=1.0, poster=False))
        out.append(sofa(560))
        for i in range(5):  # angin segar masuk
            ph = ((t * 0.9 + i * 0.2) % 1)
            if mk > 0.05:
                yy = 760 + i * 50
                x0 = 340 + ph * 420
                out.append(f'<path d="M{x0:.1f} {yy} q40 -18 80 0 t80 0" stroke="#ffffff" stroke-width="7" fill="none" stroke-linecap="round" opacity="{mk*(1-ph)*.8:.2f}"/>')
        svg, _ = person(330, la=(8, 10), ra=(-160 if t > T_JENDELA - 0.2 else -20, -20), look=-0.6, mood="happy", blink=blink(t), flip=True, shirt="#2fd4a7")
        out.append(svg)
        out.append(check(215, 640, t, T_JENDELA + 0.3, 40))
    else:  # 6: tamu datang, rumah rapi
        out.append(room(t, morning=1.0, lamp_on=0.4, door=1.0, poster=False))
        out.append(sofa(470))
        gk = ease_out(prog(t, T_KNOCK + 0.3, .9))
        if gk > 0:  # tokoh kedua: tamu masuk dari pintu
            ll, rl, la, ra, bob = walk(t, 2.2) if gk < 1 else (4, -4, (8, 10), (150, 20 + 30 * math.sin(t * 11)), 0)
            gx = lerp(980, 820, gk)
            svg, _ = person(gx, s=0.92, la=la, ra=ra, ll=ll, rl=rl, bob=bob, look=-0.6, mood="happy", blink=blink(t + 1), flip=True,
                            hair_style="long", hair="#1a1a1a", shirt="#ff9a3d", skin="#e2a77e")
            out.append(svg)
        svg, _ = person(240, la=(8, 10), ra=(150, 20 + 30 * math.sin(t * 10)) if gk > 0.6 else (-10, -10), look=0.6, mood="happy", blink=blink(t), shirt="#2fd4a7")
        out.append(svg)
        out.append(timer(560, 760, t, B5, 0, sc=0.8))
        out.append(check(640, 690, t, T_RAPI, 34))
        out += [sparkle(380, 980, t, T_RAPI + 0.2), sparkle(600, 1050, t, T_RAPI + 0.4, 22)]
    return "".join(out)

SFX = (f"pop:0.45,boing:{T_SAMPAI:.2f},whoosh:{B2:.2f},pop:{T_KERANJANG:.2f},ding:{T_PINTU:.2f},ding:{T_JENDELA+0.3:.2f},"
       f"knock:{T_KNOCK-0.1:.2f},ding:{T_RAPI:.2f}")

if __name__ == "__main__":
    if sys.argv[1] == "--still":
        still(scene, float(sys.argv[2]), CHUNKS, TITLES, sys.argv[3], camera=camera)
    elif sys.argv[1] == "--info":
        print(json.dumps({"dur": DUR, "sfx": SFX, "B": [B1, B2, B3, B4, B5]}))
    else:
        render(scene, DUR, CHUNKS, TITLES, sys.argv[1], camera=camera)
