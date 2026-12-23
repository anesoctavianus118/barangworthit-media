# Rencana Sutradara — 2026-12-23-1 "Kamar kos terasa sempit"

Suara: `suara/2026-12-23-1.wav` (15,31 dtk, kata tidak diubah). Offset video +0,35 → total ±16,2 dtk.
Kanvas 1080×1920, SVG 2D berlapis (latar dinding → lantai → kasur/benda → tokoh → benda depan → teks/subtitle).

## Tokoh
- **Sasa**, anak kos: `cerita.person(..., hair_style="long", shirt="#ff7a59", pants="#34507e", eyes=1.3)`.
  Mood yang dipakai: `shock`, `despair`, `worried`, `think`, `happy`. Pose lewat sudut `la/ra/ll/rl`, `tilt`, `bob`, `flip`; lip-sync `talk=talk_amount(t, windows)` hanya bila perlu (narator Nika = suara luar, jadi mulut Sasa cukup ekspresi, bukan bicara).
- Tanpa merek, tanpa tokoh nyata. Subtitle di y≈1640; wajah Sasa dijaga di y 700–1250.

## Aset (realistis untuk diprogram)
| Benda | Sumber | Catatan |
|---|---|---|
| Dinding + pintu | `cerita.room(t, door=k)` atau `bimo_set.kamar_dinding()` | `door` 0..1 = pintu membuka |
| Lantai | `bimo_set.lantai()` | |
| Kasur | `bimo_set.kasur(x, y, w)` | kolong = persegi gelap di bawah kasur (tambahan kecil: rect `#1b1b24` opacity .8) |
| Koper | **baru** `koper(x,y,rot)`: rect rx=18 biru + gagang + 2 roda | ±10 baris |
| Kardus | **baru** `kardus(x,y,rot,label="")`: rect cokelat `#c8915a` + garis lakban + flap | tumpuk 3 |
| Gantungan pintu | **baru** `gantungan(x,y,k)`: batang + 4 kait; baju pakai `cerita.tshirt()` | |
| Cermin besar | **baru** `cermin(x,y,k,inner_svg)`: bingkai + kaca gradasi + kilau diagonal; isi = salinan ruang dicerminkan (`scale(-1,1)`, opacity .55) | ilusi "ruang dua kali" |
| Efek | `debu()`, `puing()`, `sparkle()`, `check()`, `sweat()`, `qmark()`, `fly()`, `garis_cepat()`, `punch()`, `split_vs()` | sudah ada |

## Ide visual besar (0,0–2,2 dtk) — "KAMAR MENJEPIT"
Frame pertama sudah ramai: Sasa membuka pintu kamar (door 0→0,6) → daun pintu **mentok koper** ("DUK"), menara 3 kardus goyang lalu **runtuh menimpa Sasa** (BRUK + debu). Sasa terjepit, mood `shock`, mata besar. Bersamaan, **dua dinding samping bergeser masuk** (translate x ±60 px, ease_io) seperti kamar menyempit → Sasa makin terjepit, keringat (`sweat`). Pukulan kamera `punch` di 0,9 dtk. Judul "KENAPA KAMAR KOS / SELALU KERASA SEMPIT?" pop di 0,5 dtk, besar di atas.
Alasan: aksi + kekacauan + ekspresi kaget dalam 1 dtk pertama, tidak bergantung teks.

