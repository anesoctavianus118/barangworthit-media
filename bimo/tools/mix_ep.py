"""Mix audio episode Bimo: dialog (potongan dari file suara) + musik + SFX sintetis + foley asli.
Pakai: python3 mix_ep.py jadwal.json suara_dir musik.wav out.wav
jadwal.json = keluaran `ep0X.py --audio` (lines: [file, a, b, t_video], sfx: [[jenis, t]], real: [[nama, t, gain, (loop_to)]],
duck: [[a, b, faktor]] opsional = musik diturunkan pada rentang itu)."""
import sys, os, json, subprocess, numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path += [os.path.join(ROOT, "tools"), os.path.join(ROOT, "theunanswered", "tools")]
import sfx as SFX, sfx_lib as LIB

SR = 44100
J = json.load(open(sys.argv[1])); vdir = sys.argv[2]; music = sys.argv[3]; out = sys.argv[4]
N = int(J["dur"] * SR)

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)

def rms_norm(x, target_db=-18.0):
    r = np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2) + 1e-12)
    return x * (10 ** (target_db / 20) / r)

voice = np.zeros(N); files = {}
for name, a, b, tv in J["lines"]:
    if name not in files:
        files[name] = rms_norm(load(os.path.join(vdir, name + ".wav")))
    seg = files[name][int(a * SR):int(b * SR)].copy()
    f = int(0.01 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    s = int(tv * SR); e = min(N, s + len(seg)); voice[s:e] += seg[:e - s]

fx = np.zeros(N)
for item in J["sfx"]:   # [jenis, waktu] atau [jenis, waktu, pengali_volume]
    kind, t = item[0], item[1]; g = item[2] if len(item) > 2 else 1.0
    x = SFX.make(kind, SR); s = int(t * SR); e = min(N, s + len(x)); fx[s:e] += 0.8 * g * x[:e - s]
for r in J.get("real", []):
    nama, t, g = r[0], r[1], r[2]
    LIB.place(fx, nama, t, gain=g, loop_to=(r[3] if len(r) > 3 else None), fade=0.05 if len(r) > 3 else 0.01)

m = load(music)[:N]; m = np.pad(m, (0, N - len(m)))
env = np.ones(N)
for a, b, k in J.get("duck", []):
    env[int(a * SR):int(b * SR)] = k
env = np.convolve(env, np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
# sidechain ringan: musik turun saat ada suara
venv = np.convolve(np.abs(voice), np.ones(int(0.2 * SR)) / int(0.2 * SR), mode="same")
side = 1 - 0.45 * np.clip(venv / (venv.max() + 1e-9) * 4, 0, 1)
mix = voice + fx + 0.55 * m * env * side
mix /= max(1.0, np.abs(mix).max() / 0.95)
wavfile.write(out, SR, (mix * 32767).astype(np.int16))
print("ok", out, round(len(mix) / SR, 2), "dtk")
