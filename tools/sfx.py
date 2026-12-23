#!/usr/bin/env python3
"""Efek suara kecil orisinal (sintesis) ditumpuk di atas musik: pop, ding, whoosh, boing, knock (ketuk pintu), tick (detak jam), bruk (benda runtuh).
Pakai: python3 sfx.py music.wav out.wav "ding:3.2,pop:5.1,whoosh:7.0"
Contoh pemakaian: ding saat trik/centang muncul, pop saat benda muncul, whoosh saat pindah babak,
boing saat tokoh kaget."""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

def make(kind, sr):
    rng = np.random.default_rng(3)
    if kind == "pop":
        tt = np.arange(int(.12 * sr)) / sr
        return .35 * np.sin(2 * np.pi * (500 + 1400 * tt / .12) * tt) * np.exp(-tt * 35)
    if kind == "ding":
        tt = np.arange(int(.9 * sr)) / sr
        return .22 * (np.sin(2 * np.pi * 1568 * tt) + .5 * np.sin(2 * np.pi * 2349 * tt) + .25 * np.sin(2 * np.pi * 3136 * tt)) * np.exp(-tt * 5) * np.minimum(1, tt / .004)
    if kind == "whoosh":
        n = int(.35 * sr); tt = np.arange(n) / sr
        b, a = butter(2, [500 / (sr / 2), 3500 / (sr / 2)], "band")
        return .5 * lfilter(b, a, rng.standard_normal(n)) * np.sin(np.pi * tt / .35) ** 2
    if kind == "boing":
        tt = np.arange(int(.4 * sr)) / sr
        f = 260 + 120 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt * 6)
        return .3 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 7)
    if kind == "knock":  # ketukan pintu: 3 dentuman kayu
        n = int(.75 * sr); out = np.zeros(n)
        for j, st in enumerate((0, .2, .4)):
            tt = np.arange(int(.12 * sr)) / sr; i0 = int(st * sr)
            b, a = butter(2, [120 / (sr / 2), 900 / (sr / 2)], "band")
            hit = lfilter(b, a, rng.standard_normal(len(tt))) * np.exp(-tt * 45) * 1.6 + .5 * np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 40)
            out[i0:i0 + len(tt)] += hit
        return .5 * out
    if kind == "tick":  # detak jam
        tt = np.arange(int(.04 * sr)) / sr
        b, a = butter(2, 2500 / (sr / 2), "high")
        return .35 * lfilter(b, a, rng.standard_normal(len(tt))) * np.exp(-tt * 160)
    if kind == "krik":  # jangkrik (hening canggung)
        n = int(1.2 * sr); tt = np.arange(n) / sr
        env = ((np.sin(2 * np.pi * 3.2 * tt) > 0.55).astype(float)) * (0.5 + 0.5 * np.sin(2 * np.pi * 38 * tt) ** 2)
        return .10 * np.sin(2 * np.pi * 4300 * tt) * env
    if kind == "tss":  # ba-dum-tss (punchline)
        out = np.zeros(int(1.0 * sr))
        for i, (f, at) in enumerate([(180, 0.0), (130, 0.16)]):
            tt = np.arange(int(.18 * sr)) / sr; i0 = int(at * sr)
            out[i0:i0 + len(tt)] += .45 * np.sin(2 * np.pi * f * tt * (1 - tt)) * np.exp(-tt * 18)
        n = int(.6 * sr); i0 = int(.34 * sr); tt = np.arange(n) / sr
        b, a = butter(2, 5000 / (sr / 2), "high")
        out[i0:i0 + n] += .30 * lfilter(b, a, rng.standard_normal(n)) * np.exp(-tt * 7)
        return out
    if kind == "sadtrombone":  # wah wah wah waaah (gagal/sial)
        out = []
        for f0, d in [(392, .32), (370, .32), (349, .32), (330, 1.1)]:
            tt = np.arange(int(d * sr)) / sr
            vib = 1 + (0.02 * np.sin(2 * np.pi * 6 * tt) if d > 1 else np.zeros_like(tt))
            ph = 2 * np.pi * np.cumsum(f0 * vib) / sr
            env = np.minimum(1, tt / .03) * np.exp(-tt * (1.2 if d > 1 else 1.5))
            out.append(.34 * (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph)) * env)
        return np.concatenate(out)
    if kind == "roket":  # gemuruh roket meluncur
        n = int(2.2 * sr); tt = np.arange(n) / sr
        b, a = butter(2, [80 / (sr / 2), 1200 / (sr / 2)], "band")
        return .45 * lfilter(b, a, rng.standard_normal(n)) * np.minimum(1, tt / .2) * np.exp(-tt * 0.9)
    if kind == "sting":  # hentakan dramatis (akor rendah + dentum) untuk momen putus asa
        n = int(1.8 * sr); tt = np.arange(n) / sr
        env = np.minimum(1, tt / .01) * np.exp(-tt * 2.2)
        chord = sum(np.sin(2 * np.pi * f * tt) + .4 * np.sin(4 * np.pi * f * tt) for f in (98, 116.5, 146.8, 196))
        boom = np.sin(2 * np.pi * (60 * np.exp(-tt * 3)) * tt) * np.exp(-tt * 5)
        return .16 * chord * env + .5 * boom
    if kind == "bruk":  # benda (kardus/tumpukan) runtuh: noise low-pass + dentum 60 Hz + 2 pantulan kecil
        n = int(.7 * sr); tt = np.arange(n) / sr; out = np.zeros(n)
        b, a = butter(2, 400 / (sr / 2), "low")
        out += 1.4 * lfilter(b, a, rng.standard_normal(n)) * np.exp(-tt * 9) * np.minimum(1, tt / .004)
        out += .6 * np.sin(2 * np.pi * 60 * tt) * np.exp(-tt * 10)
        for at, g in ((.16, .45), (.27, .25)):
            i0 = int(at * sr); m = int(.1 * sr); t2 = np.arange(m) / sr
            out[i0:i0 + m] += g * lfilter(b, a, rng.standard_normal(m)) * np.exp(-t2 * 40) * 2
        return .5 * out
    raise ValueError(kind)

if __name__ == "__main__":
    sr, m = wavfile.read(sys.argv[1])
    m = m.astype(np.float64) / 32768
    if m.ndim == 1: m = m[:, None]
    for item in filter(None, sys.argv[3].split(",")):
        k, at = item.split(":"); i0 = int(float(at) * sr)
        s = make(k, sr); n = min(len(s), len(m) - i0)
        if n > 0: m[i0:i0 + n] += s[:n, None]
    m /= max(1.0, np.max(np.abs(m)) / 0.95)
    wavfile.write(sys.argv[2], sr, (m * 32767).astype(np.int16))
    print("ok", sys.argv[2])
