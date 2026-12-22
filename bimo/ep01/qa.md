# QA SUARA & VISUAL — Bimo Ep 1 "Gajian Cuma Numpang Lewat"

Diperiksa: `bimo/tools/ep01_gajian.py`, `audio.json` (lines/sfx/real/duck), MP4 final `bimo-ep01-gajian-numpang-lewat.mp4`
(1080x1920, 30 fps, 34,6 dtk, audio mono 44,1 kHz). Still frame diambil dari MP4 final di 0.2, 0.6, 0.95, 1.5, 1.6, 2.0, 2.8, 4.8, 6.5, 9.0,
10.65, 10.75, 10.8, 10.9, 11.05, 11.2, 11.5, 13.0, 14.3, 15.0, 16.5, 19.5, 23.7, 24.5, 26.9, 27.2, 28.8, 29.8, 30.5, 31.0, 32.35, 33.5 dtk.

## KEPUTUSAN: **PERLU PERBAIKAN**

Masih ada beberapa baris "TIDAK": transisi s2→s3 tanpa suara, layar m-banking muncul tanpa suara, benturan UTANG TEMAN tidak sinkron (0,35 dtk terlalu awal),
punchline narator tanpa tss/trombon, loudness −16,2 LUFS (target ≈ −14), angin di momen hening nyaris tak terdengar.

## 1. Tabel adegan demi adegan (aksi → suara seharusnya → ada/tidak, toleransi ±0,15 dtk)

