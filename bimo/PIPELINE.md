# BIMO — panduan produksi seri komedi animasi (barangworthit.id)

Seri: **Bimo** — komedi absurd Indonesia 30–40 detik. Platform: TikTok, YouTube Shorts, Instagram Reels, Threads.
Akun: sementara tetap **@barangworthit.id** (pemilik belum memutuskan nama baru — jangan ganti nama akun tanpa izin).
Contoh acuan: `bimo/ep01` (Episode 1 "Gajian Cuma Numpang Lewat"), mesin `bimo/tools/ep01_gajian.py`, aset `bimo/tools/bimo_art.py`.
Dokumen bible produksi: https://claude.ai/artifact/Fiw2LqzAeGovBKVWWSbVsw
Gaya bicara ke pemilik: santai, bahasa Indonesia, singkat.

## 0. IDENTITAS TETAP (tidak boleh diganti)
- **Bimo**: kurus (slim 0.86), rambut hitam berantakan (hair_style "messy", #121212), mata besar (eyes 1.3), kulit #e7b58c,
  kaos hijau #3fbf5a, celana pendek navy #2b3550 (shorts=True), sneakers putih. Pakai dict `BIMO` dari ep01_gajian.py.
  Sifat: optimis, polos, ceroboh, suka melamun, selalu sial. Lembar ekspresi: `bimo/bimo_ekspresi.png`.
- **Suara**: Bimo = AI Studio speaker **Mako**; Narator = **Cruz**. Tokoh tambahan: Andi (teman sinis) = **Sami**.
  Jangan ganti suara antar episode. Kalau suara tidak tersedia → tunda, jangan pakai suara lain.
- **Gaya visual**: 2D vektor modern, outline hitam tebal, warna cerah, wajah ekspresif. Tanpa karakter/merek berhak cipta.
- Subtitle per kata (putih, kata aktif oranye), judul kuning Anton di atas, watermark @barangworthit.id.
- Wajib: suara + musik + SFX di setiap episode. Label AI (TikTok isAiGenerated, IG is_ai_generated, "(suara AI)" di deskripsi YouTube).

## 1. Rumus episode (30–40 dtk, 4–5 adegan)
1. **Hook ≤ 3 dtk** — kejadian/teriakan paling relate langsung di frame pertama + judul besar ("GAJIAN CUMA NUMPANG LEWAT").
2. **Eskalasi** (±10 dtk) — masalah membesar secara absurd (personifikasi: tagihan jadi monster, notifikasi jadi raksasa, dll).
3. **Momen hening** (±8 dtk) — hitam-putih / krik-krik / rumput kering, narator Cruz memberi kalimat sarkas datar.
4. **Punchline** (±6 dtk) — twist + zoom dramatis ke wajah.
5. **Absurd ending + kartu akhir** (±4 dtk) — "TAG TEMEN KAMU yang …" → loop ke awal.
- Topik: kehidupan sehari-hari anak muda Indonesia (gaji, kos, ojol, grup WA keluarga, mudik, diet gagal, alarm, sinyal, cicilan, belanja online,
  teman pinjam duit, dosen/bos, mantan, tanggal tua). Hindari: SARA, politik, agama, kesehatan/obat, menghina kelompok/fisik, tokoh nyata, merek dagang.
- Catat semua topik di `bimo/topik.md` supaya tidak mengulang.

## 2. TIM AGEN (subagent terpisah — WAJIB, prompt lengkap ada di `bimo/agents/`)
| Agen | Kapan | Tugas | File |
|---|---|---|---|
| Penulis Komedi | awal | sesi utama menulis 2–3 opsi naskah memakai rumus §1 | (sesi utama) |
| **Uji Lucu** | setelah naskah, sebelum suara | menilai lucu/relate/hook/aman, skor 1–10, revisi kalimat; < 7 → tulis ulang | agents/uji_lucu.md |
| **Analis Data Viral** | sebelum memilih topik + laporan Senin | baca views/reach/retensi semua platform via Windsor & Buffer, cari pola menang, tren gratis (web search) → 3 topik + hook | agents/analis_data.md |
| **Marketing & Growth** | setelah render | judul, caption per platform, hashtag 3–5, SEO, komentar pertama IG, teks Threads, ide kolaborasi | agents/marketing.md |
| **QA Suara & Visual** | sebelum render penuh DAN sesudah | tabel adegan: aksi → suara yang seharusnya → ada/tidak; cek still frame, subtitle, sinkron mulut, level audio | agents/qa_suara_visual.md |
| Balas Komentar | tiap sesi laporan | balasan santai, manusiawi, tidak terasa AI (skill reply-and-comment-writer) | agents/balas_komentar.md |
Setiap temuan "tidak ada"/"perlu perbaikan" dari agen WAJIB diperbaiki sebelum lanjut. Simpan hasil di `bimo/epXX/qa.md`, `bimo/epXX/uji_lucu.md`.

## 3. Suara (Google AI Studio lewat browser bawaan di laptop pemilik)
- `https://aistudio.google.com/generate-speech`, multi-speaker: Speaker 1 = Mako (Bimo), Speaker 2 = Cruz (Narator) atau Sami (Andi).
- Jangan klik Download. Pasang hook `AudioBufferSourceNode.prototype.start` (salin buffer ke `window.__all`, `disconnect()` → senyap),
  ambil buffer terbesar / gabung potongan, resample 24k→16k, WAV PCM16 base64 di `window.__vo`, baca per 250.000 karakter, gabung dengan `/home/claude/bin/joinvo.py`
  (atau salin ulang skrip dari catatan; regex `"([A-Za-z0-9+/=]+)"`).
- Laptop pemilik biasanya mati setelah 18.00 → **rekam suara stok 3–5 episode sekaligus** saat laptop menyala; simpan di `bimo/epXX/` (bimo.wav, narator.wav + segmen di audio.json).
- Tanpa stok suara dan laptop tidak terjangkau → jangan posting video bisu; kirim email ke pemilik.

## 4. Visual & render
- Salin `bimo/tools/ep01_gajian.py` → `epXX_<slug>.py`; aset baru masuk `bimo_art.py` (gaya sama). Mesin dasar `tools/cerita.py` (person: moods normal/happy/angry/sad/despair/blank/shock).
- Render still di 10–12 titik (`--still T f.png`), LIHAT semua, perbaiki tumpang-tindih (notifikasi menutupi wajah, judul menabrak objek), baru render penuh.
- `--audio` → audio.json; tambah `duck`; `python3 bimo/tools/mix_ep.py audio.json <dir suara> musik.wav mix.wav` (musik: `SEED=… BPM=… tools/make_music.py`);
  mux + `loudnorm=I=-14:TP=-1.5`. Foley asli dari `theunanswered/sfx_lib` (koin, puing_jatuh, angin_melolong, keramaian, dll) + SFX komedi `tools/sfx.py`
  (pop, ding, boing, whoosh, krik, tss, sadtrombone, roket). Kredit CC-BY dari `sfx_lib.credits()` masuk deskripsi YouTube.

## 5. Posting (sama seperti barangworthit harian)
- Video di-push ke `bimo/videos/YYYY-MM-DD/` → URL GitHub Pages.
- TikTok: Buffer channel **6b2788b701be4a856c83c738** (tiktokaffiliate7189) — JANGAN channel The Unanswered.
- Instagram: Windsor `instagram` akun **17841460972075046**; lalu komentar pertama pancingan.
- YouTube: Windsor `youtube` akun **233293** (batas 1 upload/hari untuk seluruh tim Windsor, reset ±15.00 WIB) → kalau penuh, antre di `bimo/youtube_tertunda.md`.
- Threads: bila konektor Threads tersedia, posting gambar still paling lucu + caption, lalu balas dengan link/ajakan nonton.
- Jam tayang: 18.30 dan 20.30 WIB. Maksimal 2 video/hari.

## 6. Pertumbuhan — tanpa bot, beli follower, atau engagement palsu
1. Hook ≤ 3 dtk, teks hook tampil sejak frame pertama.
2. Ganti visual tiap 2–3 dtk; punchline paling kuat di 60–80% durasi; ending loop.
3. Kartu "TAG TEMEN KAMU yang …" di akhir (ajakan share/DM = sinyal terkuat).
4. Judul & caption memuat kata kunci yang dicari ("gajian", "tanggal tua", "anak kos").
5. Seri berulang: penonton menunggu "Bimo episode berikutnya" → sebut nomor episode.
6. Laporan Senin oleh Analis Data: episode/topik/jam terbaik → minggu depan perbanyak pola menang.
