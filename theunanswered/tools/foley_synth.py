"""Foley tambahan yang tidak ada di bank rekaman (organik, berbasis noise — BUKAN nada).
rip(dur, seed)  : kain/kanvas/tenda sobek (rangkaian serat putus, band 200 Hz–7 kHz).
ice_grains(src) : butiran langkah di salju beku/ES dari rekaman langkah salju (dicerahkan + klik kerak es).
Contoh pemakaian: lihat tools/contoh_25d_dyatlov.py dan demo v4 (23 Des)."""
import numpy as np
from scipy.signal import butter, sosfilt
SR = 44100
def _bp(x, lo, hi, sr=SR): return sosfilt(butter(4, [lo, hi], btype='band', fs=sr, output='sos'), x)
def _hp(x, f, sr=SR): return sosfilt(butter(4, f, btype='high', fs=sr, output='sos'), x)
def rip(dur=0.8, seed=0, sr=SR):
    r = np.random.default_rng(seed); m = int(dur * sr); out = np.zeros(m); t = 0.0
    while t < dur:
        k = t / dur; gap = 0.006 + 0.02 * (abs(k - 0.35) ** 1.5)
        L = int(r.uniform(0.004, 0.018) * sr); j = int(t * sr)
        if j + L < m: out[j:j + L] += r.standard_normal(L) * np.hanning(L) * r.uniform(0.4, 1.0)
        t += gap * r.uniform(0.6, 1.4)
    body = _bp(out, 900, 7000) + _bp(out, 200, 900) * 0.5
    env = np.minimum(1, np.arange(m) / (0.02 * sr)) * np.exp(-np.arange(m) / sr * 1.2)
    x = body * env; return x / (np.abs(x).max() + 1e-9)
def ice_grains(src, n=10, seed=7, sr=SR):
    r = np.random.default_rng(seed); env = np.convolve(np.abs(src), np.ones(441) / 441, 'same')
    picks = []
    for i in np.argsort(env)[::-1]:
        if i < 2000 or i > len(src) - 9000: continue
        if all(abs(i - p) > 11000 for p in picks): picks.append(int(i))
        if len(picks) >= n: break
    out = []
    for p in picks:
        g = src[p - 1200:p + 7300] * np.hanning(8500); g = _hp(g, 1400) + g * 0.35
        clk = np.zeros(8500)
        for _ in range(r.integers(3, 7)):
            j = r.integers(1000, 4000); L = r.integers(60, 220); clk[j:j + L] += r.standard_normal(L) * np.hanning(L)
        out.append(g / np.sqrt((g ** 2).mean() + 1e-9) * 0.22 + _hp(clk, 3000) * 0.35)
    return out
