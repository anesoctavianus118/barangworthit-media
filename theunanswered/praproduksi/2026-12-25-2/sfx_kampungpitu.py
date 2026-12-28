"""Trek efek suara TANPA narasi — 2026-12-25-2 Kampung Pitu (44,0 dtk). python3 sfx_kampungpitu.py out.wav
Organik: rekaman sfx_lib (malam desa, jangkrik, angin puncak, burung hantu, anjing jauh, api pelita, hujan, pintu kayu berderit)
+ foley_synth (gesek/sobek kertas) + klik kayu berbasis noise (daun jendela). Tanpa ding/stinger/riser bernada/sweep UFO.
Langkah sesuai permukaan: jalan setapak berbatu-kerikil di puncak gunung api purba."""
import sys
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/tools")
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/praproduksi/2026-12-25-2")
from mixkit import Mix, footfalls
import kampungpitu_25d as V

DUR = V.DUR
NARASI = [(0.25, 6.79), (6.79, 10.63), (10.63, 17.17), (17.17, 21.02), (21.02, 23.71), (23.71, 26.4), (26.4, 27.42),
          (27.92, 30.87), (30.87, 34.33), (34.33, 36.64), (36.64, 40.9), (40.9, 43.6)]
m = Mix(DUR)

# alas malam pedesaan Gunungkidul (berlapis) — diputus saat HENING
m.put("malam_desa", 0, -22, -0.3, loop_to=DUR, fade=0.05, bus="bed")
m.put("jangkrik_1", 0, -28, 0.4, loop_to=DUR, fade=0.05, bus="bed")
# ---- 0–2,3 HOOK: puncak gunung api purba, angin puncak, dentum rendah + burung hantu
m.put("angin_melolong", 0, -22, 0.0, loop_to=2.4, fade=0.05, bus="bed", lp=1500)
m.sub_boom(0.03, gain=-9, src="ledakan_2", rate=0.5, length=2.6)
m.put("burung_hantu_1", 0.8, -16, 0.6, length=1.8, fade=0.05, fade_out=0.4)
# ---- 2,3–5,0 tujuh jendela menyala satu per satu (tiap 0,32 dtk): klik daun jendela kayu, pan kiri→kanan
for i in range(7):
    m.click(2.3 + i * 0.32, gain=-15, pan=-0.6 + i * 0.2, soft=True, seed=10 + i)
m.put("api_gemeretak", 2.3, -28, 0.0, loop_to=5.0, fade=0.3, bus="bed")
# ---- 5,0–6,79 rumah kedelapan: muncul samar, tanda silang (5,45) = dentum kayu berat
m.put("angin_vent", 5.0, -24, 0.0, loop_to=6.9, fade=0.2, bus="bed")
m.sub_boom(5.45, gain=-10, src="ledakan_1", rate=0.6, length=2.0)
m.put("langkah_dalam", 5.46, -12, 0.0, rate=0.6)
# ---- 6,79–8,7 papan nama berayun (derit kayu) + pelita
m.put("tangga_derit_turun", 6.85, -20, 0.2, rate=0.6, length=1.8, fade=0.1, fade_out=0.4)
m.put("api_gemeretak", 6.8, -24, 0.4, loop_to=8.75, fade=0.2, bus="bed")
# ---- 8,7–10,63 peta: kertas digeser
m.rip(8.72, dur=0.35, gain=-21, pan=0.1, seed=3)
# ---- 10,63–12,7 jalan setapak berbatu: langkah di kerikil tiap pijakan + angin puncak
m.steps(footfalls(10.63, 12.7, phase=0.7), src="kerikil_jalan", gain=-14, pan=-0.3, seed=4)
m.put("angin_melolong", 10.6, -21, 0.0, loop_to=12.8, fade=0.3, bus="bed", lp=1800)
# ---- 12,7–17,17 pohon besar: angin di dedaunan, burung hantu; pusaka bercahaya → detak mulai
m.put("angin_hutan_kencang", 12.65, -22, 0.0, loop_to=17.2, fade=0.3, bus="bed", lp=2200)
m.put("burung_hantu_2", 13.4, -20, -0.5, length=2.0, fade=0.1, fade_out=0.5)
m.heartbeat(15.0, 17.1, bpm0=54, bpm1=60, gain=-15)
# ---- 17,17–19,2 keraton: gumam orang banyak (jauh), lampu gantung
m.put("kerumunan_gumam", 17.1, -25, 0.0, loop_to=19.25, fade=0.3, bus="bed", lp=2000)
m.put("api_gemeretak", 17.1, -28, 0.3, loop_to=19.25, fade=0.2, bus="bed")
# ---- 19,2–21,02 gulungan sayembara dibuka (kertas)
m.rip(19.22, dur=0.9, gain=-17, pan=0.0, seed=6)
# ---- 21,02–23,0 Eyang Iro Dikromo mendaki dengan pelita: langkah kerikil tiap pijakan + napas
m.steps(footfalls(21.02, 23.0, phase=0.0), src="kerikil_jalan", gain=-10, pan=-0.1, seed=7)
m.put("napas_berat_2", 21.1, -27, 0.0, length=1.9, fade=0.3)
m.put("angin_melolong", 21.0, -24, 0.0, loop_to=23.1, fade=0.3, bus="bed", lp=1600)
# ---- 23,0–26,4 rumah pertama berasap (api dapur), lalu tujuh atap dari atas; anjing jauh
m.put("api_unggun", 22.95, -22, 0.3, loop_to=24.75, fade=0.3, bus="bed")
m.put("anjing_melolong", 25.0, -28, 0.6, length=2.5, fade=0.3, fade_out=0.8)
# ---- 26,4–27,5 warga berbisik di dekat pelita
m.put("api_gemeretak", 26.35, -24, 0.0, loop_to=27.45, fade=0.1, bus="bed")
# HENING sebelum bisik, lalu alas sangat tipis (angin rendah) — rumah kedelapan
m.silence(27.42, 27.9, floor_db=-60)
m.put("angin_melolong", 27.9, -32, 0.0, loop_to=30.9, fade=0.6, bus="bed", lp=700)
# pelita padam (30,30): hembusan angin pendek
m.whoosh(V.LAMP_OUT + 0.05, gain=-20, pan0=0.2, pan1=-0.2, dur=0.35, seed=77)
# ---- 30,87–32,6 keluarga turun gunung membawa buntelan: langkah kerikil 3 figur tiap pijakan
for i, ph in enumerate((0.0, 1.6, 3.1)):
    m.steps(footfalls(30.87, 32.6, phase=ph), src="kerikil_jalan", gain=-11 - i * 2, pan=0.4 - i * 0.3, seed=20 + i)
