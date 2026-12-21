#!/usr/bin/env python3
"""Cocokkan potongan subtitle (chunks) dengan file suara narasi.

Pakai: python3 tools/align.py suara/2026-12-21-1.wav naskah/2026-12-21-1.json
Mencetak JSON: {"duration": d, "speak": [[mulai, selesai], ...]} — satu pasang per chunk,
dalam detik dari awal file suara. Tambahkan offset (mis. 0.35) saat dipakai di video.

Cara kerja: cari jeda (silencedetect), lalu batas antar chunk ditaruh di jeda yang paling
dekat dengan posisi perkiraan berdasarkan jumlah huruf. Kalau jumlah jeda kurang, batas
memakai perkiraan huruf saja.
"""
import json, re, subprocess, sys


def silences(path, noise="-35dB", d=0.12):
    err = subprocess.run(["ffmpeg", "-i", path, "-af", f"silencedetect=noise={noise}:d={d}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return list(zip(st, en))


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout)


def align(wav, chunks):
    dur = duration(wav)
    sil = silences(wav)
    # awal & akhir ucapan
    t0 = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
    t1 = sil[-1][0] if sil and sil[-1][1] >= dur - 0.05 else dur
    gaps = [(a, b) for a, b in sil if a > t0 + 0.2 and b < t1 - 0.2]
    w = [len(c) + 4 for c in chunks]
    tot = sum(w)
    bounds, acc, used = [], 0, set()
    for i in range(len(chunks) - 1):
        acc += w[i]
        guess = t0 + (t1 - t0) * acc / tot
        best = None
        for j, (a, b) in enumerate(gaps):
            if j in used:
                continue
            m = (a + b) / 2
            if (best is None or abs(m - guess) < abs(best[1] - guess)) and abs(m - guess) < 1.2:
                best = (j, m, a, b)
        if best and (not bounds or best[2] > bounds[-1][1]):
            used.add(best[0]); bounds.append((best[2], best[3]))
        else:
            bounds.append((guess - 0.05, guess + 0.05))
    speak, start = [], t0
    for a, b in bounds:
        speak.append([round(start, 2), round(a, 2)]); start = b
    speak.append([round(start, 2), round(t1, 2)])
    return {"duration": round(dur, 2), "speak": speak}


if __name__ == "__main__":
    wav, naskah = sys.argv[1], sys.argv[2]
    chunks = json.load(open(naskah))["chunks"]
    print(json.dumps(align(wav, chunks)))
