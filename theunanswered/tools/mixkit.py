"""Mixkit — trek efek suara STEREO organik untuk The Unanswered (tanpa narasi; tanpa nada sintetis/ding/sweep UFO).
Sumber utama: rekaman asli sfx_lib (sfx_lib.load) + foley_synth (rip, ice_grains). Sintesis hanya untuk bunyi mekanis
berbasis noise (klik kunci Morse) dan detak jantung sub (thump 40–60 Hz).

    from mixkit import Mix
    m = Mix(45.0)
    m.put("angin_melolong", 0, gain=-20, loop_to=45, pan=-.3, fade=1)
    m.steps(times, src="salju_jalan_1", gain=-8, ice=True)     # langkah per pijakan
    m.duck(narasi_intervals, db=-8)                            # ruang narasi utk lapisan ambient
    m.export("sfx.wav", lufs=-20)
"""
import sys, os, math, subprocess, json
import numpy as np
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx_lib as S
import foley_synth as F

SR = 44100


def _bp(x, lo, hi): return sosfilt(butter(4, [lo, hi], btype="band", fs=SR, output="sos"), x)
def _lp(x, f): return sosfilt(butter(4, f, btype="low", fs=SR, output="sos"), x)
def _hp(x, f): return sosfilt(butter(4, f, btype="high", fs=SR, output="sos"), x)


def footfalls(t0, t1, phase=0.0, panic=0.0):
    """Waktu pijakan humanoid.walker: p = t*(5.2+3.5*panic)+phase, pijakan saat p = π/2 + kπ."""
    spd = 5.2 + 3.5 * panic; out = []
    k = math.ceil((t0 * spd + phase - math.pi / 2) / math.pi)
    while True:
        t = (math.pi / 2 + k * math.pi - phase) / spd
        if t > t1: break
        if t >= t0: out.append(t)
        k += 1
    return out


