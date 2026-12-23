# Rencana Sutradara — 2026-12-23-2 "Sayur cepat layu di kulkas"

Naskah: `naskah/2026-12-23-2.json` · Suara: `suara/2026-12-23-2.wav` (17,9 dtk, kata TIDAK diubah) · Video ±18,8 dtk (offset suara +0,35).
Format 1080×1920, SVG 2D berlapis (2.5D: latar dapur → meja/kulkas → tokoh → benda depan). Tanpa merek, tanpa klaim kesehatan/angka.

## Tokoh
**Rani** — `cerita.person()` orisinal: `hair_style="long"`, kaos `shirt="#ff8a5c"`, celana `#34507e`, `eyes=1.25` (ekspresif kartun).
Mood yang dipakai (semua tersedia di person()): `shock`, `despair`, `worried`, `think`, `angry`, `happy`, `normal`. Lip-sync `talk=talk_amount(t, windows)` hanya bila Rani dibuat "ikut bicara"; default Nika = narator, Rani bereaksi (talk=0, mulut sesuai mood).
Pose tangan via `la/ra` (sudut lengan atas, lengan bawah) — tangan mengembalikan posisi `{"L","R"}` untuk menempelkan benda (sayur, tisu, wadah).

## Satu ide visual besar (0–2 dtk) — "SAYUR PINGSAN"
Frame pertama TIDAK kosong: pintu kulkas sudah sedang terbanting terbuka (`fridge(open_k)` 0,6→1 dlm 0,25 dtk, cahaya dalam `glow`). Sebatang sawi hijau di rak **berdiri tegak sesaat, lalu "pingsan"**: daun-daunnya melorot lemas satu per satu (rotasi daun 0→70° dgn ease_back, warna hijau segar → hijau kusam kekuningan), batang membengkok seperti orang lemas. Satu daun copot, melayang zig-zag (`fly`) dan **mendarat menutupi hidung Rani** → Rani `shock`, mata besar, keringat (`sweat`), lalu cabut daun dengan dua jari (jijik). Punch-zoom kamera saat sawi melorot.

## Tabel babak (waktu VIDEO, sudah +0,35)