| Waktu | Yang terlihat / terjadi | Suara seharusnya | Ada di audio.json? | Catatan |
|---|---|---|---|---|
| 0.00 | s1: kamar, Bimo rebahan main HP, judul "GAJIAN CUMA NUMPANG LEWAT" | (musik) | ya (musik) | HP melayang di atas bantal, tidak dipegang Bimo |
| 0.35 | Notif "GAJI MASUK +Rp4.500.000" muncul | ding | **ADA** ding 0.35 | ok |
| 0.90 | Dialog "YESSS! AKHIRNYA GAJIAN!" | dialog | ADA (line 1, 0.90–4.24) | Bimo masih rebahan tanpa gerak mulut 0.90–1.00 (0,1 dtk, bisa diterima) |
| 1.00 | Lompatan girang (pindah pose rebahan → berdiri) | boing | **ADA** boing 1.0 + punch zoom | ok |
| 1.15 | Konfeti/uang kertas meledak | pop | **ADA** pop 1.2 | ok |
| 1.0–4.4 | Bimo memantul 3–4 kali | (boing kecil opsional) | — | tidak wajib; ada musik + dialog |
| 4.40 | Transisi s1→s2 (ruang merah, lampu sorot) | whoosh/pop | **ADA** whoosh 4.4 | ok |
| 4.60 / 5.00 / 5.40 / 5.80 | Monster LISTRIK / KOS / INTERNET / CICILAN muncul (pop-in) | pop | **ADA** pop ×4 tepat | ok |
| 5.60 | "Tenang... tenang. Kita hadapi satu per satu!" | dialog | ADA (5.60–8.47) | mulut bergerak ok |
| 8.50 | HP diangkat | pop kecil | TIDAK | minor, tertutup koin 8.7 |
| 8.25–10.05 | 4 koin terbang ke monster, mendarat di 8.70/9.15/9.60/10.05 | koin asli | **ADA** koin_1 ×4 (−4 dB) tepat | ok (puncak −10 dBFS, terdengar) |
| 9.05/9.50/9.95/10.40 | Monster mengunyah (munch) & membesar | kunyah/nyam | TIDAK | opsional, menambah lucu |
| 10.60 | Bimo pose kaget; monster UTANG TEMAN mulai jatuh dari atas (masih di luar layar sampai ±10.85) | — | boing + puing_jatuh + guncangan kamera di 10.60 | **TIDAK SINKRON**: suara & guncangan terjadi 0,35 dtk sebelum monster terlihat |
| 10.95 | UTANG TEMAN mendarat (drop 0,35 dtk dari y −400) | boing/puing + guncangan kamera | **TIDAK** (selisih 0,35 dtk > 0,15) | geser boing+puing+shake ke 10.95, atau percepat drop |
| 11.00 | "Utang temen? Lah, ini kan uangku!" | dialog | ADA (11.00–13.89) | ok |
| 14.20 | Transisi s2→s3 + 5 monster lenyap (poof awan) | whoosh/pop ("poof") | **TIDAK** | RMS turun ke −34 dB di 14.1–14.5 (musik di-duck, tanpa SFX) |
| 14.35 | Layar m-banking besar muncul & bergetar: "Saldo Rp12.500" | pop/ding (+ getar) | **TIDAK** | |
| 14.45 | Punchline saldo habis | sadtrombone | ADA di jadwal, **tapi lemah**: 0,9 dtk pertama hanya −34…−37 dB, nada utama baru 15.35 | perkeras awal trombon / pakai varian yang langsung terdengar |
| 14.90 | Layar memudar hitam-putih | (opsional desis) | — | |
| 15.60 | "Gajiku... ke mana?" (wajah kosong) | dialog | ADA (15.60–17.96) | mulut bergerak ok |
| 18.40 | Narator "Gaji itu... cuma mampir. Untuk bersilaturahmi." + zoom pelan | dialog narator | ADA (18.40–23.34) | Bimo tidak bicara (B_WIN tanpa narator) ok |
| 18.6–23.2 | Momen hening absurd, tumbleweed menggelinding 19.0–23.3 | angin / krik | ADA angin_melolong −20 dB | **Hampir tak terdengar**: RMS angin −35…−37 dB vs campuran −16…−20 dB; di jeda 19.5 & 21.0 total cuma −29…−34 dB. Tidak ada krik |
| 23.34 | Akhir kalimat narator "bersilaturahmi" = punchline | tss / trombon | **TIDAK** | whoosh 23.5 adalah transisi, bukan punchline |
| 23.60 | Transisi s3→s4 (malam, mie cup, judul tampil lagi) | whoosh | **ADA** whoosh 23.5 (−0.1) | ok |
| 24.00 | "Nggak apa-apa. Bulan depan aku pasti kaya." | dialog | ADA (24.00–26.35) | ok |
| 26.60 | Notif "PENGINGAT — Tagihan jatuh tempo BESOK" | ding | **ADA** ding 26.6 | ok |
| 27.00 | Bimo kaget + punch zoom | boing | **ADA** boing 27.0 | ok |
| 27.4–27.8 | Jeda dramatis (musik di-duck 0.25) | — | — | dip −38…−42 dB 0,4 dtk, wajar |
| 28.00 | Bimo menangis putus asa, zoom dramatis ke wajah + getar 28.0–30.35 | sting dramatis / isak tangis | **TIDAK** (hanya dialog) | |
| 28.00 | "AKU MAU PINDAH PLANET!" | dialog | ADA (28.00–30.23) | mulut bergerak ok, selesai sebelum s5 |
| 30.35 | Transisi s4→s5: Bimo naik roket kardus ke luar angkasa | whoosh + roket | **ADA** whoosh 30.3 + roket 30.35 | ok |
| 32.30 | s6: CTA "TAG TEMEN KAMU — YANG GAJINYA NUMPANG LEWAT" muncul, roket mengecil | tss (punchline) / pop | **ADA** tss 32.4 | ok (pop kecil opsional) |
| 32.4–34.6 | Penutup | musik | ADA | ok |

Aturan "tidak ada bagian > 4 dtk tanpa suara selain dialog": secara jadwal terpenuhi (celah terpanjang 16.5→18.6 ≈ 2,1 dtk),
**tetapi** karena angin −35 dB praktis tak terdengar, rentang 16.5–23.5 (±7 dtk) terdengar hanya dialog + musik yang di-duck 0.15 → perlu diperbaiki.

