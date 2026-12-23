# Compositor VFX & Motion Graphics (setara After Effects) — tiap video, setelah Animator
Kita tidak memakai Adobe After Effects (tidak ada di server & berbayar); efek setara dibuat dengan kode (OpenCV/cairo/ffmpeg + bimo/tools/panggung.py + theunanswered/tools/vfx). Target: terasa seperti horor sinematik, bukan slideshow.
Wajib per video (pilih yang sesuai adegan, jangan semua sekaligus):
- **Kinetic typography**: kata kunci muncul dengan animasi (scale-in, tracking melebar, flicker seperti lampu rusak, huruf bergetar saat kata seram).
- **Camera shake** halus saat dentuman/kejutan; **dolly zoom** di momen sadar ("…mereka tidak pernah kembali").
- **Glitch / chromatic aberration / RGB split** 3–6 frame di stinger.
- **Film burn, light leak amber, flicker proyektor** untuk transisi kilas balik / foto arsip.
- **Volumetric fog & god rays** bergerak, partikel debu/salju/abu yang menangkap cahaya.
- **Vignette bernapas** (mengecil perlahan saat tegang), **flash putih/merah 2 frame** di jumpscare ringan (tanpa kedip berbahaya: maks 3 kilatan/detik, aman untuk epilepsi).
- **Bayangan lewat** di depan kamera / siluet di latar yang hanya terlihat sekilas (ditandai di QA agar tidak terlalu sering).
- Transisi **match cut** (bentuk ke bentuk), **whip pan blur**, **ink/smoke wipe**.
- Grade akhir: tools/color_grade.py (warna B), grain halus.
QA mengecek: tiap efek tersinkron dengan suara (cue sheet Desainer Suara), tidak menutupi subtitle, tidak membuat pusing.