m.put("kerikil_seret", 31.0, -26, 0.0, length=1.5, fade=0.2, fade_out=0.4)
# ---- 32,6–34,33 rumah redup di tengah hujan (jatuh sakit): hujan, detak pelan
m.put("hujan_ringan", 32.55, -18, 0.0, loop_to=34.4, fade=0.3, bus="bed")
m.heartbeat(32.6, 34.3, bpm0=50, bpm1=48, gain=-15)
# ---- 34,33–36,64 gulungan kosong tertiup angin: kibasan kertas + angin
m.put("angin_vent", 34.3, -18, 0.0, loop_to=36.7, fade=0.2, bus="bed")
for k, t in enumerate((34.5, 35.2, 35.9)):
    m.rip(t, dur=0.25, gain=-24, pan=-0.2 + k * 0.2, seed=30 + k)
# ---- 36,64–38,8 delapan rumah (hitungan 1..8): klik kayu halus tiap hitungan
for i in range(8):
    m.click(36.64 + i * 0.22, gain=-19, pan=-0.6 + i * 0.17, soft=True, seed=50 + i)
# ---- 38,8–40,74 rumah kosong: hening sejenak lalu pintu berderit terbuka sendiri
m.silence(38.78, 39.25, floor_db=-50)
m.put("pintu_derit_buka", V.DOOR, -10, 0.1, length=1.4, fade=0.02, fade_out=0.3)
m.put("angin_melolong", 39.3, -24, 0.0, loop_to=40.8, fade=0.3, bus="bed", lp=1200)
# ---- 40,74–44 pertanyaan: angin puncak, burung hantu; kembali ke puncak (loop)
m.put("angin_melolong", 40.7, -21, 0.0, loop_to=DUR, fade=0.3, bus="bed", lp=1500)
m.put("burung_hantu_1", 41.6, -20, -0.5, length=1.8, fade=0.05, fade_out=0.4)
# transisi organik (potongan angin) di pergantian shot kecuali momen hening/dentum
for i, (t0, nm) in enumerate(V.SHOTS[1:]):
    if nm in ("eighth", "eighth_door", "lamp_out", "empty_house"): continue
    m.whoosh(t0, gain=-21, pan0=(-0.6 if i % 2 else 0.6), pan1=(0.6 if i % 2 else -0.6), seed=i)

m.duck(NARASI, db=-8)
if __name__ == "__main__":
    print(m.export(sys.argv[1], lufs=-20))
    for e in sorted(m.log): print(e)
    print("KREDIT:", m.credits())
