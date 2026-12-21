#!/usr/bin/env python3
"""Efek suara horor ORISINAL (sintesis, bebas hak cipta) untuk The Unanswered.
Pakai:  python3 horror_sfx.py in.wav out.wav "langkah:3.2,pintu_banting:7.5,screech:12.0@0.8"
  - in.wav = mix narasi+ambient (mono/stereo, 48k/44.1k); efek ditumpuk lalu dinormalisasi.
  - "nama:detik" atau "nama:detik@volume" (volume default 1.0).
  - Buat demo semua efek:  python3 horror_sfx.py --demo demo.wav
Daftar efek: langkah, langkah_lari, pintu_derit, pintu_banting, ketukan, ledakan, petir, dentum,
  screech, jeritan_jauh, detak, bisikan, rantai, kaca_pecah, riser, stinger, angin, air_tetes, napas.
Aturan: jangan menutupi narasi (taruh di jeda / di bawah -6 dB dari suara), maks 1 efek keras per 10 dtk."""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

def _f(x, sr, lo=None, hi=None):
    if lo and hi: b, a = butter(2, [lo/(sr/2), hi/(sr/2)], "band")
    elif hi: b, a = butter(2, hi/(sr/2), "low")
    else: b, a = butter(2, lo/(sr/2), "high")
    return lfilter(b, a, x)

def _t(d, sr): return np.arange(int(d*sr))/sr
def _env(t, a=.005, k=8): return np.minimum(1, t/a)*np.exp(-t*k)
def _rev(x, sr, dec=1.2, mix=.35):
    n = int(dec*sr); ir = np.random.default_rng(1).standard_normal(n)*np.exp(-np.arange(n)/sr*5/dec)
    w = np.convolve(x, ir*.02)[:len(x)+n]; y = np.zeros(len(w)); y[:len(x)] = x
    return y*(1-mix)+w*mix

