#!/usr/bin/env python3
"""barangworthit 2026-12-22 video 1: Kabel charger kusut di laci (naskah 2026-12-21-2)."""
import sys, json, math
sys.path.insert(0, "/home/claude/barangworthit-media/tools")
from cerita import *

OFF = 0.35
TXT = json.load(open("/home/claude/barangworthit-media/naskah/2026-12-21-2.json"))["chunks"]
SPEAK = [[0.0, 2.11], [2.43, 3.51], [3.85, 5.9], [6.43, 7.6], [7.83, 9.09], [9.35, 10.97], [11.31, 12.06], [12.28, 15.09]]
SPEAK = [(a + OFF, b + OFF) for a, b in SPEAK]
DUR = round(SPEAK[-1][1] + 1.5, 2)
CHUNKS = []
for i, (txt, (sa, sb)) in enumerate(zip(TXT, SPEAK)):
    end = SPEAK[i + 1][0] - 0.06 if i + 1 < len(SPEAK) else DUR - 0.6
    CHUNKS.append((txt, sa - 0.06, end, sa, sb))

def wt(i, word):
    words, times = word_times(TXT[i], CHUNKS[i][3], CHUNKS[i][4] + 0.15)
    return times[[w.strip(",.!?") for w in words].index(word)]

S = [c[3] for c in CHUNKS]
T_KUSUT = wt(1, "kusut")
T_TELAT = wt(2, "telat")
T_GULUNG = wt(3, "Gulung")
T_KLIP = wt(4, "klip")
T_TABUNG = wt(5, "tabung")
T_RAPI = wt(6, "rapi")
B1, B2, B3, B4 = S[1] - 0.15, S[3] - 0.2, S[6] - 0.15, DUR
TITLES = [
    ("JANGAN LAGI", ["STOP LEMPAR", "KABEL KE LACI!"], 0.1, B1 - 0.05),
    ("AKIBATNYA", ["KUSUT &", "TELAT"], B1, B2 - 0.05),
    ("TRIKNYA", ["GULUNG", "& JEPIT"], B2, B3 - 0.05),
    ("SAVE & FOLLOW", ["@BARANGWORTHIT.ID"], S[7] - 0.1, None),
]
MOMENTS = [0.35, T_KUSUT, T_TELAT, T_GULUNG, T_KLIP, T_TABUNG, T_RAPI]
def camera(t): return punch(t, MOMENTS, 0.10, 540, 1050)

def blink(t): return 1.0 if (t % 3.1) < 0.12 else 0.0
DESK_X = 760
THROWS = [0.55, 1.45]

