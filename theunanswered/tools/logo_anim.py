"""Logo bergerak The Unanswered.

python3 logo_anim.py out.mp4 [detik]     -> kartu logo 1080x1920 (default 3.0 dtk) dengan suara
Dipakai juga sebagai modul:
    from logo_anim import Watermark, EndCard
    wm = Watermark(); wm.paste(frame_bgr, t)        # watermark kecil berkedip (pojok kanan atas)
    ec = EndCard();   ec.frame(t, under=frame_bgr)  # kartu penutup animasi di atas frame
"""
import sys, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
F = '/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio[wght].ttf'
FI = '/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio-Italic[wght].ttf'
GOLD = (48, 194, 242)      # BGR #f2c230
CREAM = (192, 220, 233)    # #e9dcc0
RED = (42, 48, 181)        # #b5302a
TEAL = (178, 184, 143)     # #8fb8b2
BG = (28, 26, 13)          # #0d1a1c


def font(path, size, bold=False):
    f = ImageFont.truetype(path, size)
    try: f.set_variation_by_name('Bold' if bold else 'Regular')
    except Exception: pass
    return f


def glyph(text, f, color_bgr, pad=40):
    """RGBA (BGRA) layer of text, tight with padding."""
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    im = Image.new('L', (r - l + pad * 2, b - t + pad * 2), 0)
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=f, fill=255)
    a = np.array(im)
    out = np.zeros(a.shape + (4,), np.uint8); out[..., :3] = color_bgr; out[..., 3] = a
    return out


def over(dst, src, x, y, alpha=1.0):
    """alpha-composite BGRA src onto BGR dst at top-left x,y (clipped)."""
    h, w = src.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0 or alpha <= 0: return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    a = s[..., 3:4].astype(np.float32) / 255 * alpha
    roi = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = (roi * (1 - a) + s[..., :3] * a).astype(np.uint8)


