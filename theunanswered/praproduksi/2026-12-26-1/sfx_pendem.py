"""Trek efek suara TANPA narasi — 2026-12-26-1 Benteng Pendem (timing suara Neno asli). python3 sfx_pendem.py out.wav
Organik dari sfx_lib: malam desa/jangkrik, angin, air sungai & parit, langkah per pijakan humanoid (kerikil, rumput, batu),
lonceng (dentang pembuka brand), api lentera, pintu kayu berderit, tembakan jauh (legenda), tanah sekop. Tanpa ding/sweep UFO."""
import sys, json, os
sys.path.insert(0, "/home/claude/barangworthit-media/theunanswered/tools")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mixkit import Mix, footfalls
import pendem_25d as V

DUR = V.DUR
NARASI = [(s["start"], s["end"]) for s in V.TL]
S = dict((n, t) for t, n in V.SHOTS)
m = Mix(DUR)

# ---- alas malam: jangkrik & desa, angin tipis (siang hanya di adegan tanam paksa)
m.put("malam_desa", 0.0, -22, 0.0, loop_to=S["tanam"], fade=0.05, bus="bed")
m.put("angin_vent", 0.0, -27, 0.3, loop_to=DUR, fade=0.05, bus="bed", lp=2500)
m.put("jangkrik_1", S["corridor"] + 2.0, -24, -0.2, loop_to=DUR, fade=0.6, bus="bed")
# ---- PEMBUKA BRAND: korek "krsk" → api lentera "fwoosh" → dentang lonceng berat saat api penuh
m.put("kerikil_seret", 0.10, -13, 0.2, rate=1.6, length=0.22, fade=0.005, fade_out=0.08, hp=900)
m.put("api_whoosh", 0.20, -11, 0.2, rate=1.1, length=0.7, fade=0.01, fade_out=0.3)
m.put("lonceng_pukul", V.FLAME_ON, -7, 0.0, rate=0.72, length=4.0, fade=0.002, fade_out=1.5)
m.sub_boom(0.02, gain=-10, src="dentum_jauh", rate=0.6, length=2.0)
m.put("api_gemeretak", 0.3, -24, 0.3, length=1.6, fade=0.2, fade_out=0.4)
# ---- 3,3 diagram potongan & 9,0 peta: gesek kertas
m.rip(S["cross"] + 0.05, dur=0.35, gain=-20, seed=3)
m.rip(S["map"] + 0.05, dur=0.35, gain=-20, seed=4)
m.rip(S["map"] + 1.1, dur=0.25, gain=-24, pan=0.2, seed=5)
# ---- 5,15 warga berjalan di jalan tanah sambil membawa pelita (langkah per pijakan)
m.steps(footfalls(S["warga"], S["gate"], phase=0.0), src="kerikil_jalan", gain=-12, pan=0.3, seed=1)
m.put("api_gemeretak", S["warga"], -24, 0.4, length=1.8, fade=0.3, fade_out=0.4)
# ---- 7,0 gerbang: lentera dinding berdesis, kayu pintu berderit pelan
m.put("api_gemeretak", S["gate"], -22, 0.0, length=2.0, fade=0.3, fade_out=0.5)
m.put("pintu_derit_buka", S["gate"] + 0.6, -21, -0.3, rate=0.8, length=1.4, fade=0.05, fade_out=0.4)
# ---- 10,8 pertemuan dua sungai: air mengalir
m.put("air_surut_batu", S["rivers"] - 0.2, -18, 0.0, loop_to=S["aerial"] + 0.3, fade=0.3, bus="bed", lp=2800)
m.put("gagak_raven", S["rivers"] + 1.1, -25, 0.6, length=1.2, fade=0.05)
# ---- 12,9 udara & 15,0 dinding gundukan: angin di atas tanggul
m.put("angin_hutan_kencang", S["aerial"], -21, 0.0, length=4.2, fade=0.4, fade_out=0.8, lp=2500)
# ---- 17,0 orang berjalan di punggung gundukan berumput
m.steps(footfalls(S["berm_walk"], S["plaque"], phase=1.0), src="hutan_malam_langkah", gain=-12, pan=-0.2, seed=2)
# ---- 19,1 Sang Penjaga menerangi papan nama: api lentera membesar
m.put("api_whoosh", S["plaque"] + 0.2, -15, 0.3, rate=0.8, length=0.9, fade=0.02, fade_out=0.4)
m.put("api_gemeretak", S["plaque"], -20, 0.3, length=2.2, fade=0.2, fade_out=0.4)
# ---- 21,3 tanam paksa: siang di kebun, angin & burung, gumam pekerja jauh
m.put("angin_hutan_kencang", S["tanam"], -24, 0.0, length=2.4, fade=0.3, fade_out=0.4, lp=3000)
m.put("kerumunan_gumam", S["tanam"], -30, -0.3, length=2.4, fade=0.4, fade_out=0.5, lp=2000)
m.put("gagak_raven", S["tanam"] + 0.8, -26, 0.5, length=1.0, fade=0.05)
# ---- HENING sebelum "Tapi yang paling aneh…" → lorong: tetes air, langkah jauh bergema
m.silence(V.TL[4]["end"] + 0.05, S["corridor"] + 0.05, floor_db=-55)
m.put("tetes_gua", S["corridor"], -18, 0.0, length=2.2, fade=0.2, fade_out=0.4)
m.put("langkah_dalam", S["corridor"] + 1.3, -22, 0.5, rate=0.85)
m.heartbeat(S["corridor"] + 0.4, S["grave"], bpm0=58, bpm1=72, gain=-15)
# ---- 25,8 barisan tentara: langkah serempak di halaman batu, perlengkapan bergemerincing
for r in range(2):
    m.steps(footfalls(S["march"], S["march_low"], phase=0.0), src="sandal_bata", gain=-9 - r * 3, pan=-0.2 + r * 0.4, seed=10 + r)
