"""Trek efek suara TANPA narasi — 2026-12-24-2 Pontianak (45,0 dtk). python3 sfx_pontianak.py out.wav
Organik: rekaman sfx_lib (sungai, hutan malam, jangkrik, burung hantu, anjing melolong, api obor, meriam) + foley_synth.
Tanpa ding/stinger/riser/sweep sintetis. Catatan: tangis/tawa perempuan TIDAK ada di bank rekaman → diwakili
lolongan anjing jauh + burung hantu (dalam cerita rakyat, lolongan anjing = tanda kuntilanak). Bisa diganti rekaman VidAssets."""
import sys
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/tools")
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/praproduksi/2026-12-24-2")
from mixkit import Mix
import pontianak_25d as V

DUR = V.DUR
NARASI = [(0.25, 4.22), (4.22, 10.49), (10.49, 16.76), (17.26, 18.38), (18.38, 22.35), (22.35, 27.09), (27.09, 29.51),
          (29.51, 35.79), (35.79, 40.14), (40.14, 44.49)]
m = Mix(DUR)

# alas malam tepi sungai (berlapis, sepanjang video, diganti per lokasi)
m.put("malam_desa", 0, -18, -0.3, loop_to=DUR, fade=0.05, bus="bed")
m.put("jangkrik_1", 0, -26, 0.4, loop_to=DUR, fade=0.05, bus="bed")
m.put("air_surut_batu", 4.2, -22, -0.2, loop_to=6.9, fade=0.3, bus="bed", lp=2500)
m.put("ombak_laut", 33.5, -24, 0.0, loop_to=36.0, fade=0.3, bus="bed", lp=2000)
m.put("air_surut_batu", 0, -24, 0.2, loop_to=10.5, fade=0.05, bus="bed", lp=3000)
# hook: dentum sub rendah + burung hantu
m.sub_boom(0.03, gain=-8, src="meriam_jauh", rate=0.55, length=3.0)
m.put("burung_hantu_1", 0.6, -14, 0.6, length=2.2, fade=0.05)
m.heartbeat(0.0, 4.2, bpm0=58, bpm1=60, gain=-15)
# 2,2 sungai lebar: air, angin pohon
m.put("angin_hutan_kencang", 2.1, -28, 0.0, loop_to=6.9, fade=0.4, bus="bed", lp=2500)
# 4,22 peta: gesek kertas
m.rip(4.25, dur=0.35, gain=-21, pan=0.0, seed=4)
# 6,8–12,9 perahu: derit kayu & air beriak, obor gemeretak, dayung
m.put("perahu_dermaga", 6.75, -10, 0.0, loop_to=15.1, fade=0.3, bus="bed")
m.put("api_gemeretak", 6.8, -9, -0.3, loop_to=15.1, fade=0.3, bus="bed")
m.put("air_surut_batu", 9.2, -18, 0.3, length=3.0, fade=0.3, fade_out=0.8)
m.put("tangga_derit", 9.25, -17, -0.2, rate=0.8, length=1.4)
# 10,49 POV hutan: serangga lebih rapat, ranting patah di kejauhan
m.put("hutan_malam_langkah", 10.45, -17, 0.5, loop_to=17.1, fade=0.4, bus="bed")
m.put("ranting_patah", 11.9, -15, 0.7)
m.put("ranting_patah", 13.4, -17, -0.6, rate=0.85)
# 15,2 "tangis… lalu tawa": lolongan anjing jauh + burung hantu (bukan nada)
m.put("anjing_melolong", 14.9, -15, -0.6, length=2.2, fade=0.3, fade_out=0.6)
m.put("burung_hantu_2", 16.0, -16, 0.6, length=1.4, fade=0.05)
# HENING sebelum bisikan "Pontianak. Kuntilanak."
m.silence(16.80, 17.25, floor_db=-60)
m.put("angin_vent", 17.25, -20, 0.0, loop_to=20.4, fade=0.5, bus="bed", lp=1800)
m.heartbeat(17.3, 22.3, bpm0=60, bpm1=78, gain=-12)
# gaun berkibar (kain) — sobek halus sangat pelan sebagai desir kain
m.rip(17.6, dur=1.2, gain=-26, pan=0.2, seed=8)
m.rip(19.0, dur=1.0, gain=-28, pan=-0.2, seed=9)
m.put("anjing_nyanyi", 18.4, -20, 0.7, length=3.0, fade=0.5, fade_out=1.0)
m.put("gagak_raven", 20.5, -20, -0.5, length=1.6, fade=0.05)
# 22,35 meriam: obor, sumbu, dua tembakan (meriam jauh + ledakan diperlambat untuk sub), gema
m.put("api_gemeretak", 22.3, -7, 0.2, loop_to=27.1, fade=0.3, bus="bed")
m.put("kerikil_seret", 22.5, -20, -0.3, length=1.6, fade=0.1)          # meriam digeser
m.put("api_whoosh", 24.55, -18, 0.3, length=0.5)                       # sumbu menyala
m.silence(24.70, 25.03, floor_db=-45)
for ft in V.FIRE:
    m.put("meriam_jauh", ft, -6, 0.2, rate=0.9, length=4.0, fade=0.002, fade_out=1.5)
    m.sub_boom(ft, gain=-5, src="ledakan_2", rate=0.55, length=3.5)