def add_glow(dst, mask, x, y, color_bgr, strength, sigma):
    """additive glow from a single-channel mask placed at x,y."""
    h, w = mask.shape
    big = np.zeros((h + 4 * sigma, w + 4 * sigma), np.float32)
    big[2 * sigma:2 * sigma + h, 2 * sigma:2 * sigma + w] = mask.astype(np.float32) / 255
    sm = cv2.resize(big, (big.shape[1] // 4, big.shape[0] // 4))
    sm = cv2.GaussianBlur(sm, (0, 0), sigma / 4)
    g = cv2.resize(sm, (big.shape[1], big.shape[0])) * strength
    layer = np.dstack([g * c for c in color_bgr])
    gx, gy = int(x) - 2 * sigma, int(y) - 2 * sigma
    x0, y0 = max(0, gx), max(0, gy)
    x1, y1 = min(dst.shape[1], gx + layer.shape[1]), min(dst.shape[0], gy + layer.shape[0])
    if x1 <= x0 or y1 <= y0: return
    roi = dst[y0:y1, x0:x1].astype(np.float32) + layer[y0 - gy:y1 - gy, x0 - gx:x1 - gx]
    dst[y0:y1, x0:x1] = np.clip(roi, 0, 255).astype(np.uint8)


def flicker(t, seed=0):
    """api lentera: denyut tak beraturan 0.75..1.15"""
    return 0.92 + 0.10 * np.sin(t * 7.3 + seed) * np.sin(t * 3.1 + 1.7 * seed) + 0.06 * np.sin(t * 17.0 + seed * 2)


def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


class Embers:
    def __init__(self, n=70, seed=4, area=(0, 0, W, H)):
        r = np.random.default_rng(seed); self.a = area
        self.x = r.uniform(area[0], area[2], n); self.y0 = r.uniform(area[1], area[3], n)
        self.v = r.uniform(40, 120, n); self.s = r.uniform(1.5, 4.5, n); self.ph = r.uniform(0, 6.3, n)

    def draw(self, fr, t, alpha=1.0):
        hh = self.a[3] - self.a[1]
        lay = np.zeros((fr.shape[0] // 2, fr.shape[1] // 2, 3), np.uint8)
        for x, y0, v, s, ph in zip(self.x, self.y0, self.v, self.s, self.ph):
            y = self.a[1] + (y0 - self.a[1] - v * t) % hh
            xx = x + 18 * np.sin(t * 1.3 + ph)
            b = alpha * (0.4 + 0.6 * abs(np.sin(t * 3 + ph)))
            cv2.circle(lay, (int(xx / 2), int(y / 2)), max(1, int(s / 2)), tuple(int(c * b) for c in (70, 170, 255)), -1, cv2.LINE_AA)
        lay = cv2.resize(lay, (fr.shape[1], fr.shape[0]))
        glow = cv2.GaussianBlur(lay, (0, 0), 4)
        cv2.add(fr, cv2.add(lay, glow), dst=fr)


class EndCard:
    """Kartu penutup: '?' menyala seperti api, tulisan muncul huruf demi huruf, garis merah tergambar."""

    def __init__(self, cta="Ikuti, Penjaga Lentera"):
        self.q = glyph('?', font(F, 520, True), GOLD)
        self.the = [glyph(c, font(F, 92), CREAM, 10) for c in 'THE']
        self.un = [glyph(c, font(F, 94), CREAM, 6) for c in 'UNANSWERED']
        self.tag = glyph('Misteri & Legenda', font(FI, 50), TEAL)
        self.cta = glyph(cta, font(F, 58, True), GOLD)
        self.emb = Embers()
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.vig = (1 - 0.6 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2, 0, 1))[..., None]
        r = np.random.default_rng(9)
        fog = cv2.GaussianBlur(r.random((H // 16, W // 8)).astype(np.float32), (0, 0), 3)
        fog = (fog - fog.min()) / (fog.max() - fog.min())
        self.fog = (cv2.resize(fog, (W * 2, H)) ** 2 * 50).astype(np.uint8)

    def _row(self, letters, spacing):
        ws = [g.shape[1] for g in letters]; tot = sum(ws) + spacing * (len(ws) - 1)
        xs, x = [], (W - tot) / 2
        for w in ws: xs.append(x); x += w + spacing
        return xs

    def frame(self, t, under=None, dim=0.88):
        if under is None:
            fr = np.full((H, W, 3), BG, np.uint8)
        else:
            a = ease(t / 0.4) * dim
            fr = cv2.addWeighted(under, 1 - a, np.full_like(under, BG), a, 0)
        off = int(t * 25) % W
        f1 = self.fog[:, off:off + W]; fr = cv2.add(fr, cv2.merge([f1 // 2, f1 // 2, f1 // 3]))
        # "?" menyala
        qa = ease(t / 0.35); fl = flicker(t)
        qh, qw = self.q.shape[:2]; qx, qy = (W - qw) / 2, 330
        if qa > 0:
            add_glow(fr, self.q[..., 3], qx, qy, (30, 120, 255), 1.6 * qa * fl, 110)
            add_glow(fr, self.q[..., 3], qx, qy, (70, 200, 255), 0.9 * qa * fl, 26)
            over(fr, self.q, qx + 3 * np.sin(t * 9) * (1 - qa), qy, qa)
        # THE
        xs = self._row(self.the, 34)
        for i, (g, x) in enumerate(zip(self.the, xs)):
            a = ease((t - 0.35 - i * 0.06) / 0.25); over(fr, g, x, 1000 + 20 * (1 - a), a)
        xs = self._row(self.un, 4)
        for i, (g, x) in enumerate(zip(self.un, xs)):
            a = ease((t - 0.55 - i * 0.045) / 0.25); over(fr, g, x, 1110 + 20 * (1 - a), a)
        # garis merah
        lp = ease((t - 1.05) / 0.45)
        if lp > 0:
            x0, x1 = 150, 150 + int((W - 300) * lp)
            cv2.line(fr, (x0, 1278), (x1, 1278), RED, 6, cv2.LINE_AA)
            add_glow(fr, np.full((6, max(1, x1 - x0)), 255, np.uint8), x0, 1275, (40, 40, 200), 0.5, 12)
        ta = ease((t - 1.35) / 0.4); over(fr, self.tag, (W - self.tag.shape[1]) / 2, 1300, ta)
        ca = ease((t - 1.7) / 0.4) * (0.85 + 0.15 * fl)
        over(fr, self.cta, (W - self.cta.shape[1]) / 2, 1460, ca)
        self.emb.draw(fr, t, ease(t / 0.6) * 0.8)
        return (fr.astype(np.float32) * self.vig).astype(np.uint8)


class Watermark:
    """Watermark kecil: '?' emas berdenyut seperti api + nama."""

    def __init__(self, width=210):
        q = glyph('?', font(F, 120, True), GOLD, 12)
        n1 = glyph('THE', font(F, 32, True), CREAM, 4)
        n2 = glyph('UNANSWERED', font(F, 38, True), CREAM, 4)
        w = q.shape[1] + 8 + max(n1.shape[1], n2.shape[1]); h = max(q.shape[0], n1.shape[0] + n2.shape[0])
        base = np.zeros((h, w, 4), np.uint8)

        def put(dst, src, x, y):
            hh, ww = src.shape[:2]; a = src[..., 3:4].astype(np.float32) / 255
            dst[y:y + hh, x:x + ww, :3] = (dst[y:y + hh, x:x + ww, :3] * (1 - a) + src[..., :3] * a).astype(np.uint8)
            dst[y:y + hh, x:x + ww, 3] = np.maximum(dst[y:y + hh, x:x + ww, 3], src[..., 3])
        put(base, q, 0, (h - q.shape[0]) // 2)
        yy = (h - n1.shape[0] - n2.shape[0]) // 2
        put(base, n1, q.shape[1] + 8, yy); put(base, n2, q.shape[1] + 8, yy + n1.shape[0])
        s = width / w
        self.img = cv2.resize(base, (width, int(h * s)), interpolation=cv2.INTER_AREA)
        qm = np.zeros(self.img.shape[:2], np.uint8)
        qw = int(q.shape[1] * s); qm[:, :qw] = self.img[:, :qw, 3]
        self.qmask = qm

    def paste(self, fr, t, x=None, y=250, alpha=0.95):
        h, w = self.img.shape[:2]; x = W - w - 60 if x is None else x
        fl = flicker(t, 2)
        if not hasattr(self, 'shadow'):
            sh = cv2.GaussianBlur(self.img[..., 3], (0, 0), 6).astype(np.float32) / 255
            self.shadow = np.clip(sh * 1.4, 0, 1)[..., None]
        # bayangan lembut (tanpa kotak) supaya terbaca di gambar terang
        if not hasattr(self, 'sh2'):
            al = self.img[..., 3]
            pad = 30
            big = np.zeros((h + 2 * pad, w + 2 * pad), np.float32); big[pad:pad + h, pad:pad + w] = al / 255
            big = np.maximum(cv2.GaussianBlur(big, (0, 0), 10) * 2.2, cv2.GaussianBlur(cv2.dilate(big, np.ones((5, 5))), (0, 0), 2.5))
            self.sh2 = np.clip(big, 0, 1)[..., None]; self.pad = pad
        pd = self.pad; y0, x0 = y - pd, x - pd
        roi = fr[y0:y0 + h + 2 * pd, x0:x0 + w + 2 * pd].astype(np.float32)
        fr[y0:y0 + h + 2 * pd, x0:x0 + w + 2 * pd] = (roi * (1 - 0.8 * alpha * self.sh2)).astype(np.uint8)
        add_glow(fr, self.qmask, x, y, (40, 140, 255), 0.9 * fl * alpha, 18)
        over(fr, self.img, x, y, alpha * (0.82 + 0.18 * fl))


def main():
    out = sys.argv[1]; dur = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
    ec = EndCard(); n = int(dur * FPS)
    tmp = out + '.v.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(cv2.cvtColor(ec.frame(i / FPS), cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); p.wait()
    # suara: nyala api + dentum rendah + lonceng
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sfx_lib as S
    sr = 44100; tr = np.zeros(int(dur * sr)); tt = np.arange(len(tr)) / sr
    tr += 0.45 * np.sin(2 * np.pi * (36 + 30 * np.exp(-tt * 6)) * tt) * np.exp(-tt * 2.2)
    S.place(tr, 'api_whoosh', 0.0, gain=-10, fade=0.01)
    S.place(tr, 'lonceng_pukul', 1.05, gain=-16, fade=0.01)
    tr = tr / max(1.0, np.abs(tr).max() / 0.9)
    from scipy.io import wavfile
    wavfile.write(out + '.wav', sr, (tr * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    os.remove(tmp); os.remove(out + '.wav')
    print('selesai', out)


if __name__ == '__main__':
    main()
