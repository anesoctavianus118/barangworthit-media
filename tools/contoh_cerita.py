#!/usr/bin/env python3
"""Contoh video gaya cerita 2D: "Kenapa barang kecil selalu hilang?" (±19 detik).
Pakai: python3 contoh_cerita.py out.mp4        (render penuh)
       python3 contoh_cerita.py --still 3.0 f.png   (satu frame untuk dicek)
"""
import math, sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
from cerita import *

DUR = 19.0
SUBS = [
    ("Tiap mau berangkat,", 0.3, 2.3),
    ("kunci selalu entah di mana.", 2.3, 4.6),
    ("Masalahnya bukan karena pelupa,", 4.7, 6.9),
    ("tapi barangnya nggak punya rumah.", 6.9, 9.2),
    ("Taruh satu wadah dekat pintu,", 9.3, 11.6),
    ("khusus kunci, dompet, dan HP.", 11.6, 14.2),
    ("Pulang langsung taruh,", 14.3, 16.3),
    ("berangkat tinggal ambil.", 16.3, 18.9),
]
TITLES = [
    ("KENAPA BARANG KECIL", ["SELALU", "HILANG?"], 0.15, 9.0),
    ("TRIKNYA CUMA SATU", ["KASIH BARANG", "RUMAHNYA"], 9.3, 14.0),
    ("BESOK PAGINYA", ["NGGAK PANIK", "LAGI"], 14.3, 17.4),
    ("SAVE & FOLLOW", ["@BARANGWORTHIT.ID"], 17.6, None),
]
CUTS = [4.6, 9.2, 14.2]

def wt(chunk_i, word):
    words, times = word_times(*SUBS[chunk_i])
    return times[words.index(word)]

T_RUMAH = wt(3, "rumah.")
T_ITEMS = [wt(5, "kunci,"), wt(5, "dompet,"), wt(5, "HP.")]
ITEMS = [KEYS, WALLET, PHONE]
BOWL = (720, 1150)
IN_BOWL = [(-30, -40), (24, -44), (0, -58)]

def blink(t): return 1.0 if (t % 3.3) < 0.12 else 0.0

