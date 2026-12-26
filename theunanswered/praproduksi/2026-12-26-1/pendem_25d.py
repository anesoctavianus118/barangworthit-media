"""The Unanswered 2026-12-26-1 — BENTENG PENDEM (Benteng Van den Bosch), Ngawi. 2.5D 1080x1920 30fps, tanpa suara.
Mesin: bimo/tools/panggung.py · figur: tools/humanoid.py · aset bersama: tools/u25d.py.
Pertama dengan karakter khas SANG PENJAGA (kepala lentera, brand.md): dinyalakan di awal, menerangi papan nama di tengah,
pamit & api padam di akhir. Timing = suara Neno asli 26 Des (atempo 1.15; /home/claude/work/2026-12-26-1/timeline_s.json).
Render: python3 pendem_25d.py render out.mp4      Still: python3 pendem_25d.py still 0.5 10 ..."""
import sys, math, random, os, json
sys.path.insert(0, "/home/claude/barangworthit-media/bimo/tools")
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/tools")
import panggung as P
from panggung import static, dyn, keys, handheld, shake, ease, W, H
import humanoid as Hm
import u25d as U

DUR = 56.2
SHOTS = [(0.00, "ignite"), (1.70, "fort_low"), (3.30, "cross"), (5.15, "warga"), (7.00, "gate"),
         (8.97, "map"), (10.80, "rivers"), (12.89, "aerial"), (15.00, "berm_wall"), (17.00, "berm_walk"),
         (19.08, "plaque"), (21.30, "tanam"), (23.70, "corridor"), (25.83, "march"), (28.00, "march_low"),
         (30.28, "grave"), (32.50, "grave_warga"), (34.96, "legend"), (37.40, "buried"), (40.35, "moat"),
         (42.70, "descend"), (46.14, "penjaga_end"), (50.30, "invite"), (53.13, "farewell")]
GOLD = "#ffcf7a"; RED = "#ff6a5a"; PALE = "#dfe6ee"
FLAME_ON = 0.55        # api lentera Sang Penjaga penuh (dentang lonceng)
SHOTS_GUN = [35.55, 35.95, 36.35]   # kilatan senapan (legenda kebal peluru)

# ---------------------------------------------------------------- subtitle otomatis dari timeline suara Neno
TL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "timeline_s.json")))
SUBTXT = [
    ["DI NGAWI", "ADA BENTENG BELANDA", "SENGAJA DIBANGUN", "LEBIH RENDAH", "DARI TANAH SEKITARNYA"],
    ["WARGA MENYEBUTNYA", "BENTENG PENDEM", "BENTENG YANG TERPENDAM"],
    ["HAMPIR DUA ABAD LALU", "DI PERTEMUAN", "BENGAWAN SOLO", "DAN KALI MADIUN"],
    ["DULU, GUNDUKAN TANAH", "SETINGGI BANGUNANNYA", "MENGELILINGINYA", "HINGGA DARI LUAR", "TAMPAK SEOLAH TERPENDAM"],
    ["NAMANYA DIAMBIL DARI", "GUBERNUR JENDERAL", "VAN DEN BOSCH", "OTAK DI BALIK", "TANAM PAKSA"],
    ["TAPI YANG PALING ANEH…", "CERITA WARGANYA"],
    ["KONON, ROMBONGAN", "TENTARA BELANDA", "TANPA KEPALA", "KERAP TERLIHAT", "BERBARIS DI SANA"],
    ["DI DALAMNYA ADA MAKAM", "YANG DIYAKINI WARGA", "MILIK KYAI", "MUHAMMAD NURSALIM"],
    ["KONON PENGIKUT", "DIPONEGORO", "MENURUT LEGENDA", "KEBAL PELURU", "LALU DIKUBUR", "HIDUP-HIDUP"],
    ["GUNDUKAN DAN PARIT", "DULU JADI PERTAHANAN…"],
    ["TAPI KENAPA", "DIBUAT SEDALAM ITU", "TAK PERNAH", "DIJELASKAN TUNTAS"],
    ["ADA PERTANYAAN…", "YANG TIDAK PERNAH DIJAWAB"],
    ["INI THE UNANSWERED"],
    ["BERANI MASUK SENDIRIAN", "MALAM HARI,", "PENJAGA LENTERA?"],
    ["TULIS DI KOMENTAR", "KIRIM KE TEMAN", "YANG PALING PENAKUT"],
]
REDW = {"TANPA KEPALA", "HIDUP-HIDUP", "LEBIH RENDAH"}
GOLDW = {"BENTENG PENDEM", "VAN DEN BOSCH", "TANAM PAKSA", "KEBAL PELURU", "BENGAWAN SOLO", "DAN KALI MADIUN", "PENJAGA LENTERA?",
         "INI THE UNANSWERED", "TAMPAK SEOLAH TERPENDAM", "MUHAMMAD NURSALIM"}


def _cues():
    cues = []
    for s, groups in zip(TL, SUBTXT):
        tot = sum(len(g) + 3 for g in groups); a, b = s["start"], s["end"]; acc = 0
        for g in groups:
            t0 = a + (b - a) * acc / tot; acc += len(g) + 3; t1 = a + (b - a) * acc / tot
            col = RED if g in REDW else GOLD if g in GOLDW else "#ffffff"
            cues.append((t0, t1, g, col))
    return cues


CUES = _cues()

# ---------------------------------------------------------------- aset statis
SKY_NIGHT = static("skyn", U.sky(top="#103040", mid="#2a6070", bot="#8aa8a4", moon=(0.70, 0.30), stars=120, moon_r=85, seed=5), d=6.0, cw=2400, ch=3200)
SKY_DUSK = static("skyd", U.sky(top="#13283e", mid="#4a5e74", bot="#d4905e", moon=(0.25, 0.34), stars=40, moon_r=60, seed=6), d=6.0, cw=2400, ch=3200)
SKY_DAY = static("skyday", U.sky(top="#2a5470", mid="#6a90a0", bot="#e0b888", moon=None, stars=0, seed=7), d=6.0, cw=2400, ch=3200)


def trees(cw, ch, seed, base, n, hmin, hmax, col):
    """Pohon tropis (beringin/asam) siluet bulat bertumpuk + batang."""
    rnd = random.Random(seed); out = []
    for i in range(n):
        x = cw * i / max(1, n - 1) + rnd.uniform(-60, 60); h = rnd.uniform(hmin, hmax)
        out.append(f'<rect x="{x - h * .04:.0f}" y="{base - h * .55:.0f}" width="{h * .08:.0f}" height="{h * .55:.0f}" fill="{col}"/>')
        for k in range(5):
            out.append(f'<circle cx="{x + rnd.uniform(-.3, .3) * h:.0f}" cy="{base - h * rnd.uniform(.55, .95):.0f}" r="{h * rnd.uniform(.18, .3):.0f}" fill="{col}"/>')
    return f'<rect x="0" y="{base}" width="{cw}" height="{ch - base}" fill="{col}"/>' + "".join(out)


FAR_TREES = static("ftr", trees(2800, 2600, 3, 1600, 22, 260, 420, "#1d3a40"), d=3.4, cw=2800, ch=2600)
MID_TREES = static("mtr", trees(2600, 2600, 8, 1760, 9, 520, 760, "#12262c"), d=2.2, cw=2600, ch=2600)