class Mix:
    def __init__(self, dur):
        self.dur = dur; self.n = int(dur * SR)
        self.bed = np.zeros((self.n, 2))      # ambient (kena ducking narasi)
        self.fx = np.zeros((self.n, 2))       # efek/foley (tidak di-duck, diletakkan di jeda)
        self.log = []; self.names = set()

    def _add(self, x, t, gain, pan, bus, fade=0.01, fade_out=None):
        x = x * (10 ** (gain / 20.0))
        fi = int(fade * SR); fo = int((fade if fade_out is None else fade_out) * SR)
        if 0 < fi < len(x): x[:fi] *= np.linspace(0, 1, fi)
        if 0 < fo < len(x): x[-fo:] *= np.linspace(1, 0, fo)
        s = int(round(t * SR))
        if s < 0: x = x[-s:]; s = 0
        e = min(self.n, s + len(x))
        if e <= s: return
        seg = x[: e - s]
        if np.ndim(pan) == 0:
            pl = math.cos((pan + 1) * math.pi / 4); pr = math.sin((pan + 1) * math.pi / 4)
            st = np.stack([seg * pl, seg * pr], 1)
        else:  # pan bergerak (array -1..1 sepanjang seg)
            pa = np.interp(np.linspace(0, 1, len(seg)), np.linspace(0, 1, len(pan)), pan)
            st = np.stack([seg * np.cos((pa + 1) * math.pi / 4), seg * np.sin((pa + 1) * math.pi / 4)], 1)
        (self.bed if bus == "bed" else self.fx)[s:e] += st

    def put(self, name, t, gain=0.0, pan=0.0, rate=1.0, loop_to=None, fade=0.02, fade_out=None, bus="fx", start=0.0, length=None, lp=None, hp=None):
        x = S.load(name)
        if start: x = x[int(start * SR):]
        if rate != 1.0: x = S._resample(x, rate)
        if loop_to is not None: x = S._loop(x, max(1, int((loop_to - t) * SR)), 0.6 * SR)
        elif length is not None: x = x[: int(length * SR)]
        if lp: x = _lp(x, lp)
        if hp: x = _hp(x, hp)
        self._add(x, t, gain, pan, bus, fade, fade_out)
        self.names.add(name); self.log.append((round(t, 2), name, gain, bus))

    def raw(self, x, t, gain=0.0, pan=0.0, bus="fx", label="synth", fade=0.005):
        self._add(np.asarray(x, float).copy(), t, gain, pan, bus, fade)
        self.log.append((round(t, 2), label, gain, bus))

    # ---------- foley
    def _grains(self, src, n=12):
        key = ("gr", src, n)
        if not hasattr(self, "_gc"): self._gc = {}
        if key not in self._gc:
            x = S.load(src); env = np.convolve(np.abs(x), np.ones(441) / 441, "same"); picks = []
            for i in np.argsort(env)[::-1]:
                if i < 2000 or i > len(x) - 9000: continue
                if all(abs(i - p) > 9000 for p in picks): picks.append(int(i))
                if len(picks) >= n: break
            out = []
            for p in picks:
                g = x[p - 1500:p + 7500] * np.hanning(9000)
                out.append(g / (np.abs(g).max() + 1e-9))
            self._gc[key] = out
        return self._gc[key]

    def steps(self, times, src="salju_jalan_1", gain=-8.0, pan=0.0, ice=False, seed=1, label=None):
        """Satu potongan transien rekaman asli per pijakan (dinormalisasi). ice=True → foley_synth.ice_grains (lari/jalan di es)."""
        r = np.random.default_rng(seed)
        if ice:
            if not hasattr(self, "_ice"): self._ice = {}
            if src not in self._ice:
                self._ice[src] = [g / (np.abs(g).max() + 1e-9) for g in F.ice_grains(S.load(src), n=10)]
            gr = self._ice[src]
        else:
            gr = self._grains(src)
        for i, t in enumerate(times):
            g = gr[r.integers(len(gr))] * r.uniform(0.75, 1.0)
            self._add(g.copy(), t - 0.03, gain + r.uniform(-1.5, 1.0), pan + r.uniform(-.08, .08), "fx", 0.003)
        self.names.add(src); self.log.append((round(times[0], 2) if times else 0, f"langkah x{len(times)} ({src}{', es' if ice else ''})", gain, "fx"))

    def click(self, t, gain=-14.0, pan=0.0, soft=False, seed=0):
        """Klik mekanis kuningan (kunci Morse/printer pita) — burst noise pendek band 1,5–6 kHz + ketuk kayu 300 Hz, bukan nada."""
        r = np.random.default_rng(seed); L = int(0.03 * SR)
        nz = r.standard_normal(L) * np.exp(-np.arange(L) / (0.0025 * SR))
        x = _bp(nz, 1500, 6000) + _bp(nz, 180, 500) * (0.25 if soft else 0.6)
        x /= np.abs(x).max() + 1e-9
        self._add(x, t, gain - (5 if soft else 0), pan, "fx", 0.0005)

    def heartbeat(self, t0, t1, bpm0=56, bpm1=56, gain=-12.0):
        """Detak jantung rendah (lub-dub thump 40–60 Hz)."""
        t = t0; nb = 0
        while t < t1:
            k = (t - t0) / max(1e-6, t1 - t0); bpm = bpm0 + (bpm1 - bpm0) * k
            for dt, a, f in ((0, 1.0, 52), (0.16, 0.6, 46)):
                L = int(0.22 * SR); tt = np.arange(L) / SR
                x = np.sin(2 * math.pi * f * tt * (1 - 0.25 * tt / 0.22)) * np.exp(-tt / 0.06) * a
                x += _lp(np.random.default_rng(nb).standard_normal(L), 120) * np.exp(-tt / 0.03) * 0.4 * a
                self._add(x, t + dt, gain, 0.0, "fx", 0.002)
            t += 60.0 / bpm; nb += 1
        self.log.append((round(t0, 2), f"detak jantung {bpm0}->{bpm1} bpm s/d {t1:.1f}", gain, "fx"))

    def whoosh(self, t, gain=-16.0, pan0=-0.6, pan1=0.6, dur=0.45, src="angin_vent", seed=0):
        """Transisi organik: potongan rekaman angin (bukan sweep sintetis) dengan envelope cepat & pan bergerak."""
        x = S.load(src); r = np.random.default_rng(seed)
        st = int(r.uniform(1, len(x) / SR - 2) * SR); L = int(dur * SR)
        seg = _hp(x[st:st + L], 250) * np.sin(np.linspace(0, math.pi, L)) ** 1.5
        seg /= np.abs(seg).max() + 1e-9
        self._add(seg, t - dur * 0.6, gain, np.linspace(pan0, pan1, 32), "fx", 0.01)
        self.names.add(src)

    def sub_boom(self, t, gain=-6.0, src="ledakan_1", rate=0.55, length=4.0):
        """Dentuman sub: rekaman ledakan diperlambat (rate 0,5–0,6), low-pass."""
        x = S._resample(S.load(src), rate)[: int(length * SR)]
        x = _lp(x, 900) * 1.0 + _lp(x, 160) * 0.8
        x /= np.abs(x).max() + 1e-9
        self._add(x, t - 0.02, gain, 0.0, "fx", 0.003, 1.2)
        self.names.add(src); self.log.append((round(t, 2), f"dentum sub ({src} x{rate})", gain, "fx"))

    def rip(self, t, dur=0.8, gain=-8, pan=0.0, seed=0):
        self._add(F.rip(dur, seed), t, gain, pan, "fx", 0.005); self.log.append((round(t, 2), "sobek (foley_synth.rip)", gain, "fx"))

    # ---------- ruang narasi & hening
    def duck(self, intervals, db=-8.0, ramp=0.15):
        g = np.ones(self.n); a = 10 ** (db / 20)
        for t0, t1 in intervals:
            s = int(t0 * SR); e = int(t1 * SR); r = int(ramp * SR)
            g[max(0, s):min(self.n, e)] = np.minimum(g[max(0, s):min(self.n, e)], a)
        k = int(ramp * SR); g = np.convolve(g, np.ones(k) / k, "same")
        self.bed *= g[:, None]

    def silence(self, t0, t1, floor_db=-40.0, ramp=0.08):
        """HENING: semua bus turun ke floor (−40 dB) di [t0,t1]."""
        g = np.ones(self.n); a = 10 ** (floor_db / 20)
        g[int(t0 * SR):int(t1 * SR)] = a
        k = int(ramp * SR); g = np.convolve(g, np.ones(k) / k, "same")
        self.bed *= g[:, None]; self.fx *= g[:, None]
        self.log.append((round(t0, 2), f"HENING s/d {t1:.2f}", floor_db, "all"))

    def export(self, path, lufs=-20.0, bed_db=0.0):
        x = _hp(self.bed.T, 35).T * (10 ** (bed_db / 20)) + _hp(self.fx.T, 30).T
        tmp = path + ".tmp.wav"
        y = (x / (np.abs(x).max() + 1e-9) * 0.8 * 32767).astype(np.int16)
        import wave
        with wave.open(tmp, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())
        af = f"loudnorm=I={lufs}:TP=-1.5:LRA=18"
        J = subprocess.run(["ffmpeg", "-v", "info", "-i", tmp, "-af", af + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
        j = json.loads(J[J.rindex("{"):J.rindex("}") + 1])
        af2 = (f"{af}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
               f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=44100")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", af2, "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", path], check=True)
        os.remove(tmp)
        r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        return " ".join(l.strip() for l in r.splitlines() if l.strip().startswith(("I:", "Peak:", "LRA:")))

    def credits(self):
        return S.credits(sorted(self.names))
