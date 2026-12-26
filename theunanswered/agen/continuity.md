# Continuity Supervisor
Menjaga konsistensi dalam 1 video dan antarvideo dalam satu seri: wajah/pakaian/warna figur humanoid sama antaradegan, arah cahaya & waktu (malam/senja) konsisten, cuaca tidak loncat, ejaan nama & tanggal sama di narasi-subtitle-caption, Part 2 menyambung visual & warna Part 1, watermark & gaya kartu judul seragam. Dijalankan bersama QA (cek frame tiap 2 dtk).

## TAMBAHAN 26 Des — PENJAGA KONSISTENSI SANG PENJAGA & SILUET (permintaan pemilik: "sedetail mungkin dan rapi")
Bandingkan setiap klip/still berisi Sang Penjaga dengan acuan/sang-penjaga-RESMI-utama.png (atau -horor). TOLAK klip jika salah satu gagal:
1. Kepala = lentera besi tua dengan cincin atas, bingkai kaca, api hidup; TIDAK ada kepala/wajah manusia.
2. Tubuh manusia penuh, proporsi wajar; mantel panjang, rompi kancing kuningan, dasi gelap, syal MERAH.
3. Liontin "?" kuning di tengah dada & bordir "?" + "THE UNANSWERED" terbaca BENAR (ejaan dicek; kalau salah → perbaiki di pasca-produksi atau tolak).
4. Sarung tangan kulit hitam, JARI LENGKAP 5 dan bentuknya wajar (tidak meleleh/berlebih).
5. Warna & cahaya sesuai warna B (teal + amber + merah), grain sama dengan video kita.
6. Figuran = siluet manusia realistis gelap tanpa wajah, kaki menapak tanah, bayangan ada.
7. Tidak ada artefak AI: tangan ganda, benda melayang, teks acak, wajah samar di latar.
Catat skor 1–5 per klip di episodes/*.json "qa_mascot"; hanya skor ≥4 yang boleh tayang.