m.put("gagak_kawanan", 25.6, -17, -0.4, length=2.5, fade=0.2, fade_out=0.8)   # burung terbang kaget
# 27,09 peluru melayang (desir angin) & jatuh
m.whoosh(27.6, gain=-12, pan0=-0.8, pan1=0.8, dur=0.7, seed=31)
m.put("batu_jatuh", V.LAND, -9, 0.5, rate=0.75, length=2.0)
m.sub_boom(V.LAND, gain=-10, src="ledakan_1", rate=0.6, length=2.0)
# 28,3 istana senja: air sungai tenang
m.put("ombak_laut", 28.25, -28, 0.0, loop_to=29.6, fade=0.3, bus="bed", lp=1500)
# 29,51 naskah: gesek kertas, obor
m.rip(29.55, dur=0.5, gain=-19, pan=-0.1, seed=12)
m.put("api_unggun", 29.5, -8, 0.4, loop_to=31.7, fade=0.3, bus="bed")
# 31,6 pohon punti: angin di pohon tinggi
m.put("angin_hutan_kencang", 31.55, -18, [-0.6, 0.6], loop_to=33.7, fade=0.3, bus="bed")
# 33,6 perompak: perahu, obor, air
m.put("perahu_dermaga", 33.55, -10, 0.2, loop_to=35.9, fade=0.3, bus="bed", start=5.0)
m.put("api_gemeretak", 33.55, -9, -0.3, loop_to=35.9, fade=0.3, bus="bed")
# 35,79 meriam karbit malam Lebaran: keramaian + dentuman berulang
m.put("kerumunan_gumam", 35.7, -18, 0.0, loop_to=40.2, fade=0.4, bus="bed")
for i, ft in enumerate(V.KARBIT):
    m.put("dentum_jauh", ft, -8 - (i % 2) * 2, [-0.5, 0.0, 0.5, -0.2][i], start=1.0 + i * 2.5, length=2.5, fade=0.002, fade_out=1.0)
    m.sub_boom(ft, gain=-9, src="meriam_jauh", rate=0.6, length=2.5)
# 40,14 pertanyaan: kembali ke sungai malam, obor, burung hantu, detak
m.put("perahu_dermaga", 40.1, -14, 0.0, loop_to=DUR, fade=0.4, bus="bed", start=9.0)
m.put("api_gemeretak", 40.1, -11, -0.3, loop_to=DUR, fade=0.4, bus="bed")
m.put("burung_hantu_1", 42.5, -15, 0.6, length=2.0, fade=0.05)
m.heartbeat(40.2, DUR - 0.2, bpm0=62, bpm1=70, gain=-14)
# transisi organik di pergantian shot (kecuali yang berhening/aksi)
for i, (t0, nm) in enumerate(V.SHOTS[1:]):
    if nm in ("ghost", "cannon_fire", "karbit_close"): continue
    m.whoosh(t0, gain=-20, pan0=(-0.6 if i % 2 else 0.6), pan1=(0.6 if i % 2 else -0.6), seed=i + 50)

# dayung: percik air tiap kayuhan (potongan transien rekaman air asli), selaras goyang perahu
m.steps([6.9 + i * 1.15 for i in range(7)], src="air_surut_batu", gain=-13, pan=0.2, seed=21)
m.steps([10.6 + i * 1.3 for i in range(5)], src="air_surut_batu", gain=-16, pan=-0.3, seed=22)
m.steps([33.7 + i * 1.0 for i in range(2)], src="air_surut_batu", gain=-13, pan=-0.2, seed=23)
m.steps([40.3 + i * 1.2 for i in range(4)], src="air_surut_batu", gain=-14, pan=0.2, seed=24)
m.put("burung_hantu_2", 30.3, -18, -0.6, length=1.3, fade=0.05)
m.put("air_surut_batu", 4.3, -18, 0.0, length=2.4, fade=0.3, fade_out=0.6)
m.duck(NARASI, db=-8)
if __name__ == "__main__":
    print(m.export(sys.argv[1], lufs=-20, bed_db=5))
    for e in sorted(m.log): print(e)
    print("KREDIT:", m.credits())
