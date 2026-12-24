"""Trek efek suara TANPA narasi — 2026-12-25-1 Tunguska (45,6 dtk). python3 sfx_tunguska.py out.wav
Organik: rekaman sfx_lib (angin taiga, api/kobaran diperlambat = deru bola api, letusan jauh, kaca pecah, ranting/puing,
langkah hutan & kerikil & batu, jangkrik, gagak) + foley_synth (gesek kertas). Tanpa ding/stinger/riser bernada/sweep UFO.
Langkah = satu potongan rekaman per pijakan humanoid.walker (mixkit.footfalls), sesuai permukaan:
tanah pos dagang → kerikil_jalan · jalan kota Eropa → sandal_bata · lantai hutan tumbang → hutan_ranting_jalan."""
import sys
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/tools")
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/praproduksi/2026-12-25-1")
from mixkit import Mix, footfalls
import tunguska_25d as V

DUR = V.DUR
NARASI = [(0.25, 5.63), (5.63, 10.25), (10.25, 15.63), (15.63, 18.71), (18.71, 21.40), (21.40, 24.48), (24.48, 27.56),
          (27.56, 30.63), (30.63, 32.56), (33.06, 37.06), (37.06, 39.75), (39.75, 42.06), (42.06, 45.14)]
m = Mix(DUR)

# ---- alas: taiga pagi (angin pinus), lalu kota malam, lalu taiga lagi
m.put("angin_hutan_kencang", 0, -24, -0.2, loop_to=21.4, fade=0.05, bus="bed", lp=3000)
m.put("angin_vent", 0, -26, 0.3, loop_to=21.4, fade=0.05, bus="bed")
m.put("angin_hutan_kencang", 24.4, -24, 0.2, loop_to=39.8, fade=0.4, bus="bed", lp=2500)
m.put("angin_vent", 39.7, -24, 0.0, loop_to=DUR, fade=0.4, bus="bed")
# ---- hook 0–2,2: deru bola api melintas (kobaran api diperlambat, pan kiri→kanan) + dentum sub
m.put("kobaran_api", 0.0, -9, [-0.7, 0.6], rate=0.55, length=2.4, fade=0.02, fade_out=0.3, lp=1600)
m.put("api_whoosh", 0.05, -10, -0.4, rate=0.7, length=1.6)
m.sub_boom(0.03, gain=-8, src="letusan_jauh", rate=0.6, length=2.5)
m.heartbeat(0.0, 2.2, bpm0=60, bpm1=64, gain=-15)
# ---- 2,45 kilat ledakan: hening sekejap → letusan + sub, gelombang angin, pohon tumbang (ranting & batang jatuh)
m.silence(2.22, 2.43, floor_db=-50)
m.put("letusan_jauh", V.HOOK_FLASH, -4, 0.0, length=5.0, fade=0.002, fade_out=1.5)
m.sub_boom(V.HOOK_FLASH, gain=-4, src="ledakan_1", rate=0.55, length=4.0)
m.put("angin_melolong", V.HOOK_FLASH + 0.15, -10, [0.7, -0.7], length=2.6, fade=0.05, fade_out=1.0)
for i, dt in enumerate((0.35, 0.55, 0.8, 1.05, 1.3)):
    m.put("ranting_patah", V.HOOK_FLASH + dt, -9 - i, [0.6, 0.2, -0.3, 0.4, -0.6][i], rate=0.6)