def scene(t):
    out = []
    if t < 4.6:                                     # 1. panik mencari
        out.append(room(t))
        k = t
        look = math.sin(k * 5.5)
        pat = math.sin(k * 9)
        la = (-30 - 14 * pat, -112)
        ra = (30 - 14 * pat, 112)
        svg, _ = person(540 + 14 * math.sin(k * 4), la=la, ra=ra, look=look, tilt=8 * math.sin(k * 5.5),
                        mood="worried", blink=blink(t), bob=-6 * abs(math.sin(k * 9)), flip=math.sin(k * 1.6) < 0)
        out.append(svg)
        out += [qmark(390, 780, t, 1.0), qmark(700, 740, t, 1.8), qmark(560, 700, t, 2.7), sweat(470, 830, t, 3.3), sweat(620, 820, t, 3.9)]
    elif t < 9.2:                                   # 2. jam berputar, sadar masalahnya
        lt = t - 4.6
        clock_pop = pop_scale(t, 4.6)
        out.append(room(t, clock=7 + lt * 0.75))
        if clock_pop < 1:  # jam muncul membesar
            out.append(f'<circle cx="845" cy="640" r="{70*(1-clock_pop):.1f}" fill="#ffd34d" opacity="{0.5*(1-clock_pop):.2f}"/>')
        if lt < 2.2:
            ll, rl, la, ra, bob = walk(lt, 2.4)
            x = lerp(540, 330, ease_io(lt / 2.2))
            svg, _ = person(x, la=la, ra=ra, ll=ll, rl=rl, bob=bob, look=-0.6 + 0.4 * math.sin(lt * 4), mood="worried", blink=blink(t), flip=True)
        else:
            shock = t >= T_RUMAH - 0.1
            svg, _ = person(330, la=(10, 6) if not shock else (-62, -112), ra=(-10, -6) if not shock else (62, 112),
                            look=0.5, mood="shock" if shock else "think", blink=blink(t), tilt=-6 if shock else 4)
        out.append(svg)
        out.append(sweat(400, 800, t, 5.2))
        # ikon rumah kecil bertanda tanya muncul saat kata "rumah"
        hs = pop_scale(t, T_RUMAH)
        out.append(at(330, 620, hs, '<path d="M-70 10 L0 -55 L70 10 Z" fill="#ffd34d" stroke="#0a0a12" stroke-width="8" stroke-linejoin="round"/>'
                      '<rect x="-52" y="6" width="104" height="72" fill="#ffd34d" stroke="#0a0a12" stroke-width="8"/>'
                      '<text x="0" y="66" text-anchor="middle" font-family="Anton" font-size="62" fill="#0a0a12">?</text>',
                      6 * math.sin((t - T_RUMAH) * 5)))
    else:                                           # 3 & 4. wadah dekat pintu → pagi tenang
        lt = t - 9.2
        morning = ease_io(prog(t, 14.2, 1.0))
        out.append(room(t, morning=morning, lamp_on=1 - morning, door=prog(t, 9.2, 0.6)))
        out.append(shelf(BOWL[0], BOWL[1]))
        glow = 0.0
        if t < 14.2:
            glow = ease_back(prog(t, 9.8, .5)) * (0.85 + 0.15 * math.sin(t * 6))
        out.append(bowl(BOWL[0], BOWL[1], glow))
        grab_t = 15.6
        for i, (item, ti) in enumerate(zip(ITEMS, T_ITEMS)):
            if i == 0 and t >= grab_t:
                continue  # kunci sudah diambil pagi hari
            if t >= ti + 0.55:
                ox, oy = IN_BOWL[i]
                out.append(at(BOWL[0] + ox, BOWL[1] + oy, 0.9, item, -10 + i * 12))
        # tokoh
        if t < 10.6:
            ll, rl, la, ra, bob = walk(t, 2.4)
            x = lerp(330, 520, ease_io(prog(t, 9.2, 1.4)))
            svg, hands = person(x, la=la, ra=ra, ll=ll, rl=rl, bob=bob, look=0.6, mood="think", blink=blink(t))
        elif t < 14.2:
            throw = max((math.exp(-((t - ti - 0.05) / 0.18) ** 2) for ti in T_ITEMS), default=0)
            svg, hands = person(520, la=(8, 10), ra=(20 + 90 * throw, -40 + 30 * throw), look=0.8,
                                mood="happy" if t > T_ITEMS[2] + 0.5 else "normal", blink=blink(t))
        else:
            reach = math.exp(-((t - grab_t) / 0.35) ** 2)
            wave = prog(t, 16.4, .3)
            ra = (20 + 75 * reach, -30 + 10 * reach) if t < 16.4 else (150, 20 + 35 * math.sin(t * 12))
            svg, hands = person(520, la=(8, 10), ra=ra, look=0.4, mood="happy", blink=blink(t), bob=-4 * abs(math.sin(t * 3)))
        out.append(svg)
        # benda terbang dari tangan ke wadah
        if t < 14.2:
            for i, (item, ti) in enumerate(zip(ITEMS, T_ITEMS)):
                if ti <= t < ti + 0.55:
                    x, y, k = fly(t, ti, 0.55, hands["R"], (BOWL[0] + IN_BOWL[i][0], BOWL[1] + IN_BOWL[i][1]), 170)
                    out.append(at(x, y, 0.9, item, k * 360))
            out.append(check(BOWL[0], BOWL[1] - 190, t, T_ITEMS[2] + 0.6))
        else:
            if t >= grab_t:  # kunci di tangan
                hx, hy = hands["R"]
                out.append(at(hx, hy - 10, 0.9, KEYS, -20))
            out += [sparkle(400, 780, t, 16.5), sparkle(660, 720, t, 16.8, 24), sparkle(250, 1000, t, 17.1, 20)]
    return "".join(out)

if __name__ == "__main__":
    if sys.argv[1] == "--still":
        still(scene, float(sys.argv[2]), SUBS, TITLES, sys.argv[3])
    else:
        render(scene, DUR, SUBS, TITLES, sys.argv[1])
        import json; print(json.dumps({"duration": DUR, "cuts": CUTS}))