## 2. Masalah visual (dari still frame MP4 final)

| Waktu | Masalah | Tingkat |
|---|---|---|
| 0.0–1.0 | HP (`phone_small` 330,1040) melayang di atas bantal, tidak di tangan Bimo yang rebahan | sedang |
| ±1.6 (puncak lompatan) | Ujung rambut Bimo menabrak bawah judul "NUMPANG LEWAT" (lompatan −260 px) | sedang (aturan: judul tidak menabrak objek) |
| 2.0–3.5 | Konfeti/uang menutupi judul & watermark | ringan |
| 4.4–5.55 / 14.2–15.5 / 23.6–23.95 / 26.4–27.95 | Subtitle baris sebelumnya masih tampil setelah adegan berganti / setelah suaranya selesai (mis. "Nggak apa-apa…" masih ada saat notif & kaget 27.0) | ringan |
| 10.6–14.2 | Punch zoom + monster membesar (size 1.25) → monster LISTRIK/INTERNET menempel tepi kiri, CICILAN/KOS tepi kanan (label INTERNET mepet tepi di 10.8) | sedang |
| 10.60–10.85 | Bimo sudah pose kaget sebelum monster UTANG TEMAN terlihat | sedang (terkait sinkron SFX) |
| 11.0–14.2 | Bagian bawah UTANG TEMAN (y=600, size 1.55) menimpa rambut Bimo; wajah tetap terlihat | ringan |
| 14.2–14.7 | Awan poof besar (size 2.0) menutupi sebagian rambut/dahi Bimo | ringan |
| 19.5–23.3 | Tumbleweed hanya terlihat di tepi kiri di beberapa frame; subtitle narator mepet dengan kaki Bimo | ringan |
| 28.0–30.35 | Zoom 2,15x: subtitle "AKU MAU PINDAH PLANET!" bertumpuk dengan HP & tepi meja; mie & tangan terpotong tepi (disengaja, close-up) | ringan |

Desain Bimo sesuai identitas di semua frame: kaos hijau, rambut hitam berantakan, celana pendek biru tua, sepatu putih. Watermark kiri atas tidak bertabrakan.
Subtitle selalu utuh di sepertiga bawah (y ≈ 1500–1720).

## 3. Sinkron mulut

- B_WIN hanya baris Bimo; narator (18.4–23.34) tidak menggerakkan mulut Bimo — ok.
- Semua 6 baris Bimo jatuh di adegan dengan `talk=talk(t)`; baris 7 selesai 30.23 sebelum s5 (roket `talk=0`) — ok.
- Satu-satunya celah: 0.90–1.00 Bimo masih rebahan (pose tanpa `talk`) saat "YESSS" mulai — 0,1 dtk, dapat diterima.

## 4. Level audio (MP4 final)

| Ukuran | Hasil | Target | Status |
|---|---|---|---|
| volumedetect mean | −16,6 dB | −20…−14 dB | ok |
| volumedetect max | −1,4 dB | ≤ −1 dB | ok |
| ebur128 integrated | **−16,2 LUFS** | ≈ −14 LUFS | **kurang ±2 LU** |
| True peak | −1,4 dBFS | ≤ −1 | ok |
| LRA | 5,9 LU | — | ok |
| Lubang hening > 1,2 dtk (< −40 dB) | tidak ada | tidak ada | ok |
| Dip < −35 dB (≥ 0,3 dtk) | 18.0–18.4, 27.4–27.8 | — | wajar (jeda) |
| Dip < −30 dB | 12.5–12.8, 14.1–14.5, 16.5–16.8, 18.0–18.4, 19.5–20.0, 27.3–27.8, 33.8–34.2 | — | 14.1–14.5 = transisi tanpa SFX |
| Durasi | 34,6 dtk | 30–40 | ok |

