"""Trek efek suara TANPA narasi — 2026-12-24-1 Star Dust (45,7 dtk). python3 sfx_stardust.py out.wav
Semua bunyi organik (rekaman sfx_lib + foley_synth); tanpa ding/stinger/riser/sweep sintetis."""
import sys, math
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/tools")
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/praproduksi/2026-12-24-1")
from mixkit import Mix, footfalls
import stardust_25d as V

DUR = V.DUR
NARASI = [(0.25, 6.14), (6.14, 13.18), (13.18, 17.92), (17.92, 19.19), (19.69, 20.81), (20.81, 22.85), (22.85, 24.9),
          (24.9, 30.4), (30.4, 37.06), (37.06, 39.87), (39.87, 41.15), (41.15, 45.11)]
m = Mix(DUR)

# ---- kunci Morse: klik mekanis tersinkron pola layar (morse_key: unit 0,09 dtk)
def morse_clicks(t0, t1, gain=-13, pan=0.15, soft=False):
    seq = "".join(V.MORSE[c] + " " for c in "STENDEC"); pat = []
    for ch in seq:
        pat += [1, 0] if ch == "." else ([1, 1, 1, 0] if ch == "-" else [0, 0])
    unit = 0.09; prev = 0; k = int(t0 / unit)
    while k * unit < t1:
        cur = pat[k % len(pat)]
        if cur and not prev: m.click(k * unit, gain, pan, soft, seed=k)
        if prev and not cur: m.click(k * unit, gain - 6, pan, True, seed=k + 7)
        prev = cur; k += 1

# 0–2,4 ruang radio + Morse
m.put("statis_gelombang_pendek", 0, -24, -0.2, loop_to=2.5, fade=0.01, bus="bed", hp=300)
morse_clicks(0.0, 2.4)
m.sub_boom(0.02, gain=-8, src="ledakan_2", rate=0.5, length=2.6)
# 2,4–6,14 pesawat malam: baling-baling, lewat dekat (pan kanan→kiri), angin
m.put("pesawat_baling", 2.3, -15, 0.0, loop_to=6.3, fade=0.3, bus="bed")
m.put("angin_melolong", 2.3, -24, -0.3, loop_to=6.3, fade=0.4, bus="bed")
m.put("pesawat_lewat", 4.45, -9, [0.7, -0.7], length=2.0, fade=0.15, fade_out=0.5)
# 6,14–8,7 landasan Buenos Aires: mesin idle + langkah penumpang di beton (tiap pijakan 4 figur)
m.put("pesawat_baling", 6.1, -21, 0.4, rate=0.85, loop_to=8.8, fade=0.2, bus="bed")
m.put("angin_vent", 6.1, -26, -0.4, loop_to=8.8, fade=0.2, bus="bed")
for i in range(4):
    m.steps(footfalls(6.14, 8.7, phase=i * 1.9), src="sandal_bata", gain=-13 - i, pan=-0.5 + i * 0.3, seed=i)
