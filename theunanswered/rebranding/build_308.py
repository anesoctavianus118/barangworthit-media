"""Render video rebranding #1 — Kamar 308 (1080x1920, 30 fps).
Pakai: python3 build_308.py narr.wav out.mp4 [--preview]
Klip Veo opsional di aset_flow/v_*.mp4 dipakai bila ada, selain itu foto + gerak halus.
"""
import sys, os, re, subprocess, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, 'aset_flow')
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import sfx_lib as S

W, H, FPS = 1080, 1920, 30
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
CRIM = '/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-SemiBold.ttf'
GOLD = (242, 194, 48)

LINES = [
    ('Di hotel ini, ada satu kamar yang konon sengaja dikosongkan… untuk penghuni yang bukan manusia.', 'v_pintu_308|s_pintu_308', 'push', False),
    ('Aku Sang Penjaga. Ini kamar 308, Samudra Beach Hotel, Pelabuhan Ratu.', 'sp_koridor_ssst_buku', 'push', True),
    ('Menurut cerita pihak hotel, saat hotel ini mulai dibangun tahun 1962,', 's_hotel_tebing', 'up', False),
    ('Presiden Sukarno menerima pesan ketika berdoa.', 's_pria_pantai', 'push', False),
    ('Hotel boleh berdiri… asal satu kamar disisakan untuk penguasa laut selatan.', 'v_jendela_hijau|s_jendela_hijau', 'push', False),
    ('Tapi yang bikin merinding… justru isinya.', 'sp_kaca_pembesar_lemari', 'push', True),
    ('Lemari kaca berisi gaun dan kebaya bernuansa hijau, seolah menunggu pemiliknya pulang.', 'sp_kaca_pembesar_lemari@kebaya', 'left', False),
    ('Pengunjung datang membawa bunga, buah, bahkan alat rias.', 's_sesaji_meja', 'push', False),
    ('Warga percaya, pemilik kamar ini adalah Nyi Roro Kidul, Ratu Laut Selatan.', 's_cermin_wanita', 'push', False),
    ('Tahun 2012, beredar kabar kamar ini akan dibongkar.', 's_koran_tua', 'down', False),
    ('Tapi kamar itu tetap ada, sampai hari ini.', 's_pintu_308', 'pull', False),
    ('Kalau tengah malam pintu 308 terbuka sendiri… kamu masuk, atau kabur?', 'sp_koridor_308', 'push', True),
    ('Ada pertanyaan… yang memang tidak pernah dijawab. Ini The Unanswered.', 'v_ssst|sp_ssst', 'pendant', True),
]

CROPS = {'kebaya': (0.0, 0.18, 0.55, 0.75)}  # x0,y0,x1,y1 (fraksi) untuk close-up


def chunks_from_silence(path, n):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=noise=-38dB:d=0.30", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    ss = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", out)]
    se = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", out)]
    sr, a = wavfile.read(path); D = len(a) / sr
    ch = []; cur = 0.0
    for s, e in zip(ss, se):
        if s > cur + 0.05: ch.append([cur, s])
        cur = e
    if D > cur + 0.05: ch.append([cur, D])
    return ch, D


def assign(ch, texts):
    """bagi potongan bicara ke kalimat dengan DP: durasi grup ~ panjang karakter."""
    n, m = len(texts), len(ch)
    tot_t = sum(e - s for s, e in ch); tot_c = sum(len(t) for t in texts)
    if m < n:
        a, b = ch[0][0], ch[-1][1]; res = []; cur = a
        for t in texts:
            d = (b - a) * len(t) / tot_c; res.append((cur, cur + d)); cur += d
        return res
    exp = [len(t) / tot_c * tot_t for t in texts]
    dur = lambda i, j: sum(ch[k][1] - ch[k][0] for k in range(i, j))
    INF = 1e18; dp = [[INF] * (m + 1) for _ in range(n + 1)]; bk = [[0] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0
    for k in range(1, n + 1):
        for j in range(k, m - (n - k) + 1):
            for i in range(k - 1, j):
                if dp[k - 1][i] == INF: continue
                c = dp[k - 1][i] + ((dur(i, j) - exp[k - 1]) / exp[k - 1]) ** 2
                if c < dp[k][j]: dp[k][j] = c; bk[k][j] = i
    res = []; j = m
    for k in range(n, 0, -1):
        i = bk[k][j]; res.append((ch[i][0], ch[j - 1][1])); j = i
    return res[::-1]


def load_still(name):
    key = None
    if '@' in name: name, key = name.split('@')
    im = cv2.imread(os.path.join(A, name + '.jpg'))
    if key:
        x0, y0, x1, y1 = CROPS[key]; h, w = im.shape[:2]
        im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    # isi 9:16 lalu besar 1.12x supaya ada ruang gerak
    h, w = im.shape[:2]; s = max(W / w, H / h) * 1.12
    im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_LANCZOS4)
    im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 1.2), -0.35, 0)
    return im