def make(kind, sr):
    r = np.random.default_rng(abs(hash(kind)) % 999)
    N = lambda d: r.standard_normal(int(d*sr))
    if kind in ("langkah", "langkah_lari"):
        step, n = (.55, 5) if kind == "langkah" else (.28, 8)
        out = np.zeros(int((step*n+.4)*sr))
        for i in range(n):
            t = _t(.18, sr); thud = np.sin(2*np.pi*(90-40*t)*t)*_env(t, .002, 30)
            scuff = _f(N(.18), sr, 300, 2500)*_env(t, .003, 22)*.5
            s = (thud+scuff)*(.8+.2*r.random()); i0 = int((i*step+r.random()*.03)*sr)
            out[i0:i0+len(s)] += s
        return _rev(out*.6, sr, .9, .3)
    if kind == "pintu_derit":
        t = _t(1.8, sr); f = 180+120*np.sin(2*np.pi*.6*t)+40*np.sin(2*np.pi*7*t)
        x = np.sign(np.sin(2*np.pi*np.cumsum(f)/sr))*.3 + .2*_f(N(1.8), sr, 800, 3000)
        return _rev(_f(x, sr, 300, 2800)*np.sin(np.pi*t/1.8)**.5*.45, sr, 1.0, .3)
    if kind == "pintu_banting":
        t = _t(1.2, sr); body = np.sin(2*np.pi*(70-25*t)*t)*_env(t, .001, 9)
        crack = _f(N(1.2), sr, 200, 5000)*_env(t, .001, 40)
        return _rev((body+crack*.8)*.9, sr, 1.6, .45)
    if kind == "ketukan":
        out = np.zeros(int(1.4*sr))
        for i, d in enumerate([0, .28, .56]):
            t = _t(.2, sr); k = np.sin(2*np.pi*140*t)*_env(t, .001, 35)+_f(N(.2), sr, 500, 3000)*_env(t, .001, 60)*.6
            out[int(d*sr):int(d*sr)+len(k)] += k
        return _rev(out*.7, sr, 1.1, .35)
    if kind == "ledakan":
        t = _t(3.0, sr); low = np.sin(2*np.pi*(55-30*t/3)*t)*_env(t, .003, 1.6)
        rumble = _f(N(3.0), sr, None, 400)*_env(t, .01, 1.3)*3
        crack = _f(N(3.0), sr, 800, 8000)*_env(t, .001, 18)
        return _rev(np.tanh((low+rumble+crack)*1.5)*.9, sr, 2.0, .4)
    if kind == "petir":
        t = _t(4.0, sr); crack = _f(N(4.0), sr, 1500, 9000)*_env(t, .001, 25)
        roll = _f(N(4.0), sr, None, 250)*np.exp(-((t-.9)/1.1)**2)*4
        return np.tanh((crack+roll)*1.3)*.8
    if kind == "dentum":
        t = _t(2.5, sr); x = np.sin(2*np.pi*(48-18*t/2.5)*t)*_env(t, .002, 2.2)+_f(N(2.5), sr, None, 180)*_env(t, .005, 4)
        return _rev(np.tanh(x*1.6)*.9, sr, 2.2, .45)
    if kind == "screech":
        t = _t(1.6, sr); f = 1900+900*np.sin(2*np.pi*.7*t)+300*r.standard_normal(len(t)).cumsum()/sr*30
        x = np.sin(2*np.pi*np.cumsum(f)/sr)+.6*np.sin(2*np.pi*np.cumsum(f*1.497)/sr)+.4*_f(N(1.6), sr, 2000, 7000)
        return _rev(np.tanh(x*1.5)*np.sin(np.pi*t/1.6)**.7*.35, sr, 1.5, .5)
    if kind == "jeritan_jauh":
        t = _t(2.2, sr); f = 620+260*np.sin(np.pi*t/2.2)+25*np.sin(2*np.pi*6*t)
        x = sum(np.sin(2*np.pi*np.cumsum(f*h)/sr)/h for h in (1, 2, 3, 4))
        return _rev(_f(x, sr, 400, 3500)*np.sin(np.pi*t/2.2)**1.5*.22, sr, 2.5, .75)
    if kind == "detak":
        out = np.zeros(int(4.2*sr))
        for i in range(5):
            for d, a in ((0, 1), (.22, .7)):
                t = _t(.25, sr); b = np.sin(2*np.pi*55*t)*_env(t, .004, 18)*a
                i0 = int((i*.8+d)*sr); out[i0:i0+len(b)] += b
        return np.tanh(out*1.8)*.8
    if kind == "bisikan":
        t = _t(2.5, sr); am = (np.abs(np.sin(2*np.pi*3.3*t))**2)*(.5+.5*np.sin(2*np.pi*.4*t))
        x = _f(N(2.5), sr, 1800, 6500)*am*np.sin(np.pi*t/2.5)
        return _rev(x*.35, sr, 1.8, .6)
    if kind == "rantai":
        out = np.zeros(int(1.8*sr))
        for i in range(14):
            t = _t(.12, sr); fr = 2500+3000*r.random()
            c = (np.sin(2*np.pi*fr*t)+np.sin(2*np.pi*fr*1.41*t))*_env(t, .0005, 45)
            i0 = int((i*.1+r.random()*.04)*sr); out[i0:i0+len(c)] += c*(.4+.6*r.random())
        return _rev(out*.25, sr, 1.0, .35)
    if kind == "kaca_pecah":
        out = _f(N(1.5), sr, 2500, 10000)*_env(_t(1.5, sr), .001, 6)*.5
        for i in range(25):
            t = _t(.3, sr); fr = 3000+6000*r.random(); s = np.sin(2*np.pi*fr*t)*_env(t, .0005, 20)
            i0 = int(r.random()*.9*sr); out[i0:i0+len(s)] += s*.15
        return _rev(out, sr, 1.2, .35)
    if kind == "riser":
        t = _t(3.0, sr); f = 80*2**(t*1.6)
        x = np.sin(2*np.pi*np.cumsum(f)/sr)*.5+_f(N(3.0), sr, 500, 6000)*(t/3)**2
        return x*(t/3)**1.5*.5
    if kind == "stinger":
        t = _t(2.5, sr); fs = [110, 116.5, 155.6, 233]  # cluster sumbang
        x = sum(np.sign(np.sin(2*np.pi*f*t))*.3+np.sin(2*np.pi*f*2*t) for f in fs)
        return _rev(_f(x, sr, None, 2500)*_env(t, .004, 1.4)*.22, sr, 2.0, .5)
    if kind == "angin":
        t = _t(5.0, sr); w = .5+.5*np.sin(2*np.pi*.18*t+1)*np.sin(2*np.pi*.07*t)
        x = _f(N(5.0), sr, 250, 1400)*w + .3*np.sin(2*np.pi*np.cumsum(420+180*w)/sr)*w*.3
        return x*np.sin(np.pi*t/5)*.35
    if kind == "air_tetes":
        out = np.zeros(int(3.0*sr))
        for d in (0, .9, 1.6, 2.4):
            t = _t(.2, sr); s = np.sin(2*np.pi*(1200+1800*t/.2)*t)*_env(t, .001, 30)
            out[int(d*sr):int(d*sr)+len(s)] += s*.4
        return _rev(out, sr, 2.0, .6)
    if kind == "napas":
        t = _t(3.2, sr); am = np.maximum(0, np.sin(2*np.pi*t/1.6))**1.5
        return _f(N(3.2), sr, 400, 2500)*am*.25
    raise ValueError("efek tidak dikenal: " + kind)

ALL = ["langkah", "langkah_lari", "pintu_derit", "pintu_banting", "ketukan", "ledakan", "petir", "dentum", "screech",
       "jeritan_jauh", "detak", "bisikan", "rantai", "kaca_pecah", "riser", "stinger", "angin", "air_tetes", "napas"]

if __name__ == "__main__":
    if sys.argv[1] == "--demo":
        sr = 48000; parts = []
        for k in ALL: parts += [make(k, sr), np.zeros(int(.6*sr))]
        m = np.concatenate(parts); m /= np.max(np.abs(m))/.9
        wavfile.write(sys.argv[2], sr, (m*32767).astype(np.int16)); print("demo", sys.argv[2], len(m)/sr, "dtk"); sys.exit()
    sr, m = wavfile.read(sys.argv[1]); m = m.astype(np.float64)/32768
    if m.ndim == 1: m = m[:, None]
    for item in filter(None, sys.argv[3].split(",")):
        k, rest = item.split(":"); at, _, vol = rest.partition("@")
        s = make(k.strip(), sr)*float(vol or 1); i0 = int(float(at)*sr); n = min(len(s), len(m)-i0)
        if n > 0: m[i0:i0+n] += s[:n, None]
    m /= max(1.0, np.max(np.abs(m))/.95)
    wavfile.write(sys.argv[2], sr, (m*32767).astype(np.int16)); print("ok", sys.argv[2])
