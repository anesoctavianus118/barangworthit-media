# Rencana Affiliate, LIVE & YouTube (mulai 29 Des 2026)
Fokus utama dari pemilik: affiliate (sumber penghasilan), lalu LIVE. YouTube diurus penuh oleh Lentera.

## Etalase
- Produk TIDAK bisa ditambah dari laptop: affiliate web dialihkan ke Seller Center, dan app TikTok di laptop hanya versi web. Produk hanya bisa ditambah lewat app TikTok di HP (Profil → Etalase → Tambah produk).
- Sudah ada: AOKI senter kepala, Lampu Sensor Gerak, HINAR lampu dinding, Basreng, Makaroni, Usus Krispi.
- Tambahan yang disarankan (cari di Tambah produk, urutkan "Terlaris", komisi ≥10%, rating ≥4.8):
  1. Power bank / charger magnetik
  2. Lampu emergency LED (untuk mati lampu saat hujan)
  3. Payung lipat / jas hujan (musim hujan)
  4. Lampu tidur proyektor bintang/galaxy (cocok dengan vibe misteri)
  5. Seblak / bakso instan (camilan hangat musim hujan)
  6. Hoodie / kardigan hitam
  7. Makaroni bantet pedas (makanan ringan paling laku)

## Jadwal video produk (format cerita Sang Penjaga, 2.5D dark fantasy, keranjang kuning)
Setiap video affiliate dikirim ke pemilik dulu sebelum tayang.
| Tanggal | Produk | Ide hook |
|---|---|---|
| 29 Des | Lampu Sensor Gerak | "Lorong rumah tua menyala sendiri jam 2 pagi… ternyata ini." |
| 30 Des | AOKI senter kepala | "Barang wajib Sang Penjaga sebelum masuk tempat angker." |
| 31 Des | (video panjang 5 Tempat Angker) + Basreng | "Camilan buat nemenin malam tahun baru yang paling seram." |
| 1 Jan | HINAR lampu dinding | "Kamar yang tidak pernah gelap…" |
| 2 Jan | Lampu emergency / power bank | "Mati lampu saat hujan di rumah tua." |
Selain itu setiap video misteri biasa ditambah keranjang kuning dengan produk yang paling cocok.

## LIVE "Sang Penjaga Menjawab"
- Syarat 1000 pengikut. Persiapan: klip loop 2.5D Sang Penjaga, overlay pertanyaan, pin produk, OBS.
- Struktur 30–60 menit: cerita singkat → tanya jawab misteri → pin produk tiap 10 menit.

## YouTube
- Shorts harian (sama dengan TikTok) + video panjang (5 Tempat Paling Angker, Kamis 31 Des).
- Syarat YPP: 1000 subscriber + 4000 jam tayang video panjang, atau 10 juta views Shorts dalam 90 hari.
- Tiap upload: judul rasa penasaran, deskripsi dengan keterangan AI, tag, playlist.

## Update pemilik 29 Des 06.18
- Durasi video jadi ±30 detik (hemat kuota + penonton lebih sering nonton sampai habis).
- LIVE sudah bisa (1000 pengikut). Konsep: Sang Penjaga BERGERAK/BERCERITA HANYA saat ada gift; makin besar gift makin dalam ceritanya. Yang cuma komentar → disapa. Otomatis lewat TikFinity (Actions & Events: gift tertentu → putar klip video di OBS). Tingkatan: Mawar → 1 fakta misteri singkat (±10 dtk); Donat → cerita lebih dalam (±30 dtk); Topi → cerita horor "khusus buat kamu" sebut nama pengirim (±60 dtk); gift besar → episode arsip rahasia 2–3 mnt + nama pengirim masuk video berikutnya. Siapkan bank klip per tingkat (acak tanpa ulang).
- Video jualan murni: 1 video animasi singkat khusus produk affiliate (tanpa unsur horor) — tampilkan produk, harga, manfaat, ajakan ke keranjang kuning.
- Masalah: Kamar 308 (28 Des) baru ±10 penonton.

## Acuan gaya baru (pemilik 29 Des 06.22)
- Video YouTube "Black Raven – A Dark 2.5D Third-Person Slasher" (PowerNana): gaya gothic pixel art, sprite 2D di lingkungan 3D (HD-2D), gelap, cahaya api, folklore. Pemilik: gaya realistis bikin orang malas menonton → pindah ke gaya ini. Uji lokal: tools/pixel_25d.py; versi final dibuat langsung di Flow dengan prompt "gothic pixel art, HD-2D, dark folklore".

## LIVE gift — revisi pemilik 29 Des 06.25
- Cerita SINGKAT (penonton malas dengar panjang). Mawar ≤7 dtk (1 fakta), Donat ≤15 dtk, Topi ≤20 dtk (horor + sebut nama), gift besar minimal PAUS atau GALAXY ≤40 dtk (Arsip Rahasia + nama pengirim masuk video berikutnya). Komentar biasa: sapa nama saja.