def scene(t):
    out = []
    if t < B1:  # 1. lempar kabel ke laci
        out.append(room(t, poster=False))
        open_k = prog(t, 0.1, .3)
        inside = tangle(0, -330, 0.25 + 0.5 * prog(t, 0.5, 1.6), 220, 50, t=t)
        out.append(desk(DESK_X, open_k, inside))
        thr = max(math.exp(-((t - th - 0.05) / 0.16) ** 2) for th in THROWS)
        svg, hands = person(330, la=(8, 10), ra=(40 + 100 * thr, -60 + 40 * thr), look=0.7, mood="normal", blink=blink(t), hair_style="short", shirt="#4e7dff")
        out.append(svg)
        for th in THROWS:
            if th <= t < th + 0.5:
                x, y, k = fly(t, th, 0.5, hands["R"], (DESK_X, FLOOR_Y + 40 - 300), 200)
                out.append(at(x, y, 0.6, coil(0, 0, 1, "#f4f4f4" if th == THROWS[0] else "#1a1a22"), k * 540))
        # tanda STOP
        sc = pop_scale(t, 0.35)
        out.append(at(610, 690, sc * 0.8, '<polygon points="-60,-145 60,-145 145,-60 145,60 60,145 -60,145 -145,60 -145,-60" fill="#e5484d" stroke="#fff" stroke-width="12"/>'
                      '<text x="0" y="34" text-anchor="middle" font-family="Anton" font-size="100" fill="#fff">STOP</text>', 6 * math.sin(t * 5)))
    elif t < B2:  # 2. laci kusut + telat
        lt = t - B1
        out.append(room(t, poster=False, clock=7.5 + lt * 0.6))
        # laci diperbesar (kamera dekat)
        kusut = 0.5 + 0.5 * prog(t, T_KUSUT - 0.2, .6)
        inside = tangle(0, -330, kusut, 250, 60, t=t)
        out.append(f'<g transform="translate(700,{FLOOR_Y+40}) scale(1.3) translate(-700,{-FLOOR_Y-40})">{desk(700, 1, inside)}</g>')
        if t >= T_KUSUT:
            out.append(at(720, 760, pop_scale(t, T_KUSUT), '<text x="0" y="0" text-anchor="middle" font-family="Anton" font-size="96" fill="#ff7a59" stroke="#0a0a12" stroke-width="9" paint-order="stroke">KUSUT!</text>', -8))
        shock = t >= T_TELAT - 0.1
        pull = math.sin(t * 14) * 10 if t < T_TELAT else 0
        svg, hands = person(250, la=(-30, -40) if not shock else (-62, -112), ra=(70 + pull, -10) if not shock else (62, 112),
                            look=0.8 if not shock else 0, mood="worried" if not shock else "shock", blink=blink(t), tilt=-5 if shock else 4, s=0.95, hair_style="short", shirt="#4e7dff")
        out.append(svg)
        out.append(sweat(320, 840, t, S[2] + 0.2))
        out.append(sweat(190, 860, t, T_TELAT + 0.3))
        if shock:  # jam membesar
            k = pop_scale(t, T_TELAT)
            out.append(f'<circle cx="845" cy="640" r="{90*k:.1f}" fill="#e5484d" opacity=".25"/>')
    elif t < B3:  # 3. tiga trik di atas meja
        out.append(room(t, poster=False, lamp_on=1))
        out.append('<rect x="70" y="760" width="940" height="560" rx="36" fill="#0d1230" opacity=".82" stroke="#ffd34d" stroke-width="8"/>')
        cols = [(250, T_GULUNG), (540, T_KLIP), (830, T_TABUNG)]
        labels = ["GULUNG", "JEPIT", "TABUNG"]
        for i, ((cx, ts), lab) in enumerate(zip(cols, labels)):
            if t < ts - 0.05: continue
            a = ease_out(prog(t, ts - 0.05, .3))
            out.append(f'<g opacity="{a:.2f}"><circle cx="{cx}" cy="860" r="34" fill="#ffd34d"/><text x="{cx}" y="880" text-anchor="middle" font-family="Anton" font-size="46" fill="#0a0a12">{i+1}</text>'
                       f'<text x="{cx}" y="1270" text-anchor="middle" font-family="Anton" font-size="52" fill="#fff">{lab}</text></g>')
            if i == 0:
                out.append(coil(cx, 1060, prog(t, ts, 1.0), "#f4f4f4", 85))
            elif i == 1:
                out.append(coil(cx, 1080, 1, "#1a1a22", 80, plug=False))
                y = lerp(900, 1000, ease_back(prog(t, ts, .35)))
                out.append(at(cx, y, 1.2, CLIP))
            else:
                out.append(at(cx, 1100, pop_scale(t, ts) * 0.95, tube()))
                for j, col in enumerate(("#f4f4f4", "#1a1a22", "#ff7a59")):
                    k = prog(t, ts + 0.25 + j * 0.25, .35)
                    if k > 0:
                        out.append(at(lerp(cx - 60, cx + 30, ease_io(k)), 1035 - j * 0, 0.45 * (1 - 0.6 * k), coil(0, 0, 1, col, 70, plug=False)))
            out.append(check(cx + 95, 950, t, ts + 0.5, 30))
        # tokoh kecil menunjuk dari bawah kiri tidak perlu: ruang dipakai untuk kartu
    else:  # 4. sebelum vs sesudah + bahagia
        out.append(room(t, poster=False, morning=ease_io(prog(t, B3, 1.0)) * 0.6))
        left = tangle(0, -40, 1, 330, 200, t=t)
        right = (at(0, -120, 0.8, tube("USB")) + at(0, 0, 0.8, tube("HP")) + at(0, 120, 0.8, tube("")))
        out.append(split_vs(t, T_RAPI - 0.5, left, right))
        out += [check(540, 700, t, T_RAPI + 0.1, 50), sparkle(300, 640, t, S[7] + 0.1), sparkle(800, 620, t, S[7] + 0.4, 24), sparkle(540, 1330, t, S[7] + 0.7, 26)]
    return "".join(out)

SFX = (f"pop:0.35,whoosh:{THROWS[0]:.2f},boing:{T_KUSUT:.2f},boing:{T_TELAT:.2f},whoosh:{B2:.2f},ding:{T_GULUNG+0.5:.2f},ding:{T_TABUNG+0.5:.2f},whoosh:{T_RAPI-0.5:.2f}")

if __name__ == "__main__":
    if sys.argv[1] == "--still":
        still(scene, float(sys.argv[2]), CHUNKS, TITLES, sys.argv[3], camera=camera)
    elif sys.argv[1] == "--info":
        print(json.dumps({"dur": DUR, "sfx": SFX, "B": [B1, B2, B3]}))
    else:
        render(scene, DUR, CHUNKS, TITLES, sys.argv[1], camera=camera)