| # | Waktu video | Narasi (chunk) | Aksi fisik di layar | Emosi Rani | Gag visual | Transisi masuk/keluar | Momen SFX |
|---|---|---|---|---|---|---|---|
| 1a | 0,00–1,30 | "Baru beli sayur, …" (0,35–) | Pintu kulkas terbanting terbuka, cahaya dingin menyembur; sawi di rak berdiri tegak lalu daun melorot satu per satu, warnanya pudar. Judul "BARU BELI SAYUR" pop. | normal → `shock` (tangan ke pipi, `la/ra` naik) | Sawi "pingsan" — batang membungkuk seperti orang lemas, ada uap dingin `uap` keluar seolah "napas terakhir" | Buka langsung di aksi (tanpa fade); punch-zoom 1,0→1,12 saat daun melorot (~0,8) | 0,00 pintu kulkas "klak" + dengung kulkas; 0,8 "plooop" lemas (seperti balon kempis); 1,0 nada sedih "wah-wah" pendek |
| 1b | 1,30–2,75 | "… dua hari udah layu?" | Satu daun copot, melayang zig-zag, menempel di hidung Rani. Rani mencabutnya dengan dua jari, dijauhkan. Judul kecil "DUA HARI / UDAH LAYU?" | `shock` → `despair` | Daun menempel di hidung (wajah tetap terlihat sebagian; mata tidak tertutup) | Kamera dolly pelan masuk ke Rani | 1,6 "swish" daun jatuh; 2,0 "plek" daun menempel; 2,4 "boing" kecil saat dicabut |
| 1c | 2,75–3,36 | (jeda) | Rani menatap daun di tangan lalu menoleh tajam ke kamera, `qmark` muncul di atas kepala. | `think` | Tanda tanya berputar | **Whip pan** ke kiri menuju bak cuci (blur garis `garis_cepat`) | 3,1 "whoosh" whip pan |
| 2a | 3,36–4,60 | "Salahnya, sayur langsung dicuci …" | FLASHBACK (filter sepia tipis + tepi bergaris): Rani versi riang mengguyur sawi di bawah keran, air mengucur deras, cipratan tetes ke mana-mana. Judul "SALAHNYA / LANGSUNG DICUCI". | `happy` (polos, tidak tahu salah) | Air keran kebanyakan sampai sawi "basah kuyup" — daun meneteskan air terus, menggenang di meja | Masuk dari whip pan; tanda X merah besar "cap" di pojok saat kata "Salahnya" (3,4) | 3,4 "buzzer salah" pendek; 3,7 keran dibuka "srrr" air mengucur (loop sampai 4,6) |
| 2b | 4,60–5,70 | "… terus dimasukin kulkas." | Sawi basah dilempar ke kulkas, masih meneteskan air; pintu ditutup. Di dalam (cut ke inset/interior) tetes air menetes "tik-tik" dan awan lembap kehijauan mengepul di sekitar sawi. | `happy` → kamera menangkap Rani masih senyum polos | Sawi melambai "minta tolong" dengan satu daun saat pintu menutup | Zoom tembus pintu kulkas (scale pintu sampai memenuhi layar → interior) | 4,7 "fwip" lempar; 5,1 pintu kulkas "duk"; 5,3 "tik… tik…" tetes air |
| 2c | 5,70–5,97 | (jeda) | Sawi di dalam kulkas melorot lagi (pengulangan singkat gag pingsan), keluar dari flashback. | — | Bunyi kempis kedua sebagai callback | Flash putih 2 frame keluar flashback, kembali ke warna normal | 5,75 "plooop" pendek |
| 3a | 5,97–7,11 | "Jangan dicuci dulu," | Masa kini: Rani berdiri di bak cuci, tangan sudah mau buka keran — tangan satunya menahan sendiri (tepok tangan sendiri). Keran yang mulai menetes berhenti. | `angry` ke diri sendiri → `think` | **Rani menepuk tangannya sendiri** ("eits!"); keran setetes air "membeku" di udara lalu masuk balik ke keran (reverse) | Cut tajam dari flash | 6,05 "plak" tepukan; 6,3 tetes air reverse "bloop↑" |
| 3b | 7,11–7,57 | (jeda) | Rani merobek beberapa lembar tisu dapur dari gulungan (gulungan berputar cepat, lembar menjuntai). Judul "TRIKNYA / BUNGKUS TISU DAPUR" pop. | `think` → `happy` (ide) | Gulungan tisu berputar terlalu kencang, lembar menjuntai panjang | Match cut gerak tangan (tangan menahan keran → tangan menarik tisu, posisi tangan sama) | 7,2 "srek-srek" sobek tisu; 7,4 "ting" ide |
| 4 | 7,57–10,37 | "bungkus pakai tisu dapur," | Close-up meja (dari atas, 3/4): sawi KERING diletakkan di atas tisu, tisu dilipat menyelimuti sawi seperti membedong bayi (3 lipatan bergantian kiri–kanan–bawah, tiap ±0,7 dtk). Sawi mengeluarkan "zzz" kecil, wajah daun tenang. | `happy`, lembut | Sawi "dibedong" lalu tidur pulas (zzz), satu daun mengintip keluar lalu masuk lagi | Shot baru tiap lipatan (OTS 3/4 → top-down → close sawi) agar ganti ≤2 dtk | 7,7 / 8,4 / 9,1 "fsst" lipat kertas; 9,8 "zzz" lucu; 10,2 "pop" kecil |
| 5 | 10,63–11,91 | "lalu simpan di wadah tertutup." (jeda 10,37–10,63 = bungkusan diangkat) | Bungkusan dimasukkan ke wadah bening, tutup ditekan di satu sudut lalu sudut lain — "klik, klik". Sinar "ting" mengelilingi wadah (`sparkle`). | `happy` puas | Tutup wadah melompat sedikit lalu ditekan pakai telapak tangan sekuat tenaga (otot lengan menegang) | Wadah "fly" ke kulkas: kamera follow lalu pintu kulkas menutup ke kamera (wipe pintu) | 10,5 "swoop" angkat; 11,1 "klik"; 11,4 "klik"; 11,7 "ting" kilau |
| 6 | 12,43–13,64 | "Cuci pas mau dimasak aja." (jeda 11,91–12,43 = transisi waktu) | Transisi waktu tanpa angka: di jendela/latar matahari ↔ bulan berputar cepat (2 putaran). Lalu Rani membuka wadah, mencuci sawi SEBENTAR di keran, langsung ke wajan panas di kompor — uap & minyak menari. | `normal` → `happy` | Sawi melompat sendiri dari keran ke wajan (salto kecil) dengan `fly` busur | Wipe pintu kulkas dibuka → pan ke kompor | 12,0 "tik-tok" cepat (waktu); 12,6 keran "srr" singkat; 13,1 "cesss" masuk wajan; sizzle loop |
| 7 | 14,07–15,59 | "Sayur jadi lebih awet segar." (jeda 13,64–14,07 = whoosh ke split) | **BUKTI SEBELUM/SESUDAH** `split_vs`: kiri "LANGSUNG DICUCI" — sawi layu kuning, lemas, tetes air, `stink` hijau samar; kanan "BUNGKUS + WADAH" — sawi tegak hijau cerah, `sparkle`, `check` hijau besar. Rani di bawah tengah mengangkat jempol ke kanan. | `happy` bangga | Sawi kanan "pamer otot" (dua daun ditekuk seperti lengan), sawi kiri lemas menunduk iri | Whoosh + garis pemisah turun dari atas (slam) | 14,0 "whoosh"; 14,2 "dum" garis slam; 14,6 "ting" kilau kanan; 15,0 "ding" centang |
| 8 | 16,10–18,80 | "Kamu tim cuci dulu atau langsung simpan?" (jeda 15,59–16,10 = split meluncur keluar) | Dua papan pilihan muncul di kiri/kanan: ikon keran ("TIM CUCI DULU") vs ikon wadah ("TIM LANGSUNG SIMPAN"). Rani menoleh kiri–kanan bergantian (`look` −1↔1) sambil menunjuk, lalu menunjuk kamera. Judul akhir "SAVE & FOLLOW / @BARANGWORTHIT.ID". | `think` → menunjuk kamera, senyum | Sawi segar ikut menoleh kiri-kanan di bahu Rani; terakhir mengedip | Split meluncur keluar ke samping; akhir: zoom-in pelan ke Rani + papan bergoyang | 16,2 "pop" papan kiri; 16,6 "pop" papan kanan; 17,4 "tuing" tunjuk kamera; 18,3 jingle penutup pendek |