# 8,7–11 peta: kertas digeser (sobek halus pendek = gesek kertas), ruang
m.rip(8.72, dur=0.35, gain=-20, pan=0.1, seed=3)
m.put("hujan_jendela", 8.6, -22, 0.3, loop_to=11.1, fade=0.3, bus="bed")
m.put("pesawat_lewat", 8.7, -20, [0.6, -0.6], length=2.4, fade=0.4, fade_out=0.6)
# 11–13,18 menyeberangi Andes: badai, mesin jauh, kilat (12,1) → guruh 0,5 dtk kemudian
m.put("badai_salju_malam", 10.9, -18, 0.0, loop_to=13.3, fade=0.3, bus="bed")
m.put("pesawat_baling", 10.9, -22, [-0.5, 0.5], loop_to=13.3, fade=0.3, bus="bed")
m.put("petir_gemuruh", 12.6, -12, -0.3, length=3.0, fade=0.02, fade_out=1.0)
# 13,18–19,4 ruang radio Santiago: hujan di jendela, statis, Morse (operator & pita)
m.put("hujan_jendela", 13.1, -22, 0.5, loop_to=19.5, fade=0.3, bus="bed")
m.put("statis_radio", 13.1, -26, -0.2, loop_to=19.69, fade=0.3, bus="bed", hp=400)
morse_clicks(13.18, 15.4, gain=-15, pan=0.3)
morse_clicks(15.4, 19.4, gain=-12, pan=0.0)          # pita tercetak: STENDEC ... diulang
# 19,4–20,81 HENING (statis terputus 19,69)
m.silence(19.69, 20.75, floor_db=-60)
# 20,81–24,9 puncak kosong & gletser: angin, detak mulai pelan
m.put("angin_melolong", 20.75, -15, 0.0, loop_to=25.0, fade=0.25, bus="bed")
m.put("badai_salju_malam", 20.75, -22, 0.4, loop_to=25.0, fade=0.25, bus="bed")
m.heartbeat(22.9, 35.75, bpm0=54, bpm1=96, gain=-13)
# 24,9–27,6 dua pendaki: langkah di ES (foley_synth.ice_grains) tiap pijakan + napas
m.steps(footfalls(24.9, 27.6, phase=0.0), src="salju_jalan_1", gain=-7, pan=-0.25, ice=True, seed=4)
m.steps(footfalls(24.9, 27.6, phase=2.3), src="salju_jalan_2", gain=-9, pan=0.25, ice=True, seed=5)
m.put("napas_berat_1", 24.9, -24, -0.2, length=2.7, fade=0.3, bus="bed")
m.put("angin_vent", 24.9, -22, 0.0, loop_to=30.5, fade=0.3, bus="bed")
# 27,6–30,4 mesin di es: retak es, derit logam berat (kayu diperlambat)
m.put("ranting_patah", 27.62, -12, 0.2, rate=0.6)
m.put("tangga_derit_turun", 28.0, -16, -0.1, rate=0.45, fade=0.2)
m.put("batu_jatuh", 29.2, -22, 0.4, rate=0.8, length=1.2)
# 30,4–35,6 angin kencang & turun menembus badai: mesin tegang, badai makin keras
m.put("angin_hutan_kencang", 30.3, -14, [-0.6, 0.6], loop_to=35.8, fade=0.2, bus="bed")
m.put("pesawat_baling", 30.3, -16, 0.0, rate=0.92, loop_to=35.8, fade=0.2, bus="bed")
m.put("badai_salju_malam", 33.0, -14, 0.0, loop_to=35.8, fade=0.5, bus="bed")
# HENING 0,45 dtk sebelum tabrakan → dentum sub (ledakan diperlambat) + puing
m.silence(35.82, 36.27, floor_db=-50)
m.sub_boom(36.3, gain=-3, src="ledakan_1", rate=0.55, length=4.5)
m.put("puing_jatuh", 36.4, -10, 0.3, rate=0.8)
# 37,06–39,87 longsoran salju + gletser: gemuruh runtuh, salju menggulung, derit es lambat
m.put("letusan_jauh", 36.9, -12, 0.0, rate=0.7, length=4.0, fade=0.3, fade_out=1.5)
m.put("runtuh_tunda", 37.1, -11, -0.3, rate=0.7)
m.put("batu_jatuh", 37.5, -14, 0.4, rate=0.6, length=2.5)
m.put("angin_melolong", 37.0, -18, 0.0, loop_to=41.2, fade=0.6, bus="bed")
m.put("tangga_derit_turun", 38.45, -15, 0.2, rate=0.35, fade=0.3)
# 39,87–41,15 STENDEC di pita: hening sejenak lalu Morse
m.silence(39.6, 39.95, floor_db=-45)
morse_clicks(39.95, 41.15, gain=-12)
m.put("statis_gelombang_pendek", 39.9, -26, 0.0, loop_to=41.2, fade=0.1, bus="bed", hp=300)
# 41,15–43,2 dua pendaki menatap puncak: angin tipis, napas
m.put("angin_melolong", 41.1, -17, 0.0, loop_to=43.4, fade=0.4, bus="bed")
m.put("napas_berat_2", 41.3, -26, 0.2, length=1.8, fade=0.3, bus="bed")
# 43,2–45,7 kembali ke radio (loop ke awal): statis + Morse
m.put("statis_gelombang_pendek", 43.15, -24, -0.2, loop_to=DUR, fade=0.2, bus="bed", hp=300)
morse_clicks(43.3, DUR - 0.1, gain=-13)
# transisi organik (potongan angin) di tiap pergantian shot kecuali yang diberi HENING
for i, (t0, nm) in enumerate(V.SHOTS[1:]):
    if nm in ("silence", "impact", "stendec_end"): continue
    m.whoosh(t0, gain=-19, pan0=(-0.6 if i % 2 else 0.6), pan1=(0.6 if i % 2 else -0.6), seed=i)

m.duck(NARASI, db=-8)
if __name__ == "__main__":
    print(m.export(sys.argv[1], lufs=-20))
    for e in sorted(m.log): print(e)
    print("KREDIT:", m.credits())
