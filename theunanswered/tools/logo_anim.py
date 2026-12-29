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


LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rebranding', 'logo3d', 'teks_lentera.jpg')
FM = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'


def _logo_img():
    return cv2.imread(LOGO)


class EndCard:
    """Kartu penutup logo resmi (teks_lentera): panggung gelap, lampu sorot menyala dari atas,
    lentera berkedip, tulisan muncul blur-ke-tajam, kilau cahaya melintas, bara melayang."""

    def __init__(self, cta="IKUTI UNTUK MISTERI BERIKUTNYA"):
        im = cv2.resize(_logo_img(), (W, H), interpolation=cv2.INTER_CUBIC)
        s = W / 786.0
        self.img = im.astype(np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.ty0, self.ty1 = int(640 * s), int(800 * s)          # pita tulisan + tagline
        self.lx, self.ly = int(393 * s), int(590 * s)           # pusat lentera
        band = np.zeros((H, W), np.float32); band[self.ty0:self.ty1] = 1
        self.band = cv2.GaussianBlur(band, (0, 0), 6)[..., None]
        cone = np.clip(1 - np.abs(xx - W / 2) / (90 + yy * 0.22), 0, 1) * np.clip(1 - yy / (H * 0.62), 0, 1)
        self.cone = cv2.GaussianBlur(cone, (0, 0), 25)[..., None]
        lr = np.hypot(xx - self.lx, yy - self.ly)
        self.lglow = np.exp(-(lr / 60) ** 2)[..., None]
        self.blur = cv2.GaussianBlur(self.img, (0, 0), 14)
        lum = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
        tm = cv2.GaussianBlur(np.clip((lum - 55) / 90, 0, 1), (0, 0), 1.5)[..., None] * self.band
        self.tm = tm
        self.bgimg = self.img * (1 - tm) + np.array([24, 22, 22], np.float32) * tm
        self.xx = xx
        self.cta = glyph(cta, font(FM, 34, True), (200, 205, 210), 8)
        self.emb = Embers(45, 7, (int(150 * s), int(450 * s), int(640 * s), int(900 * s)))

    def frame(self, t, under=None, dim=0.92):
        fl = flicker(t)
        spot = ease(t / 0.5)                                    # lampu sorot nyala
        lamp = ease((t - 0.25) / 0.35) * fl                     # lentera menyala
        txt = ease((t - 0.55) / 0.6)                            # tulisan blur -> tajam
        bg_l = 0.10 + 0.90 * spot
        img = self.img
        tx = cv2.addWeighted(self.blur, 1 - txt, self.img, txt, 0)
        tmb = cv2.GaussianBlur(self.tm, (0, 0), 1 + 10 * (1 - txt))[..., None] if txt < 1 else self.tm
        base = self.bgimg * bg_l * (1 - tmb) + tx * tmb * txt
        base = base * (1 - self.lglow * (1 - lamp)) if t < 1.2 else base
        base += self.cone * spot * 18
        # kilau cahaya melintas di tulisan
        sp = (t - 1.25) / 0.7
        if 0 < sp < 1:
            sx = -200 + (W + 400) * sp
            sweep = np.exp(-((self.xx - sx - (self.xx * 0) ) / 70) ** 2)[..., None] * self.band
            base += sweep * 120 * (img / 255.0)
        base += self.lglow * np.array([40, 120, 255], np.float32) * 0.35 * lamp
        if under is not None:
            a = ease(t / 0.35) * dim
            base = under.astype(np.float32) * (1 - a) + base * a
        fr = np.clip(base, 0, 255).astype(np.uint8)
        self.emb.draw(fr, t, ease((t - 0.4) / 0.6) * 0.6)
        ca = ease((t - 1.7) / 0.4) * (0.85 + 0.15 * fl)
        over(fr, self.cta, (W - self.cta.shape[1]) / 2, 1500, ca)
        return fr


class Watermark:
    """Watermark logo resmi (lentera + THE UNANSWERED), tanpa kotak, lentera berkedip."""

    def __init__(self, width=400, tagline=False):
        c = _logo_img()[535:(800 if tagline else 770), 115:672]
        lum = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY).astype(np.float32)
        hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
        a = np.clip((lum - 75) / 110, 0, 1)
        a = np.maximum(a, np.clip((hsv[..., 2].astype(np.float32) - 120) / 80, 0, 1) * (hsv[..., 1] > 90))
        col = c.astype(np.float32)
        col = np.where((hsv[..., 1] > 90)[..., None], col, np.clip(col * 1.25, 0, 255))
        rgba = np.dstack([col, a * 255]).astype(np.uint8)
        s = width / rgba.shape[1]
        self.img = cv2.resize(rgba, (width, int(rgba.shape[0] * s)), interpolation=cv2.INTER_AREA)
        qm = np.zeros(self.img.shape[:2], np.uint8)
        lx0, lx1, ly1 = int((372 - 115) * s), int((416 - 115) * s), int((635 - 535) * s)
        qm[:ly1, lx0:lx1] = self.img[:ly1, lx0:lx1, 3]
        self.qmask = qm

    def paste(self, fr, t, x=None, y=250, alpha=0.95):
        h, w = self.img.shape[:2]; x = (W - w) // 2 if x is None else x
        fl = flicker(t, 2)
        if not hasattr(self, 'sh2'):
            al = self.img[..., 3]; pad = 30
            big = np.zeros((h + 2 * pad, w + 2 * pad), np.float32); big[pad:pad + h, pad:pad + w] = al / 255
            big = np.maximum(cv2.GaussianBlur(big, (0, 0), 10) * 2.2, cv2.GaussianBlur(cv2.dilate(big, np.ones((5, 5))), (0, 0), 2.5))
            self.sh2 = np.clip(big, 0, 1)[..., None]; self.pad = pad
        pd = self.pad; y0, x0 = y - pd, x - pd
        roi = fr[y0:y0 + h + 2 * pd, x0:x0 + w + 2 * pd].astype(np.float32)
        fr[y0:y0 + h + 2 * pd, x0:x0 + w + 2 * pd] = (roi * (1 - 0.75 * alpha * self.sh2)).astype(np.uint8)
        add_glow(fr, self.qmask, x, y, (40, 140, 255), 0.9 * fl * alpha, 16)
        over(fr, self.img, x, y, alpha * (0.85 + 0.15 * fl))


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
