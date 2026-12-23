"""Ukur 'kehidupan' video: python3 agen/ukur_gerak.py video.mp4
rata-rata selisih piksel antar-frame (5 fps, 36x64), % frame hampir diam (<3), jumlah ganti shot (>38)."""
import sys, subprocess, numpy as np
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vf", "fps=5,scale=36:64", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                     check=True, capture_output=True).stdout
d = np.frombuffer(raw, np.uint8).reshape(-1, 64, 36, 3).astype(int)
m = np.abs(np.diff(d, axis=0)).mean(axis=(1, 2, 3)); dur = len(d) / 5
cuts = int((m > 38).sum())
print(f"gerak rata-rata {m.mean():.1f} (target ≥12) | diam {100 * (m < 3).mean():.0f}% (target ≤15%) | ganti shot {cuts} (≈1 per {dur / max(1, cuts):.1f} dtk, target ≤2)")