def fort(x, base, w, h, lit=1.0, seed=1, wall="#a89c84"):
    """Fasad benteng kolonial: dinding bata berplester kusam, deret jendela lengkung, atap genteng, beberapa jendela menyala amber."""
    rnd = random.Random(seed); out = []
    out.append(f'<rect x="{x}" y="{base - h}" width="{w}" height="{h}" fill="{wall}"/>')
    out.append(f'<rect x="{x}" y="{base - h}" width="{w}" height="{h * .12:.0f}" fill="#8a7e68"/>')   # lis atas
    for k in range(6):   # noda lumut & retak
        out.append(f'<ellipse cx="{x + rnd.uniform(0, w):.0f}" cy="{base - rnd.uniform(0, h * .5):.0f}" rx="{rnd.uniform(30, 90):.0f}" ry="{rnd.uniform(14, 40):.0f}" fill="#5e6a4e" opacity=".45"/>')
    out.append(f'<path d="M{x - 30},{base - h} L{x + w * .08:.0f},{base - h - h * .45:.0f} L{x + w * .92:.0f},{base - h - h * .45:.0f} L{x + w + 30},{base - h} Z" fill="#4a2a22"/>')
    out.append(f'<path d="M{x + w * .08:.0f},{base - h - h * .45:.0f} L{x + w * .92:.0f},{base - h - h * .45:.0f}" stroke="#ffd9a0" stroke-width="5" opacity=".5"/>')
    n = max(3, int(w // 150)); ww = w / n
    for i in range(n):
        cx = x + ww * (i + .5); on = rnd.random() < 0.45
        col = "#ffd28a" if on else "#1a1c20"
        op = (0.95 * lit) if on else 0.95
        out.append(f'<path d="M{cx - ww * .22:.0f},{base - h * .12:.0f} L{cx - ww * .22:.0f},{base - h * .62:.0f} A{ww * .22:.0f},{ww * .22:.0f} 0 0 1 {cx + ww * .22:.0f},{base - h * .62:.0f} L{cx + ww * .22:.0f},{base - h * .12:.0f} Z" fill="{col}" opacity="{op:.2f}"/>')
        if on:
            out.append(U.glow(cx, base - h * .45, ww * .7, "#ffcf7a", 0.35 * lit, f"fw{seed}_{i}"))
    return "".join(out)


def berm(cw, y, col="#2f4a36", hi="#6a8a5a", seed=2, amp=40):
    """Gundukan tanah berumput (tanggul tanah buatan) dengan helai rumput & garis cahaya bulan di punggungnya."""
    rnd = random.Random(seed)
    d = f"M0,{y + 30} " + " ".join(f"Q{cw * (i + .5) / 6:.0f},{y - amp * rnd.uniform(.4, 1):.0f} {cw * (i + 1) / 6:.0f},{y + rnd.uniform(-10, 20):.0f}" for i in range(6)) + f" L{cw},3000 L0,3000 Z"
    grass = "".join(f'<path d="M{gx:.0f},{y + 10 + rnd.uniform(0, 60):.0f} l{rnd.uniform(-10, 10):.0f},-{rnd.uniform(25, 60):.0f}" stroke="{hi}" stroke-width="4" opacity=".6"/>' for gx in [rnd.uniform(0, cw) for _ in range(160)])
    return f'<path d="{d}" fill="{col}"/><path d="{d}" fill="none" stroke="{hi}" stroke-width="7" opacity=".55"/>{grass}'


FORT_FAR = static("fortf", fort(500, 1880, 1600, 330, seed=3), d=3.0, cw=2600, ch=2600)
BERM_FRONT = static("bermf", berm(2600, 1640, seed=4, amp=60), d=2.0, cw=2600, ch=2600)
BERM_NEAR = static("bermn", berm(2000, 2050, col="#203428", hi="#86a46a", seed=9, amp=90), d=1.1, cw=2000, ch=2400)


def gate_svg(open_k=0.0):
    """Gerbang utama: gapura lengkung bata, pintu kayu tebal (terbuka open_k), lentera dinding."""
    gx, gy = 800, 1980
    door = 260 * (1 - open_k)
    return (f'<rect x="0" y="900" width="1600" height="1100" fill="#9c9078"/>'
            + "".join(f'<rect x="0" y="{900 + k * 70}" width="1600" height="3" fill="#7a6e58" opacity=".6"/>' for k in range(16))
            + f'<rect x="0" y="900" width="1600" height="90" fill="#7e725c"/><path d="M-20,900 L800,560 L1620,900 Z" fill="#4a2a22"/>'
            + f'<path d="M{gx - 300},{gy} L{gx - 300},1360 A300,300 0 0 1 {gx + 300},1360 L{gx + 300},{gy} Z" fill="#06080a"/>'
            + f'<path d="M{gx - 300},{gy} L{gx - 300},1360 A300,300 0 0 1 {gx + 300},1360 L{gx + 300},{gy}" fill="none" stroke="#c8b896" stroke-width="34"/>'
            + f'<rect x="{gx - 300}" y="1200" width="{door:.0f}" height="780" fill="#4a3220"/><rect x="{gx + 300 - door:.0f}" y="1200" width="{door:.0f}" height="780" fill="#3e2a1a"/>'
            + "".join(f'<circle cx="{gx - 300 + door * .5:.0f}" cy="{1300 + k * 120}" r="9" fill="#1a120a"/><circle cx="{gx + 300 - door * .5:.0f}" cy="{1300 + k * 120}" r="9" fill="#1a120a"/>' for k in range(6))
            + U.glow(380, 1250, 220, "#ffc060", .65, "gl1") + U.glow(1220, 1250, 220, "#ffc060", .65, "gl2")
            + '<rect x="364" y="1220" width="32" height="48" rx="6" fill="#fff0c0"/><rect x="1204" y="1220" width="32" height="48" rx="6" fill="#fff0c0"/>'
            + '<rect x="0" y="1980" width="1600" height="500" fill="#3a3a30"/>')


GATE = static("gate", gate_svg(), d=1.0, cw=1600, ch=2400)


def cross_svg(k):
    """Diagram potongan: permukaan tanah, benteng di bawah garis tanah, gundukan setinggi bangunan."""
    g = 1500; e = ease(k)
    return (f'<rect width="1600" height="2400" fill="#cbbd98"/>'
            + "".join(f'<line x1="0" y1="{y}" x2="1600" y2="{y}" stroke="#a8996e" stroke-width="2" opacity=".5"/>' for y in range(60, 2400, 60))
            + f'<rect x="0" y="{g}" width="1600" height="900" fill="#8a6e48"/>'
            + f'<path d="M0,{g} L300,{g} L360,{g - 330 * e:.0f} L420,{g - 330 * e:.0f} L480,{g + 120} L1120,{g + 120} L1180,{g - 330 * e:.0f} L1240,{g - 330 * e:.0f} L1300,{g} L1600,{g} L1600,{g + 30} L0,{g + 30} Z" fill="#5e7a48"/>'
            + f'<rect x="520" y="{g + 120 - 300}" width="560" height="300" fill="#efe4c8" stroke="#3a2a18" stroke-width="8"/>'
            + f'<path d="M500,{g - 180} L800,{g - 300} L1100,{g - 180} Z" fill="#7a3a2a" stroke="#3a2a18" stroke-width="8"/>'
            + "".join(f'<path d="M{x},{g + 80} L{x},{g - 60} A24,24 0 0 1 {x + 48},{g - 60} L{x + 48},{g + 80} Z" fill="#3a2a18"/>' for x in (580, 700, 852, 972))
            + f'<line x1="0" y1="{g}" x2="1600" y2="{g}" stroke="#2a1a0e" stroke-width="10" stroke-dasharray="40 20"/>'
            + f'<text x="800" y="{g + 240}" text-anchor="middle" font-family="{U.FONT}" font-weight="800" font-size="44" fill="#2a1a0e">- - - PERMUKAAN TANAH - - -</text>'
            + f'<path d="M1360,{g} L1360,{g + 120}" stroke="#8a1c14" stroke-width="10" opacity="{e:.2f}"/><path d="M1340,{g + 100} L1360,{g + 130} L1380,{g + 100}" fill="none" stroke="#8a1c14" stroke-width="10" opacity="{e:.2f}"/>')


def nusantara_map(t, prog):
    k = ease(prog); pulse = 1 + 0.15 * math.sin(t * 6)
    return (f'<rect x="150" y="430" width="1300" height="1560" rx="30" fill="#c8b88e"/><rect x="150" y="430" width="1300" height="1560" rx="30" fill="none" stroke="#7a5a30" stroke-width="12"/>'
            f'<path d="M180,1500 C380,1460 600,1520 820,1480 C1000,1450 1250,1500 1420,1470 L1420,1960 L180,1960 Z" fill="#b8a882"/>'
            f'<path d="M300,700 C420,900 560,1050 760,1160" stroke="#4f7488" stroke-width="{24 * k + 2:.0f}" fill="none" stroke-linecap="round"/>'
            f'<path d="M1180,1400 C1050,1300 900,1230 760,1160" stroke="#4f7488" stroke-width="{20 * k + 2:.0f}" fill="none" stroke-linecap="round"/>'
            f'<path d="M760,1160 C800,1000 900,820 1100,620" stroke="#4f7488" stroke-width="{30 * k + 2:.0f}" fill="none" stroke-linecap="round"/>'
            f'<rect x="{730}" y="{1130}" width="60" height="60" fill="none" stroke="#8a1c14" stroke-width="9" opacity="{k:.2f}" transform="rotate(12 760 1160)"/>'
            f'<circle cx="760" cy="1160" r="{80 * pulse * k:.0f}" fill="none" stroke="#8a1c14" stroke-width="6" opacity="{k * .7:.2f}"/>'
            f'<text x="430" y="860" font-family="{U.FONT}" font-weight="800" font-size="40" fill="#2a2a20" opacity="{k:.2f}" transform="rotate(48 430 860)">BENGAWAN SOLO</text>'
            f'<text x="900" y="1400" font-family="{U.FONT}" font-weight="800" font-size="40" fill="#2a2a20" opacity="{k:.2f}" transform="rotate(30 900 1400)">KALI MADIUN</text>'
            f'<text x="800" y="1900" text-anchor="middle" font-family="{U.FONT}" font-weight="900" font-size="80" fill="#3a2010" opacity=".85">NGAWI</text>'
            f'<text x="800" y="1290" text-anchor="middle" font-family="{U.FONT}" font-weight="900" font-size="46" fill="#5a1410" opacity="{k:.2f}">BENTENG</text>')


def aerial_svg(t):
    """Tampak atas: benteng persegi di tengah, dikelilingi gundukan tanah & parit berair."""
    out = ['<rect width="2400" height="2600" fill="#3e5a3a"/>']
    rnd = random.Random(12)
    for _ in range(70):
        out.append(f'<circle cx="{rnd.uniform(0, 2400):.0f}" cy="{rnd.uniform(0, 2600):.0f}" r="{rnd.uniform(40, 120):.0f}" fill="#2a4630" opacity=".8"/>')
    out.append('<rect x="560" y="660" width="1280" height="1280" rx="40" fill="#5e7e90"/>')      # parit
    out.append('<rect x="610" y="710" width="1180" height="1180" rx="30" fill="#5c7a48"/>')      # gundukan
    out.append('<rect x="700" y="800" width="1000" height="1000" fill="#3a4a34"/>')              # halaman rendah
    out.append('<path d="M760,860 L1640,860 L1640,1000 L900,1000 L900,1740 L760,1740 Z" fill="#7a3a2a"/>')   # atap bangunan L
    out.append('<path d="M1500,1100 L1640,1100 L1640,1740 L1000,1740 L1000,1600 L1500,1600 Z" fill="#6e342a"/>')
    out.append(f'<rect x="560" y="660" width="1280" height="1280" rx="40" fill="none" stroke="#e8f0f4" stroke-width="5" opacity="{.35 + .15 * math.sin(t * 2):.2f}"/>')
    return "".join(out)


AERIAL_FIELD = static("aer", aerial_svg(0), d=1.0, cw=2400, ch=2600)


def corridor_svg():
    """Lorong berlengkung di dalam benteng: deret lengkung menjauh, lantai batu, lentera dinding."""
    out = ['<rect width="1600" height="2400" fill="#2a2a26"/>']
    for i in range(7):
        s = 1 - i * 0.13; cx = 800; top = 900 + i * 70; w = 1300 * s; h = 1300 * s
        col = ["#8e8470", "#7e7462", "#6e6656", "#5e584a", "#4e4a40", "#3e3c34", "#2e2e2a"][i]
        out.append(f'<path d="M{cx - w / 2:.0f},{top + h:.0f} L{cx - w / 2:.0f},{top + w * .3:.0f} A{w / 2:.0f},{w * .3:.0f} 0 0 1 {cx + w / 2:.0f},{top + w * .3:.0f} L{cx + w / 2:.0f},{top + h:.0f}" fill="none" stroke="{col}" stroke-width="{70 * s:.0f}"/>')
    out.append('<path d="M0,2200 L640,1700 L960,1700 L1600,2200 L1600,2400 L0,2400 Z" fill="#3a3830"/>')
    out.append("".join(f'<line x1="{800 + (x - 800) * .3:.0f}" y1="1700" x2="{x}" y2="2400" stroke="#2a2822" stroke-width="5"/>' for x in range(-400, 2000, 240)))
    out.append(U.glow(300, 1300, 260, "#ffc060", .7, "cl1") + '<rect x="284" y="1270" width="32" height="50" rx="6" fill="#fff0c0"/>')
    out.append(U.glow(1130, 1450, 160, "#ffc060", .5, "cl2") + '<rect x="1120" y="1430" width="20" height="32" rx="5" fill="#fff0c0"/>')
    return "".join(out)


CORRIDOR = static("cor", corridor_svg(), d=1.0, cw=1600, ch=2400)


def courtyard(cw=2600, base=1820):
    return fort(200, base, 2200, 520, lit=0.8, seed=7, wall="#8e8470") + f'<rect x="0" y="{base}" width="{cw}" height="800" fill="#3e4436"/>'


COURT = static("court", courtyard(), d=2.0, cw=2600, ch=2600)


def grave_svg(x=800, y=1960):
    """Makam sederhana (gundukan + nisan batu polos, pagar rendah), pohon kamboja di belakang — tanpa simbol agama."""
    return (f'<rect x="{x - 260}" y="{y - 40}" width="520" height="70" fill="#8a8270"/>'
            f'<path d="M{x - 220},{y - 40} Q{x},{y - 160} {x + 220},{y - 40} Z" fill="#5a4a34"/>'
            f'<rect x="{x - 175}" y="{y - 250}" width="56" height="200" rx="18" fill="#d8d0bc"/><rect x="{x + 119}" y="{y - 210}" width="50" height="170" rx="16" fill="#cfc6b0"/>'
            + "".join(f'<rect x="{x - 300 + k * 60}" y="{y - 90}" width="14" height="120" fill="#3a3a30"/>' for k in range(11))
            + f'<rect x="{x - 300}" y="{y - 90}" width="614" height="12" fill="#3a3a30"/>')


def kamboja(x, base, h, col="#0e1e1c"):
    return (f'<path d="M{x},{base} C{x - 20},{base - h * .5} {x + 40},{base - h * .7} {x - 60},{base - h}" stroke="{col}" stroke-width="{h * .06:.0f}" fill="none"/>'
            + "".join(f'<circle cx="{x - 60 + dx:.0f}" cy="{base - h + dy:.0f}" r="{h * .14:.0f}" fill="{col}"/>' for dx, dy in ((-80, 10), (40, -30), (120, 30), (-10, 80), (-150, 70)))
            + "".join(f'<circle cx="{x - 60 + dx:.0f}" cy="{base - h + dy:.0f}" r="10" fill="#f6ead0" opacity=".85"/>' for dx, dy in ((-60, 20), (50, -10), (110, 50), (0, 90))))


def field_svg():
    """Sawah/kebun tanam paksa: petak berundak dengan tanaman (nila/kopi) berderet."""
    out = ['<rect width="2600" height="2600" fill="#5a6a3a"/>']
    for r in range(14):
        y = 1500 + r * 70
        out.append(f'<rect x="0" y="{y}" width="2600" height="8" fill="#7a8a4a" opacity=".6"/>')
        out.append("".join(f'<ellipse cx="{(x + r * 37) % 2600}" cy="{y - 10}" rx="{16 + r * 2}" ry="{24 + r * 3}" fill="#2e4424"/>' for x in range(0, 2600, 90 - r * 2)))
    return "".join(out)


FIELD = static("field", field_svg(), d=1.6, cw=2600, ch=2600)

# ---------------------------------------------------------------- SANG PENJAGA (brand.md)


def penjaga(x, y, h, t, flame=1.0, point=0.0, wave=0.0, turn=0.0, gid="pj"):
    """Sang Penjaga: mantel panjang gelap, syal merah, kepala = lentera besi tua tanpa wajah (api di dalam kaca),
    liontin "?" di dada, "?" bordir emas tua di dada kiri (sisi penonton). point/wave 0..1 = lengan kanan menunjuk/melambai."""
    u = h / 7.5
    body = U.stander(x, y, h, t, phase=0.3, facing=1, coat="#1e1a1c", rim="#ffcf8a", rim_k=0.35 + 0.45 * flame, turn=turn, scarf="#9a2a20")
    hx, hy = x + math.sin(math.radians(turn)) * 6 * u, y - 7.55 * u
    fl = flame * (1 + 0.07 * math.sin(t * 17) + 0.04 * math.sin(t * 29))
    lw, lh = u * 1.05, u * 1.25
    lamp = (U.glow(hx, hy, u * 6.5 * max(0.05, fl), "#ffc46b", 0.55 * min(1, fl), gid + "g")
            + f'<path d="M{hx - lw * .7:.1f},{hy - lh * .5:.1f} L{hx:.1f},{hy - lh * .95:.1f} L{hx + lw * .7:.1f},{hy - lh * .5:.1f} Z" fill="#2a2420"/>'
            + f'<circle cx="{hx:.1f}" cy="{hy - lh * 1.12:.1f}" r="{u * .22:.1f}" fill="none" stroke="#2a2420" stroke-width="{u * .09:.1f}"/>'
            + f'<rect x="{hx - lw / 2:.1f}" y="{hy - lh / 2:.1f}" width="{lw:.1f}" height="{lh:.1f}" fill="#{"ffe2a0" if fl > .2 else "2c3640"}" opacity="{0.35 + 0.6 * min(1, fl):.2f}"/>'
            + (f'<ellipse cx="{hx:.1f}" cy="{hy + lh * .1:.1f}" rx="{lw * .2 * fl:.1f}" ry="{lh * .32 * fl:.1f}" fill="#fff6d8"/>' if fl > 0.03 else "")
            + f'<rect x="{hx - lw / 2:.1f}" y="{hy - lh / 2:.1f}" width="{lw:.1f}" height="{lh:.1f}" fill="none" stroke="#2a2420" stroke-width="{u * .12:.1f}"/>'
            + f'<path d="M{hx - lw / 2:.1f},{hy - lh / 2:.1f} L{hx + lw / 2:.1f},{hy + lh / 2:.1f} M{hx + lw / 2:.1f},{hy - lh / 2:.1f} L{hx - lw / 2:.1f},{hy + lh / 2:.1f}" stroke="#2a2420" stroke-width="{u * .06:.1f}"/>'
            + f'<rect x="{hx - lw * .62:.1f}" y="{hy + lh * .45:.1f}" width="{lw * 1.24:.1f}" height="{u * .2:.1f}" fill="#2a2420"/>')
    ny = y - 6.6 * u
    badge = (f'<text x="{x - u * .42:.1f}" y="{ny + u * 1.15:.1f}" text-anchor="middle" font-family="DejaVu Serif, serif" font-weight="900" font-size="{u * .62:.1f}" fill="#c99a2a" opacity=".9" transform="rotate(-4 {x - u * .42:.1f} {ny + u:.1f})">?</text>'
             f'<circle cx="{x + u * .05:.1f}" cy="{ny + u * 1.25:.1f}" r="{u * .17:.1f}" fill="#b08a3a"/><text x="{x + u * .05:.1f}" y="{ny + u * 1.36:.1f}" text-anchor="middle" font-family="DejaVu Serif, serif" font-weight="900" font-size="{u * .26:.1f}" fill="#f2c230">?</text>')
    arm = ""
    if point > 0 or wave > 0:
        sx, sy = x + u * .45, ny + u * .45
        ang = math.pi + 0.25 + 0.45 * ease(point) if point > 0 else -1.7 + 0.35 * math.sin(t * 9) * ease(wave)
        L = 2.6 * u
        ex, ey = sx + math.cos(ang) * L, sy + math.sin(ang) * L
        arm = (f'<path d="M{sx:.1f},{sy:.1f} L{ex:.1f},{ey:.1f}" stroke="#1e1a1c" stroke-width="{u * .44:.1f}" stroke-linecap="round"/>'
               f'<path d="M{sx:.1f},{sy - u * .08:.1f} L{ex:.1f},{ey - u * .08:.1f}" stroke="#ffcf8a" stroke-width="{u * .08:.1f}" opacity="{.6 * flame:.2f}" stroke-linecap="round"/>'
               f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{u * .24:.1f}" fill="#d8b890"/>')
    return body + badge + arm + lamp


def gesture(text, t, t0, x, y, size=46):
    """Teks gestur kecil serif miring krem + garis merah tipis (brand.md)."""
    k = ease(min(1.0, max(0.0, (t - t0) / 0.4)))
    if k <= 0:
        return ""
    return (f'<g opacity="{k:.2f}"><text x="{x}" y="{y}" font-family="DejaVu Serif, serif" font-style="italic" font-size="{size}" fill="#f0e2c4" stroke="#05080f" stroke-width="5" paint-order="stroke">{text}</text>'
            f'<line x1="{x}" y1="{y + 14}" x2="{x + (len(text) * size * .5) * k:.0f}" y2="{y + 14}" stroke="#c0392b" stroke-width="3"/></g>')


def logo_q():
    """Logo "?" kuning pojok kanan atas (di luar zona UI), opasitas ±60%."""
    return '<text x="1010" y="120" text-anchor="middle" font-family="DejaVu Serif, serif" font-weight="900" font-size="92" fill="#f2c230" opacity=".6" stroke="#05080f" stroke-width="4" paint-order="stroke">?</text>'


def villager(x, y, h, t, phase=0.0, facing=1, walk=True, torch=True, gid="vt"):
    fig = (Hm.walker(x, y, h, t, phase=phase, facing=facing, coat="#4a3426", rim="#ffd9a0", rim_k=0.7, scarf="#8a5a2a") if walk
           else U.stander(x, y, h, t, phase=phase, facing=facing, coat="#4a3426", rim="#ffd9a0", rim_k=0.7, scarf="#8a5a2a"))
    if torch:
        u = h / 7.5; lx, ly = x + facing * u * 1.0, y - 4.6 * u
        f = 1 + .08 * math.sin(t * 13 + phase)
        fig += U.glow(lx, ly, u * 4 * f, "#ffc060", .6, gid) + f'<rect x="{lx - u * .16:.1f}" y="{ly - u * .22:.1f}" width="{u * .32:.1f}" height="{u * .44:.1f}" rx="{u * .08:.1f}" fill="#fff0c0"/>'
    return fig


def soldiers(t, lt, x0, y, h, n=5, rows=2, speed=60, facing=1):
    """Barisan tentara kolonial (seragam biru tua, senapan di bahu), langkah serempak."""
    out = []
    for r in range(rows):
        for i in range(n):
            x = x0 + facing * (lt * speed - i * h * 0.42) + r * h * 0.2
            yy = y - r * h * 0.12; hh = h * (1 - r * 0.12)
            u = hh / 7.5
            out.append(Hm.walker(x, yy, hh, t, phase=0.0, facing=facing, coat="#26324a" if r == 0 else "#1a2234", rim="#bcd4e0", rim_k=0.55, scarf="#c8c0a8"))
            out.append(f'<line x1="{x - facing * u * .2:.1f}" y1="{yy - 6.2 * u:.1f}" x2="{x - facing * u * 1.0:.1f}" y2="{yy - 8.6 * u:.1f}" stroke="#141820" stroke-width="{u * .18:.1f}" stroke-linecap="round"/>')
    return "".join(out)


def legend_panel(t, lt):
    """Panel legenda bergaya lukisan tua (sepia): sosok berdiri tegak di tengah kilatan senapan yang tak melukainya."""
    out = ['<rect x="120" y="600" width="1360" height="1500" fill="#d8c49a"/><rect x="120" y="600" width="1360" height="1500" fill="none" stroke="#5a3a1a" stroke-width="18"/>',
           '<rect x="150" y="630" width="1300" height="1440" fill="#c2a878"/>', '<rect x="150" y="1720" width="1300" height="350" fill="#9a8058"/>']
    out.append(Hm.walker(820, 1760, 520, t, phase=0.5, facing=-1, coat="#3a2a1a", rim="#fff0c8", rim_k=0.6, stand=True, scarf="#e8e0c8"))
    for i, sx in enumerate((300, 420, 1260)):
        fac = 1 if sx < 800 else -1
        out.append(Hm.walker(sx, 1800, 300, t, phase=i, facing=fac, coat="#2a2a30", rim="#fff0c8", rim_k=0.3, stand=True, scarf="#4a4a50"))
        bx = sx + fac * 90
        out.append(f'<line x1="{sx + fac * 10}" y1="1620" x2="{bx}" y2="1600" stroke="#1a1a1a" stroke-width="10"/>')
        for g in SHOTS_GUN:
            dt = (t - g - i * 0.05)
            if 0 <= dt < 0.18:
                out.append(U.glow(bx + fac * 20, 1598, 90, "#fff2c0", 1 - dt / 0.18, f"mz{i}") + f'<circle cx="{bx + fac * 20}" cy="1598" r="22" fill="#fffbe8"/>')
    out.append(U.glow(820, 1500, 420, "#fff0c8", 0.25 + 0.1 * math.sin(t * 3), "aura"))
    return "".join(out)


def headfog(t, y, h, op=0.8):
    """Pita kabut tebal setinggi kepala: tubuh tentara terlihat, kepala lenyap dalam kabut (legenda — tanpa gore)."""
    out = []
    for i in range(16):
        x = ((i * 137 + t * 45) % 2000) - 200
        out.append(f'<ellipse cx="{x:.0f}" cy="{y + math.sin(t * .8 + i) * 12:.0f}" rx="{220 + (i * 53) % 120}" ry="{h * (0.8 + 0.25 * math.sin(i)):.0f}" fill="#a8c2c4" opacity="{op:.2f}"/>')
    return "".join(out)


def falling_earth(t, lt, cx=800, top=1250):
    rnd = random.Random(int(lt * 3)); out = []
    for i in range(40):
        ph = (lt * 1.6 + i / 40) % 1.0
        x = cx + (i * 37 % 300) - 150 + math.sin(i) * 30; y = top + ph * 500
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{6 + i % 5 * 3}" fill="#4a3624" opacity="{1 - ph:.2f}"/>')
    return "".join(out)


def pit_svg(lt):
    fill = min(1.0, lt / 2.6)
    return ('<rect width="1600" height="2400" fill="#3e4a4a"/>' + U.glow(800, 900, 900, "#9ab8c0", .35, "pm") + '<rect x="0" y="1450" width="1600" height="950" fill="#6a5438"/>'
            f'<path d="M420,1510 L1180,1510 L1120,1900 L480,1900 Z" fill="#160f0a"/>'
            f'<path d="M480,{1900 - 390 * fill:.0f} L1120,{1900 - 390 * fill:.0f} L1120,1900 L480,1900 Z" fill="#7a6040"/>'
            '<path d="M200,1490 Q300,1310 420,1490 Z" fill="#7a6040"/><path d="M1180,1490 Q1320,1330 1420,1490 Z" fill="#7a6040"/>')


def shovel(x, y, t, ph, s=1.0):
    a = math.sin(t * 3.2 + ph) * 25
    return (f'<g transform="rotate({a:.1f} {x} {y})"><line x1="{x}" y1="{y}" x2="{x + 260 * s:.0f}" y2="{y + 200 * s:.0f}" stroke="#1a140e" stroke-width="{16 * s:.0f}" stroke-linecap="round"/>'
            f'<path d="M{x + 250 * s:.0f},{y + 190 * s:.0f} l{50 * s:.0f},{10 * s:.0f} l{-10 * s:.0f},{70 * s:.0f} l{-60 * s:.0f},{-30 * s:.0f} Z" fill="#2a2018"/></g>')


# ---------------------------------------------------------------- shot
def main(t):
    name, t0, t1 = U.shot_at(SHOTS, t, DUR); lt = t - t0; L = t1 - t0
    hx, hy, hr = handheld(t, amp=7, seed=3)
    post = dict(bloom=0.5, vignette=True, sat=1.05, bright=1.0)
    ui = ""
    mist = lambda y=1750, op=.3, col="#cfe0e0", gid="f": dyn(U.fog(t, y=y, op=op, col=col, speed=50, gid=gid), d=1.4, cw=2600, ch=2600)
    dust = lambda s, n=20, col="#ffe2b0": dyn(U.fireflies(t, s, n, col=col, op=.5), d=0.7, blur=3)
    if name in ("ignite", "farewell"):
        end = name == "farewell"
        if not end:
            flame = 0.0 if lt < 0.18 else min(1.0, (lt - 0.18) / (FLAME_ON - 0.18)) ** 0.6
            spark = U.glow(1060, 1340, 60, "#fff2c0", 1.0, "sp") if 0.12 < lt < 0.3 else ""
            cam = dict(x=keys(lt, [(0, 60), (L, -40)]) + hx, y=keys(lt, [(0, -40), (L, 10)]) + hy, z=keys(lt, [(0, 0.0), (L, 0.16)]), roll=hr - 2)
            fig = penjaga(1060, 2010, 560, t, flame=flame) + spark
        else:
            flame = 1.0 if lt < L - 1.1 else max(0.0, (L - 0.25 - lt) / 0.85)
            cam = dict(x=keys(lt, [(0, -40), (L, 60)]) + hx, y=keys(lt, [(0, 10), (L, -40)]) + hy, z=keys(lt, [(0, 0.16), (L, 0.02)]), roll=hr - 2)
            fig = penjaga(1060, 2010, 560, t, flame=flame, wave=min(1, lt / 0.4) * (1 if lt < L - 1.0 else 0))
            ui += gesture("sampai jumpa, Penjaga Lentera", t, t0 + 0.3, 300, 560, size=44)
        layers = [SKY_NIGHT, FAR_TREES, FORT_FAR, BERM_FRONT, mist(1700, .3), dyn(fig, d=1.0, cw=1600, ch=2400), dust(1, 16)]
        post["bloom"] = 0.75; post["rays"] = (W * 0.68, 460, 0.18, (220, 236, 240))
        if not end:
            ui += U.kinetic("BENTENG YANG", t, -0.5, y=400, size=92, col=GOLD, track=False)
            ui += U.kinetic("DISEMBUNYIKAN?", t, -0.5, y=510, size=104, col=GOLD, track=False)
    elif name == "fort_low":
        cam = dict(x=keys(lt, [(0, -180), (L, 120)]) + hx, y=keys(lt, [(0, 260), (L, 120)]) + hy, z=keys(lt, [(0, 0.15), (L, 0.35)]), roll=hr + 2)
        layers = [SKY_NIGHT, FAR_TREES, FORT_FAR, BERM_FRONT, mist(1650, .35), BERM_NEAR, dust(2, 18)]
        post["rays"] = (W * 0.7, 420, 0.2, (220, 236, 240))
    elif name == "cross":
        k = min(1.0, lt / 1.2)
        cam = dict(x=keys(lt, [(0, 80), (L, -60)]) + hx * .5, y=keys(lt, [(0, 60), (L, -20)]) + hy * .5, z=keys(lt, [(0, -0.05), (L, 0.18)]), roll=hr + 2)
        layers = [dyn(cross_svg(k), d=1.0, cw=1600, ch=2400), dust(3, 10)]
        ui += U.kinetic("LEBIH RENDAH DARI TANAH", t, t0 + 0.2, y=330, size=58, col=GOLD)
    elif name == "warga":
        cam = dict(x=keys(lt, [(0, -160), (L, 120)]) + hx, y=keys(lt, [(0, 300), (L, 330)]) + hy, z=keys(lt, [(0, 0.1), (L, 0.3)]), roll=hr - 1)
        v = villager(1050 - lt * 120, 1990, 420, t, phase=0.0, facing=-1)
        layers = [SKY_NIGHT, FAR_TREES, FORT_FAR, BERM_FRONT, dyn(v, d=1.0, cw=1600, ch=2400), mist(1900, .25), dust(4, 14)]
        ui += U.kinetic("“BENTENG PENDEM”", t, 5.3, y=330, size=74, col=GOLD)
    elif name == "gate":
        cam = dict(x=keys(lt, [(0, 60), (L, -40)]) + hx, y=keys(lt, [(0, 40), (L, 140)]) + hy, z=keys(lt, [(0, 0.0), (L, 0.32)]), roll=hr)
        layers = [SKY_NIGHT, GATE, mist(1950, .3), dust(5, 16)]
        post["bloom"] = 0.7
    elif name == "map":
        cam = dict(x=keys(lt, [(0, 120), (L, -60)]) + hx * .5, y=keys(lt, [(0, 100), (L, -20)]) + hy * .5, z=keys(lt, [(0, -0.05), (L, 0.2)]), roll=hr + 3)
        layers = [static("desk", '<rect width="2000" height="2800" fill="#3a2a1c"/>' + U.glow(1000, 1300, 1000, "#ffcf7a", .5, "dg"), d=1.4, cw=2000, ch=2800),
                  dyn(nusantara_map(t, min(1, lt / 1.4)), d=1.0, cw=1600, ch=2400), dust(6, 14)]
        ui += U.kinetic("±1839–1845", t, t0 + 0.2, y=330, size=96, col=GOLD)
    elif name == "rivers":
        cam = dict(x=keys(lt, [(0, -220), (L, 160)]) + hx, y=keys(lt, [(0, 60), (L, 140)]) + hy, z=keys(lt, [(0, 0.05), (L, 0.3)]), roll=hr + 2)
        water = ('<path d="M0,1760 C500,1720 900,1800 1300,1860 L2600,1900 L2600,2600 L0,2600 Z" fill="#7a96a0"/>'
                 '<path d="M1300,1860 C1700,1820 2200,1760 2600,1700 L2600,1900 Z" fill="#6a8a98"/>'
                 + "".join(f'<line x1="{(i * 173 - t * 50) % 2600:.0f}" y1="{1820 + (i * 61) % 700}" x2="{(i * 173 - t * 50) % 2600 + 160:.0f}" y2="{1820 + (i * 61) % 700}" stroke="#ffe8c0" stroke-width="5" opacity=".45"/>' for i in range(34)))
        layers = [SKY_DUSK, FAR_TREES, static("fortr", fort(900, 1640, 900, 200, seed=5), d=3.0, cw=2600, ch=2600), dyn(water, d=2.0, cw=2600, ch=2600), mist(1800, .35, "#e8d8c8"), dust(7)]
        post["rays"] = (W * 0.3, 640, 0.3, (255, 226, 170))
        ui += U.kinetic("BENGAWAN SOLO + KALI MADIUN", t, t0 + 0.2, y=330, size=50, col=GOLD)
    elif name == "aerial":
        cam = dict(x=keys(lt, [(0, -120), (L, 100)]) + hx * .6, y=keys(lt, [(0, 120), (L, -60)]) + hy * .6, z=keys(lt, [(0, -0.3), (L, 0.15)]), roll=keys(lt, [(0, -10), (L, 6)]) + hr)
        layers = [AERIAL_FIELD, dyn(U.fog(t, y=1000, op=.22, col="#e0e8e8", gid="f3"), d=0.6, cw=2600, ch=2600, blur=4)]
        post["rays"] = (W * 0.8, 200, 0.18, (255, 226, 170))
        ui += U.kinetic("GUNDUKAN + PARIT", t, t0 + 0.3, y=330, size=64, col=GOLD)
    elif name == "berm_wall":
        cam = dict(x=keys(lt, [(0, 140), (L, -100)]) + hx, y=keys(lt, [(0, 200), (L, 120)]) + hy, z=keys(lt, [(0, 0.1), (L, 0.3)]), roll=hr - 2)
        layers = [SKY_NIGHT, FAR_TREES, static("forttop", fort(600, 1740, 1400, 380, seed=8), d=2.6, cw=2600, ch=2600),
                  static("bermtall", berm(2600, 1560, col="#2a4630", hi="#7a9a62", seed=11, amp=30), d=2.2, cw=2600, ch=2600), mist(1700, .3), dust(8, 14)]
        ui += U.kinetic("SETINGGI BANGUNAN", t, t0 + 0.2, y=330, size=64, col=GOLD)
    elif name == "berm_walk":
        cam = dict(x=keys(lt, [(0, -120), (L, 140)]) + hx, y=keys(lt, [(0, 260), (L, 300)]) + hy, z=keys(lt, [(0, 0.15), (L, 0.35)]), roll=hr + 1)
        v = villager(520 + lt * 110, 1960, 360, t, phase=1.0, facing=1, gid="vt2")
        layers = [SKY_NIGHT, FAR_TREES, FORT_FAR, static("bermw", berm(2600, 1720, col="#2a4630", hi="#7a9a62", seed=13, amp=20), d=1.6, cw=2600, ch=2600),
                  dyn(v, d=1.0, cw=1600, ch=2400), mist(1950, .3), dust(9, 12)]
    elif name == "plaque":
        k = ease(min(1.0, lt / 0.8))
        cam = dict(x=keys(lt, [(0, 60), (L, -40)]) + hx * .7, y=keys(lt, [(0, 120), (L, 150)]) + hy * .7, z=keys(lt, [(0, 0.0), (L, 0.16)]), roll=hr)
        sweep = 1000 - 560 * ease(min(1.0, lt / 1.6))
        board = (f'<rect x="400" y="1060" width="580" height="340" rx="12" fill="#6a6250"/><rect x="425" y="1085" width="530" height="290" rx="8" fill="#8e8670"/>'
                 f'<text x="690" y="1195" text-anchor="middle" font-family="DejaVu Serif, serif" font-weight="900" font-size="54" fill="#2a2418">BENTENG</text>'
                 f'<text x="690" y="1275" text-anchor="middle" font-family="DejaVu Serif, serif" font-weight="900" font-size="52" fill="#2a2418">VAN DEN BOSCH</text>'
                 f'<text x="690" y="1340" text-anchor="middle" font-family="DejaVu Serif, serif" font-size="30" fill="#3a3428">NGAWI</text>'
                 f'<rect x="670" y="1400" width="40" height="580" fill="#4a4232"/>' + U.glow(sweep, 1230, 320, "#ffcf7a", 0.55, "sw"))
        layers = [SKY_NIGHT, FAR_TREES, FORT_FAR, dyn(board + '<rect x="0" y="1980" width="1600" height="500" fill="#2e3a2c"/>' + penjaga(1110, 2000, 560, t, flame=1.0, point=k, turn=-4), d=1.0, cw=1600, ch=2400), mist(1950, .25), dust(10, 12)]
        post["bloom"] = 0.7
        ui += gesture("dengar ini…", t, t0 + 0.4, 640, 560)
    elif name == "tanam":
        cam = dict(x=keys(lt, [(0, -160), (L, 140)]) + hx, y=keys(lt, [(0, 240), (L, 280)]) + hy, z=keys(lt, [(0, 0.1), (L, 0.3)]), roll=hr - 2)
        farmers = "".join(U.stander(x, 2000 - i * 30, 300 - i * 30, t, phase=i, facing=1, coat="#5a4430", rim="#ffd9a0", rim_k=0.5, turn=14, scarf="#8a6a3a") for i, x in enumerate((480, 680, 860)))
        boss = U.stander(1110, 1990, 380, t, phase=0.4, facing=-1, coat="#e0d8c8", rim="#ffd9a0", rim_k=0.4, scarf="#2a2a2a")
        layers = [SKY_DAY, FAR_TREES, FIELD, dyn(farmers + boss, d=1.0, cw=1600, ch=2400), mist(1900, .2, "#f0e0c0"), dust(11, 10)]
        post["rays"] = (W * 0.75, 500, 0.3, (255, 226, 170)); post["sat"] = 0.95
        ui += U.kinetic("TANAM PAKSA · 1830", t, t0 + 0.2, y=330, size=60, col=GOLD)
    elif name == "corridor":
        cam = dict(x=hx * .8 + keys(lt, [(0, 40), (L, -30)]), y=keys(lt, [(0, 40), (L, 60)]) + hy * .8, z=keys(lt, [(0, 0.0), (L, 0.42)]), roll=hr)
        layers = [CORRIDOR, dyn(U.fog(t, y=1900, op=.35, col="#b8c8c8", speed=30, gid="fc"), d=1.0, cw=1600, ch=2400, blur=2), dust(12, 18, "#d0e0e0")]
        post["bloom"] = 0.6; post["sat"] = 0.95
    elif name in ("march", "march_low"):
        low = name == "march_low"
        if not low:
            cam = dict(x=keys(lt, [(0, -100), (L, 100)]) + hx, y=keys(lt, [(0, 220), (L, 260)]) + hy, z=keys(lt, [(0, 0.05), (L, 0.25)]), roll=hr)
            sol = soldiers(t, lt, 640, 1990, 330, n=5, rows=2, speed=60, facing=-1)
            layers = [SKY_NIGHT, COURT, dyn(sol, d=1.0, cw=1600, ch=2400),
                      dyn(headfog(t, 1690, 120), d=0.98, cw=1600, ch=2400, blur=10),
                      mist(1980, .35), dust(13, 14, "#d8e8e8")]
            ui += U.kinetic("LEGENDA WARGA", t, t0 + 0.2, y=330, size=64, col=PALE)
        else:
            cam = dict(x=keys(lt, [(0, 120), (L, -100)]) + hx, y=keys(lt, [(0, 260), (L, 300)]) + hy, z=keys(lt, [(0, 0.25), (L, 0.38)]), roll=hr + 2)
            sol = soldiers(t, lt, 760, 2020, 640, n=3, rows=1, speed=70, facing=-1)
            layers = [SKY_NIGHT, COURT, dyn(sol, d=1.0, cw=1600, ch=2400), dyn(headfog(t, 1440, 180), d=0.98, cw=1600, ch=2400, blur=12), mist(2050, .4), dust(14, 14, "#d8e8e8")]
        post["sat"] = 0.85; post["bloom"] = 0.6; post["tint"] = (150, 200, 210, 0.08)
    elif name in ("grave", "grave_warga"):
        w = name == "grave_warga"
        cam = dict(x=keys(lt, [(0, -80 if not w else 120), (L, 80 if not w else -60)]) + hx, y=keys(lt, [(0, 260), (L, 300)]) + hy,
                   z=keys(lt, [(0, 0.1 if not w else 0.25), (L, 0.32 if not w else 0.45)]), roll=hr)
        lamp = U.glow(1000, 1900, 240, "#ffc060", .7, "gl") + '<rect x="985" y="1880" width="30" height="44" rx="6" fill="#fff0c0"/>'
        fig = villager(560, 1990, 400, t, phase=0.5, facing=1, walk=False, gid="vt3") if w else ""
        layers = [SKY_NIGHT, COURT, dyn(kamboja(1250, 1960, 700) + grave_svg() + lamp + fig, d=1.0, cw=1600, ch=2400), mist(1950, .35), dust(15, 16)]
        post["bloom"] = 0.7
        if not w:
            ui += U.kinetic("MAKAM DI DALAM BENTENG", t, t0 + 0.2, y=330, size=54, col=GOLD)
    elif name == "legend":
        cam = dict(x=keys(lt, [(0, 60), (L, -40)]) + hx * .6, y=keys(lt, [(0, 60), (L, 0)]) + hy * .6, z=keys(lt, [(0, 0.0), (L, 0.2)]), roll=hr + 1)
        layers = [static("desk2", '<rect width="2000" height="2800" fill="#2a2018"/>' + U.glow(1000, 1300, 1100, "#ffcf7a", .45, "dg2"), d=1.4, cw=2000, ch=2800),
                  dyn(legend_panel(t, lt), d=1.0, cw=1600, ch=2400), dust(16, 12)]
        post["sat"] = 0.9
        ui += U.kinetic("MENURUT LEGENDA", t, t0 + 0.2, y=330, size=62, col=GOLD)
    elif name == "buried":
        cam = dict(x=keys(lt, [(0, 40), (L, -40)]) + hx, y=keys(lt, [(0, 120), (L, 200)]) + hy, z=keys(lt, [(0, 0.1), (L, 0.4)]), roll=hr - 1)
        lamp = U.glow(1150, 1440, 420, "#ffb050", .8, "bl") + '<rect x="1134" y="1420" width="32" height="48" rx="6" fill="#fff0c0"/>'
        art = pit_svg(lt) + shovel(430, 1250, t, 0) + falling_earth(t, lt) + lamp
        layers = [dyn(art, d=1.0, cw=1600, ch=2400), mist(1900, .3, "#c0c8c0"), dust(17, 12)]
        post["bloom"] = 0.65; post["sat"] = 0.9
    elif name == "moat":
        cam = dict(x=keys(lt, [(0, -200), (L, 160)]) + hx, y=keys(lt, [(0, 120), (L, 60)]) + hy, z=keys(lt, [(0, 0.05), (L, 0.28)]), roll=hr + 3)
        water = ('<rect x="0" y="1820" width="2600" height="300" fill="#4e6e78"/>'
                 + "".join(f'<line x1="{(i * 151 + t * 40) % 2600:.0f}" y1="{1840 + (i * 37) % 260}" x2="{(i * 151 + t * 40) % 2600 + 140:.0f}" y2="{1840 + (i * 37) % 260}" stroke="#e0f0f0" stroke-width="4" opacity=".4"/>' for i in range(30))
                 + '<rect x="0" y="2120" width="2600" height="500" fill="#24382a"/>')
        layers = [SKY_NIGHT, FAR_TREES, FORT_FAR, static("bermm", berm(2600, 1700, seed=17, amp=50), d=2.2, cw=2600, ch=2600), dyn(water, d=1.6, cw=2600, ch=2600), mist(1850, .3), dust(18, 12)]
    elif name == "descend":
        k = ease(min(1.0, lt / L))
        cam = dict(x=hx * .6 + keys(lt, [(0, 0), (L, 20)]), y=keys(lt, [(0, -200), (L, 360)]) + hy * .6, z=keys(lt, [(0, 0.0), (L, 0.3)]), roll=hr * .6)
        layers = [SKY_NIGHT, FAR_TREES, static("bermd", berm(2600, 1500, col="#24402c", hi="#7a9a62", seed=21, amp=30), d=2.4, cw=2600, ch=2600),
                  static("fortd", fort(300, 2300, 2000, 520, seed=9), d=2.0, cw=2600, ch=2600), mist(2100, .4), dust(19, 16)]
        post["bloom"] = 0.6
        ui += U.kinetic("KENAPA DIBUAT TERPENDAM?", t, t0 + 0.6, y=330, size=56, col=GOLD)
    elif name == "penjaga_end":
        cam = dict(x=keys(lt, [(0, 80), (L, -60)]) + hx * .7, y=keys(lt, [(0, 120), (L, 160)]) + hy * .7, z=keys(lt, [(0, 0.05), (L, 0.3)]), roll=hr)
        layers = [SKY_NIGHT, GATE, dyn(penjaga(1020, 2010, 520, t, flame=1.0 + 0.25 * math.sin(t * 2)), d=1.0, cw=1600, ch=2400), mist(1980, .3), dust(20, 16)]
        post["bloom"] = 0.75
        if t >= 48.6:
            ui += (U.kinetic("THE UNANSWERED", t, 48.6, y=440, size=96, col="#f3e6c4")
                   + U.kinetic("?", t, 48.75, y=600, size=150, col="#f2c230"))
    else:   # invite — gerbang terbuka, lorong gelap memanggil
        open_k = ease(min(1.0, lt / 1.6))
        cam = dict(x=hx * .6, y=keys(lt, [(0, 140), (L, 200)]) + hy * .6, z=keys(lt, [(0, 0.2), (L, 0.62)]), roll=hr * .6)
        layers = [SKY_NIGHT, dyn(gate_svg(open_k) + U.glow(800, 1700, 200 * open_k + 1, "#ffcf7a", .35, "inv"), d=1.0, cw=1600, ch=2400), mist(1980, .35), dust(21, 16)]
        post["bloom"] = 0.7
        ui += U.kinetic("BERANI MASUK SENDIRIAN?", t, t0 + 0.2, y=330, size=58, col=GOLD)
    ui += U.subtitle(t, CUES) + U.watermark() + logo_q()
    return dict(shot=name, layers=layers, cam=cam, post=post, ui=ui, bg=(14, 22, 28))


if __name__ == "__main__":
    me = os.path.abspath(__file__)
    if sys.argv[1] == "still":
        os.makedirs("/home/claude/work/2026-12-26-1/st", exist_ok=True)
        for a in sys.argv[2:]:
            P.still(main, float(a), f"/home/claude/work/2026-12-26-1/st/s_{float(a):05.1f}.png")
    elif sys.argv[1] == "render":
        P.render(me, "main", float(os.environ.get("T1", DUR)), sys.argv[2], workers=int(os.environ.get("WORKERS", "1")), t0=float(os.environ.get("T0", "0")))
