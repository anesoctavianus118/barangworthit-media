#!/usr/bin/env python3
"""Versi bersuara dari contoh_cerita.py: waktu animasi & subtitle disesuaikan dengan narasi.
SPEAK = (mulai, selesai) tiap potongan kalimat di file suara (detik), dari deteksi jeda.
Pakai: python3 contoh_cerita_suara.py out.mp4 | --still T f.png
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import contoh_cerita as C
from cerita import render, still, punch

OFF = 0.35  # suara mulai pada detik ini
SPEAK = [(0.01, 0.88), (1.08, 2.85), (3.39, 4.97), (5.34, 6.71), (7.33, 8.70), (8.96, 11.00), (11.54, 12.52), (12.77, 13.73)]
SPEAK = [(a + OFF, b + OFF) for a, b in SPEAK]
TAIL = 2.0
DUR = round(SPEAK[-1][1] + TAIL, 2)

# titik pemetaan waktu lama (contoh 19 dtk) -> waktu baru (mengikuti suara)
old_k, new_k = [0.0], [0.0]
for (txt, a, b), (sa, sb) in zip(C.SUBS, SPEAK):
    old_k += [a, b - 0.15]; new_k += [sa, sb]
old_k.append(C.DUR); new_k.append(DUR)

def interp(x, xs, ys):
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            k = (x - xs[i]) / (xs[i + 1] - xs[i]) if xs[i + 1] > xs[i] else 0
            return ys[i] + k * (ys[i + 1] - ys[i])
    return ys[-1] if x > xs[-1] else ys[0]

def to_old(t): return interp(t, new_k, old_k)
def to_new(t): return interp(t, old_k, new_k)

def scene(t): return C.scene(to_old(t))

CHUNKS = []
for i, ((txt, a, b), (sa, sb)) in enumerate(zip(C.SUBS, SPEAK)):
    show_end = SPEAK[i + 1][0] - 0.06 if i + 1 < len(SPEAK) else DUR - 0.9
    CHUNKS.append((txt, sa - 0.06, show_end, sa, sb))
TITLES = [(s, big, to_new(a), (to_new(e) if e else None)) for s, big, a, e in C.TITLES]
CUTS = [round(to_new(c), 2) for c in C.CUTS]
MOMENTS = [to_new(1.0), to_new(C.T_RUMAH)] + [to_new(x + 0.5) for x in C.T_ITEMS] + [to_new(16.5)]
def camera(t): return punch(t, MOMENTS, 0.10, 540, 1000)

if __name__ == "__main__":
    if sys.argv[1] == "--still":
        still(scene, float(sys.argv[2]), CHUNKS, TITLES, sys.argv[3], camera=camera)
    else:
        render(scene, DUR, CHUNKS, TITLES, sys.argv[1], camera=camera)
        print(json.dumps({"duration": DUR, "cuts": CUTS, "speech_offset": OFF}))
