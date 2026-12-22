#!/usr/bin/env python3
"""Efek suara horor ORISINAL (sintesis, bebas hak cipta) untuk The Unanswered.
Pakai:  python3 horror_sfx.py in.wav out.wav "langkah:3.2,pintu_banting:7.5,screech:12.0@0.8"
  - in.wav = mix narasi+ambient (mono/stereo, 48k/44.1k); efek ditumpuk lalu dinormalisasi.
  - "nama:detik" atau "nama:detik@volume" (volume default 1.0).
  - Buat demo semua efek:  python3 horror_sfx.py --demo demo.wav
Daftar efek: langkah, langkah_lari, pintu_derit, pintu_banting, ketukan, ledakan, petir, dentum,
  screech, jeritan_jauh, detak, bisikan, rantai, kaca_pecah, riser, stinger, angin, air_tetes, napas,
  + (22 Des) whoosh, swish, hit_kecil, boom_sub (transisi/hook), tik (aksen label emas), statis_radio, api_gemeretak,
  lonceng_jauh, ombak, kain_berkibar, ranting.
  + (24 Des) pahat (ketukan pahat kayu), gores_kayu, derit_kapal, meriam_jauh.
  + (24 Des #2) koin (denting koin + pantulan), burung (kicau sintesis), riuh_pasar (bisikan berlapis + gumam jauh), langkah_kerikil.
  render_track(spec, n, sr) -> trek efek mono terpisah (untuk di-duck sendiri sebelum dicampur).
Aturan: jangan menutupi narasi (taruh di jeda / di bawah -6 dB dari suara), maks 1 efek keras per 10 dtk."""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter, fftconvolve

def _f(x, sr, lo=None, hi=None):
    if lo and hi: b, a = butter(2, [lo/(sr/2), hi/(sr/2)], "band")
    elif hi: b, a = butter(2, hi/(sr/2), "low")
    else: b, a = butter(2, lo/(sr/2), "high")
    return lfilter(b, a, x)

def _t(d, sr): return np.arange(int(d*sr))/sr
def _env(t, a=.005, k=8): return np.minimum(1, t/a)*np.exp(-t*k)
def _rev(x, sr, dec=1.2, mix=.35):
    n = int(dec*sr); ir = np.random.default_rng(1).standard_normal(n)*np.exp(-np.arange(n)/sr*5/dec)
    w = fftconvolve(x, ir*.02)[:len(x)+n]; y = np.zeros(len(w)); y[:len(x)] = x
    return y*(1-mix)+w*mix