Cek ritme: tiap babak ≤ ±1,5 dtk ada benda/aksi baru; semua jeda antar-chunk (2,75–3,36 · 5,70–5,97 · 7,11–7,57 · 10,37–10,63 · 11,91–12,43 · 13,64–14,07 · 15,59–16,10) diisi aksi/transisi — tidak ada momen diam > 1 dtk.

## Bukti hasil (wajib)
- Satu frame split (babak 7, 14,07–15,59): kiri layu vs kanan segar, label besar terbaca di HP (≥ 70 px tebal), tanpa angka/hari/persen dan tanpa klaim kesehatan.
- Tambahan kontras: sawi "pingsan" di babak 1 = gambar yang sama dengan sisi kiri split (konsisten), sawi bedong tidur di babak 4 = sisi kanan.

## Aset & cara memprogram (realistis)
**Sudah ada di `tools/cerita.py`:** `person()`, `room(tiles=True)` (dinding dapur ubin), `fridge(x, open_k, glow, inside)` (isi rak lewat `inside` → sisipkan SVG sawi), `stink`, `sparkle`, `check`, `split_vs`, `sweat`, `qmark`, `bubble`, `fly` (lintasan busur), `title`, `subtitle`, `punch` (punch-zoom), `pop_scale`, `ease_back`.
**Sudah ada di `bimo/tools/bimo_set.py`:** `uap` (uap kulkas/wajan), `garis_cepat` (whip pan / speed lines), `debu` (cipratan air → ganti warna biru muda `#bfe6ff`), `motes`, `lampu_gantung`, `lantai`, `tanaman` (bisa jadi pot di jendela). Teknik kamera dari `bimo/tools/ep01v2_gajian.py` + `panggung.py`.
**Perlu dibuat baru (sederhana, semua path SVG 2D):**
1. `sawi(x, y, s, layu=0..1, rot_daun=[...], wajah=None)` — 5–6 daun elips (path) di batang putih; parameter `layu` mengatur rotasi daun (0→70°), lengkung batang, dan warna lerp `#3fbf4a`→`#a8a94a`. Opsi wajah mini (mata titik + zzz) untuk gag.
2. `keran(x, y, on=0..1, t)` — pipa abu + aliran air (rect biru transparan bergelombang) + tetes (`debu` biru).
3. `tisu_gulung(x, y, spin, juntai)` + `lembar_tisu(k_lipat)` — persegi putih bertekstur titik; lipatan = 3 polygon yang berputar menutup sawi.
4. `wadah(x, y, tutup=0..1, isi_svg)` — kotak bening (fill putih opasitas .35, stroke biru muda) + tutup biru yang turun/klik.
5. `wajan(x, y, t)` + kompor sederhana (elips gelap + gagang + api biru kecil) + `uap`.
6. `papan_pilihan(x, y, ikon, label)` untuk CTA.
7. Langit jendela matahari↔bulan (lingkaran berputar di sumbu) untuk lompatan waktu tanpa angka.

## Catatan untuk sinematografer/animator
- Subtitle di y≈1640; jaga wajah Rani di zona y 500–1300. Daun di hidung jangan menutupi mata.
- Ganti shot tiap ≤ 2 dtk (babak 4 sengaja dipecah 3 shot).
- Tidak ada merek pada kulkas/tisu/wadah; tidak ada teks angka (tanpa "2 hari" di layar selain judul naskah yang sudah ada).