m.put("rantai_gemerincing", S["march"] + 0.2, -27, 0.2, length=2.0, fade=0.2, fade_out=0.5)
m.steps(footfalls(S["march_low"], S["grave"], phase=0.0), src="langkah_dalam", gain=-8, pan=0.0, seed=14)
m.put("rantai_gemerincing", S["march_low"], -25, -0.2, length=2.2, fade=0.2, fade_out=0.5)
# ---- 30,3 makam: angin, burung hantu, lonceng jauh sekali
m.put("burung_hantu_1", S["grave"] + 0.4, -24, -0.6, length=1.6, fade=0.05)
m.put("lonceng_pukul", S["grave"] + 1.6, -30, 0.5, rate=0.6, length=2.5, fade=0.01, fade_out=1.0, lp=1200)
m.put("api_gemeretak", S["grave"], -24, 0.4, length=4.6, fade=0.3, fade_out=0.5)
# ---- 35,0 legenda kebal peluru: tembakan jauh tepat di kilatan senapan
for i, g in enumerate(V.SHOTS_GUN):
    m.put("tembakan_pistol", g, -13, [-0.5, 0.5, 0.2][i], rate=0.85, lp=3500)
# ---- 37,4 dikubur: tanah dari sekop jatuh tiap ayunan
for k in range(4):
    m.put("kerikil_seret", S["buried"] + 0.35 + k * 0.98, -13, -0.2, rate=0.8, length=0.6, fade=0.01, fade_out=0.2)
    m.put("batu_jatuh", S["buried"] + 0.55 + k * 0.98, -19, 0.1, rate=0.9, length=0.7, fade=0.01, fade_out=0.3)
m.heartbeat(S["buried"], S["moat"], bpm0=72, bpm1=48, gain=-13)
# ---- 40,3 parit: air
m.put("air_surut_batu", S["moat"], -20, 0.2, length=2.4, fade=0.3, fade_out=0.4, lp=2500)
# ---- 42,7 kamera turun ke dalam benteng: dentum rendah, angin mengecil
m.sub_boom(S["descend"] + 0.3, gain=-12, src="dentum_jauh", rate=0.55, length=3.0)
m.heartbeat(S["descend"] + 0.5, S["penjaga_end"], bpm0=60, bpm1=60, gain=-15)
# ---- 46,1 Sang Penjaga di gerbang: api lentera; 48,6 nama channel: hit rendah
m.put("api_gemeretak", S["penjaga_end"], -20, 0.3, loop_to=S["invite"], fade=0.3, bus="bed")
m.sub_boom(48.6, gain=-12, src="dentum_jauh", rate=0.6, length=2.0)
# ---- 50,3 gerbang terbuka: derit pintu kayu berat
m.put("pintu_derit_buka", S["invite"] + 0.1, -11, 0.0, rate=0.75, length=2.2, fade=0.02, fade_out=0.5)
# ---- 53,1 pamit: api lentera padam di akhir (menyambung ke korek di detik 0)
m.put("api_gemeretak", S["farewell"], -21, 0.3, length=2.0, fade=0.3, fade_out=0.6)
m.put("api_whoosh", DUR - 1.2, -15, 0.2, rate=0.6, length=0.9, fade=0.05, fade_out=0.6)
# transisi organik di pergantian shot tanpa aksi besar
for i, (t0, nm) in enumerate(V.SHOTS[1:]):
    if nm in ("corridor", "invite", "legend"):
        continue
    m.whoosh(t0, gain=-21, pan0=(-0.6 if i % 2 else 0.6), pan1=(0.6 if i % 2 else -0.6), seed=i + 40)
m.duck(NARASI, db=-8)
if __name__ == "__main__":
    print(m.export(sys.argv[1], lufs=-20, bed_db=5))
    print(len(m.log), "event")
    print("KREDIT:", m.credits())
