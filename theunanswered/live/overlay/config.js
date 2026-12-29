// ===== PENGATURAN LIVE SANG PENJAGA — boleh diubah pakai Notepad, simpan, lalu refresh sumber di OBS =====
window.CFG = {
  TIKFINITY: "ws://127.0.0.1:21213/",
  SUARA_EFEK: 0.5,            // 0 = tanpa efek suara, 1 = penuh
  SAPA_JEDA_DETIK: 3,         // jeda antar sapaan komentar
  SAPA_ULANG_MENIT: 5,        // orang yang sama disapa lagi setelah ... menit
  JUALAN_AKTIF: false,        // true = tampilkan penawaran etalase
  JUALAN_TIAP_MENIT: 10,
  JUALAN_LAMA_DETIK: 20,
  PRODUK: [
    ["🔦","AOKI Senter Kepala","Tangan bebas, jalan tetap terang."],
    ["💡","Lampu Sensor Gerak","Lorong gelap di rumah? Menyala saat ada gerakan."],
    ["🏮","HINAR Lampu Dinding","Buat sudut kamar yang terlalu gelap."],
    ["🍘","Basreng","Teman begadang dengar cerita misteri."],
    ["🌶️","Makaroni","Camilan nemenin malam panjang."],
    ["🍟","Usus Krispi","Kriuk di tengah suasana sunyi."]
  ],
  // animasi: api, hati, es, parfum, corgi, mawar, donat, topi, uang, portal, semesta
  // kiri = potongan nama gift dari TikTok (huruf kecil), dicek dari atas ke bawah
  GIFT: [
    ["tiktok universe","semesta"],["universe","semesta"],["semesta","semesta"],["singa","semesta"],["lion","semesta"],
    ["galaxy","portal"],["galaksi","portal"],["whale","portal"],["paus","portal"],
    ["money gun","uang"],["pistol uang","uang"],
    ["hat and mustache","topi"],["topi","topi"],["cap","topi"],
    ["doughnut","donat"],["donut","donat"],["donat","donat"],
    ["perfume","parfum"],["parfum","parfum"],["corgi","corgi"],
    ["ice cream","es"],["es krim","es"],
    ["rose","mawar"],["mawar","mawar"],
    ["finger heart","hati"],["heart","hati"],["hati","hati"],["gg","hati"],
    ["tiktok","api"]
  ],
  // gift yang tidak ada di daftar: dipilih dari jumlah koin
  KOIN: [[10000,"semesta"],[1000,"portal"],[500,"uang"],[99,"topi"],[30,"donat"],[5,"mawar"],[0,"api"]],
  MENU: [["🌹","Mawar","1 fakta"],["🍩","Donat","cerita"],["🎩","Topi","horor + namamu"],["💸","Money Gun","ditelan bumi"],["🐋","Paus / Galaxy","Arsip Rahasia"],["🦁","Singa","langit terbelah"],["✨","Parfum, Es, Corgi","kejutan"]],
  // "|" = ganti halaman teks. {nama} = nama pengirim.
  CERITA: {
    mawar: [
      "Mary Celeste ditemukan terapung tahun 1872. Kapalnya utuh, sepuluh orang di dalamnya tidak ada.",
      "Sinyal Wow! tahun 1977 terdengar sekitar 72 detik. Sesudah itu tidak pernah terdengar lagi.",
      "Tahun 1945, lima pesawat hilang saat latihan. Pesawat yang mencari mereka ikut hilang.",
      "Pesan terakhir pesawat Star Dust hanya satu kata: STENDEC. Artinya masih diperdebatkan.",
      "Ledakan Tunguska 1908 meratakan hutan luas di Siberia. Kawahnya tidak ditemukan.",
      "Sembilan pendaki Dyatlov merobek tenda dari dalam, lalu lari ke salju tanpa sepatu.",
      "Koloni Roanoke lenyap. Yang tersisa hanya ukiran satu kata: CROATOAN.",
      "Benteng Pendem di Ngawi sengaja dibangun lebih rendah dari tanah di sekitarnya.",
      "Menurut cerita warga Alas Purwo: kalau namamu dipanggil di hutan, jangan menoleh.",
      "Lawang Sewu dulu kantor kereta api Belanda. Ruang bawah tanahnya pernah jadi penjara.",
      "Pendaki Lawu bercerita tentang riuh pasar di hutan sunyi. Mereka menyebutnya Pasar Setan."
    ],
    donat: [
      "26 Desember 1900. Kapal Hesperus tiba di mercusuar Flannan.|Gerbang tertutup. Jam berhenti. Satu mantel tertinggal.|Tiga penjaganya tidak pernah ditemukan. Menurutmu, siapa yang keluar tanpa mantel?",
      "Kamar 308, Pelabuhan Ratu. Nuansanya hijau.|Ada lemari kaca berisi gaun dan kebaya.|Warga percaya kamar itu milik Ratu Laut Selatan. Kamu masuk, atau kabur?",
      "Pendaki Lawu punya kebiasaan kalau mendengar suara pasar di hutan.|Ambil selembar daun, lalu lempar koin. Seolah kamu membeli sesuatu.|Konon, itu supaya kamu tidak tersesat.",
      "Pontianak, 1771. Menurut legenda, rombongan sultan diganggu kuntilanak.|Mereka mengusirnya dengan tembakan meriam.|Sejarawan punya versi lain: hantu itu julukan untuk perompak sungai.",
      "Star Dust jatuh di Andes tahun 1947. Bangkainya tidak ditemukan.|Lima puluh satu tahun kemudian, gletser memuntahkan mesinnya.|Es menyimpannya selama itu."
    ],
    topi: [
      "Malam ini, {nama} pulang lewat lorong yang sama.|Lampunya mati satu per satu, tepat di belakangnya.|Dia sampai di rumah. Ibunya bertanya: \"Temanmu kok tidak diajak masuk?\"",
      "{nama} menerima foto dari nomor tak dikenal.|Foto dirinya sedang tidur. Diambil dari atas lemari.|Padahal lemari itu baru datang besok pagi.",
      "Jam dua pagi, {nama} mendengar pintu diketuk tiga kali.|Dia mengintip. Kosong.|Lalu terdengar ketukan keempat. Kali ini dari dalam kamar.",
      "{nama} menemukan buku tamu tua di penginapan.|Namanya sudah tertulis di halaman terakhir. Tahun 1962.|Tulisannya sama persis dengan tulisan tangannya.",
      "{nama} bercermin sebelum tidur, lalu tersenyum.|Bayangannya ikut tersenyum.|Terlambat satu detik."
    ],
    uang: [
      "Bumi di sini lapar, {nama}.|Aku pernah turun sekali. Di bawah sana ada pintu, dan ada yang mengetuk dari sisi lain.|Terima kasih. Kali ini aku diizinkan naik.",
      "Uangmu jatuh ke tanah, {nama}. Tanahnya menelan semuanya.|Aku ikut turun untuk mengambilnya.|Yang di bawah minta kusampaikan satu pesan: dia sudah tahu namamu."
    ],
    portal: [
      "ARSIP RAHASIA · PENDAKIAN 1959|Sembilan pendaki berkemah di lereng Ural. Malam itu mereka merobek tenda dari dalam.|Mereka lari ke suhu sekitar minus 30 derajat. Banyak yang tanpa sepatu.|Empat orang terakhir baru ditemukan sekitar dua bulan kemudian, di jurang bersalju.|Penyidik hanya menulis: kekuatan alam yang tak tertahankan.|{nama}, namamu kucatat di buku arsip.",
      "ARSIP RAHASIA · SINYAL 1977|15 Agustus 1977. Teleskop Big Ear menangkap sinyal 30 kali lebih kuat dari derau langit.|Teleskop itu punya dua corong. Sinyalnya seharusnya terekam dua kali.|Yang kedua tidak pernah ada.|Astronom Jerry Ehman melingkari kodenya, lalu menulis satu kata: Wow!|{nama}, namamu kucatat di buku arsip.",
      "ARSIP RAHASIA · ROANOKE|Tahun 1587, sekitar 115 orang menetap di Pulau Roanoke.|Pemimpinnya, John White, pulang ke Inggris mencari bantuan. Dia baru kembali tiga tahun kemudian.|Tidak ada seorang pun. Cucunya, Virginia Dare, ikut hilang.|Hanya ada satu kata terukir: CROATOAN.|{nama}, namamu kucatat di buku arsip."
    ],
    api: ["Terima kasih, {nama}. Apiku berubah warna."],
    hati: ["{nama}, lentera ini membalas."],
    es: ["Dingin sekali… terima kasih, {nama}."],
    parfum: ["Wanginya mengusir yang mengintip tadi, {nama}."],
    corgi: ["Dia hanya datang kalau dipanggil {nama}."]
  },
  FIKSI: ["topi","uang"],
  NAMA_TERLARANG: ["anjing","anjg","bangsat","babi","kontol","memek","ngentot","jancok","goblok","tolol","pepek","fuck","bitch","nigg","porn","bokep","slot","judi","gacor"]
};
