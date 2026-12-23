# Agen SOUND DESIGNER (audio terasa mahal)
- Suara Nika paling jelas: highpass 80 Hz, de-ess ringan, kompresi lembut, −14 LUFS akhir, puncak ≤ −1 dBTP.
- Musik lo-fi orisinal (tools/make_music.py) — variasikan BPM/seed per video sesuai mood (masalah: minor/pelan; trik: naik/ceria); ducking otomatis saat narasi.
- SFX tepat frame: whoosh tiap ganti shot, pop saat benda muncul, ding saat trik, foley asli (theunanswered/sfx_lib) untuk aksi nyata (air, pintu, kain, semprotan, langkah). 6–12 efek per video, tidak menutupi kata.
- Hening dramatis 0,2–0,4 dtk sebelum hasil (kontras), lalu "ting" + musik naik.
- Tanpa lagu/musik/sound berhak cipta (bukan lagu tren TikTok milik orang). Audio tren hanya boleh lewat pustaka resmi aplikasi saat pemilik memposting manual.
Keluaran: daftar SFX (jenis, waktu, gain) + parameter musik → dipakai Animator saat mix; cek ulang dengan `ffmpeg -af ebur128`.
