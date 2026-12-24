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
NARASI = [(0.25, 3.617), (4.115, 12.119), (12.617, 20.001), (20.554, 23.18), (23.678, 27.014), (27.512, 31.26), (31.758, 34.194), (34.693, 40.359), (40.857, 44.7), (45.198, 48.701)]
m = Mix(DUR)

# alas malam tepi sungai (berlapis, sepanjang video, diganti per lokasi)
m.put("malam_desa", 0.0, -18, -0.3, loop_to=DUR, fade=0.05, bus="bed")
m.put("jangkrik_1", 0.0, -26, 0.4, loop_to=DUR, fade=0.05, bus="bed")
m.put("air_surut_batu", 4.1, -22, -0.2, loop_to=7.75, fade=0.3, bus="bed", lp=2500)
m.put("ombak_laut", 38.61, -24, 0.0, loop_to=41.07, fade=0.3, bus="bed", lp=2000)
m.put("air_surut_batu", 0.0, -24, 0.2, loop_to=12.63, fade=0.05, bus="bed", lp=3000)
# hook: dentum sub rendah + burung hantu
m.sub_boom(0.03, gain=-8, src="meriam_jauh", rate=0.55, length=3.0)
m.put("burung_hantu_1", 0.59, -14, 0.6, length=2.2, fade=0.05)
m.heartbeat(0.0, 4.1, bpm0=58, bpm1=60, gain=-15)
# 2,2 sungai lebar: air, angin pohon
m.put("angin_hutan_kencang", 2.05, -28, 0.0, loop_to=7.75, fade=0.4, bus="bed", lp=2500)
# 4,22 peta: gesek kertas
m.rip(4.16, dur=0.35, gain=-21, pan=0.0, seed=4)
# 6,8–12,9 perahu: derit kayu & air beriak, obor gemeretak, dayung
m.put("perahu_dermaga", 7.55, -10, 0.0, loop_to=18.05, fade=0.3, bus="bed")
m.put("api_gemeretak", 7.61, -9, -0.3, loop_to=18.05, fade=0.3, bus="bed")
m.put("air_surut_batu", 10.87, -18, 0.3, length=3.0, fade=0.3, fade_out=0.8)
m.put("tangga_derit", 10.94, -17, -0.2, rate=0.8, length=1.4)
# 10,49 POV hutan: serangga lebih rapat, ranting patah di kejauhan
m.put("hutan_malam_langkah", 12.56, -17, 0.5, loop_to=20.38, fade=0.4, bus="bed")
m.put("ranting_patah", 14.28, -15, 0.7)
m.put("ranting_patah", 16.04, -17, -0.6, rate=0.85)
# 15,2 "tangis… lalu tawa": lolongan anjing jauh + burung hantu (bukan nada)
m.put("anjing_melolong", 17.81, -15, -0.6, length=2.2, fade=0.3, fade_out=0.6)
m.put("burung_hantu_2", 19.11, -16, 0.6, length=1.4, fade=0.05)
# HENING sebelum bisikan "Pontianak. Kuntilanak."
m.silence(20.05, 20.54, floor_db=-60)
m.put("angin_vent", 20.54, -20, 0.0, loop_to=25.63, fade=0.5, bus="bed", lp=1800)
m.heartbeat(20.67, 27.46, bpm0=60, bpm1=78, gain=-12)
# gaun berkibar (kain) — sobek halus sangat pelan sebagai desir kain
m.rip(21.5, dur=1.2, gain=-26, pan=0.2, seed=8)
m.rip(24.28, dur=1.0, gain=-28, pan=-0.2, seed=9)
m.put("anjing_nyanyi", 23.7, -20, 0.7, length=3.0, fade=0.5, fade_out=1.0)
m.put("gagak_raven", 25.73, -20, -0.5, length=1.6, fade=0.05)
# 22,35 meriam: obor, sumbu, dua tembakan (meriam jauh + ledakan diperlambat untuk sub), gema
m.put("api_gemeretak", 27.46, -7, 0.2, loop_to=31.77, fade=0.3, bus="bed")
m.put("kerikil_seret", 27.65, -20, -0.3, length=1.6, fade=0.1)          # meriam digeser
m.put("api_whoosh", 29.1, -18, 0.3, length=0.5)                       # sumbu menyala
m.silence(29.32, 29.63, floor_db=-45)
for ft in V.FIRE:
    m.put("meriam_jauh", ft, -6, 0.2, rate=0.9, length=4.0, fade=0.002, fade_out=1.5)
    m.sub_boom(ft, gain=-5, src="ledakan_2", rate=0.55, length=3.5)
