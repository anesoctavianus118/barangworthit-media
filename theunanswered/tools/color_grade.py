#!/usr/bin/env python3
"""Grade warna 'B' The Unanswered (disetujui pemilik 23 Des 2026): 3 warna —
TEAL di bayangan, AMBER/emas di cahaya (glow hangat di sumber cahaya), MERAH darah hanya aksen di momen seram.
Pemakaian:
  from color_grade import grade          # per frame (BGR uint8), panggil sebelum teks/subtitle & watermark
  python3 color_grade.py in.mp4 out.mp4  # terapkan ke video jadi (audio disalin)
  python3 color_grade.py --still in.png out.png
"""
import cv2, numpy as np, subprocess, sys
_x = np.arange(256) / 255.0
_LUT = (np.clip(0.5 + ((_x ** 0.6) - 0.5) * 1.22, 0, 1) * 255).astype(np.uint8)  # angkat midtone + kontras
_SH = np.array([0.09, 0.06, -0.06], np.float32)   # BGR: bayangan teal
_HI = np.array([-0.10, 0.03, 0.12], np.float32)   # BGR: sorotan emas
_WARM = np.array([0.05, 0.45, 1.0], np.float32)   # BGR amber

def grade(im, glow=0.35, sat=1.15, red_accent=0.0):
    """im BGR uint8. red_accent 0..1 untuk momen paling seram (tepi merah redup)."""
    im = cv2.GaussianBlur(im, (3, 3), 0)  # redam grain yang ikut terangkat
    im = cv2.LUT(im, _LUT)
    f = im.astype(np.float32) * (1 / 255)
    Y = 0.299 * f[..., 2] + 0.587 * f[..., 1] + 0.114 * f[..., 0]
    h, w = Y.shape
    sm = cv2.resize(Y, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    m = (sm > np.percentile(sm, 97)).astype(np.float32)
    g = cv2.GaussianBlur(m, (0, 0), 18)
    g = cv2.resize(g / (g.max() + 1e-6), (w, h))[..., None] * glow
    f = f * (1 - g) + (Y[..., None] * 0.6 + 0.4) * _WARM * g
    Y = (0.299 * f[..., 2] + 0.587 * f[..., 1] + 0.114 * f[..., 0])[..., None]
    f = f + _SH * (1 - Y) ** 2 + _HI * Y ** 1.5
    if red_accent > 0:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
        v = np.clip((r - 0.6) / 0.6, 0, 1)[..., None] * red_accent
        f = f * (1 - 0.5 * v) + np.array([0.02, 0.02, 0.35], np.float32) * v
    im = (np.clip(f, 0, 1) * 255).astype(np.uint8)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=sat)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

def video(src, dst, crf="24"):
    cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    w = int(cap.get(3)); h = int(cap.get(4))
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
        "-r", str(fps), "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", crf, "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", dst],
        stdin=subprocess.PIPE)
    while True:
        ok, fr = cap.read()
        if not ok: break
        p.stdin.write(grade(fr).tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    if sys.argv[1] == "--still":
        cv2.imwrite(sys.argv[3], grade(cv2.imread(sys.argv[2])))
    else:
        video(sys.argv[1], sys.argv[2])