m.put("puing_jatuh", V.HOOK_FLASH + 0.7, -12, 0.3, rate=0.7)
m.put("batu_jatuh", V.HOOK_FLASH + 1.1, -14, -0.4, rate=0.6, length=2.0)
# 3,8 hutan rata dari udara: angin mereda
m.put("angin_vent", 3.8, -18, 0.0, length=1.9, fade=0.3, fade_out=0.6)
# ---- 5,63 peta: gesek kertas peta
m.rip(5.66, dur=0.35, gain=-21, pan=0.0, seed=4)
m.rip(6.9, dur=0.25, gain=-24, pan=0.2, seed=5)
# ---- 7,8 sungai Tunguska pagi: air mengalir, gagak jauh
m.put("air_surut_batu", 7.75, -20, 0.0, loop_to=10.3, fade=0.3, bus="bed", lp=2500)
m.put("gagak_raven", 8.6, -24, 0.6, length=1.4, fade=0.05)
# ---- 10,25 pos dagang Vanavara: asap cerobong (api tungku pelan), pria berjalan di tanah (langkah per pijakan)
m.put("api_gemeretak", 10.2, -22, 0.4, loop_to=18.7, fade=0.4, bus="bed", lp=3000)
m.steps(footfalls(10.25, 12.6, phase=0.0), src="kerikil_jalan", gain=-12, pan=0.3, seed=1)
# 12,6 beranda: papan berderit saat bobot bergeser
m.put("tangga_derit", 13.3, -20, -0.2, rate=0.85, length=1.2)
m.put("gagak_raven", 14.4, -25, -0.6, length=1.2, fade=0.05)
# ---- 15,63 langit terbelah: deru api membesar melintas langit (pan), kilat 15,9
m.put("kobaran_api", 15.3, -10, [-0.8, 0.8], rate=0.6, length=2.0, fade=0.3, fade_out=0.4, lp=2000)
m.put("api_whoosh", V.SPLIT - 0.05, -8, 0.2, rate=0.6, length=2.0)
m.sub_boom(V.SPLIT, gain=-12, src="letusan_jauh", rate=0.55, length=2.0)
# 17,2 panas: kobaran dekat + detak cepat
m.put("kobaran_api", 17.2, -12, 0.0, length=1.5, fade=0.2, fade_out=0.3)
m.heartbeat(17.2, 18.65, bpm0=88, bpm1=104, gain=-12)
# ---- 18,92 gelombang kejut: hening → letusan + sub, angin menyapu, pria terlempar & jatuh (thud), kayu berderit
m.silence(18.70, 18.90, floor_db=-50)
m.put("letusan_jauh", V.WAVE, -3, 0.0, start=0.3, length=4.0, fade=0.002, fade_out=1.2)
m.sub_boom(V.WAVE, gain=-3, src="ledakan_2", rate=0.55, length=3.5)
m.put("angin_melolong", V.WAVE + 0.05, -9, [0.8, -0.8], length=2.4, fade=0.03, fade_out=1.0)
m.put("tangga_derit_turun", V.WAVE + 0.1, -14, 0.3, rate=1.2, length=0.8)
m.put("langkah_dalam", V.WAVE + 0.88, -6, -0.3, rate=0.6)           # tubuh menghantam tanah
m.put("kerikil_seret", V.WAVE + 0.9, -14, -0.4, length=0.7, fade=0.02, fade_out=0.3)
# ---- 20,12 kaca jendela pecah + serpihan berjatuhan
m.put("kaca_pecah_1", V.GLASS, -4, 0.0)
m.put("kaca_pecah_2", V.GLASS + 0.06, -7, 0.3)
for i, dt in enumerate((0.35, 0.5, 0.62, 0.8, 0.95, 1.1)):
    m.put("kaca_pecah_2", V.GLASS + dt, -16 - i * 1.5, [-0.5, 0.4, -0.2, 0.6, 0.1, -0.4][i], rate=1.3)
# ---- 21,4 kota Eropa tengah malam: malam kota, kertas koran, langkah di jalan batu
m.put("malam_desa", 21.35, -20, 0.0, loop_to=24.5, fade=0.3, bus="bed")
m.put("kereta_kuda", 21.4, -28, -0.7, length=3.0, fade=0.5, fade_out=0.8)
m.rip(21.7, dur=0.4, gain=-22, pan=-0.2, seed=8)                     # koran dibalik
m.steps(footfalls(23.0, 24.48, phase=2.0), src="sandal_bata", gain=-13, pan=0.4, seed=2)
# ---- 24,48 ekspedisi Kulik: langkah lantai hutan (3 orang), napas, ranting di bawah kaki
for i in range(3):
    m.steps(footfalls(24.48, 27.56, phase=i * 1.7), src="hutan_ranting_jalan", gain=-10 - i * 2, pan=-0.4 + i * 0.4, seed=10 + i)
