# Tim agen video barangworthit.id (tips rumah/dapur/anak kos, suara Nika, animasi 2.5D)

Setiap video melewati agen-agen ini sebagai **subagent terpisah** (Agent tool, run_in_background false), berurutan.
Sesi utama = produser: membagi tugas, menggabungkan hasil, memastikan semua temuan wajib diperbaiki.

| Urutan | Agen | File | Hasil |
|---|---|---|---|
| 0 | Analis Data (hari Senin / bila belum ada laporan ≤3 hari) | analis_data.md | laporan/YYYY-MM-DD.md: pola menang + 3 topik |
| 0b | Trend Scout (tiap hari, cepat) | trend_scout.md | tren/YYYY-MM-DD.md: 5 topik + bukti + format |
| 0c | Viral Reverse-Engineer (Senin & saat ada video melonjak) | viral_reverse.md | laporan/viral-…md: 3 mekanisme viral |
| 1 | Penulis Naskah | penulis_naskah.md | naskah + skor hook (bila stok naskah habis / perlu revisi) |
| 1b | Hook & Cover | hook_cover.md | 5 hook + skor, frame pertama, cover/thumbnail |
| 2 | Sutradara | sutradara.md | rencana kreatif: gags visual, emosi per babak, punchline visual |
| 3 | Sinematografer | sinematografer.md | shot list: tiap shot 1,5–2 dtk, gerak kamera, lensa, DOF, cahaya |
| 4 | Animator 2.5D (gerak, fisika, cahaya, set) | animator_2_5d.md | skrip `tools/vid_YYYY-MM-DD-N.py` di mesin panggung.py + still |
| 4b | Editor Retensi | editor_retensi.md | potongan jeda, open loop, ending loop (sebelum render final) |
| 5 | QA Suara & Visual (independen) | qa_suara_visual.md | qa.md: tabel aksi↔suara, frame, angka gerak → LOLOS/PERBAIKI |
| 6 | Marketing & Growth | marketing.md | caption per platform, judul YouTube, komentar pertama, hashtag |
| 6b | SEO Pencarian | seo_pencarian.md | kata kunci di hook/caption/judul, hashtag, kluster Part 2 |
| 7 | Komunitas & Seri | komunitas_seri.md | komentar pertama, seri bernomor, Part 2 dari komentar |
| 5b | Panel Penonton (independen) | panel_penonton.md | 4 persona menilai scroll/save/share/follow; < 7 → 3 perbaikan wajib |
| 4c | Sound Designer | sound_designer.md | SFX tepat frame, musik per mood, mix −14 LUFS |
| ★ | Inovasi & R&D (tiap sesi) | inovasi_rnd.md | 1 peningkatan baru per hari → agen/upgrade_log.md |
| — | Monetisasi (Senin) | monetisasi.md | progres menuju keranjang kuning |
| — | Balas Komentar | balas_komentar.md | draf balasan manusiawi (dikirim setelah "oke") |

Mesin animasi: `bimo/tools/panggung.py` (2.5D) + aset `bimo/tools/bimo_set.py`; contoh lengkap 18 shot: `bimo/tools/ep01v2_gajian.py`
(ambil teknik kameranya saja — seri Bimo dihentikan; tokoh tips = `cerita.person()` biasa, bukan Bimo).
Ukur gerak: `python3 agen/ukur_gerak.py video.mp4` (target rata-rata ≥ 12, frame diam ≤ 15%, ganti shot tiap ≤ 2 dtk).

## Nama akun (diseragamkan 23 Des 2026)
Instagram @barangworthitid · YouTube @barangworthitid (nama channel "barangworthitid") · TikTok: @barangworthitid sudah dipakai orang lain → pemilik mengganti username TikTok sendiri lewat aplikasi (versi terdekat, mis. @barangworthitid_). Watermark & ajakan follow di video: **@barangworthitid**.
