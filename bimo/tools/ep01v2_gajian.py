#!/usr/bin/env python3
"""BIMO Episode 1 v2 (gaya 'hidup' 2.5D): GAJIAN CUMA NUMPANG LEWAT — 34,6 dtk, 18 shot, kamera selalu bergerak.
Pakai: python3 ep01v2_gajian.py out.mp4 | --still T f.png | --audio"""
import math, sys, os, json, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools")); sys.path.insert(0, HERE)
import cerita as C
from bimo_art import monster, bank_app, noodle_cup, low_table
from bimo_set import *
import panggung as P
from panggung import static, dyn, keys, handheld, shake, squash, ease, ease_out

LINES = [  # (siapa, teks, file, a, b, mulai_video)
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
UTANG_T = 10.6
BIMO = dict(shirt="#3fbf5a", hair_style="messy", hair="#121212", skin="#e7b58c", pants="#2b3550",
            shorts=True, eyes=1.3, slim=0.86, shoes="#e9e9e9")
MON = [("LISTRIK", "#ffd34d", (330, 1080), 4.62, 8.70), ("KOS", "#ff8a5c", (1270, 1080), 5.02, 9.15),
       ("INTERNET", "#5cc8ff", (330, 1560), 5.42, 9.60), ("CICILAN", "#c78bff", (1270, 1560), 5.82, 10.05)]

# shot: (mulai, nama)
SHOTS = [(0.0, "hp_gaji"), (1.25, "lompat"), (2.7, "joget"), (4.4, "monster_snap"), (6.2, "pahlawan"),
         (8.4, "bayar_koin"), (10.25, "jatuh"), (11.0, "cu_kaget"), (12.6, "raksasa"), (14.2, "poof"),
         (15.2, "saldo"), (18.4, "sepi_lebar"), (21.2, "rumput_dekat"), (23.6, "mie"), (26.6, "hp_tagihan"),
         (27.9, "crash_zoom"), (30.35, "roket"), (32.3, "angkasa")]


def shot_at(t):
    cur = SHOTS[0]
    for s in SHOTS:
        if t >= s[0]:
            cur = s
    i = SHOTS.index(cur)
    end = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else DUR
    return cur[1], cur[0], end


def talk(t):
    return C.talk_amount(t, B_WIN, 13)


def blink(t):
    return 1.0 if (t % 3.1) < 0.1 else 0.0


def bimo(x, y, t, s=1.0, sq=(1.0, 1.0), rot=0.0, breathe=True, **pose):
    pose.setdefault("talk", talk(t)); pose.setdefault("blink", blink(t))
    by = 1 + (0.014 * math.sin(t * 2.6) if breathe else 0)
    svg, hands = C.person(x, y, s=s, **pose, **BIMO)
    return (f'<g transform="translate({x},{y}) rotate({rot:.2f}) scale({sq[0]:.3f},{sq[1] * by:.3f}) translate({-x},{-y})">{svg}</g>'), hands


# ------------------------------------------------------------------ lapisan kamar
WALL = kamar_dinding()
FLOOR = lantai()
LAMP = lampu_gantung(920, 640)
BED = kasur(380, 1800, 960)


def room(blur_wall=6.0, blur_floor=0.0, bed=False, blur_bed=0.0, plant=None, mood="night"):
    L = [static("wall", WALL, 2.0, 2600, 3400, blur=blur_wall),
         static("floor", FLOOR, 1.0, 2200, 2600, blur=blur_floor),
         static("lamp", LAMP, 1.5, 1600, 2400, blur=blur_wall * 0.6)]
    if bed:
        L.append(static("bed", BED, 1.08, 1600, 2400, blur=blur_bed))
    return L


def fg_plant(x=150, y=2050, d=0.55, blur=14, s=1.3):
    return static(f"plant{x}", tanaman(x, y, s), d, 1600, 2400, blur=blur)


def ui_caption(t):
    """Subtitle 1 kata ala video referensi (Montserrat Black, tengah bawah), kata muncul 'pop'."""
    for (who, text, *_), (a, b) in zip(LINES, WIN):
        if a - 0.02 <= t < b + 0.25:
            words, times = C.word_times(text, a, b + 0.1)
            idx = max((i for i, tt in enumerate(times) if tt <= t), default=0)
            w = words[idx]; k = min(1.0, (t - times[idx]) / 0.12)
            sc = 0.75 + 0.25 * C.ease_back(k)
            col = "#ffd34d" if who == "N" else "#ffffff"
            fs = 104 if len(w) <= 9 else int(104 * 9 / len(w))
            return (f'<g transform="translate(540,1395) scale({sc:.3f})"><text x="0" y="0" text-anchor="middle" font-family="Montserrat" font-weight="900" '
                    f'font-size="{fs}" fill="{col}" stroke="#0a0a12" stroke-width="16" stroke-linejoin="round" paint-order="stroke">{C.esc(w.upper())}</text></g>')
    return ""


def ui_title(t):
    if t < 4.3:
        op = min(1.0, t / 0.15) * (1 - max(0.0, (t - 4.05) / 0.25))
        return (f'<g opacity="{op:.2f}"><text x="540" y="200" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="38" fill="#fff" '
                f'stroke="#0a0a12" stroke-width="8" paint-order="stroke" letter-spacing="6">BIMO · EPISODE 1</text>'
                f'<text x="540" y="300" text-anchor="middle" font-family="Anton" font-size="104" fill="#ffd34d" stroke="#0a0a12" stroke-width="14" paint-order="stroke">GAJIAN CUMA</text>'
                f'<text x="540" y="410" text-anchor="middle" font-family="Anton" font-size="104" fill="#ffd34d" stroke="#0a0a12" stroke-width="14" paint-order="stroke">NUMPANG LEWAT</text></g>')
    if t >= 32.3:
        k = C.ease_back(min(1.0, (t - 32.3) / 0.4))
        return (f'<g transform="translate(540,330) scale({k:.3f})"><text x="0" y="-70" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="46" fill="#fff" '
                f'stroke="#0a0a12" stroke-width="9" paint-order="stroke" letter-spacing="5">TAG TEMEN KAMU</text>'
                f'<text x="0" y="40" text-anchor="middle" font-family="Anton" font-size="100" fill="#ffd34d" stroke="#0a0a12" stroke-width="14" paint-order="stroke">YANG GAJINYA</text>'
                f'<text x="0" y="150" text-anchor="middle" font-family="Anton" font-size="100" fill="#ffd34d" stroke="#0a0a12" stroke-width="14" paint-order="stroke">NUMPANG LEWAT</text></g>')
    return ""


def wm():
    return '<text x="40" y="70" font-family="Inter" font-weight="800" font-size="34" fill="#fff" opacity=".75">@barangworthit.id</text>'


# ------------------------------------------------------------------ shot
def S(t):
    name, a, b = shot_at(t)
    lt = t - a
    out = dict(shot=name, layers=[], cam=dict(), post=dict(bloom=0.35), bg=(18, 18, 30))
    hx, hy, hr = handheld(t, 7, seed=hash(name) % 50)
    L = out["layers"]

    if name == "hp_gaji":
        # close-up HP di tangan, kamar kabur di belakang, notif gaji meluncur
        L += room(blur_wall=16, blur_floor=14, bed=True, blur_bed=12)
        L.append(dyn(tangan_hp(layar_notif(t, 0.35, "GAJI MASUK", "+Rp4.500.000")), 0.6, 1600, 2400))
        sh = shake(t, 0.35, 0.25, 10)
        out["cam"] = dict(x=-40 + lt * 30 + hx + sh[0], y=-40 + hy + sh[1], z=keys(lt, [(0, 0.0), (1.25, 0.16)]), zoom=1.05, roll=hr - 2)
        out["post"].update(rays=(560, 420, 0.25, (120, 160, 255)), flash=0.35 * max(0.0, 1 - (t - 0.35) / 0.15) if t >= 0.35 else 0)

    elif name == "lompat":
        # sudut rendah: Bimo melompat dari kasur, kamera ikut naik, uang & konfeti berhamburan (dekat = kabur)
        jump_t = lt
        yj = -380 * math.sin(min(1.0, jump_t / 0.75) * math.pi) if jump_t < 0.75 else -140 * abs(math.sin((jump_t - 0.75) * 4.5)) * math.exp(-(jump_t - 0.75) * 2)
        sq = squash(t, a + 0.75, 0.2) if jump_t > 0.75 else ((0.9, 1.12) if jump_t < 0.12 else (1, 1))
        L += room(blur_wall=8, blur_floor=0, bed=True, blur_bed=3)
        svg, _ = bimo(800, 1720 + yj, t, sq=sq, la=(-150, -12), ra=(150, 12), ll=-16, rl=16, mood="happy")
        L.append(dyn(hujan_uang(t, a + 0.1, 30, seed=3, s=0.9), 1.3, 1600, 2400, blur=3))
        L.append(dyn(svg, 1.0))
        L.append(dyn(hujan_uang(t, a + 0.2, 14, seed=8, s=1.6), 0.5, 1600, 2400, blur=10))
        out["cam"] = dict(x=hx, y=keys(lt, [(0, 260), (0.6, 40), (1.45, 120)]) + hy + yj * 0.35, z=keys(lt, [(0, -0.05), (1.45, 0.22)]),
                          zoom=1.0, roll=keys(lt, [(0, 5), (1.45, -3)]) + hr)
        out["post"].update(rays=(920, 700, 0.3, (255, 220, 150)))

    elif name == "joget":
        # lebar, kamera menyamping (parallax tanaman di depan), Bimo joget
        L += room(blur_wall=4, bed=True)
        hop = -60 * abs(math.sin(lt * 7.5))
        arm = 40 * math.sin(lt * 15)
        svg, _ = bimo(760, 1720 + hop, t, la=(-120 + arm, 0), ra=(120 + arm, 0), ll=-10, rl=10, mood="happy", tilt=6 * math.sin(lt * 7.5))
        L.append(dyn(hujan_uang(t, a - 1.2, 26, seed=4, s=0.9), 1.3, 1600, 2400, blur=3))
        L.append(dyn(svg, 1.0))
        L.append(fg_plant(260, 2080, 0.58, 12))
        out["cam"] = dict(x=keys(lt, [(0, -260), (1.7, 220)]) + hx, y=-20 + hy, z=keys(lt, [(0, 0.05), (1.7, -0.08)]), zoom=1.0, roll=hr)
        out["post"].update(rays=(920, 700, 0.3, (255, 220, 150)))

    elif name in ("monster_snap", "pahlawan", "bayar_koin", "jatuh", "raksasa"):
        red = min(1.0, (t - 4.4) / 0.6)
        out["post"].update(tint=(255, 80, 80, 0.28 * red), rays=(920, 560, 0.18, (255, 120, 120)))
        L += room(blur_wall=7, blur_floor=1.5)
        mons, mons_fg = [], []
        for i, (lab, col, (x, y), t0, tf) in enumerate(MON):
            fed = C.prog(t, tf + 0.35, 0.3)
            m = monster(x, y, t, t0, lab, col, size=1.05 + 0.3 * fed, munch=0 <= t - tf - 0.35 < 0.7)
            (mons_fg if i >= 2 and name == "pahlawan" else mons).append(m)
        if t >= UTANG_T - 0.15:
            mons.append(monster(800, 820, t, UTANG_T - 0.15, "UTANG TEMAN", "#ff4d6d", size=1.9, drop=True, drop_dur=0.15,
                                munch=t > UTANG_T + 0.4))
        L.append(dyn("".join(mons), 1.12, 1600, 2400, blur=1.0 if name != "raksasa" else 0))
        # Bimo
        if name == "monster_snap":
            pose = dict(la=(-35, 115), ra=(35, -115), mood="shock" if t < 5.6 else "angry")
        elif name == "pahlawan":
            pose = dict(la=(-35, 115), ra=(35, -115), mood="angry")
        elif name == "bayar_koin":
            pose = dict(la=(-30, 20), ra=(150, -40), mood="worried")
        else:
            pose = dict(la=(-150, -40), ra=(150, 40), mood="shock")
        bx = 800 if name != "raksasa" else 560
        svg, hands = bimo(bx, 1720, t, **pose)
        L.append(dyn(svg, 1.0 if name != "raksasa" else 0.82, blur=0))
        if name == "bayar_koin":   # koin terbang dari HP ke mulut monster
            px, py = hands["R"]
            cs = [f'<g transform="translate({px},{py - 30})">{C.PHONE}</g>'.replace("<g>", '<g transform="scale(2)">', 1)]
            for i, (lab, col, (x, y), t0, tf) in enumerate(MON):
                for j in range(3):
                    tt = (t - (tf - 0.45 + j * 0.1)) / 0.45
                    if 0 <= tt <= 1:
                        cx = px + (x - px) * tt; cy = py + (y - py) * tt - 260 * math.sin(math.pi * tt)
                        cs.append(koin(cx, cy, tt * 720, 1.1))
            L.append(dyn("".join(cs), 0.98))
        if name == "jatuh" or (name == "cu_kaget"):
            pass
        if mons_fg:
            L.append(dyn("".join(mons_fg), 0.78, 1600, 2400, blur=5))
        if t >= UTANG_T:
            L.append(dyn(debu(800, 1700, t, UTANG_T, 30, 760) + puing(800, 1650, t, UTANG_T), 1.05))
        sh = shake(t, UTANG_T, 0.55, 34)
        if name == "monster_snap":
            # kamera 'nyambar' ke tiap monster yang muncul (whip kecil + tahan)
            tg = [(4.4, (0, -60, 1.0))]
            for lab, col, (x, y), t0, tf in MON:
                tg += [(t0 - 0.02, None), (t0 + 0.12, (x - 800, y - 1200, 1.55))]
            pts = []
            last = tg[0][1]
            for tt, v in tg:
                pts.append((tt, last if v is None else v))
                if v is not None:
                    last = v
            pts.append((6.2, (0, -80, 1.15)))
            cx, cy, zz = keys(t, pts)
            out["cam"] = dict(x=cx + hx, y=cy + hy, z=0, zoom=zz, roll=hr + 3 * math.sin(t * 2))
        elif name == "pahlawan":
            out["cam"] = dict(x=hx + keys(lt, [(0, 120), (2.2, -60)]), y=keys(lt, [(0, 160), (2.2, 40)]) + hy, z=keys(lt, [(0, -0.1), (2.2, 0.3)]),
                              zoom=1.0, roll=keys(lt, [(0, -6), (2.2, -2)]) + hr)
        elif name == "bayar_koin":
            # kamera mengikuti koin (pan bergantian ke kiri-kanan)
            follow = [(8.4, (60, -120))] + [(tf - 0.1, ((x - 800) * 0.55, (y - 1200) * 0.5 - 100)) for _, _, (x, y), _, tf in MON] + [(10.25, (0, -150))]
            cx, cy = keys(t, follow)
            out["cam"] = dict(x=cx + hx, y=cy + hy, z=0.18, zoom=1.0, roll=hr + 0.02 * cx)
        elif name == "jatuh":
            out["cam"] = dict(x=hx + sh[0], y=keys(t, [(10.25, -40), (10.45, -520), (10.6, -420), (11.0, -260)]) + sh[1],
                              z=0.05, zoom=0.92, roll=hr + sh[2] * 2)
            out["post"]["flash"] = 0.5 * max(0.0, 1 - (t - UTANG_T) / 0.12) if t >= UTANG_T else 0
        else:  # raksasa: sudut rendah ke monster raksasa
            out["cam"] = dict(x=hx + keys(lt, [(0, 60), (1.6, -40)]), y=keys(lt, [(0, -260), (1.6, -360)]) + hy, z=keys(lt, [(0, 0.0), (1.6, 0.18)]),
                              zoom=1.05, roll=keys(lt, [(0, 4), (1.6, 7)]) + hr)

    elif name == "cu_kaget":
        out["post"].update(tint=(255, 80, 80, 0.28))
        L += room(blur_wall=18, blur_floor=14)
        L.append(dyn(monster(800, 820, t, UTANG_T - 0.15, "UTANG TEMAN", "#ff4d6d", size=1.9, drop=True, drop_dur=0.15, munch=True), 1.35, blur=12))
        svg, _ = bimo(800, 1720, t, la=(-60, 40), ra=(60, -40), mood="shock" if lt < 0.9 else "angry")
        L.append(dyn(svg, 1.0))
        out["cam"] = dict(x=hx * 0.6 + 10, y=-150 + hy * 0.6, z=keys(lt, [(0, 0.48), (1.6, 0.58)]), zoom=1.0, roll=hr + 2 * math.sin(t * 9) * (lt < 0.4))

    elif name == "poof":
        k = lt / (b - a)
        L += room(blur_wall=7)
        svg, _ = bimo(800, 1720, t, la=(-30, 20), ra=(30, -20), mood="blank")
        L.append(dyn(svg, 1.0))
        L.append(dyn(asap_besar(t, a, 800, 1150, 22, grow=1.3), 0.9, blur=4))
        L.append(dyn(asap_besar(t, a + 0.05, 700, 1300, 10, seed=3, grow=1.6), 0.55, blur=12))
        out["cam"] = dict(x=hx, y=-60 + hy, z=keys(lt, [(0, 0.1), (1.0, -0.05)]), zoom=1.0, roll=hr)
        out["post"].update(sat=1 - k)

    elif name == "saldo":
        # HP di depan (tajam) -> rack focus ke wajah Bimo yang kosong
        rf = ease((lt - 1.4) / 0.5)
        L += room(blur_wall=16, blur_floor=12)
        svg, _ = bimo(1000, 1720, t, la=(-20, 15), ra=(40, -60), mood="blank")
        L.append(dyn(svg, 1.0, blur=10 * (1 - rf) + 0.5))
        L.append(dyn(tangan_hp(layar_bank(t, a + 0.15)), 0.62, blur=0.5 + 14 * rf))
        out["cam"] = dict(x=keys(lt, [(0, -120), (3.2, -40)]) + hx * 0.6, y=keys(lt, [(0, -40), (3.2, -110)]) + hy * 0.6,
                          z=keys(lt, [(0, 0.05), (3.2, 0.25)]), zoom=1.0, roll=hr)
        out["post"].update(sat=0.0, bright=0.95)

    elif name == "sepi_lebar":
        # crane mundur pelan: kamar kosong, debu di berkas cahaya, rumput kering lewat
        L += room(blur_wall=2.5, bed=True)
        svg, _ = bimo(900, 1720, t, la=(-15, 10), ra=(15, -10), mood="blank")
        L.append(dyn(svg, 1.0))
        tx = -300 + (t - 18.9) * 520
        L.append(dyn(rumput_kering(tx, 1640 - 40 * abs(math.sin(t * 6)), t * 400, 1.0), 1.0))
        L.append(dyn(motes(t, 920, 1000), 1.2))
        out["cam"] = dict(x=keys(lt, [(0, 60), (2.8, -60)]) + hx * 0.4, y=keys(lt, [(0, -40), (2.8, -160)]) + hy * 0.4,
                          z=keys(lt, [(0, 0.15), (2.8, -0.12)]), zoom=1.0, roll=hr * 0.5)
        out["post"].update(sat=0.0, rays=(920, 700, 0.45, (255, 255, 255)))

    elif name == "rumput_dekat":
        # kamera rendah di lantai: rumput kering besar lewat dekat kamera, Bimo kecil di belakang
        L += room(blur_wall=10, blur_floor=1.0)
        svg, _ = bimo(800, 1720, t, la=(-15, 10), ra=(15, -10), mood="blank", s=1.0)
        L.append(dyn(svg, 1.35, blur=5))
        tx = 1900 - (t - 21.2) * 900
        L.append(dyn(rumput_kering(tx, 1880 - 70 * abs(math.sin(t * 5)), -t * 300, 2.2), 0.65, blur=2))
        L.append(dyn(motes(t, 800, 1300, 30, seed=3), 0.8, blur=2))
        out["cam"] = dict(x=keys(lt, [(0, -80), (2.4, 80)]) + hx * 0.5, y=keys(lt, [(0, 250), (2.4, 220)]) + hy * 0.5, z=0.1, zoom=1.0, roll=hr - 2)
        out["post"].update(sat=0.0, rays=(920, 700, 0.3, (255, 255, 255)))

    elif name == "mie":
        L += room(blur_wall=6)
        slurp = 18 * abs(math.sin(lt * 5))
        svg, hands = bimo(800, 1720 + 120, t, la=(-60, 60), ra=(70, -30 - slurp * 0.6), mood="happy" if lt < 2.4 else "normal")
        L.append(dyn(svg, 1.0))
        L.append(dyn(low_table(800, 1580) + noodle_cup(610, 1580, t) + uap(610, 1440, t)
                     + f'<g transform="translate(1000,1540) rotate(-8)">{C.PHONE.replace("<g>", "<g transform=\"scale(2.2)\">", 1)}</g>', 0.9))
        L.append(static("kursi_fg", kursi_depan(1450, 2300, 1.4), 0.55, 1600, 2400, blur=14))
        out["cam"] = dict(x=keys(lt, [(0, 160), (3.0, -140)]) + hx, y=-30 + hy, z=keys(lt, [(0, 0.1), (3.0, 0.24)]), zoom=1.0, roll=hr)
        out["post"].update(rays=(920, 700, 0.3, (255, 220, 150)))

    elif name == "hp_tagihan":
        L += room(blur_wall=18, blur_floor=12)
        L.append(dyn(low_table(800, 1580), 1.0, blur=8))
        vib = 5 * math.sin(t * 90) if 26.6 <= t < 27.4 else 0
        L.append(dyn(f'<g transform="rotate({vib:.1f} 800 1150)">' + tangan_hp(layar_notif(t, 26.62, "PENGINGAT", "Tagihan jatuh tempo BESOK", col="#e5484d"))
                     .replace('fill="#e7b58c"', 'fill="#e7b58c" opacity="0"') + '</g>', 0.62))
        snap = ease_out((t - 26.62) / 0.18)
        out["cam"] = dict(x=hx * 0.5, y=-60 + hy * 0.5, z=0.05 + 0.18 * snap, zoom=1.0, roll=hr + 3 * snap)

    elif name == "crash_zoom":
        L += room(blur_wall=20, blur_floor=16)
        svg, _ = bimo(800, 1720 + 120, t, la=(-130, -40), ra=(130, 40), mood="despair")
        L.append(dyn(low_table(800, 1580) + noodle_cup(610, 1580, t), 0.9, blur=8))
        L.append(dyn(svg, 1.0))
        cz = ease_out((t - 27.95) / 0.35)
        sh = shake(t, 28.0, 2.3, 14)
        out["cam"] = dict(x=sh[0] + hx * 0.4, y=keys(t, [(27.9, -40), (28.3, 0)]) + sh[1], z=0.62 * cz, zoom=1.0, roll=sh[2] * 3 + hr)
        out["post"].update(tint=(120, 120, 255, 0.18 * cz), vignette=True)
        out["ui_extra"] = garis_cepat(t, k=min(1.0, cz * 1.3)) if t > 27.95 else ""

    elif name == "roket":
        L.append(static("langit", langit_malam(), 6.0, 2600, 3600))
        L.append(static("kota", kota_jauh(), 3.2, 2600, 3000, blur=2))
        L.append(static("atap", atap(), 1.0, 2400, 2600))
        up = max(0.0, lt - 0.35)
        ry = 1600 - 900 * up ** 1.6
        look, _ = C.person(0, 40, s=0.6, la=(-150, -10), ra=(150, 10), mood="despair" if lt < 0.9 else "happy", talk=0, shadow=False, **BIMO)
        L.append(dyn(asap_besar(t, a + 0.2, 800, 1680, 20, seed=11, col="#cfd3e0", grow=1.2, rise=60), 1.05, blur=2))
        L.append(dyn(f'<g transform="translate(800,{ry:.0f})">{roket_kardus(t, look, 4 * math.sin(t * 9))}</g>', 1.0))
        L.append(dyn(asap_besar(t, a + 0.35, 900, 1900, 10, seed=12, col="#e4e7f1", grow=1.8), 0.55, blur=14))
        sh = shake(t, a + 0.2, 1.6, 22)
        out["cam"] = dict(x=sh[0], y=keys(lt, [(0, 120), (1.95, -420)]) + sh[1], z=keys(lt, [(0, 0.0), (1.95, -0.1)]), zoom=1.0, roll=sh[2] * 2 + 3)
        out["post"].update(bloom=0.6)

    elif name == "angkasa":
        L.append(static("bintang", langit_malam(seed=9), 8.0, 2600, 3600))
        L.append(static("planet", planet(), 4.0, 2600, 3400))
        k = (t - a) / (b - a)
        look, _ = C.person(0, 40, s=0.6, la=(-150, -10), ra=(150, 10), mood="happy", talk=0, shadow=False, **BIMO)
        L.append(dyn(f'<g transform="translate({500 + 360 * k:.0f},{1500 - 420 * k:.0f}) scale({1 - 0.45 * k:.2f})">{roket_kardus(t, look, -25)}</g>', 1.0))
        out["cam"] = dict(x=keys(lt, [(0, -60), (2.3, 60)]), y=keys(lt, [(0, 0), (2.3, -60)]), z=keys(lt, [(0, 0.0), (2.3, 0.15)]), zoom=1.0, roll=1.5 * math.sin(t))
        out["post"].update(bloom=0.5)

    ui = ui_title(t) + out.pop("ui_extra", "") + ui_caption(t) + wm()
    out["ui"] = ui
    return out


# ------------------------------------------------------------------ audio
def audio_plan():
    cuts = [s[0] for s in SHOTS[1:]]
    sfx = [("ding", 0.35), ("whoosh", 1.2), ("boing", 1.95), ("pop", 2.05)] + [("whoosh", c - 0.06, 0.55) for c in cuts if c not in (1.25,)]
    sfx += [("pop", m[3]) for m in MON] + [("boing", UTANG_T), ("sadtrombone", 15.3, 1.0), ("ding", 15.35),
            ("krik", 19.5), ("krik", 21.0), ("tss", 23.35), ("ding", 26.62), ("boing", 27.0), ("sting", 28.0),
            ("roket", 30.5), ("pop", 32.3), ("tss", 32.45), ("pop", 8.45)]
    real = [("koin_1", m[4], -4) for m in MON] + [("puing_jatuh", UTANG_T, -8), ("angin_melolong", 18.6, -10, 23.2)]
    return dict(dur=DUR, lines=[(f, a, b, v) for _, _, f, a, b, v in LINES], sfx=sfx, real=real,
                duck=[[14.2, 23.6, 0.15], [27.0, 30.3, 0.25]])


if __name__ == "__main__":
    if sys.argv[1] == "--still":
        P.still(S, float(sys.argv[2]), sys.argv[3])
    elif sys.argv[1] == "--audio":
        print(json.dumps(audio_plan()))
    else:
        P.render(os.path.abspath(__file__), "S", DUR, sys.argv[1])