m.put("napas_berat_1", 24.5, -24, 0.2, length=3.0, fade=0.3, fade_out=0.5)
m.put("ranting_patah", 25.9, -15, 0.3)
# 27,56 hutan tumbang dari udara: angin tinggi
m.put("angin_melolong", 27.5, -20, 0.0, length=1.8, fade=0.3, fade_out=0.5)
for i in range(2):
    m.steps(footfalls(29.2, 30.63, phase=i * 1.7), src="hutan_ranting_jalan", gain=-11 - i * 2, pan=0.3 - i * 0.5, seed=20 + i)
m.put("ranting_patah", 29.8, -14, -0.3)
# ---- 30,63 rawa: air menggenang, angin tipis
m.put("tetes_air", 30.6, -20, 0.2, length=2.0, fade=0.3, fade_out=0.4)
m.put("air_surut_batu", 30.6, -26, -0.2, length=2.0, fade=0.3, fade_out=0.4, lp=1500)
# ---- HENING sebelum bisikan → hutan tiang hangus: angin sangat tipis, batang mati berderit, detak lambat
m.silence(32.56, 33.06, floor_db=-60)
m.put("angin_vent", 33.06, -26, 0.0, length=4.0, fade=0.6, fade_out=0.6, lp=1200)
m.put("tangga_derit_turun", 34.4, -22, -0.5, rate=0.6, length=1.6)
m.heartbeat(33.1, 37.0, bpm0=54, bpm1=56, gain=-14)
# ---- 37,06 penjelasan: batu angkasa masuk atmosfer (deru) → hening → ledakan di udara, gelombang & pohon tumbang
m.put("kobaran_api", 37.06, -12, [-0.6, 0.3], rate=0.6, length=0.8, fade=0.1, fade_out=0.15, lp=1800)
m.silence(37.78, 37.93, floor_db=-50)
m.put("letusan_jauh", V.AIRBURST, -6, 0.0, length=3.5, fade=0.002, fade_out=1.2)
m.sub_boom(V.AIRBURST, gain=-6, src="ledakan_1", rate=0.55, length=3.0)
m.put("angin_melolong", 38.5, -13, [-0.6, 0.6], length=1.3, fade=0.05, fade_out=0.5)
m.put("puing_jatuh", 38.9, -16, -0.4, rate=0.75)
m.put("ranting_patah", 38.8, -15, 0.5, rate=0.7)
# ---- 39,75 senja: tim berlentera mencari bongkahan — jangkrik, langkah hutan, gagang lentera bergemerincing
m.put("jangkrik_1", 39.7, -24, 0.3, loop_to=43.9, fade=0.4, bus="bed")
for i in range(3):
    m.steps(footfalls(39.75, 42.06, phase=i * 1.7), src="hutan_ranting_jalan", gain=-12 - i * 2, pan=-0.3 + i * 0.3, seed=30 + i)
m.put("rantai_gemerincing", 40.0, -28, 0.2, length=1.5, fade=0.2, fade_out=0.5)
m.put("burung_hantu_1", 41.0, -24, -0.6, length=1.5, fade=0.05)
# ---- 42,06 pertanyaan: angin, detak; 43,8 loop: deru bola api kembali (menyambung ke detik 0)
m.heartbeat(42.1, 43.8, bpm0=58, bpm1=60, gain=-15)
m.put("kobaran_api", 43.8, -11, [-0.7, -0.1], rate=0.55, length=1.8, fade=0.3, fade_out=0.05, lp=1600)
m.put("api_whoosh", 44.4, -12, -0.5, rate=0.7, length=1.2)
# transisi organik (potongan rekaman angin) di pergantian shot yang tak berisi aksi besar
for i, (t0, nm) in enumerate(V.SHOTS[1:]):
    if nm in ("blast", "thrown", "windows", "standing", "airburst", "loop", "sky_split"):
        continue
    m.whoosh(t0, gain=-21, pan0=(-0.6 if i % 2 else 0.6), pan1=(0.6 if i % 2 else -0.6), seed=i + 40)
m.duck(NARASI, db=-8)
if __name__ == "__main__":
    print(m.export(sys.argv[1], lufs=-20, bed_db=5))
    for e in sorted(m.log): print(e)
    print("KREDIT:", m.credits())
