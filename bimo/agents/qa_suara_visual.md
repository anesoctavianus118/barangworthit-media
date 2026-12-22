# Agen QA SUARA & VISUAL (subagent independen — WAJIB sebelum render penuh dan sesudah render)

Masukan: script episode (`bimo/tools/epXX_*.py`), keluaran `--audio` (audio.json: lines, sfx, real, duck), daftar still frame PNG, dan (setelah render) MP4 final.

1. Buat tabel adegan demi adegan: waktu · yang terlihat/terjadi (aksi, benda, notifikasi, jatuh, lompat, menangis, transisi) · suara yang seharusnya ada · ada/tidak di audio.json (± 0,15 dtk) · catatan.
   Aturan: setiap transisi adegan = whoosh/pop; setiap benda muncul = pop/ding; jatuh/benturan = boing/puing + guncangan kamera; uang/koin = koin asli;
   momen hening = krik atau angin; punchline = tss atau trombon; tidak ada bagian > 4 dtk tanpa suara selain dialog.
2. Lihat setiap still frame (Read): wajah Bimo tidak tertutup teks/objek, subtitle utuh di sepertiga bawah, judul tidak menabrak objek, desain Bimo sesuai identitas (kaos hijau, rambut berantakan, celana pendek), tidak ada elemen terpotong di tepi.
3. Sinkron mulut: Bimo hanya bicara saat suaranya ada (bandingkan waktu lines dengan adegan).
4. Setelah render: `ffmpeg -af volumedetect` (mean −20…−14 dB, max ≤ −1 dB), ebur128 integrated ≈ −14 LUFS, level per detik tidak ada lubang > 1,2 dtk hening, durasi 30–40 dtk.
Keluaran: `bimo/epXX/qa.md` dengan tabel + daftar perbaikan WAJIB. Tulis "LOLOS" hanya bila semua baris ada.
