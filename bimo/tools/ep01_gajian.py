#!/usr/bin/env python3
"""BIMO — Episode 1: GAJIAN CUMA NUMPANG LEWAT (±34 dtk, 9:16).
Pakai: python3 ep01_gajian.py out.mp4 | --still T f.png | --audio  (cetak jadwal audio JSON)
"""
import math, sys, os, json, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, HERE)
from cerita import *
from bimo_art import *

# ---------------- naskah & waktu (detik video) ----------------
# (siapa, teks, file, mulai_di_file, selesai_di_file, mulai_di_video)
LINES = [
    ("B", "YESSS! AKHIRNYA GAJIAN!", "bimo", 0.00, 3.34, 0.90),
    ("B", "Tenang... tenang. Kita hadapi satu per satu!", "bimo", 4.28, 7.15, 5.60),
    ("B", "Utang temen? Lah, ini kan uangku!", "bimo", 7.90, 10.79, 11.00),
    ("B", "Gajiku... ke mana?", "bimo", 11.56, 13.92, 15.60),
    ("N", "Gaji itu... cuma mampir. Untuk bersilaturahmi.", "narator", 0.00, 4.94, 18.40),
    ("B", "Nggak apa-apa. Bulan depan aku pasti kaya.", "bimo", 14.53, 16.88, 24.00),
    ("B", "AKU MAU PINDAH PLANET!", "bimo", 17.68, 19.91, 28.00),
]
WIN = [(v, v + (b - a)) for _, _, _, a, b, v in LINES]
B_WIN = [w for w, l in zip(WIN, LINES) if l[0] == "B"]
DUR = 34.6
S2, S3, S4, S5, S6 = 4.4, 14.2, 23.6, 30.35, 32.3
UTANG_T = 10.6

CHUNKS = []
for i, ((w, txt, *_), (a, b)) in enumerate(zip(LINES, WIN)):
    nxt = WIN[i + 1][0] - 0.05 if i + 1 < len(WIN) else S5
    CHUNKS.append((txt, a - 0.05, min(nxt, b + 1.6), a, b))
TITLES = [
    ("BIMO · EPISODE 1", ["GAJIAN CUMA", "NUMPANG LEWAT"], 0.0, UTANG_T - 0.2),
    ("BIMO · EPISODE 1", ["GAJIAN CUMA", "NUMPANG LEWAT"], S4, 27.9),
    ("TAG TEMEN KAMU", ["YANG GAJINYA", "NUMPANG LEWAT"], S6, None),
]
MON = [  # monster tagihan: label, warna, posisi, waktu muncul, waktu disuapi koin
    ("LISTRIK", "#ffd34d", (215, 860), 4.60, 8.70),
    ("KOS", "#ff8a5c", (870, 860), 5.00, 9.15),
    ("INTERNET", "#5cc8ff", (205, 1230), 5.40, 9.60),
    ("CICILAN", "#c78bff", (875, 1230), 5.80, 10.05),
]
NOTIF2_T = 26.6

SFX = ([("ding", 0.35), ("boing", 1.0), ("pop", 1.2), ("whoosh", S2)] +
       [("pop", m[3]) for m in MON] + [("boing", UTANG_T), ("sadtrombone", 14.45, 1.0), ("whoosh", S4 - 0.1),
        ("ding", NOTIF2_T), ("boing", 27.0), ("whoosh", S5 - 0.05), ("roket", S5), ("tss", S6 + 0.1),
        ("pop", 8.5), ("whoosh", S3), ("pop", S3 + 0.05), ("ding", 14.35), ("krik", 19.5), ("krik", 21.0),
        ("tss", 23.35), ("sting", 28.0), ("pop", S6)])
REAL = ([("koin_1", m[4], -4) for m in MON] + [("puing_jatuh", UTANG_T, -10), ("angin_melolong", 18.6, -10, 23.2)])

BIMO = dict(shirt="#3fbf5a", hair_style="messy", hair="#121212", skin="#e7b58c", pants="#2b3550",
            shorts=True, eyes=1.3, slim=0.86, shoes="#e9e9e9")

def blink(t): return 1.0 if (t % 3.4) < 0.11 else 0.0
def talk(t): return talk_amount(t, B_WIN, 13)

# ---------------- adegan ----------------
def s1(t):
    out = [room(t, morning=0.7, lamp_on=0.2, poster=True), bed(170, 1340)]
    if t < 1.0:   # rebahan main HP
        svg, hands = person(860, 1250, s=0.95, la=(10, 6), ra=(150, 40), mood="normal", look=-0.3, blink=blink(t), shadow=False, **BIMO)
        out.append(f'<g transform="rotate(-90 860 1250)">{svg}</g>')
        hx, hy = hands["R"]   # koordinat sebelum diputar -90 di sekitar (860,1250)
        out.append(phone_small(860 + (hy - 1250), 1250 - (hx - 860) - 30, -10))
        out.append(notif(540, 760, t, 0.35, "GAJI MASUK", "+Rp4.500.000", "#2fbf71"))
    else:         # lompat girang
        k = t - 1.0
        jump = -200 * abs(math.sin(min(k, 3.2) * 2.6)) * math.exp(-k * 0.25)
        svg, hands = person(540, STAGE_Y + jump, la=(-150, -10), ra=(150, 10), ll=-14, rl=14,
                            mood="happy", talk=talk(t), blink=blink(t), **BIMO)
        out.append(svg)
        out.append(confetti(t, 1.15))
        out.append(notif(540, 760, t, 0.35, "GAJI MASUK", "+Rp4.500.000", "#2fbf71", end=1.0))
    return "".join(out)

