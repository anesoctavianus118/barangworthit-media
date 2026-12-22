"""Bank efek suara rekaman asli (Wikimedia Commons) untuk The Unanswered.

Pakai:
    import sys; sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/tools")
    import sfx_lib as S
    trk = np.zeros(int(60 * 44100))                     # trek mono 44,1 kHz
    S.place(trk, "salju_lari_1", t=12.0, gain=-6, fade=0.05, loop_to=19.5)  # lari 12–19,5 dtk
    S.place(trk, "angin_melolong", t=0, gain=-14, fade=1.0, loop_to=60)     # alas angin
    S.place(trk, "kobaran_api", t=30, gain=-8, fade=0.8, loop_to=40)

    python3 sfx_lib.py --list            # daftar semua sampel
    python3 sfx_lib.py --list salju      # saring per kata (nama/kategori/tag)

Kredit CC BY / CC BY-SA ada di sfx_lib/LISENSI.md dan field "kredit" di index.json;
`credits(names)` mengembalikan baris kredit untuk deskripsi video.
"""
import json, os, subprocess, sys
import numpy as np

LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sfx_lib")
_INDEX = None
_CACHE = {}


def index():
    global _INDEX
    if _INDEX is None:
        with open(os.path.join(LIB, "index.json")) as f:
            _INDEX = json.load(f)
    return _INDEX


def _decode(path, sr):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def load(nama, sr=44100):
    """Sampel `nama` sebagai numpy float64 mono (puncak −3 dBFS)."""
    key = (nama, sr)
    if key not in _CACHE:
        idx = index()
        if nama not in idx:
            cand = [k for k in idx if nama in k]
            raise KeyError(f"sampel '{nama}' tidak ada" + (f"; mungkin: {', '.join(cand[:8])}" if cand else ""))
        _CACHE[key] = _decode(os.path.join(LIB, idx[nama]["path"]), sr)
    return _CACHE[key].copy()


def _resample(x, rate):
    """rate>1 = lebih cepat & lebih tinggi (seperti putar pita lebih cepat)."""
    if rate == 1.0:
        return x
    n = max(1, int(len(x) / rate))
    return np.interp(np.arange(n) * rate, np.arange(len(x)), x)


def _loop(x, n, xf):
    """Sambung x sampai panjang n sampel dengan crossfade equal-power sepanjang xf sampel."""
    if len(x) >= n:
        return x[:n]
    xf = int(min(xf, len(x) // 3))
    if xf < 1:
        return np.resize(x, n)
    a = np.sqrt(np.linspace(0, 1, xf)); b = np.sqrt(np.linspace(1, 0, xf))
    out = x.copy()
    while len(out) < n:
        out = np.concatenate([out[:-xf], out[-xf:] * b + x[:xf] * a, x[xf:]])
    return out[:n]


def place(track, nama, t, gain=0.0, fade=0.01, rate=1.0, loop_to=None, sr=44100, xfade=0.6, fade_out=None):
    """Tambahkan sampel ke `track` (numpy 1D mono, atau 2D [n, ch]) mulai detik `t`.

    gain     : dB (mis. −6).
    fade     : fade-in (dtk); fade_out default = fade (minimal 10 ms).
    rate     : >1 lebih cepat/tinggi, <1 lebih lambat/berat (ledakan/api lebih besar).
    loop_to  : detik akhir; sampel disambung (crossfade `xfade` dtk) sampai titik ini,
               atau dipotong bila sampel lebih panjang.
    Mengembalikan detik akhir sampel di trek.
    """
    x = _resample(load(nama, sr), rate) * (10 ** (gain / 20.0))
    if loop_to is not None:
        x = _loop(x, max(1, int((loop_to - t) * sr)), xfade * sr)
    fi = int(max(fade, 0.0) * sr); fo = int(max(fade if fade_out is None else fade_out, 0.01) * sr)
    if fi > 0 and len(x) > fi:
        x[:fi] *= np.linspace(0, 1, fi)
    if fo > 0 and len(x) > fo:
        x[-fo:] *= np.linspace(1, 0, fo)
    s = int(round(t * sr))
    if s < 0:
        x, s = x[-s:], 0
    e = min(len(track), s + len(x))
    if e <= s:
        return t
    seg = x[: e - s]
    if track.ndim == 1:
        track[s:e] += seg
    else:
        track[s:e] += seg[:, None]
    return e / sr


def find(*words):
    """Nama sampel yang cocok dengan semua kata (nama/kategori/tag)."""
    out = []
    for k, v in sorted(index().items()):
        hay = " ".join([k, v["kategori"], " ".join(v["tag"])]).lower()
        if all(w.lower() in hay for w in words):
            out.append(k)
    return out


def credits(names):
    """Baris kredit unik untuk deskripsi video (hanya yang wajib atribusi: CC BY/BY-SA)."""
    seen, rows = set(), []
    for n in names:
        v = index()[n]
        if "CC BY" not in v["lisensi"]:
            continue
        for part in v["kredit"].split("; "):
            if "(CC BY" in part and part not in seen:
                seen.add(part); rows.append(part)
    return rows


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--list":
        words = sys.argv[2:]
        names = find(*words) if words else sorted(index())
        cur = None
        for k in sorted(names, key=lambda k: (index()[k]["kategori"], k)):
            v = index()[k]
            if v["kategori"] != cur:
                cur = v["kategori"]; print(f"\n[{cur}]")
            print(f"  {k:26s} {v['durasi']:6.2f}s  {v['lisensi']:22s} {' '.join(v['tag'])}")
        print(f"\n{len(names)} sampel")
    else:
        print(__doc__)
