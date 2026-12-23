# Rencana kreatif + shot list — 2026-12-24-1 Star Dust (2.5D, 1080x1920, 30 fps, 45,7 dtk)
**Emosi per babak (Sutradara):** penasaran (0–6) → normal/dokumenter hangat (6–13) → tegang (13–19) → HENING dingin (19,7–20,8) → hampa (21–25) → kagum-ngeri (25–30) → panik (30–37, puncak tabrakan 36,3) → sunyi berat (37–41) → tanya (41–45, loop).
**Motif visual:** pita telegraf & kunci Morse kuningan (amber) ↔ es & salju (teal). Merah hanya di tabrakan & STENDEC akhir.
**Warna B:** tiap shot punya sumber cahaya hangat (lampu meja, jendela kabin pesawat, bulan, lampu landasan). Grade `color_grade.py`.
**Figur humanoid (humanoid.py):** penumpang berjalan (airfield, 4 figur, siklus jalan + syal), operator radio berdiri (napas/bobot), 2 pendaki berjalan di es, 2 pendaki berdiri menatap puncak (stand=True).

| # | detik | shot | isi & aksi | kamera | cahaya/VFX | suara tersinkron |
|---|---|---|---|---|---|---|
| 1 | 0,00–2,40 | radio | kunci Morse mengetuk STENDEC, pita berjalan, teks "1 KATA." frame 0 | dolly-in + pan kanan, handheld | lampu meja amber, bloom | klik kunci per ketukan, statis, dentum sub hook |
| 2 | 2,40–4,60 | plane | Lancastrian malam di atas awan, baling-baling berputar | pan kiri→kanan, naik | bulan + god rays | baling-baling, angin |
| 3 | 4,60–6,14 | plane_close | pesawat lewat dekat kamera, lampu navigasi berkedip | whip kanan→kiri | jendela kabin amber, garis angin | pesawat lewat (pan) |
| 4 | 6,14–8,70 | airfield | 4 penumpang berjalan ke pesawat, landasan Buenos Aires | dolly + pan | lampu landasan, sinar | langkah beton tiap pijakan (4 figur), mesin idle |
| 5 | 8,70–11,00 | map | peta rute, garis putus tumbuh, ikon pesawat bergerak | zoom-out miring | lampu meja | gesek kertas, pesawat jauh, hujan |
| 6 | 11,00–13,18 | andes_fly | pesawat kecil di atas puncak Andes, badai, kilat 12,1 | crane naik + pan | salju 2 lapis, kilat | badai, guruh 12,6 |
| 7 | 13,18–15,40 | operator | operator berdiri dekat pemancar, hujan di jendela | dolly-in | lampu meja, rim | hujan jendela, statis, klik Morse |
| 8 | 15,40–17,92 | tape | pita: titik-garis, huruf S-T-E-N-D-E-C muncul | track samping | debu amber | klik pita per simbol |
| 9 | 17,92–19,40 | tape2 | dua pita (diulang 2x) | track berlawanan | | klik |
| 10 | 19,40–20,81 | silence | kunci diam, cahaya meredup | push pelan | redup | **HENING** 19,69–20,75 |
| 11 | 20,81–22,85 | empty | puncak kosong, badai | pan kanan→kiri | salju | angin melolong |
| 12 | 22,85–24,90 | glacier | gletser Tupungato di bawah bulan, label 1998 | tilt turun | god rays | angin, detak jantung mulai 54 bpm |
| 13 | 24,90–27,60 | climbers | 2 pendaki berjalan di es | dolly ikut | rim hangat | **langkah ES (ice_grains) tiap pijakan**, napas |
| 14 | 27,60–30,40 | engine | mesin Rolls-Royce mencuat dari es, ukiran "OLLS-ROYCE" | push-in miring | glow | retak es, derit logam berat |
| 15 | 30,40–33,00 | jet | pesawat melawan angin kencang (garis angin) | handheld keras | streaks 2 lapis | angin kencang, mesin tegang |
| 16 | 33,00–35,60 | descend | pesawat turun menembus awan | crane turun, roll | salju | badai, detak makin cepat |
| 17 | 35,60–37,06 | impact | pesawat → dinding gunung, kilat putih + guncang 36,30, aksen merah | shake | flash, tint merah, salju menggulung | HENING 35,82–36,27 → dentum sub (ledakan x0,55) + puing |
| 18 | 37,06–38,40 | avalanche | longsoran salju menggulung | shake + pan | | gemuruh runtuh, batu |
| 19 | 38,40–39,87 | glacier_x | penampang gletser, puing bergerak turun | pan diagonal | | derit es diperlambat |
| 20 | 39,87–41,15 | stendec_end | pita STENDEC + teks "S T E N D E C" merah-emas | track | tint merah tipis | hening 0,35 dtk → klik Morse |
| 21 | 41,15–43,20 | question | 2 pendaki berdiri menatap puncak & bulan | crane naik | god rays | angin, napas |
| 22 | 43,20–45,70 | radio_loop | kembali ke kunci Morse (loop) | dolly | lampu meja | statis + klik (menyambung detik 0) |

Ganti shot rata-rata 2,1 dtk (22 shot). Subtitle kata kunci 2–4 kata (y≈1640), label emas kecil di atas (y≈300). Watermark "U?  THE UNANSWERED" kiri atas.

## QA render (23 Des)
- ukur_gerak: **gerak rata-rata 11,9 · diam 6% · 15 potongan tegas** (target gerak ≥10, diam ≤25%) — LOLOS.
- Kecerahan rata-rata (2 fps, setelah grade): **101,4** (min 70,1 · maks 141,8) — dalam target 80–115.
- 16 frame tiap ±3 dtk diperiksa: teks tidak menutupi figur, tak ada layar kosong; frame tabrakan 36,4 sengaja putih (kilat) ±0,4 dtk.
- Grade: tools/color_grade.py (crf 22). Ukuran file ±35 MB.
- sfx.wav: stereo 44,1 kHz, −20 LUFS terintegrasi (stem; Audio Engineer menaikkan mix akhir ke −14 LUFS bersama narasi), puncak −1,1 dBFS. Generator: sfx_stardust.py (daftar event tercetak saat dijalankan).
