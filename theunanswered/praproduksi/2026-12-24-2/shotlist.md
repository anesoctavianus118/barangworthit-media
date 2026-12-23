# Rencana kreatif + shot list — 2026-12-24-2 Pontianak (2.5D, 1080x1920, 30 fps, 45,0 dtk)
**Emosi per babak:** penasaran (0–4) → sejarah hangat (4–10) → ngeri merayap (10–17) → HENING + bisik (16,8–18,4) → ngeri (18–22) → aksi (22–28, dua tembakan) → lega/megah (28–29,5) → ragu (29,5–36) → riuh tradisi (36–40) → tanya (40–45, loop).
**Motif visual:** pohon beringin & sungai malam (teal) ↔ obor/meriam/jendela istana (amber). Merah tipis hanya di adegan sosok putih & perompak.
**Figur humanoid:** awak perahu berdiri berobor (stand=True, napas, mantel/syal tertiup), dua penembak meriam, perompak di perahu, warga di tepi Kapuas; sosok kuntilanak = siluet gaun putih melayang, rambut menutup wajah (tanpa wajah, tanpa gore).

| # | detik | shot | isi & aksi | kamera | cahaya/VFX | suara tersinkron |
|---|---|---|---|---|---|---|
| 1 | 0,00–2,20 | tree_night | beringin tepi sungai, sosok putih samar, teks "KOTA BERNAMA HANTU?" frame 0 | dolly-in + pan | bulan, god rays, kunang | dentum sub hook, burung hantu, detak |
| 2 | 2,20–4,22 | river_wide | sungai lebar, hutan, kabut | pan kanan→kiri | pantulan bulan, riak | air, angin pohon |
| 3 | 4,22–6,80 | map | peta 3 sungai, titik PONTIANAK berdenyut | push miring | lampu meja | gesek kertas, air |
| 4 | 6,80–9,20 | boats | dua perahu berobor menyusuri sungai, label 1771 | track samping | obor + glow | derit perahu, obor gemeretak, percik dayung |
| 5 | 9,20–10,49 | boats_close | awak berdiri dengan obor | dolly | rim amber | derit kayu, air |
| 6 | 10,49–12,90 | jungle_pov | POV perahu ke hutan gelap, obor di depan kamera (DOF) | pan cepat | kabut tebal | serangga, ranting patah |
| 7 | 12,90–15,00 | boat_turn | awak menoleh ke hutan | dolly | obor | ranting patah, lolongan anjing jauh |
| 8 | 15,00–17,26 | tree_close | sosok putih muncul pelan di antara akar beringin | crane | kabut | burung hantu → **HENING 16,80–17,25** |
| 9 | 17,26–18,38 | ghost | [BISIK] sosok bergaun putih melayang, rambut berkibar | push pelan | aksen merah 0,10 | angin tipis, desir kain, detak |
| 10 | 18,38–20,40 | ghost_far | sosok menjauh & memudar di kabut | pan + zoom-out | kunang | anjing melolong |
| 11 | 20,40–22,35 | moon_tree | beringin di bawah bulan | tilt turun | god rays | gagak |
| 12 | 22,35–24,60 | cannon_load | meriam digeser, penembak & obor | dolly | obor | meriam diseret, api, sumbu menyala 24,55 |
| 13 | 24,60–27,09 | cannon_fire | dua tembakan 25,05 & 26,25: kilat moncong, asap, guncang | shake | flash, asap | hening 24,70–25,03 → meriam + dentum sub, gagak kabur |
| 14 | 27,09–28,30 | ball_arc | peluru melengkung di atas hutan, jatuh 28,05 + debu | pan | jejak peluru | desir angin, batu jatuh + sub |
| 15 | 28,30–29,51 | palace | istana kayu & masjid beratap tumpang di tepi sungai senja | dolly | jendela amber | air tenang |
| 16 | 29,51–31,60 | scroll | naskah tua "pohon tinggi · pintu anak" + obor | push miring | obor DOF | gesek kertas, obor, burung hantu |
| 17 | 31,60–33,60 | punti | pohon-pohon sangat tinggi | crane naik | god rays | angin di pohon tinggi |
| 18 | 33,60–35,79 | pirates | perahu perompak berlayar dengan obor | track | aksen merah tipis | derit perahu, percik, api |
| 19 | 35,79–38,00 | karbit | meriam karbit di tepi Kapuas, warga berdiri | dolly | kilat moncong | keramaian + dentum 36,4 / 37,5 |
| 20 | 38,00–40,14 | karbit_close | dekat, dentum 38,6 / 39,4 | push + shake | kilat | dentum + sub |
| 21 | 40,14–42,40 | question | perahu berobor menghadap hutan, sosok putih jauh | dolly | obor | perahu, api, burung hantu |
| 22 | 42,40–45,00 | tree_loop | kembali ke beringin pembuka (loop) | dolly | bulan | detak, malam |

Ganti shot rata-rata 2,0 dtk (22 shot). Subtitle kata kunci (y≈1640), label emas atas (y≈300–400), watermark kiri atas.

## QA render (23 Des)
- ukur_gerak: **gerak rata-rata 13,3 · diam 9% · 23 potongan tegas** — LOLOS (target gerak ≥10, diam ≤25%).
- Kecerahan rata-rata (2 fps, setelah grade): **104,7** (min 71,3 · maks 175,2 = kilat moncong meriam sesaat) — dalam target 80–115.
- 16 frame tiap ±3 dtk diperiksa: tak ada layar kosong; teks tak menutupi wajah/figur utama (sosok putih dinaikkan di atas subtitle).
- sfx.wav: stereo 44,1 kHz, −20 LUFS (stem), puncak −1,5 dBFS. Generator: sfx_pontianak.py. Catatan: rekaman tangis/tawa perempuan belum ada di bank → diwakili lolongan anjing + burung hantu (sesuai cerita rakyat); bisa diganti rekaman asli VidAssets bila tersedia.
