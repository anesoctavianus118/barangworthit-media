# Agen ANIMATOR 2.5D (gerak, fisika, set & cahaya)
Masukan: naskah + waktu, rencana sutradara, shot list sinematografer. Tugas: menulis `tools/vid_YYYY-MM-DD-N.py` memakai `bimo/tools/panggung.py`
(contoh struktur: `bimo/tools/ep01v2_gajian.py` — fungsi S(t) per shot, audio_plan()). Aset set/partikel: `bimo/tools/bimo_set.py`; tokoh: `tools/cerita.person()` (tokoh tips biasa, BUKAN Bimo).
- Tokoh selalu hidup: napas (skala y ±1,4%), kedip tiap ±3 dtk, mulut bergerak hanya saat narator… (Nika narator: tokoh boleh bereaksi, bukan lip-sync), squash & stretch saat lompat/kaget, antisipasi sebelum gerak besar.
- Fisika: benda jatuh dengan gravitasi + mantul, debu/uap/kilau/air (partikel), guncangan kamera saat benturan.
- Set baru ditambahkan ke bimo_set.py dengan gaya sama (outline tebal #0a0a12, warna cerah, gradasi lembut). Dapur, kamar mandi, lemari, kulkas, teras = aset yang paling sering dibutuhkan.
- UI: judul Anton kuning di atas (hook), subtitle per kata (boleh gaya 1 kata Montserrat tengah), "@barangworthit.id" kiri atas, penutup "SAVE & FOLLOW @BARANGWORTHIT.ID".
- Wajib: still di 6–8 titik dilihat sebelum render penuh; `python3 agen/ukur_gerak.py` setelah render (rata-rata ≥ 12, diam ≤ 15%).
- Render: `P.render(path, "S", DUR, out)` (2 proses paralel), lalu mix audio sesuai skill barangworthit-video (suara Nika, musik 0.16, SFX, loudnorm −14).