## LIVE — animasi per gift (pemilik 29 Des 06.38). Makin besar gift, makin bagus animasinya. Semua klip MULAI & SELESAI di frame latar api unggun (live/live_api_unggun.jpg) supaya kembali mulus ke loop.
| Gift | Animasi Sang Penjaga | Cerita |
|---|---|---|
| Komentar | (tidak ada animasi) | sapa nama |
| Mawar | merogoh ke dalam mantel, mengeluarkan benda kecil (foto tua/kunci/jimat) | 1 fakta ≤7 dtk |
| Donat | membuka portal kecil di telapak tangan, mengeluarkan sesuatu | ≤15 dtk |
| Topi | teleport: hilang jadi asap & bara, muncul di sisi lain api unggun | horor + nama ≤20 dtk |
| Money Gun | ditelan bumi, uang beterbangan, lalu naik kembali | ≤20 dtk |
| Paus / Galaxy | masuk portal dimensi lain (live/live_portal.jpg), cerita dari sana, kembali membawa gulungan bercahaya | Arsip Rahasia ≤40 dtk + nama di video berikutnya |
Produksi: image-to-video di Google Flow (Veo 3.1 Lite 720p, 10 kredit/klip) dari frame latar; kredit isi ulang ±16.50 WIB.
### Tambahan (pemilik 06.42): SEMUA gift yang sering dikirim harus punya animasi. Latar memakai sedikit pixelate (blok 4 px).
| Gift | Animasi |
|---|---|
| TikTok (logo) | api lentera berkedip berubah warna teal sesaat |
| Hati jari / Heart / GG | api lentera membentuk hati lalu tanda "?" |
| Es krim | hembusan kabut dingin, embun beku menempel di mantel |
| Parfum | asap ungu berputar, siluet pengintip mundur ketakutan |
| Corgi | anjing bayangan kecil berlari dan duduk di samping Sang Penjaga |
| Singa / Universe | setara Galaxy: langit terbelah, versi paling megah |
Daftar dicek ulang setelah 2–3 LIVE pertama: gift yang benar-benar sering masuk ditambah animasinya.