def s2(t):
    red = min(1, (t - S2) / 0.6)
    out = [room(t, lamp_on=0.7), f'<rect width="{W}" height="{H}" fill="#ff2d2d" opacity="{0.10 * red + 0.03 * math.sin(t * 9):.3f}"/>']
    for i, (lab, col, (x, y), t0, tf) in enumerate(MON):
        fed = prog(t, tf + 0.35, 0.3)
        out.append(monster(x, y, t, t0, lab, col, size=1.0 + 0.25 * fed, munch=0 <= t - tf - 0.35 < 0.6))
    if t >= UTANG_T - 0.15:   # jatuh cepat: mendarat tepat di UTANG_T (sinkron boing + puing + guncangan)
        out.append(monster(540, 550, t, UTANG_T - 0.15, "UTANG TEMAN", "#ff4d6d", size=1.55, drop=True, drop_dur=0.15))
    if t < 8.5:      # pose pahlawan
        svg, hands = person(540, la=(-35, 115), ra=(35, -115), mood="angry", talk=talk(t), blink=blink(t), **BIMO)
    elif t < UTANG_T:  # bayar: HP diangkat, koin terbang
        svg, hands = person(540, la=(10, 6), ra=(150, 30), mood="worried", talk=talk(t), look=0.4, blink=blink(t), **BIMO)
    else:
        sh = t < 11.0
        svg, hands = person(540, la=(-62, -112) if sh else (10, 6), ra=(62, 112) if sh else (160, -40),
                            mood="shock" if sh else "angry", talk=talk(t), blink=blink(t), tilt=-4 if sh else 2, **BIMO)
    out.append(svg)
    if 8.5 <= t < UTANG_T:
        hx, hy = hands["R"]
        out.append(at(hx, hy - 20, 1.0, PHONE, 0))
        for lab, col, (x, y), t0, tf in MON:
            if tf - 0.45 <= t < tf:
                cx, cy, k = fly(t, tf - 0.45, 0.45, (hx, hy - 40), (x, y + 20), 160)
                out.append(at(cx, cy, 1.0, COIN, k * 720))
    return "".join(out)

def s3(t):
    out = [room(t, lamp_on=0.5)]
    for lab, col, (x, y), t0, tf in MON:   # monster hilang (poof)
        out.append(poof(x, y, t, S3))
    out.append(poof(540, 600, t, S3, 2.0))
    svg, hands = person(330, la=(10, 6), ra=(150, 30), mood="blank" if t > 15.0 else "worried", talk=talk(t), blink=0, **BIMO)
    out.append(svg)
    hx, hy = hands["R"]; out.append(at(hx, hy - 20, 1.0, PHONE, 0))
    out.append(bank_app(770, 960, t, 14.35, 0.72))
    out.append(tumbleweed(t, 19.0, 23.3))
    body = "".join(out)
    bw = prog(t, 14.9, 0.4) * (1 - prog(t, S4 - 0.3, 0.3))
    if bw > 0:
        body = (f'<defs><filter id="bw"><feColorMatrix type="saturate" values="{1 - bw:.3f}"/></filter></defs>'
                f'<g filter="url(#bw)">{body}</g>')
    return body

def s4(t):
    out = [room(t, morning=0.0, lamp_on=1.0)]
    shock = t >= 27.0
    mood = "happy" if t < NOTIF2_T else ("shock" if t < 28.0 else "despair")
    svg, hands = person(540, 1700, la=(-20, -100) if not shock else (-80, -60), ra=(20, 100) if not shock else (80, 60),
                        mood=mood, talk=talk(t), blink=blink(t), tilt=3 * math.sin(t * 30) if t > 28 else 0, **BIMO)
    out.append(svg)
    out.append(low_table(540, 1380))
    out.append(noodle_cup(330, 1370, t))
    out.append(phone_small(690, 1366, 8))
    if t < 28.0: out.append(notif(540, 760, t, NOTIF2_T, "PENGINGAT", "Tagihan jatuh tempo BESOK", "#e5484d"))
    return "".join(out)

def s5(t):
    return space(t) + rocket_bimo(t, S5, BIMO)

def s6(t):
    return space(t) + rocket_bimo(t, S5, BIMO, small=True)

def scene(t):
    if t < S2: return s1(t)
    if t < S3: return s2(t)
    if t < S4: return s3(t)
    if t < S5: return s4(t)
    if t < S6: return s5(t)
    return s6(t)

def camera(t):
    if 28.0 <= t < S5:   # zoom dramatis ke wajah + getar
        k = ease_io(prog(t, 28.0, 1.6))
        z = 1 + 1.15 * k
        r = random.Random(int(t * 30))
        return z, 540 + r.uniform(-6, 6) * k, 1090 + r.uniform(-6, 6) * k
    if 18.4 <= t < S4:   # narator: zoom pelan
        return 1 + 0.12 * ease_io(prog(t, 18.4, 4.5)), 540, 1000
    z, cx, cy = punch(t, [1.0, UTANG_T, 14.4, 27.0], 0.12, 540, 1000)
    if UTANG_T <= t < UTANG_T + 0.5:   # hentakan monster jatuh
        r = random.Random(int(t * 30)); cy += r.uniform(-14, 14) * (1 - prog(t, UTANG_T, 0.5))
    return z, cx, cy

if __name__ == "__main__":
    if sys.argv[1] == "--still":
        still(scene, float(sys.argv[2]), CHUNKS, TITLES, sys.argv[3], camera=camera)
    elif sys.argv[1] == "--audio":
        print(json.dumps({"dur": DUR, "lines": [(f, a, b, v) for _, _, f, a, b, v in LINES], "sfx": SFX, "real": REAL, "duck": [[14.2, 23.6, 0.15], [27.0, 30.3, 0.25]]}))
    else:
        render(scene, DUR, CHUNKS, TITLES, sys.argv[1], camera=camera)
