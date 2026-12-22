// Tangkap suara TTS Google AI Studio tanpa bunyi & tanpa Download (dipakai lewat javascript_tool browser bawaan).
// LANGKAH 1 — jalankan SEBELUM klik Run (ctrl+Return di kotak teks):
(() => {
  window.__all = [];
  if (!window.__hooked) {
    const orig = AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start = function (...a) {
      try { if (this.buffer) window.__all.push(this.buffer); } catch (e) {}
      try { this.disconnect(); } catch (e) {}          // senyap di speaker laptop pemilik
      return orig.apply(this, a);
    };
    window.__hooked = true;
  }
  return "hook siap";
})();

// LANGKAH 2 — setelah generate selesai (jumlah buffer berhenti bertambah), bangun WAV 16 kHz base64 di window.__vo:
(() => {
  const bufs = window.__all;
  if (!bufs.length) return "belum ada audio";
  const big = bufs.reduce((m, b) => (b.duration > m.duration ? b : m), bufs[0]);
  // Satu buffer utuh (mis. 20 dtk) → pakai itu. Kalau hanya potongan streaming (< 1.5 dtk) → sambung semuanya.
  const parts = big.duration > 1.5 ? [big] : bufs.filter(b => b.duration < 1.5);
  const sr0 = parts[0].sampleRate, sr = 16000;
  let n0 = parts.reduce((s, b) => s + b.length, 0), src = new Float32Array(n0), o = 0;
  for (const b of parts) { src.set(b.getChannelData(0), o); o += b.length; }
  const n = Math.floor(n0 * sr / sr0), pcm = new Int16Array(n);
  for (let i = 0; i < n; i++) {                       // resample linear
    const x = i * sr0 / sr, j = Math.floor(x), f = x - j;
    const v = (src[j] || 0) * (1 - f) + (src[j + 1] || 0) * f;
    pcm[i] = Math.max(-1, Math.min(1, v)) * 32767;
  }
  const hdr = new DataView(new ArrayBuffer(44)), w = (p, s) => [...s].forEach((c, k) => hdr.setUint8(p + k, c.charCodeAt(0)));
  w(0, "RIFF"); hdr.setUint32(4, 36 + n * 2, true); w(8, "WAVEfmt "); hdr.setUint32(16, 16, true); hdr.setUint16(20, 1, true);
  hdr.setUint16(22, 1, true); hdr.setUint32(24, sr, true); hdr.setUint32(28, sr * 2, true); hdr.setUint16(32, 2, true);
  hdr.setUint16(34, 16, true); w(36, "data"); hdr.setUint32(40, n * 2, true);
  const bytes = new Uint8Array(44 + n * 2); bytes.set(new Uint8Array(hdr.buffer), 0); bytes.set(new Uint8Array(pcm.buffer), 44);
  let s = ""; for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  window.__vo = btoa(s);
  return { detik: (n / sr).toFixed(2), panjang_b64: window.__vo.length };
})();

// LANGKAH 3 — ambil bertahap (alat browser memotong hasil > ±262 rb karakter):
//   JSON.stringify(window.__vo.slice(0, 250000))   lalu 250000..500000, dst.
// Hasil besar otomatis tersimpan di /tmp/claude-tool-results/*.txt → gabung:
//   python3 bimo/tools/joinvo.py out.wav file1.txt file2.txt ...