def warp(im, t, mode):
    h, w = im.shape[:2]
    e = t * t * (3 - 2 * t)  # ease
    z0, z1 = {'push': (1.0, 1.08), 'pull': (1.08, 1.0), 'pendant': (1.0, 2.6)}.get(mode, (1.04, 1.04))
    z = z0 + (z1 - z0) * e
    cx, cy = w / 2, h / 2
    if mode == 'up': cy = h / 2 + (h - H) * 0.35 * (1 - 2 * e)
    if mode == 'down': cy = h / 2 - (h - H) * 0.35 * (1 - 2 * e)
    if mode == 'left': cx = w / 2 + (w - W) * 0.4 * (1 - 2 * e)
    if mode == 'pendant': cx, cy = w * 0.545, h * (0.5 + 0.39 * min(1.0, e * 1.6))  # menuju liontin
    sc = z * W / (w / 1.12)
    M = np.float32([[sc, 0, W / 2 - cx * sc], [0, sc, H / 2 - cy * sc]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def flame_mask(im):
    hsv = cv2.cvtColor(cv2.resize(im, (W // 4, H // 4)), cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 2] > 235) & (hsv[..., 1] > 60) & (hsv[..., 0] < 30)).astype(np.float32)
    if m.sum() < 5: return None
    ys, xs = np.nonzero(m); return xs.mean() * 4 / im.shape[1], ys.mean() * 4 / im.shape[0]


def text_img(lines, size, color=(255, 255, 255), font=ANTON, stroke=6, width=W):
    f = ImageFont.truetype(font, size)
    hh = int(size * 1.2) * len(lines) + 20
    img = Image.new('RGBA', (width, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for i, (t, c) in enumerate(lines):
        tw = d.textlength(t, font=f)
        d.text(((width - tw) / 2, 10 + i * int(size * 1.2)), t, font=f, fill=c, stroke_width=stroke, stroke_fill=(0, 0, 0))
    return np.array(img)


def paste(fr, rgba, y, alpha=1.0):
    h, w = rgba.shape[:2]; y = int(y)
    if y < 0 or y + h > H: return
    a = rgba[..., 3:4].astype(np.float32) / 255 * alpha
    roi = fr[y:y + h, :w].astype(np.float32)
    fr[y:y + h, :w] = (roi * (1 - a) + rgba[..., [2, 1, 0]] * a).astype(np.uint8)


def phrases(text):
    words = text.replace('…', '…').split(); out = []; cur = []
    for wd in words:
        cur.append(wd)
        if len(cur) >= 4 or wd.endswith(('.', ',', '?', '…')):
            out.append(' '.join(cur)); cur = []
    if cur: out.append(' '.join(cur))
    return out


def main():
    narr, out = sys.argv[1], sys.argv[2]
    preview = '--preview' in sys.argv
    # rapikan narasi: potong jeda >0.5 dtk jadi 0.45, sedikit dipercepat
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', narr, '-af',
                    'silenceremove=stop_periods=-1:stop_duration=0.45:stop_threshold=-40dB,atempo=1.07,loudnorm=I=-15:TP=-1.5',
                    '-ar', '44100', '-ac', '1', '/tmp/n308.wav'], check=True)
    ch, D = chunks_from_silence('/tmp/n308.wav', len(LINES))
    spoken=[l[0].replace('308','tiga kosong delapan').replace('1962','tahun seribu sembilan ratus enam puluh dua').replace('2012','dua ribu dua belas') for l in LINES]
    spans = assign(ch, spoken)
    sr, na = wavfile.read('/tmp/n308.wav'); na = na.astype(np.float32) / 32768
    TOT = D + 1.6  # ekor kartu logo
    nF = int(TOT * FPS)
    # envelope suara untuk denyut api
    env = np.array([np.sqrt(np.mean(na[int(i / FPS * sr):int((i + 1) / FPS * sr)] ** 2) + 1e-9) if int(i / FPS * sr) < len(na) else 0 for i in range(nF)])
    env = np.clip(env / (np.percentile(env, 95) + 1e-6), 0, 1.2)
    # batas shot = awal kalimat
    starts = [0.0] + [spans[i][0] - 0.12 for i in range(1, len(spans))]
    ends = starts[1:] + [TOT]
    stills, flames, vids = [], [], []
    for _, nm, _, _ in LINES:
        opts = nm.split('|'); vid = None
        for o in opts:
            if o.startswith('v_') and os.path.exists(os.path.join(A, o + '.mp4')): vid = cv2.VideoCapture(os.path.join(A, o + '.mp4'))
        base = [o for o in opts if not o.startswith('v_')][0]
        im = load_still(base); stills.append(im); vids.append(vid)
        flames.append(flame_mask(cv2.imread(os.path.join(A, base.split('@')[0] + '.jpg'))))
    # teks
    cover = text_img([("PELABUHAN RATU, 1962.", GOLD), ("KAMAR INI DISISAKAN", (255, 255, 255)), ("UNTUK SIAPA?", (255, 255, 255))], 112)
    subs = []
    for (t, _, _, _), (s, e) in zip(LINES, spans):
        ph = phrases(t); L = sum(len(p) for p in ph); cur = s
        for p in ph:
            d = (e - s) * len(p) / L; subs.append((cur, cur + d, text_img([(p.upper(), (255, 255, 255))], 76, stroke=7))); cur += d
    q = text_img([("MASUK  /  KABUR?", GOLD)], 120)
    badge = cv2.imread(os.path.join(HERE, '..', 'acuan', 'logo-the-unanswered.png'), cv2.IMREAD_UNCHANGED)
    if badge.shape[2] == 3:
        al = np.clip((cv2.cvtColor(badge, cv2.COLOR_BGR2GRAY).astype(np.float32) - 25) * 4, 0, 255).astype(np.uint8)
        badge = np.dstack([badge, al])
    badge = cv2.resize(badge, (150, int(150 * badge.shape[0] / badge.shape[1])))
    logo_card = text_img([("?", GOLD), ("THE UNANSWERED", (255, 255, 255)), ("Ikuti, Penjaga Lentera", GOLD)], 96)
    # lapisan kabut (statis, digeser) & grain
    rng = np.random.default_rng(3)
    fog = cv2.GaussianBlur(rng.random((H // 8, W // 4)).astype(np.float32), (0, 0), 5)
    fog = cv2.resize((fog - fog.min()) / (fog.max() - fog.min()), (W * 2, H)); fog = (fog ** 2 * 60).astype(np.uint8)
    grain = [(rng.normal(0, 7, (H // 2, W // 2))).astype(np.int16) for _ in range(8)]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = (1 - 0.55 * np.clip(((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2, 0, 1)).astype(np.float32)
    vig3 = cv2.merge([vig, vig, vig])
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '/tmp/v308.mp4'], stdin=subprocess.PIPE)
    rng_frames = range(0, nF, 15) if preview else range(nF)
    for fi in rng_frames:
        t = fi / FPS
        k = max(i for i in range(len(starts)) if starts[i] <= t) if t < D + 0.2 else len(LINES) - 1
        _, nm, mode, is_sp = LINES[k]
        u = (t - starts[k]) / max(0.1, ends[k] - starts[k]) if t < D + 0.2 else 1.0
        if vids[k] is not None:
            vfps = vids[k].get(cv2.CAP_PROP_FPS) or 24; vn = int(vids[k].get(cv2.CAP_PROP_FRAME_COUNT))
            voff = 2.4 if k == 0 else 0.0  # hook: mulai saat pintu terbuka & kabut hijau keluar
            vids[k].set(cv2.CAP_PROP_POS_FRAMES, min(vn - 1, int((t - starts[k] + voff) * vfps)))
            ok, fr = vids[k].read()
            fr = cv2.resize(fr, (int(W * 1.12), int(H * 1.12)), interpolation=cv2.INTER_LANCZOS4)
            fr = warp(fr, min(u, 1.0), mode)
        else:
            fr = warp(stills[k], min(u, 1.0), mode)
        # HOOK detik pertama: punch-zoom + kilat hijau
        if t < 0.45:
            pz = 1.0 + 0.22 * (1 - t / 0.45) ** 2
            M = np.float32([[pz, 0, W / 2 * (1 - pz)], [0, pz, H / 2 * (1 - pz)]])
            fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR)
        if t < 0.12:
            fr = cv2.addWeighted(fr, 1.0, np.full_like(fr, (120, 255, 150)), 0.35 * (1 - t / 0.12), 0)
        # crossfade 8 frame dari shot sebelumnya
        if k > 0 and t - starts[k] < 8 / FPS and vids[k - 1] is None:
            prev = warp(stills[k - 1], 1.0, LINES[k - 1][2]); a = (t - starts[k]) / (8 / FPS)
            fr = cv2.addWeighted(prev, 1 - a, fr, a, 0)
        # denyut api = mulut Sang Penjaga
        if is_sp and flames[k] is not None and vids[k] is None:
            fx, fy = flames[k]; g = float(env[fi]) * 0.55
            rad = cv2.GaussianBlur(np.zeros((H // 4, W // 4), np.float32), (1, 1), 0)
            cv2.circle(rad, (int(W / 4 * (0.5 + (fx - 0.5) * 1.0)), int(H / 4 * (0.5 + (fy - 0.5) * 1.0))), 30, 1.0, -1)
            rad = cv2.resize(cv2.GaussianBlur(rad, (0, 0), 18), (W, H))
            glow = np.dstack([rad * 90 * g, rad * 170 * g, rad * 255 * g]).astype(np.uint8)
            fr = cv2.add(fr, glow)
        # kabut bergerak
        off = int(t * 18) % W
        f1 = fog[:, off:off + W]
        fr = cv2.add(fr, cv2.merge([f1, f1, f1]) // 5)
        fr = (fr.astype(np.float32) * vig3).astype(np.uint8)
        gr = cv2.resize(grain[fi % 8], (W, H), interpolation=cv2.INTER_NEAREST)
        fr = np.clip(fr.astype(np.int16) + gr[..., None], 0, 255).astype(np.uint8)
        # judul sampul 0–3 dtk
        if t < 3.2:
            cs = 1.0 + 0.1 * max(0.0, 1 - t / 0.18)  # teks 'dibanting' di frame pertama
            cv_ = cover if cs == 1.0 else cv2.resize(cover, (int(cover.shape[1] * cs), int(cover.shape[0] * cs)))[:, int(cover.shape[1] * (cs - 1) / 2):int(cover.shape[1] * (cs - 1) / 2) + W]
            paste(fr, cv_, 210 - (cv_.shape[0] - cover.shape[0]) / 2, min(1.0, (3.2 - t) / 0.3))
        # pertanyaan
        if k == 11 and u > 0.45: paste(fr, q, 300, min(1, (u - 0.45) / 0.15))
        # subtitle
        for s, e, im in subs:
            if s <= t < e and t < D: paste(fr, im, 1390); break
        # watermark (berkedip pelan seperti api)
        if t < D:
            al = 0.62 + 0.08 * np.sin(t * 5.3) * np.sin(t * 2.1)
            bh, bw = badge.shape[:2]; roi = fr[60:60 + bh, W - bw - 50:W - 50].astype(np.float32)
            a = badge[..., 3:4].astype(np.float32) / 255 * al
            fr[60:60 + bh, W - bw - 50:W - 50] = (roi * (1 - a) + badge[..., :3] * a).astype(np.uint8)
        # kartu logo penutup
        if t >= D - 0.2:
            a = min(1, (t - D + 0.2) / 0.4); fr = (fr * (1 - a * 0.85)).astype(np.uint8); paste(fr, logo_card, 760, a)
        enc.stdin.write(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB).tobytes())
    enc.stdin.close(); enc.wait()
    # audio: narasi + dengung + SFX
    n = int(TOT * 44100); trk = np.zeros(n)
    tt = np.arange(n) / 44100
    drone = 0.035 * (np.sin(2 * np.pi * 43 * tt) + 0.6 * np.sin(2 * np.pi * 64.5 * tt + 1) ) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * tt))
    trk += drone
    st = lambda i: spans[i][0]
    # HOOK audio frame 0: sub-hit + dentum + pintu terbuka
    hn = int(1.2 * 44100); th = np.arange(hn) / 44100
    trk[:hn] += 0.55 * np.sin(2 * np.pi * (38 + 40 * np.exp(-th * 9)) * th) * np.exp(-th * 3.2)
    trk[:2200] += np.random.default_rng(1).normal(0, 0.18, 2200) * np.linspace(1, 0, 2200)
    S.place(trk, 'dentum_jauh', 0, gain=-8, fade=0.0)
    S.place(trk, 'pintu_derit_buka', 0.05, gain=-13, fade=0.0)
    S.place(trk, 'ombak_laut', 0, gain=-24, fade=1.0, loop_to=TOT)
    S.place(trk, 'ombak_pantai', st(3) - 0.3, gain=-14, fade=0.5, loop_to=st(4) + 0.5)
    S.place(trk, 'langkah_dalam', st(1), gain=-18, fade=0.1)
    S.place(trk, 'pintu_derit_buka', st(5) - 0.4, gain=-12, fade=0.05)
    S.place(trk, 'pintu_derit_bukatutup', st(10) - 0.2, gain=-14, fade=0.05)
    S.place(trk, 'api_whoosh', st(1) - 0.3, gain=-16, fade=0.02)
    S.place(trk, 'lonceng_pukul', D - 0.1, gain=-16, fade=0.02)
    nn = np.zeros(n); nn[:len(na)] = na[:n] * 0.92
    mix = nn + trk
    mix = mix / max(1.0, np.max(np.abs(mix)) / 0.97)
    wavfile.write('/tmp/a308.wav', 44100, (mix * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/v308.mp4', '-i', '/tmp/a308.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-shortest', out], check=True)
    json.dump({'spans': spans, 'durasi': TOT}, open(out + '.json', 'w'))
    print('selesai', out, round(TOT, 1), 'dtk')


if __name__ == '__main__':
    main()