## Tabel babak (waktu video, sudah +0,35)
| # | Waktu video | Narasi | Aksi | Emosi Sasa | Gag visual | Transisi masuk | Momen SFX |
|---|---|---|---|---|---|---|---|
| 1a | 0,00–0,90 | "Kenapa kamar kos…" | Pintu membuka, mentok koper; kardus atas goyang (rot ±8°) | worried → kaget | Pintu cuma bisa buka sepertiga, Sasa menyelip miring (`tilt`) | Langsung (frame 1 sudah aksi) | 0,30 decit pintu · 0,55 "duk" pintu kena koper |
| 1b | 0,90–2,21 | "…selalu kerasa sempit?" | Kardus runtuh (`fly` 3 kardus) menimpa; dinding geser masuk 60 px | shock | Satu kardus mendarat di kepala Sasa seperti topi, debu | Punch zoom 1,12× di 0,9 | 0,90 BRUK + debu · 1,40 "kreek" dinding · 1,9 "ngiing" tegang |
| 2a | 2,21–2,91 | (jeda) | Kamera tarik mundur (zoom 1,15→1,0) memperlihatkan seluruh lantai penuh: koper, 3 kardus, baju bertumpuk, sepatu | despair | Ikon `qmark` di atas kepala | Zoom out cepat (tidak ada diam: benda masih bergetar) | 2,30 whoosh |
| 2b | 2,91–5,25 | "Karena lantainya penuh barang." | Panah/lingkaran merah berkedip di lantai; teks "LANTAI PENUH BARANG"; Sasa mencoba melangkah, kaki tersandung kardus (ll −20°) | despair → kesal | Kotak merah "SISA LANTAI" muncul di pojok seperti indikator, bar menyusut sampai habis (tulisan "HABIS!", tanpa angka) | — | 3,2 "tuk" tersandung · 4,1 "buzz" salah (indikator merah) |
| 3 | 5,25–7,35 | "Pindahin koper dan kardus ke kolong kasur," | Whip pan ke kasur; Sasa jongkok (bob +80) mendorong koper → koper meluncur ke kolong; 3 kardus dilempar berurutan (`fly`) masuk kolong; seprai kasur mengembang lalu rata | think → semangat | Kardus terakhir nyangkut setengah, Sasa menendangnya pelan → masuk "plop" | Whip pan kiri (garis_cepat) di 5,42 | 5,42 whoosh · 5,9 gesek roda koper · 6,4 / 6,7 / 7,0 "fup" kardus masuk · 7,2 plop + `check` hijau |
| 4 | 7,35–9,57 | "pasang gantungan di balik pintu," | Match cut ke pintu tertutup (bentuk persegi kolong → persegi pintu); gantungan pop (`pop_scale`) di balik pintu; 3 baju dari lantai **terbang** (`fly`) dan tersangkut di kait satu per satu | happy | Baju terakhir meleset, lalu "balik" sendiri ke kait (kartun) | Match cut persegi di 7,80 | 7,80 "klik" gantungan · 8,3 / 8,7 / 9,1 "swish" baju · 9,4 `sparkle` "ting" |
| 5 | 9,57–11,57 | "dan taruh cermin besar di dinding." | Kamera geser ke dinding kosong; Sasa mengangkat cermin besar (tangan `la/ra` ke atas), tempel; kaca berkilau diagonal; di dalam cermin kamar terlihat **dua kali lebih luas** | think → kagum | Bayangan Sasa di cermin mengedip duluan sebelum Sasa | Slide kanan + zoom tembus cermin di 11,4 (masuk ke babak 6) | 9,9 "dug" cermin dipasang · 10,5 kilau "shiing" · 11,4 whoosh tembus |
| 6 | 11,57–13,67 | "Kamar langsung kerasa lebih lega." | **BUKTI**: `split_vs` SEBELUM (kamar sempit, kardus, dinding menjepit) vs SESUDAH (lantai kosong, gantungan rapi, cermin). Di sisi SESUDAH dinding geser **keluar** 60 px; Sasa merentangkan tangan & berputar (flip bergantian) | happy | Bar lantai hijau "LANTAI LEGA" memanjang (tanpa angka); Sasa bisa "rebahan bintang" di lantai | Split membuka dari tengah di 12,10 | 12,10 "swoosh" split · 12,6 napas lega "haaah" · 13,2 ding naik + `check` |
| 7 | 13,67–16,20 | "Anak kos wajib save ini!" | Close-up Sasa jempol ke atas (ra lurus atas), kedip; ikon bookmark besar pop; judul "SAVE & FOLLOW @BARANGWORTHIT.ID" | happy | Kardus kecil di kolong mengintip sedikit lalu ditendang masuk lagi | Punch-in 1,1× di 14,16 | 14,16 pop · 14,9 "ting" bookmark · 15,7 bass akhir |

Tidak ada momen diam > 1 dtk: setiap babak ada benda bergerak atau kamera drift (zoom 1,0↔1,04 pelan) di sela aksi. Ganti shot/sudut tiap ≤ 2 dtk (1a/1b, 2a/2b, 3, 4, 5, 6, 7 + punch di tengah babak 3 dan 6 bila perlu untuk sinematografer).

## Bukti hasil sebelum/sesudah
- Babak 6 memakai `cerita.split_vs(t, 12.10, kiri, kanan)`: kiri = state awal (koper, 3 kardus, baju di lantai, dinding x−60), kanan = state akhir (kolong terisi tersembunyi, gantungan 3 baju, cermin, dinding x+60). Sudut kamera dan posisi kasur/pintu identik agar perbandingan jujur.
- Bar label "LANTAI PENUH" (merah, kiri) vs "LANTAI LEGA" (hijau, kanan), tanpa angka (aturan akun: tidak ada angka karangan).

## Teks layar (dari naskah)
0,5 "KENAPA KAMAR KOS / SELALU KERASA SEMPIT?" · 2,9 "PENYEBABNYA / LANTAI PENUH BARANG" · 5,4 "TRIKNYA / KOLONG, PINTU & CERMIN" (boleh muncul sebagai 3 label yang menyala bergantian di 5,4 / 7,8 / 9,7) · 14,2 "SAVE & FOLLOW / @BARANGWORTHIT.ID".
