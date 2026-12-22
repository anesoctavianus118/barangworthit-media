#!/usr/bin/env python3
"""Pilot komedi 30 detik: "Temen tanggal tua" (2 tokoh, dialog bersuara).
Pakai: python3 komedi_pinjam_duit.py out.mp4 | --still T f.png
Suara: dialog 2 pembicara (Mako = Budi, Sami = Andi) dari AI Studio, mulai di detik OFF.
"""
import math, sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from cerita import *

OFF = 0.3
RAW = [  # (siapa, teks, mulai, selesai) dalam detik file suara
    ("B", "Andi! Sahabatku yang paling ganteng sedunia!", 0.00, 3.37),
    ("A", "Mau pinjem duit, ya?", 3.98, 4.94),
    ("B", "Lho, kok tau?", 5.46, 6.41),
    ("A", "Kamu cuma bilang aku ganteng pas tanggal tua.", 7.11, 10.93),
    ("B", "Hehe... seratus ribu aja. Buat bayar utang.", 11.10, 14.11),
    ("A", "Utang ke siapa?", 14.83, 15.95),
    ("B", "Ke kamu. Yang minggu lalu.", 16.69, 18.40),
    ("A", "Jadi aku minjemin duit... buat kamu balikin ke aku?", 19.20, 24.00),
    ("B", "Iya dong! Biar kita impas!", 24.67, 26.26),
    ("A", "Bud. Pulang, Bud.", 26.88, 28.21),
]
L = [(w, s, a + OFF, b + OFF) for w, s, a, b in RAW]
END = L[-1][3]
DUR = round(END + 2.6, 2)
CHUNKS = []
for i, (w, s, a, b) in enumerate(L):
    nxt = L[i + 1][2] - 0.05 if i + 1 < len(L) else END + 0.6
    CHUNKS.append((s, a - 0.05, nxt, a, b))
TITLES = [
    ("TIPE TEMEN DI TONGKRONGAN", ["TEMEN", "TANGGAL TUA"], 0.1, END + 0.2),
    ("TAG TEMEN KAMU", ["YANG KAYAK", "GINI!"], END + 0.4, None),
]
B_WIN = [(a, b) for w, s, a, b in L if w == "B"]
A_WIN = [(a, b) for w, s, a, b in L if w == "A"]
T = {i + 1: L[i][2] for i in range(len(L))}   # waktu mulai tiap baris
MOMENTS = [T[1] + 0.1, T[3] + 0.1, T[7] + 0.2, T[8] + 2.4, T[10] + 0.6]
SFX = f"whoosh:0.15,boing:{T[3]+0.05:.2f},ding:{T[4]+2.6:.2f},pop:{T[5]+1.2:.2f},pop:{T[7]+0.2:.2f},krik:{L[6][3]+0.05:.2f},tss:{END+0.15:.2f}"

def blink(t, ph=0.0): return 1.0 if ((t + ph) % 3.1) < 0.12 else 0.0

BUDI = dict(shirt="#ff8a3d", hair_style="short", hair="#1d140d", skin="#e9b48c", pants="#2f3f63")
ANDI = dict(shirt="#4f7cff", hair_style="short", hair="#120c08", skin="#d9a57e", pants="#23262f")

def calendar(t, start):
    sc = pop_scale(t, start)
    return at(760, 610, sc, '<rect x="-70" y="-70" width="140" height="140" rx="14" fill="#fff" stroke="#0a0a12" stroke-width="8"/>'
              '<rect x="-70" y="-70" width="140" height="40" rx="10" fill="#e5484d"/>'
              '<text x="0" y="55" text-anchor="middle" font-family="Anton" font-size="78" fill="#0a0a12">28</text>'
              '<text x="0" y="-38" text-anchor="middle" font-family="Inter" font-weight="800" font-size="20" fill="#fff">TGL TUA</text>',
              6 * math.sin((t - start) * 4))

def money(t, start):
    sc = pop_scale(t, start)
    return at(300, 600, sc, '<rect x="-110" y="-46" width="220" height="92" rx="12" fill="#e8f7e4" stroke="#2f8a3a" stroke-width="8"/>'
              '<text x="0" y="20" text-anchor="middle" font-family="Anton" font-size="56" fill="#2f8a3a">Rp100.000</text>',
              -5 * math.sin((t - start) * 3))

def loading(t, start, end):
    if not (start <= t <= end): return ""
    k = (t - start) / (end - start)
    return (f'<g transform="translate(760,690)"><rect x="-130" y="-34" width="260" height="68" rx="34" fill="#0a0a12" opacity=".85"/>'
            f'<rect x="-110" y="-12" width="{220*k:.1f}" height="24" rx="12" fill="#ffd34d"/>'
            f'<text x="0" y="-48" text-anchor="middle" font-family="Inter" font-weight="800" font-size="34" fill="#fff" stroke="#0a0a12" stroke-width="8" paint-order="stroke">otak loading...</text></g>')

