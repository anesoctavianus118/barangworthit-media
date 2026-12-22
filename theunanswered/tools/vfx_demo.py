"""Demo vfx.py — 8 frame + klip ledakan/api. python3 demo.py [frames|clip]"""
import sys, time, math, os
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/tools")
import numpy as np, cv2
import vfx
from vfx import W, H, hexc

os.makedirs("/home/claude/work/vfx_demo", exist_ok=True); os.chdir("/home/claude/work/vfx_demo")
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.72 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.58)) ** 2, 0, 1))[:, :, None]
rng = np.random.default_rng(4)
GRAIN = [rng.normal(0, 8, (H // 2, W // 2)).astype(np.float32) for _ in range(4)]
NAVY = np.array(hexc("#0B1626"), np.float32)


def grade(img, t=0):
    f = img.astype(np.float32) * np.array([1.04, 0.98, 0.93]) + np.array([9, 4, 0])
    f *= VIG
    f += cv2.resize(GRAIN[int(t * 30) % 4], (W, H), interpolation=cv2.INTER_NEAREST)[:, :, None]
    return np.clip(f, 0, 255).astype(np.uint8)


def sky(top="#05080F", mid="#0B1626", hor="#1E2A3A", hy=0.6, stars=0.6, seed=1):
    t = np.array(hexc(top), np.float32); m = np.array(hexc(mid), np.float32); h = np.array(hexc(hor), np.float32)
    y = (yy[:, :1] / H) / hy
    c = np.where(y[:, :, None] < 0.6, t + (m - t) * (y[:, :, None] / 0.6), m + (h - m) * np.clip((y[:, :, None] - 0.6) / 0.4, 0, 1))
    img = np.repeat(c, W, axis=1).astype(np.float32)
    r = np.random.default_rng(seed)
    n = int(500 * stars)
    sx, sy = r.integers(0, W, n), r.integers(0, int(H * hy * 0.85), n)
    for x, y_, b in zip(sx, sy, r.random(n)):
        img[y_, x] += 60 * b ** 3 + 10
    tex = cv2.resize(vfx.NA, (W, H)) - 0.5
    img += tex[:, :, None] * 14
    return np.clip(img, 0, 255).astype(np.uint8)


def moon(img, x, y, r):
    vfx.glow(img, x, y, r * 4, (70, 62, 55), 0.5)
    cv2.circle(img, (x, y), r, hexc("#DCE3EA"), -1, cv2.LINE_AA)
    cv2.circle(img, (x + r // 3, y - r // 5), int(r * 0.92), (150, 140, 132), -1, cv2.LINE_AA)  # sabit samar


def poly(img, pts, col, hatch=True):
    pts = np.array(pts, np.int32)
    cv2.fillPoly(img, [pts], col, cv2.LINE_AA)


def ridge(seed, y0, amp, n=14, rough=0.5):
    """garis punggung gunung fraktal (midpoint displacement)."""
    r = np.random.default_rng(seed)
    xs = np.linspace(-60, W + 60, n); ys = y0 + (r.random(n) - 0.5) * amp
    pts = list(zip(xs, ys))
    d = amp * 0.25
    for _ in range(5):
        new = [pts[0]]
        for (x0, y0_), (x1, y1) in zip(pts[:-1], pts[1:]):
            new += [((x0 + x1) / 2, (y0_ + y1) / 2 + (r.random() - 0.5) * d), (x1, y1)]
        pts = new; d *= 0.5
    return [(-60, H + 10)] + [(int(x), int(y)) for x, y in pts] + [(W + 60, H + 10)]


def fogband(img, y, k, t=0, col=(150, 140, 128)):
    n = cv2.resize(vfx.NC, (W, H // 2)); n = np.roll(n, int(t * 30), axis=1)
    n = cv2.resize(n, (W, H))
    a = np.clip(n - 0.3, 0, 1) * k * np.exp(-((yy[:, :1] - y) / 260) ** 2)
    img[:] = (img * (1 - a[:, :, None]) + np.array(col, np.float32) * a[:, :, None]).astype(np.uint8)


def hatch(img, mask_y0, k=0.12):
    """arsir diagonal tipis di area bawah (nuansa graphic novel)."""
    lines = ((xx + yy) % 9 < 1.2).astype(np.float32) * (yy > mask_y0)
    img[:] = np.clip(img * (1 - k * lines[:, :, None]), 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- figur siluet
def hiker(img, x, y, s, rim=(120, 110, 100), lean=0, c=(14, 13, 14)):
    """siluet pendaki berparka berkerudung + ransel + tongkat (tampak belakang 3/4)."""
    def P(pts): return np.array([(int(x + (px + lean * (-py) / 300 * 22) * s), int(y + py * s)) for px, py in pts], np.int32)
    body = [(-30, -318), (-12, -330), (12, -330), (30, -318), (40, -290), (52, -260), (58, -200), (62, -140), (66, -110),
            (40, -104), (36, -60), (34, -8), (40, 0), (14, 0), (10, -70), (4, -104), (-4, -104), (-10, -70), (-14, 0), (-40, 0),
            (-36, -8), (-38, -60), (-42, -104), (-66, -110), (-62, -150), (-56, -210), (-50, -262), (-40, -292)]
    pack = [(-58, -300), (-22, -310), (-18, -170), (-30, -150), (-64, -158), (-70, -230)]
    head = [(-24, -320), (-26, -350), (-16, -372), (0, -378), (16, -372), (26, -352), (24, -320)]
    vfx.glow(img, x, y - 200 * s, 150 * s, (40, 36, 34), 0.5, ry=260 * s)   # cahaya belakang tipis
    for pts in (body, pack, head):
        cv2.fillPoly(img, [P(pts)], c, cv2.LINE_AA)
    cv2.line(img, (int(x + 62 * s), int(y - 150 * s)), (int(x + 100 * s), int(y + 4 * s)), (24, 24, 26), max(2, int(4 * s)), cv2.LINE_AA)
    ov = img.copy()
    cv2.polylines(ov, [P(body), P(head)], True, rim, max(1, int(2 * s)), cv2.LINE_AA)
    cv2.addWeighted(ov, 0.22, img, 0.78, 0, img)


def house(img, x, y, s, win=(40, 70, 120)):
    c = (12, 11, 12)
    body = [(-260, 0), (-260, -330), (0, -560), (260, -330), (260, 0)]
    P = np.array([(int(x + a * s), int(y + b * s)) for a, b in body])
    cv2.fillPoly(img, [P], c, cv2.LINE_AA)
    cv2.rectangle(img, (int(x + 120 * s), int(y - 560 * s)), (int(x + 175 * s), int(y - 400 * s)), c, -1)  # cerobong
    # beranda + atap kecil
    cv2.fillPoly(img, [np.array([(int(x - 320 * s), int(y - 210 * s)), (int(x + 320 * s), int(y - 210 * s)), (int(x + 290 * s), int(y - 250 * s)), (int(x - 290 * s), int(y - 250 * s))])], c, cv2.LINE_AA)
    for wx, wy in [(-170, -170), (110, -170), (-60, -400), (60, -400)]:
        cv2.rectangle(img, (int(x + (wx - 35) * s), int(y + (wy - 55) * s)), (int(x + (wx + 35) * s), int(y + (wy + 45) * s)), win, -1)
        cv2.line(img, (int(x + wx * s), int(y + (wy - 55) * s)), (int(x + wx * s), int(y + (wy + 45) * s)), c, max(1, int(5 * s)))
    cv2.rectangle(img, (int(x - 30 * s), int(y - 150 * s)), (int(x + 30 * s), int(y)), (25, 45, 80), -1)
    cv2.polylines(img, [P], True, (70, 64, 60), 1, cv2.LINE_AA)


def trees(img, y, seed, col=(16, 15, 15), n=9, hmin=300, hmax=600, xr=(-50, W + 50)):
    """siluet cemara bergerigi (lapisan cabang tak beraturan)."""
    r = np.random.default_rng(seed)
    for i in range(n):
        x = int(r.integers(*xr)); h = int(r.integers(hmin, hmax)); w = h * 0.22
        cv2.line(img, (x, y), (x, y - h), col, max(2, h // 80), cv2.LINE_AA)
        k = 14
        for j in range(k):
            yy_ = y - h * 0.12 - (h * 0.88) * j / k
            ww = w * (1 - j / k) ** 0.9 * (0.75 + 0.5 * r.random())
            droop = h * 0.06 * (0.6 + 0.6 * r.random())
            pts = [(x, yy_ - droop * 0.9), (x - ww, yy_ + droop * 0.5), (x - ww * 0.55, yy_ + droop * 0.25), (x, yy_ + droop * 0.4),
                   (x + ww * 0.6, yy_ + droop * 0.3), (x + ww * (0.8 + 0.3 * r.random()), yy_ + droop * 0.55)]
            cv2.fillPoly(img, [np.array(pts, np.int32)], col, cv2.LINE_AA)


def ship(img, x, y, s, col=(20, 18, 18)):
    hull = [(-200, -40), (200, -40), (170, 0), (-170, 0)]
    cv2.fillPoly(img, [np.array([(int(x + a * s), int(y + b * s)) for a, b in hull])], col, cv2.LINE_AA)
    for mx, mh in [(-90, 300), (20, 360), (120, 260)]:
        cv2.line(img, (int(x + mx * s), int(y - 40 * s)), (int(x + mx * s), int(y - mh * s)), col, max(1, int(5 * s)), cv2.LINE_AA)
        for k in range(3):
            yy_ = y - (mh - 30 - k * 80) * s; ww = (70 - k * 8) * s
            cv2.fillPoly(img, [np.array([(int(x + mx * s - ww), int(yy_)), (int(x + mx * s + ww), int(yy_)), (int(x + mx * s + ww * 0.9), int(yy_ + 60 * s)), (int(x + mx * s - ww * 0.9), int(yy_ + 60 * s))])], (40, 38, 36), cv2.LINE_AA)
    cv2.line(img, (int(x + 200 * s), int(y - 40 * s)), (int(x + 330 * s), int(y - 120 * s)), col, max(1, int(3 * s)), cv2.LINE_AA)


def sea(img, hy, t=0, moonx=None):
    for y in range(hy, H):
        d = (y - hy) / (H - hy)
        img[y] = np.array(hexc("#0A1420"), np.float32) * (1 - d * 0.5) + 0
    r = np.random.default_rng(2)
    for i in range(500):
        y = int(hy + (H - hy) * r.random() ** 1.6); L = int(8 + 60 * (y - hy) / (H - hy) * r.random())
        x = int(r.random() * W)
        c = 40 + 50 * r.random()
        if moonx is not None and abs(x - moonx) < 60 + (y - hy) * 0.25: c += 90
        cv2.line(img, (x, y), (x + L, y), (c * 0.95, c * 0.9, c * 0.82), 1, cv2.LINE_AA)


# ---------------------------------------------------------------- adegan
def f_house(t):
    img = sky(hy=0.62, stars=0.3)
    poly(img, ridge(3, 1050, 120), (22, 20, 20))
    trees(img, 1280, 5, (14, 13, 13), 7, 280, 520)
    poly(img, [(0, 1250), (W, 1220), (W, H), (0, H)], (13, 12, 13))
    house(img, 560, 1290, 1.15, win=(10, 10, 12))
    hatch(img, 1250)
    # api di balik jendela (digambar lalu bingkai jendela digambar ulang)
    for (wx, wy), sd in zip([(-170, -170), (110, -170), (-60, -400), (60, -400)], [11, 12, 13, 14]):
        cx, cy = 560 + wx * 1.15, 1290 + (wy + 45) * 1.15
        vfx.fire(img, t, cx, cy, 80, 120, 0.8, seed=sd, smoke=False, embers=False, light=False)
        x0, y0, x1, y1 = int(cx - 40 * 1.15), int(cy - 100 * 1.15), int(cx + 40 * 1.15), int(cy)
        cv2.rectangle(img, (x0 - 6, y0 - 6), (x1 + 6, y1 + 6), (12, 11, 12), 8)
        cv2.line(img, (int(cx), y0), (int(cx), y1), (12, 11, 12), 6)
    vfx.heat_haze(img, t, (250, 300, 880, 900), 5)
    vfx.fire(img, t, 470, 920, 340, 560, 0.95, seed=1, wind=0.15)       # atap terbakar
    vfx.fire(img, t, 720, 860, 240, 420, 0.85, seed=2, wind=0.15)
    vfx.fire(img, t, 330, 1295, 160, 210, 0.7, seed=4, smoke=False)     # semak/beranda
    trees(img, 1560, 9, (8, 8, 9), 2, 900, 1100, xr=(-60, 120))
    return img


def f_explosion(t, t0=0.0):
    img = sky(hy=0.6, stars=0.5)
    moon(img, 820, 300, 50)
    hy = 1150
    sea(img, hy, t, 820)
    ship(img, 300, hy + 8, 0.45)
    vfx.explosion(img, t, t0, 560, hy - 30, 1.1, seed=2, ground_y=hy, water=True)
    return img


def f_cannon(t, t0=0.0):
    img = sky(hy=0.62, stars=0.5)
    moon(img, 230, 420, 38)
    hy = 1180
    sea(img, hy, t, 230)
    fogband(img, hy - 20, 0.35)
    ship(img, 330, hy + 6, 0.75)
    ship(img, 840, hy + 2, 0.4, (26, 24, 24))
    vfx.cannon(img, t, t0 - 0.9, 330 + 200 * 0.75, hy - 26, dir=1, scale=1.2, seed=1, reflect_y=hy)   # asap tembakan pertama
    vfx.cannon(img, t, t0, 330 + 200 * 0.75 - 40, hy - 22, dir=1, scale=1.2, seed=2, reflect_y=hy)
    vfx.cannon(img, t, t0 + 0.02, 840 - 200 * 0.4, hy - 10, dir=-1, scale=0.6, seed=4, reflect_y=hy)
    return img


def mountains(img, t=0, lit=0.0):
    poly(img, ridge(11, 980, 380, 9), (36, 30, 28))
    fogband(img, 1100, 0.45, t)
    poly(img, ridge(12, 1250, 260, 12), (24, 20, 20))
    fogband(img, 1350, 0.35, t)
    poly(img, ridge(13, 1550, 150, 16), (14, 12, 12))


def f_lightning(t, t0=0.0):
    img = sky("#04060C", "#0A1320", "#1A2432", hy=0.5, stars=0.0)
    # awan gelap
    n = cv2.resize(vfx.NA, (W, H)); a = np.clip(n - 0.35, 0, 1) * (yy[:, :1] < 1000) * 0.9
    img[:] = (img * (1 - a[:, :, None]) + np.array([30, 26, 24]) * a[:, :, None]).astype(np.uint8)
    b = vfx.lightning(img, t, t0, seed=3, x0=420, y1=900, sky=0.5)
    mountains(img, t)
    if b > 0: vfx.glow(img, 560, 900, 700, (90, 80, 70), 0.45 * b, ry=260)
    hatch(img, 1500)
    return img


def f_blizzard(t):
    img = sky("#121A24", "#26303C", "#3A4450", hy=0.55, stars=0.0)
    poly(img, ridge(21, 950, 300, 8), (70, 64, 60))
    poly(img, ridge(22, 1300, 200, 10), (110, 104, 100))
    poly(img, [(0, 1500), (W, 1440), (W, H), (0, H)], (150, 146, 142))
    hiker(img, 600, 1560, 1.1, lean=1)
    hiker(img, 380, 1420, 0.6, lean=1)
    vfx.blizzard(img, t, 1.0, seed=2)
    return img


def f_rain(t):
    img = sky("#05080E", "#0B1626", "#182432", hy=0.55, stars=0.0)
    trees(img, 1300, 31, (20, 18, 18), 8, 500, 900)
    fogband(img, 1200, 0.35)
    poly(img, [(0, 1320), (W, 1300), (W, H), (0, H)], (18, 17, 18))
    # genangan memantulkan lentera
    vfx.glow(img, 700, 1560, 220, (30, 60, 110), 0.5, ry=30)
    # tiang lentera
    cv2.line(img, (700, 1310), (700, 900), (14, 13, 13), 10, cv2.LINE_AA)
    cv2.rectangle(img, (676, 860), (724, 920), (14, 13, 13), 3)
    vfx.lantern(img, t, 700, 890, 1.0, seed=2)
    hiker(img, 380, 1500, 0.95)
    vfx.rain(img, t, 1.0, 14, seed=1, ground_y=1330)
    return img


def f_torch(t):
    img = sky("#030408", "#06090F", "#0A0E15", hy=0.9, stars=0.0)
    # dinding batu lorong (bata berbaris, arsir)
    r = np.random.default_rng(7)
    bh = 78
    for row in range(0, 1700 // bh + 1):
        y = row * bh; off = (row % 2) * 90 - 40
        x = off - 180
        while x < W:
            w = int(r.integers(150, 230)); c = 20 + 9 * r.random()
            cv2.rectangle(img, (x + 4, y + 4), (x + w - 4, y + bh - 4), (c, c * 0.96, c * 0.92), -1)
            x += w
    hatch(img, 0, 0.18)
    poly(img, [(0, 1650), (W, 1650), (W, H), (0, H)], (10, 10, 11))
    hiker(img, 540, 1700, 1.3)
    cv2.line(img, (600, 1440), (640, 1170), (16, 14, 14), 12, cv2.LINE_AA)  # gagang obor
    vfx.torch(img, t, 640, 1175, 1.1, seed=3)
    return img


def f_sparks(t, t0=0.4):
    img = sky("#030408", "#070B12", "#0C1119", hy=0.9, stars=0.0)
    poly(img, [(0, 1500), (W, 1480), (W, H), (0, H)], (16, 15, 16))
    # balok terbakar jatuh
    cv2.line(img, (250, 1490), (830, 1380), (30, 34, 40), 34, cv2.LINE_AA)
    cv2.line(img, (250, 1476), (830, 1366), (48, 54, 62), 4, cv2.LINE_AA)
    vfx.fire(img, t, 700, 1395, 200, 300, 0.9, seed=8, smoke=True)
    vfx.sparks(img, t, 520, 1440, t0=t0 - 0.12, seed=2, n=70, speed=700, spread=70)
    vfx.sparks(img, t, 760, 1390, rate=1.2, seed=5, speed=380, spread=40)
    vfx.embers(img, t, 540, 1400, 600, 900, 50, seed=9)
    return img


FR = [("01_rumah_terbakar", f_house, 2.3), ("02_ledakan_laut", f_explosion, 0.5), ("03_meriam", f_cannon, 0.07),
      ("04_petir_gunung", f_lightning, 0.02), ("05_badai_salju", f_blizzard, 1.0), ("06_hujan", f_rain, 1.0),
      ("07_obor", f_torch, 1.3), ("08_percikan", f_sparks, 0.5)]

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "frames"
    if mode == "frames":
        sel = sys.argv[2:]
        for name, fn, t in FR:
            if sel and not any(s in name for s in sel): continue
            fn(t)   # pemanasan cache
            t1 = time.time(); img = fn(t); dt = time.time() - t1
            cv2.imwrite(name + ".png", grade(img, t)); print(name, f"{dt*1000:.0f} ms")
    elif mode == "time":   # waktu per frame (rata-rata) di beberapa t
        for name, fn, t in FR:
            ts = [time.time()]
            for k in range(10): fn(t + k / 30); ts.append(time.time())
            print(name, f"{(ts[-1]-ts[1])/9*1000:.0f} ms/frame")
    elif mode == "clip":
        import subprocess
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                              "-vf", "scale=540:960", "-c:v", "libx264", "-crf", "26", "-pix_fmt", "yuv420p", "clip_ledakan_api.mp4"], stdin=subprocess.PIPE)
        t1 = time.time()
        for i in range(120):
            t = i / 30
            if t < 2.0:
                img = f_explosion(t, 0.4)
                dx, dy = vfx.camera_shake(t, 0.4, 26)
                vfx.shake(img, dx, dy)
            else:
                img = f_house(t)
            fr = grade(img, t)
            p.stdin.write(fr.tobytes())
            if i in (12, 14, 18, 30, 50, 75, 100):
                cv2.imwrite(f"clip_{i:03d}.jpg", fr, [cv2.IMWRITE_JPEG_QUALITY, 80])
        p.stdin.close(); p.wait(); print("clip", f"{(time.time()-t1)/120*1000:.0f} ms/frame")