## STATUS SETUP LIVE (29 Des pagi)
- Overlay jadi: theunanswered/live/overlay/ (index.html = sumber OBS 1080x1920, config.js = semua teks/gift/produk, UJI-COBA.html = tombol tes). Semua animasi gift digambar langsung (tanpa kredit Flow), membaca gift & komentar dari TikFinity ws://127.0.0.1:21213. cut.py = pembuat latar & sprite.
- Terpasang di komputer desktop-84h1ne6: C:\Users\ANES\LIVE-SangPenjaga.
- Cerita masih TEKS (belum ada suara). Etalase MATI (JUALAN_AKTIF: false): aturan LIVE belanja TikTok Shop (terbit di US Academy) melarang suara AI/rekaman dan karakter animasi >50% layar; berlakunya di Indonesia belum dipastikan. Menunggu keputusan pemilik.
- 29 Des 08.20: LIVE Studio 1.43.0 & TikFinity 1.8.3 terpasang. LIVE Studio berjalan sebagai administrator → Claude tidak bisa mengklik/melihatnya, pemilik yang menempel sumber Link: https://anesoctavianus118.github.io/barangworthit-media/theunanswered/live/overlay/index.html (tambah ?uji untuk panel tes). TikFinity masih perlu login TikTok (QR); sambungan ke port 21213 belum terbukti.
- 08.22: etalase dinyalakan lewat alamat: tambah ?jual (atau ?uji&jual). Tanpa itu etalase mati.
### PEMBAGIAN CHAT (pemilik 29 Des 08.27)
- Chat UTAMA (fokus pemilik): semua produksi, konsep & perubahan LIVE. Chat "THE UNANSWERED FOR HOME PC": hanya dipakai saat akan LIVE (tersambung ke PC rumah desktop-84h1ne6), tidak mengubah bahan sendiri.
- Untuk chat utama: overlay LIVE yang dipakai = theunanswered/live/overlay/ (app.js, config.js). Gabungkan kalimat_idle & bubble chat ke situ; jangan bikin overlay kedua. LIVE Studio membaca versi GitHub Pages, jadi cukup push (aktif ±2–3 mnt). Tes tombol: tambah ?uji.
- Salinan C:\Users\ANES\LIVE-SangPenjaga di PC rumah hanya untuk uji coba dan bisa tertinggal dari repo.
- Belum selesai: login TikTok (QR) di TikFinity, tempel sumber Link di LIVE Studio, bukti status "TikFinity tersambung", tes gift asli. Pemilik condong ke opsi B (etalase nyala, ?jual).
### Gerakan kecil saat diam (pemilik 08.33): tiap pose ada gerakan, termasuk saat duduk.
Duduk: buka jam saku & lihat jam · aduk api pakai tongkat · rapikan syal · menoleh ke siluet · buka buku "?" lalu tutup · gosok tangan di dekat api · ketuk-ketuk jari di lutut · kepala lentera miring, api membesar sebentar.
Berdiri/jalan: tangan di belakang punggung · angkat tangan menunjuk hutan · berhenti & menunduk melihat tanah · menepuk debu mantel.
Produksi: klip pendek (Flow image-to-video dari frame duduk/berdiri; mulai & akhir di pose yang sama) → diputar acak bersama kalimat idle + bubble. Mulai dari 4 gerakan duduk, tambah bertahap sesuai kredit.
- 29 Des 09.00 (atas permintaan pemilik di chat PC rumah): teks overlay dibesarkan untuk penonton HP; semua panel berada ≥97 px dari tepi supaya aman di HP layar panjang. Etalase dipakai (?jual). Akses LIVE Studio 14 hari aktif sejak 29 Des, diperpanjang bila tidak dicabut.
- 08.59: teks "dibuat dengan AI" di overlay dihapus atas permintaan pemilik.
### Makhluk mitologi (pemilik 09.02). Siren Head TIDAK dipakai (karakter milik Trevor Henderson, berhak cipta). Pakai mitologi Nusantara (folklor, bebas): Buto Ijo raksasa hijau melangkah di balik bukit (hanya siluet & mata), Banaspati bola api melayang, Leak Bali kepala bercahaya terbang, Naga Antaboga melintas di awan, Garuda bayangan sayap menutupi bulan, Nyi Blorong sisik ular berkilau di sungai, Jenglot kecil di batu. Plus 1 makhluk raksasa ORIGINAL kita: "Si Penunggu Beringin" (raksasa ranting kurus setinggi pohon, mata lentera hijau) untuk momen gift besar.
- 29 Des 09.20: overlay tampil penuh di LIVE Studio (alamat GitHub), tapi gift simulasi TikFinity TIDAK memicu animasi (diduga LIVE Studio memblokir halaman internet → program lokal). Solusi: jembatan.js + MULAI-LIVE.bat (Node, di PC rumah) menyajikan overlay di http://localhost:8765/?jual dan meneruskan gift/komentar. Lolos uji dengan TikFinity tiruan. Sumber Link di LIVE Studio harus diganti ke alamat localhost itu.
- 29 Des 11.47: jembatan berjalan di PC rumah dan TERSAMBUNG ke TikFinity (terbukti di catatan-jembatan.txt). Pintasan: Desktop\MULAI-LIVE-SangPenjaga.bat, wajib dijalankan sebelum LIVE. Sisa: pemilik mengganti alamat Link di LIVE Studio ke http://localhost:8765/?jual, hapus sumber Camera & Full-screen app, lalu tes gift simulasi.
- 29 Des 12.20 (pemilik minta kerja selagi di luar): overlay ditambah gelembung bicara saat sepi (SEPI/SAPAAN di config.js), jawaban otomatis bila komentar menyebut kota (KOTA), backsound_seram, warga berobor, Banaspati, sayap melintas bulan, mata Si Penunggu Beringin. KOREKSI: gift simulasi TikFinity tidak diteruskan ke Event API (jembatan yang tersambung pun tidak menerimanya), jadi kegagalan 09.20 BUKAN bukti LIVE Studio memblokir. Tes pakai file tes-gift.txt di folder jembatan. Gift asli belum pernah diuji.
- 29 Des 14.55: OBS 33.0.3 di PC rumah SIAP (profil & scene "SangPenjaga", 1080x1920, overlay dari jembatan, mic & desktop audio dimatikan). Gift tes Galaxy lewat tes-gift.txt memicu portal di OBS: LOLOS. OBS bisa dikendalikan Claude (LIVE Studio tidak). Penentu: apakah akun punya stream key di livecenter.tiktok.com/producer; key harus dimasukkan pemilik sendiri.

### 29 Des 16.xx — Overlay LIVE v2: 66 gaya animasi (chat PC rumah)
- Tiap gift punya 5–9 gaya yang digilir tanpa berulang berurutan. Daftar gaya: `GAYA` di `live/overlay/app.js`; teks & fakta: `CERITA` di `config.js` (awalan "@gaya " = teks khusus gaya itu).
- Adegan komik baru dibuat dari aset_flow lewat `live/adegan.py` (tanpa kredit). `live/bungkus.py <folder>` menyatukan semuanya jadi satu app.js untuk PC.
- Fakta baru sudah dicek ke sumber (29 Des): Krakatau, Muna, Liang Bua, Voynich, Baychimo, Deering, Ourang Medan, siaran Chicago 1987, Strasbourg 1518, D.B. Cooper, Hessdalen, Antikythera, Tambora/Frankenstein, Bloop, Woolpit, Tamam Shud, topeng timbal 1966.