def scene(t):
    out = [room(t, poster=True)]
    # ---------------- Budi (kiri)
    tb = talk_amount(t, B_WIN, 12)
    if t < T[1] + 1.4:                                       # masuk sambil buka tangan
        k = ease_out(prog(t, 0.0, 1.3))
        x = lerp(-120, 330, k)
        ll, rl, la, ra, bob = walk(t, 2.6) if k < 1 else (4, -4, (8, 10), (-8, -10), 0)
        la, ra = (-120, -20), (120, 20)                       # tangan terbuka lebar
        b, bh = person(x, la=la, ra=ra, ll=ll, rl=rl, bob=bob, mood="happy", talk=tb, blink=blink(t), **BUDI)
    elif t < T[4]:
        shock = T[3] - 0.1 <= t < T[4]
        b, bh = person(330, la=(-62, -112) if shock else (10, 6), ra=(62, 112) if shock else (-10, -6),
                       mood="shock" if shock else "happy", talk=tb, look=0.6, blink=blink(t), tilt=-5 if shock else 0, **BUDI)
    elif t < T[7]:                                           # garuk kepala, malu-malu
        scratch = 10 * math.sin(t * 14)
        b, bh = person(330, la=(10, 6), ra=(150 + scratch, 40), mood="happy", talk=tb, look=0.5, blink=blink(t), tilt=4, **BUDI)
    elif t < T[9]:                                           # nunjuk Andi
        b, bh = person(330, la=(10, 6), ra=(100, -8), mood="normal", talk=tb, look=0.8, blink=blink(t), **BUDI)
    elif t < T[10]:                                          # jempol, bangga
        b, bh = person(330, la=(10, 6), ra=(140, -60), mood="happy", talk=tb, look=0.4, blink=blink(t), bob=-5 * abs(math.sin(t * 6)), **BUDI)
    else:                                                    # disuruh pulang: jalan keluar
        k = ease_io(prog(t, T[10] + 1.6, 1.4))
        x = lerp(330, -200, k)
        ll, rl, la, ra, bob = walk(t, 2.4) if k > 0 else (4, -4, (8, 10), (-8, -10), 0)
        b, bh = person(x, la=la, ra=ra, ll=ll, rl=rl, bob=bob, mood="worried" if k == 0 else "happy", talk=tb,
                       blink=blink(t), flip=k > 0, **BUDI)
    # ---------------- Andi (kanan, menghadap kiri)
    ta = talk_amount(t, A_WIN, 9)
    if t < T[2]:                                             # sibuk main HP
        a, ah = person(760, la=(8, 10), ra=(30, 130), mood="normal", look=-0.2, blink=blink(t, 1.1), flip=True, **ANDI)
    elif t < T[8]:
        a, ah = person(760, la=(8, 10), ra=(30, 130), mood="think", talk=ta, look=0.9, blink=blink(t, 1.1), flip=True, **ANDI)
    elif t < T[10]:                                          # mikir keras
        a, ah = person(760, la=(-30, -150), ra=(30, 130), mood="shock" if t > T[8] + 2.4 else "think", talk=ta, look=0.3,
                       blink=blink(t, 1.1), flip=True, tilt=4 * math.sin(t * 3), **ANDI)
    else:                                                    # nunjuk ke luar: pulang
        a, ah = person(760, la=(8, 10), ra=(105, -5), mood="worried", talk=ta, look=0.9, blink=blink(t, 1.1), flip=True, **ANDI)
    out += [b, a]
    if t < T[8]:  # HP di tangan Andi
        hx, hy = ah["L"]; out.append(at(hx - 8, hy - 30, 0.9, PHONE, -10))
    # ---------------- properti & efek
    if t < T[4]: out.append(qmark(330, 700, t, T[3] + 0.05))
    if T[4] + 2.6 <= t < T[5] + 0.3: out.append(calendar(t, T[4] + 2.6))
    if T[5] + 1.2 <= t < T[6] + 0.8: out.append(money(t, T[5] + 1.2))
    out.append(loading(t, T[8] + 0.2, T[8] + 4.6))
    if T[8] + 2.4 <= t < T[9]:
        out += [qmark(610, 860, t, T[8] + 2.4), qmark(915, 860, t, T[8] + 2.8)]
    if T[9] <= t < T[10] + 1.0:
        out.append(check(330, 650, t, T[9] + 0.3))
        out += [sparkle(240, 760, t, T[9] + 0.4, 24), sparkle(430, 720, t, T[9] + 0.6, 20)]
    return "".join(out)

def camera(t): return punch(t, MOMENTS, 0.11, 540, 1050)

if __name__ == "__main__":
    if sys.argv[1] == "--still":
        still(scene, float(sys.argv[2]), CHUNKS, TITLES, sys.argv[3], camera=camera)
    elif sys.argv[1] == "--info":
        print(json.dumps({"duration": DUR, "sfx": SFX, "offset": OFF}))
    else:
        render(scene, DUR, CHUNKS, TITLES, sys.argv[1], camera=camera)
        print(json.dumps({"duration": DUR, "sfx": SFX}))