RMS per 0,5 dtk (dB): 0.0 −20 · 1.0 −13 · 2.0 −13 · 3.0 −19 · 4.0 −19 · 5.0 −23 · 6.0 −13 · 7.0 −24 · 8.0 −15 · 9.0 −23 · 9.5 −26 · 10.0 −24 ·
10.5 −16 · 11.5 −15 · 13.0 −12 · **14.0 −32 · 14.5 −31** · 15.5 −14 · 17.0 −16 · 18.0 −27 · **19.5 −34** · 20.0 −18 · 21.0 −29 · 22.5 −15 · 23.0 −24 ·
24.0 −17 · 26.0 −17 · **27.5 −32** · 28.0 −14 · 29.5 −8 · 30.5 −18 · 31.5 −25 · 32.0 −16 · 33.5 −28 · 34.0 −25.

## 5. Daftar perbaikan WAJIB

1. **10.95** — pindahkan `boing` + `puing_jatuh` + guncangan kamera dari 10.60 ke saat UTANG TEMAN mendarat (UTANG_T + 0.35), atau ubah drop jadi ≤ 0,15 dtk. Mood "shock" Bimo juga mulai saat monster terlihat.
2. **14.20** — tambah `whoosh` (transisi s2→s3) + `pop`/poof untuk 5 monster yang lenyap.
3. **14.35** — tambah `pop` atau `ding` untuk layar m-banking yang muncul.
4. **14.45** — sadtrombone: 0,9 dtk awal hanya −35 dB, nada utama baru 15.35. Naikkan awal trombon ≥ +10 dB atau mulai dari nada yang terdengar, agar punchline saldo Rp12.500 langsung kena.
5. **18.6–23.2** — naikkan `angin_melolong` dari −20 ke ±−10 dB dan tambahkan `krik` di jeda narator (±19.5 dan ±21.0), supaya momen hening terdengar disengaja.
6. **23.35** — tambah `tss` atau trombon pendek untuk punchline narator "…bersilaturahmi." (sebelum whoosh 23.5).
7. **28.00** — tambah sting dramatis (dun-dun/hit) dan/atau isak tangis pelan di bawah "AKU MAU PINDAH PLANET!" saat zoom + getar.
8. **Master** — naikkan loudness ke ≈ −14 LUFS (+2 dB pakai limiter, true peak ≤ −1 dBFS).
9. **±1.6** — kurangi tinggi lompatan (−260 → ±−200) atau turunkan Bimo, agar rambut tidak menabrak judul.
10. **0.0–1.0** — letakkan HP di tangan Bimo yang rebahan (bukan melayang di atas bantal).
11. **10.6–14.2** — geser monster ke dalam (x 175→215, 160→205, 905→870, 920→875) atau kurangi pertumbuhan "fed", supaya tidak menempel/terpotong di tepi saat punch zoom.

Saran (tidak wajib): pop kecil saat HP diangkat 8.5; suara kunyah monster 9.05–10.4; UTANG TEMAN y 600→550 agar tidak menimpa rambut; potong subtitle
baris sebelumnya saat adegan berganti atau notif muncul (4.4, 14.2, 26.6); pop kecil saat CTA di 32.3.

## Perbaikan diterapkan (22 Des, sesi utama)
Semua 11 butir wajib dikerjakan: UTANG TEMAN jatuh 0,15 dtk mendarat tepat 10,6 (boing+puing+guncangan sinkron), monster digeser ke dalam,
whoosh+pop 14,2, ding 14,35, bug trombon sedih (nada pendek tadinya senyap) diperbaiki, angin −10 dB + krik 19,5/21,0, tss 23,35, sting 28,0,
lompatan −200, HP di tangan saat rebahan, pop 8,5 & 32,3, UTANG TEMAN y 550. Master −14,3 LUFS, puncak −1,4 dBFS. → LOLOS