def make(kind, sr):
    r = np.random.default_rng(sum(map(ord, kind)))  # deterministik (hash() acak per proses)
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

    # ---- efek tambahan 22 Des (transisi, aksen, benda) ----
    if kind in ("whoosh", "swish"):
        d = .95 if kind == "whoosh" else .4
        t = _t(d, sr); x = N(d); y = np.zeros_like(x); s1 = s2 = 0.0
        pk = .55 if kind == "whoosh" else .5
        fc = (300 + 3200*np.sin(np.pi*np.clip(t/d, 0, 1))**2) if kind == "whoosh" else (900 + 5500*np.sin(np.pi*t/d)**2)
        g = 1 - np.exp(-2*np.pi*fc/sr)
        for i in range(len(x)):          # lowpass dua kutub dengan frekuensi bergeser (sapuan udara)
            s1 += g[i]*(x[i]-s1); s2 += g[i]*(s1-s2); y[i] = s2
        y = _f(y, sr, 150, None) if kind == "whoosh" else _f(y, sr, 500, None)
        env = np.sin(np.pi*np.clip(t/d, 0, 1))**1.6 * (1 + .6*np.exp(-((t/d-pk)/.12)**2))
        y = y*env; y /= np.max(np.abs(y))+1e-9
        return _rev(y*(.5 if kind == "whoosh" else .35), sr, .8, .25)
    if kind == "hit_kecil":
        t = _t(1.0, sr); x = np.sin(2*np.pi*(95-45*t)*t)*_env(t, .002, 7)
        x += _f(N(1.0), sr, 120, 1800)*_env(t, .001, 45)*.35
        return _rev(np.tanh(x*1.3)*.6, sr, 1.2, .35)
    if kind == "boom_sub":
        t = _t(3.0, sr); f = 58*np.exp(-t*1.1)+30
        x = np.sin(2*np.pi*np.cumsum(f)/sr)*_env(t, .004, 1.3) + _f(N(3.0), sr, None, 140)*_env(t, .01, 2.2)*1.5
        x += _f(N(3.0), sr, 300, 3000)*_env(t, .001, 30)*.15
        return _rev(np.tanh(x*1.4)*.85, sr, 2.5, .4)
    if kind == "tik":
        t = _t(.6, sr); x = (np.sin(2*np.pi*2350*t)+.45*np.sin(2*np.pi*3525*t)+.2*np.sin(2*np.pi*5870*t))*_env(t, .0008, 11)
        x += _f(N(.6), sr, 3000, 9000)*_env(t, .0005, 160)*.4
        return _rev(x*.16, sr, 1.0, .35)
    if kind == "statis_radio":
        d = 1.6; t = _t(d, sr); gate = (np.sin(2*np.pi*(3+4*r.random())*t + 6*np.sin(2*np.pi*.9*t)) > -.3).astype(float)
        gate = _f(gate, sr, None, 120); hiss = _f(N(d), sr, 700, 3800)*(.35+.65*gate)
        crk = (r.random(len(t)) < .0025)*r.standard_normal(len(t))*4
        bip = np.sin(2*np.pi*1020*t)*((t > .25) & (t < .37) | (t > 1.15) & (t < 1.27))*.5
        x = (hiss + _f(crk, sr, 1000, 6000) + bip)*np.sin(np.pi*t/d)**.3
        return np.tanh(x*.8)*.22
    if kind == "api_gemeretak":
        d = 3.0; t = _t(d, sr); x = np.zeros(len(t))
        for i in range(int(70*d)):
            i0 = int(r.random()*(len(t)-2000)); L = int((.003+.02*r.random())*sr); tt = np.arange(L)/sr
            x[i0:i0+L] += r.standard_normal(L)*np.exp(-tt*(200+600*r.random()))*(.3+r.random())
        roar = _f(N(d), sr, 60, 500)*(.6+.4*np.sin(2*np.pi*1.3*t)**2)*.5
        x = np.tanh(_f(x, sr, 1200, 7000)*3)*.5 + roar
        x = x*np.sin(np.pi*t/d)**.4; return x/(np.max(np.abs(x))+1e-9)*.4
    if kind == "lonceng_jauh":
        d = 4.5; t = _t(d, sr); f0 = 392
        x = sum(a*np.sin(2*np.pi*f0*m*t)*np.exp(-t*k) for m, a, k in ((1, 1, .9), (2.0, .5, 1.3), (2.76, .45, 1.8), (5.4, .2, 3), (8.93, .1, 5)))
        x *= np.minimum(1, t/.004); x = _f(x, sr, None, 2200)
        return _rev(x*.2, sr, 3.0, .7)
    if kind == "ombak":
        d = 4.5; t = _t(d, sr); sw = np.exp(-((t-1.6)/.9)**2) + .5*np.exp(-((t-2.6)/.8)**2)
        x = _f(N(d), sr, None, 600)*(.25+sw) + _f(N(d), sr, 1500, 6500)*sw**2*.35
        return x*np.sin(np.pi*t/d)**.5*.45
    if kind == "kain_berkibar":
        d = 2.0; t = _t(d, sr); rate = 8 + 4*np.sin(2*np.pi*.7*t)
        pulse = np.clip(np.sin(2*np.pi*np.cumsum(rate)/sr), 0, 1)**3
        x = _f(N(d), sr, 250, 2800)*_f(pulse, sr, None, 80)*4
        x = x*np.sin(np.pi*t/d)**.6; return x/(np.max(np.abs(x))+1e-9)*.4
    if kind == "ranting":
        out = np.zeros(int(.7*sr))
        for j, (d0, a) in enumerate(((0, 1), (.05, .7), (.11, .5), (.19, .35))):
            L = int(.04*sr); tt = np.arange(L)/sr
            c = _f(r.standard_normal(L), sr, 900, 6500)*np.exp(-tt*120)*a + np.sin(2*np.pi*(420+300*r.random())*tt)*np.exp(-tt*90)*a*.4
            i0 = int(d0*sr); out[i0:i0+L] += c
        return _rev(out*.55, sr, .9, .3)
    if kind == "pahat":   # (24 Des) pahat kayu: 3 ketukan palu-pahat tajam + gores serpih
        out = np.zeros(int(1.3*sr))
        for j, d0 in enumerate((0, .2, .42)):
            L = int(.12*sr); tt = np.arange(L)/sr
            k = (np.sin(2*np.pi*(620+40*j)*tt)*np.exp(-tt*60) + .6*np.sin(2*np.pi*1450*tt)*np.exp(-tt*90)
                 + _f(r.standard_normal(L), sr, 1500, 7000)*np.exp(-tt*120)*.8)
            i0 = int(d0*sr); out[i0:i0+L] += k*(1-.15*j)
        L = int(.35*sr); tt = np.arange(L)/sr; i0 = int(.62*sr)
        out[i0:i0+L] += _f(r.standard_normal(L), sr, 1800, 6500)*(.5+.5*(np.sin(2*np.pi*31*tt) > 0))*np.sin(np.pi*tt/tt[-1])*.35
        return _rev(out*.5, sr, .9, .3)
    if kind == "gores_kayu":   # (24 Des) goresan pisau/pahat pada kulit kayu
        d = .9; t = _t(d, sr); rate = 38 + 20*np.sin(2*np.pi*1.1*t)
        grit = (np.sin(2*np.pi*np.cumsum(rate)/sr) > .2).astype(float)
        x = _f(N(d), sr, 1200, 6000)*(.35+.65*_f(grit, sr, None, 300)) + .25*np.sin(2*np.pi*(380+120*t)*t)*_f(grit, sr, None, 200)
        return _rev(x*np.sin(np.pi*t/d)**.7*.4, sr, .8, .25)
    if kind == "derit_kapal":   # (24 Des) derit lambung/tiang kapal kayu
        d = 1.6; t = _t(d, sr); f0 = 210 + 60*np.sin(np.pi*t/d) + 15*np.sin(2*np.pi*3*t)
        ph = 2*np.pi*np.cumsum(f0)/sr
        x = (np.sign(np.sin(ph))*.5 + np.sin(2.01*ph)*.5)*(.5+.5*(np.sin(2*np.pi*26*t) > 0))
        x = _f(x, sr, 180, 2400)*np.sin(np.pi*t/d)**1.4
        return _rev(x*.35, sr, 1.2, .35)
    if kind == "meriam_jauh":   # (24 Des) dentum meriam jauh, teredam
        t = _t(2.5, sr); x = np.sin(2*np.pi*(48-18*t/2.5)*t)*_env(t, .006, 2.4) + _f(N(2.5), sr, None, 260)*_env(t, .01, 2.0)*1.6
        return _rev(np.tanh(x*1.2)*.6, sr, 2.2, .55)
    if kind == "koin":   # (24 Des #2) koin logam dilempar: denting inharmonis + 2 pantulan kecil di batu
        out = np.zeros(int(1.6*sr))
        for d0, a in ((0, 1.0), (.17, .55), (.29, .3), (.36, .15)):
            t = _t(1.2, sr); x = sum(w*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f, w, k in ((2960, 1, 5), (4870, .6, 7), (7130, .35, 10), (1840, .25, 6)))
            x += _f(N(1.2), sr, 3000, 9000)*_env(t, .0005, 120)*.5
            i0 = int(d0*sr); m = min(len(x), len(out)-i0); out[i0:i0+m] += x[:m]*a
        return _rev(out*.16, sr, .9, .3)
    if kind == "burung":   # (24 Des #2) kicau burung kecil (sintesis): 3-5 cuitan FM menurun-naik
        out = np.zeros(int(1.4*sr)); d0 = 0.0
        for i in range(int(r.integers(3, 6))):
            L = r.uniform(.06, .14); t = _t(L, sr); f0 = r.uniform(3000, 4600)
            f = f0*(1 + .35*np.sin(np.pi*t/L)*(1 if i % 2 else -1)) + 220*np.sin(2*np.pi*55*t)
            x = np.sin(2*np.pi*np.cumsum(f)/sr)*np.sin(np.pi*t/L)**.6
            i0 = int(d0*sr); m = min(len(x), len(out)-i0); out[i0:i0+m] += x[:m]; d0 += L + r.uniform(.04, .16)
        return _rev(out*.22, sr, 1.0, .3)
    if kind == "riuh_pasar":   # (24 Des #2) riuh pasar samar dari kabut: bisikan berlapis + gumam keramaian jauh
        d = 3.2; t = _t(d, sr); out = np.zeros(len(t))
        for j in range(5):
            rate = r.uniform(2.6, 4.2); ph = r.uniform(0, 6)
            am = (np.abs(np.sin(2*np.pi*rate*t+ph))**2)*(.4+.6*np.abs(np.sin(2*np.pi*r.uniform(.3, .7)*t+ph)))
            lo, hi = (r.uniform(250, 400), r.uniform(900, 1500)) if j < 3 else (1800, 5500)
            out += _f(N(d), sr, lo, hi)*am*(1.0 if j < 3 else .35)
        out = _f(out, sr, None, 3500)*np.sin(np.pi*t/d)**.8
        return _rev(out*.22, sr, 2.2, .65)
    if kind == "langkah_kerikil":   # (24 Des #2) langkah di jalur berbatu/kerikil
        step, n = .5, 6; out = np.zeros(int((step*n+.4)*sr))
        for i in range(n):
            t = _t(.22, sr); thud = np.sin(2*np.pi*(80-30*t)*t)*_env(t, .002, 28)*.6
            grit = _f(N(.22), sr, 1200, 7000)*_env(t, .004, 16)*(np.sin(2*np.pi*r.uniform(60, 110)*t) > .1)
            s = (thud+grit*.8)*(.8+.2*r.random()); i0 = int((i*step+r.random()*.03)*sr); out[i0:i0+len(s)] += s
        return _rev(out*.5, sr, .8, .25)
    raise ValueError("efek tidak dikenal: " + kind)

def render_track(spec, n, sr):
    """spec: daftar (nama, detik, volume) atau string "nama:dtk@vol,..." -> array mono panjang n."""
    if isinstance(spec, str):
        spec = [(k.strip(), float(a), float(v or 1)) for k, rest in (it.split(":") for it in filter(None, spec.split(","))) for a, _, v in [rest.partition("@")]]
    out = np.zeros(n)
    for k, at, vol in spec:
        s = make(k, sr)*vol; i0 = int(at*sr); m = min(len(s), n-i0)
        if m > 0: out[i0:i0+m] += s[:m]
    return out

ALL = ["langkah", "langkah_lari", "pintu_derit", "pintu_banting", "ketukan", "ledakan", "petir", "dentum", "screech",
       "jeritan_jauh", "detak", "bisikan", "rantai", "kaca_pecah", "riser", "stinger", "angin", "air_tetes", "napas",
       "whoosh", "swish", "hit_kecil", "boom_sub", "tik", "statis_radio", "api_gemeretak", "lonceng_jauh", "ombak", "kain_berkibar", "ranting", "pahat", "gores_kayu", "derit_kapal", "meriam_jauh", "koin", "burung", "riuh_pasar", "langkah_kerikil"]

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