m.put("gagak_kawanan", 30.42, -17, -0.4, length=2.5, fade=0.2, fade_out=0.8)   # burung terbang kaget
# 27,09 peluru melayang (desir angin) & jatuh
m.whoosh(32.38, gain=-12, pan0=-0.8, pan1=0.8, dur=0.7, seed=31)
m.put("batu_jatuh", V.LAND, -9, 0.5, rate=0.75, length=2.0)
m.sub_boom(V.LAND, gain=-10, src="ledakan_1", rate=0.6, length=2.0)
# 28,3 istana senja: air sungai tenang
m.put("ombak_laut", 33.16, -28, 0.0, loop_to=34.78, fade=0.3, bus="bed", lp=1500)
# 29,51 naskah: gesek kertas, obor
m.rip(34.73, dur=0.5, gain=-19, pan=-0.1, seed=12)
m.put("api_unggun", 34.68, -8, 0.4, loop_to=36.84, fade=0.3, bus="bed")
# 31,6 pohon punti: angin di pohon tinggi
m.put("angin_hutan_kencang", 36.7, -18, [-0.6, 0.6], loop_to=38.81, fade=0.3, bus="bed")
# 33,6 perompak: perahu, obor, air
m.put("perahu_dermaga", 38.66, -10, 0.2, loop_to=40.97, fade=0.3, bus="bed", start=5.0)
m.put("api_gemeretak", 38.66, -9, -0.3, loop_to=40.97, fade=0.3, bus="bed")
# 35,79 meriam karbit malam Lebaran: keramaian + dentuman berulang
m.put("kerumunan_gumam", 40.77, -18, 0.0, loop_to=45.25, fade=0.4, bus="bed")
for i, ft in enumerate(V.KARBIT):
    m.put("dentum_jauh", ft, -8 - (i % 2) * 2, [-0.5, 0.0, 0.5, -0.2][i], start=1.0 + i * 2.5, length=2.5, fade=0.002, fade_out=1.0)
    m.sub_boom(ft, gain=-9, src="meriam_jauh", rate=0.6, length=2.5)
# 40,14 pertanyaan: kembali ke sungai malam, obor, burung hantu, detak
m.put("perahu_dermaga", 45.16, -14, 0.0, loop_to=DUR, fade=0.4, bus="bed", start=9.0)
m.put("api_gemeretak", 45.16, -11, -0.3, loop_to=DUR, fade=0.4, bus="bed")
m.put("burung_hantu_1", 47.1, -15, 0.6, length=2.0, fade=0.05)
m.heartbeat(45.25, DUR - 0.2, bpm0=62, bpm1=70, gain=-14)
# transisi organik di pergantian shot (kecuali yang berhening/aksi)
for i, (t0, nm) in enumerate(V.SHOTS[1:]):
    if nm in ("ghost", "cannon_fire", "karbit_close"): continue
    m.whoosh(t0, gain=-20, pan0=(-0.6 if i % 2 else 0.6), pan1=(0.6 if i % 2 else -0.6), seed=i + 50)

# dayung: percik air tiap kayuhan (potongan transien rekaman air asli), selaras goyang perahu
m.steps([7.75, 9.31, 10.87, 12.43, 13.81, 15.16, 16.52], src="air_surut_batu", gain=-13, pan=0.2, seed=21)
m.steps([12.75, 14.28, 15.81, 17.34, 18.87], src="air_surut_batu", gain=-16, pan=-0.3, seed=22)
m.steps([38.81, 39.79], src="air_surut_batu", gain=-13, pan=-0.2, seed=23)
m.steps([45.33, 46.29, 47.26, 48.23], src="air_surut_batu", gain=-14, pan=0.2, seed=24)
m.put("burung_hantu_2", 35.47, -18, -0.6, length=1.3, fade=0.05)
m.put("air_surut_batu", 4.22, -18, 0.0, length=2.4, fade=0.3, fade_out=0.6)
m.duck(NARASI, db=-8)
if __name__ == "__main__":
    print(m.export(sys.argv[1], lufs=-20, bed_db=5))
    for e in sorted(m.log): print(e)
    print("KREDIT:", m.credits())
