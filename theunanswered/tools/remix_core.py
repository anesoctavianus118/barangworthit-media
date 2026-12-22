"""Inti remix audio The Unanswered (22 Des): narasi + ambient berlapis per adegan + efek padat (horror_sfx) dengan ducking.
Pakai dari skrip per-episode:  mix(voice, bed, events, "mix2.wav")  lalu loudnorm (lihat CATATAN_PRODUKSI.md).
  voice  : array narasi mono (SR)
  bed    : (bedL, bedR) ambient stereo yang SUDAH di-duck
  events : daftar (nama_efek, detik, volume[, pan -1..1]) — detik boleh negatif (mis. riser yang memuncak di awal)
Efek di-duck terhadap narasi (−45% saat narasi bicara); efek keras sebaiknya di jeda kalimat."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
import horror_sfx as hs

SR = 44100


def lp(x, f): b, a = butter(2, f / (SR / 2), "low"); return lfilter(b, a, x)
def bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], "band"); return lfilter(b, a, x)
def nz(x, p): return x / (np.max(np.abs(x)) + 1e-9) * p


def load_voice(path):
    sr, n = wavfile.read(path); n = n.astype(np.float32) / 32768
    if n.ndim > 1: n = n.mean(1)
    if sr != SR:
        from scipy.signal import resample_poly; n = resample_poly(n, SR, sr).astype(np.float32)
    return n


def voice_activity(voice):
    venv = lp(np.abs(voice), 5); venv /= venv.max() + 1e-9
    return np.clip(venv * 4, 0, 1)


def fx_tracks(events, N, act, duck=0.45):
    L = np.zeros(N); R = np.zeros(N)
    for ev in events:
        k, at, vol = ev[:3]; pan = ev[3] if len(ev) > 3 else 0.0
        s = hs.make(k, SR) * vol; i0 = int(round(at * SR))
        if i0 < 0: s = s[-i0:]; i0 = 0
        m = min(len(s), N - i0)
        if m <= 0: continue
        gl, gr = np.sqrt((1 - pan) / 2) * 1.414, np.sqrt((1 + pan) / 2) * 1.414
        L[i0:i0 + m] += s[:m] * gl; R[i0:i0 + m] += s[:m] * gr
    g = 1 - duck * act
    return L * g, R * g


def mix(voice, bed, events, out, duck=0.45):
    N = len(bed[0]); v = np.zeros(N); v[:min(N, len(voice))] = voice[:N]
    act = voice_activity(v)
    fl, fr = fx_tracks(events, N, act, duck)
    vv = nz(v, .85)
    L = vv + bed[0] + fl; R = vv + bed[1] + fr
    fi = int(0.03 * SR); fo = int(0.6 * SR)
    for x in (L, R): x[:fi] *= np.linspace(0.3, 1, fi); x[-fo:] *= np.linspace(1, 0.5, fo)
    st = np.tanh(np.stack([L, R], 1) * 1.05) * .92
    wavfile.write(out, SR, (np.clip(st, -1, 1) * 32767).astype(np.int16))
    wavfile.write(out.replace('.wav', '_stem_narasi.wav'), SR, (np.clip(vv, -1, 1) * 32767).astype(np.int16))
    wavfile.write(out.replace('.wav', '_stem_efek.wav'), SR, (np.clip(np.stack([fl, fr], 1), -1, 1) * 32767).astype(np.int16))
    pk_v = np.max(np.abs(vv)); pk_fx = max(np.max(np.abs(fl)), np.max(np.abs(fr)))
    # puncak efek per event (setelah ducking) untuk laporan
    rep = []
    for ev in events:
        a = max(0, int(ev[1] * SR)); b = min(N, a + int(1.5 * SR))
        rep.append((ev[0], round(ev[1], 2), round(float(max(np.max(np.abs(fl[a:b])), np.max(np.abs(fr[a:b])))), 3)))
    print(f"ok {out}: {N / SR:.2f} dtk, {len(events)} event, puncak narasi {pk_v:.3f}, puncak trek efek {pk_fx:.3f}")
    return pk_v, pk_fx, rep
