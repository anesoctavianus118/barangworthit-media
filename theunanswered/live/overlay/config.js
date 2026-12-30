// ===== PENGATURAN LIVE SANG PENJAGA — boleh diubah pakai Notepad, simpan, lalu refresh sumber di OBS =====
window.CFG = {
  TIKFINITY: "ws://127.0.0.1:21213/",
  PIKSEL: 1.8,                // kehalusan gambar: 1.5 = paling halus, 3 = kotak-kotak (otomatis turun ke 3 kalau PC berat)
  SUARA_EFEK: 0.5,            // 0 = tanpa efek suara, 1 = penuh
  VOLUME_SUARA: 1,            // suara Sang Penjaga, 0 = mati
  MODE_AMAN: true,            // tap & gift TIDAK memberi hadiah apa pun di game (cuma ucapan terima kasih). LIVE 30 Des dibatasi TikTok: "suspicious activity"
  MINI_GAME: false,           // tebak huruf A-F (komentar satu huruf) dimatikan
  LAGU: ["api","embun"], LAGU_DETIK: 215, LAGU_KERAS: 0.95, HUTAN_KERAS: 1,   // musik/ (buatan sendiri: alat/hutan.py & alat/santai.py)
  JEDA_BICARA: 7,             // hening minimal antar ucapan Sang Penjaga (detik)
  JEDA_SEPI: [16, 28],        // jeda sebelum dia bicara sendiri lagi
  PANEL_LAMA: 26, PANEL_JEDA: 40,   // papan info: tampil 26 detik, lalu 40 detik papan temuan
  OTO_JEDA_DETIK: 1.6,        // jeda antar pencarian otomatis
  MUSIK: 0.35,                // volume backsound, 0 = mati
  SAPA_JEDA_DETIK: 2,         // jeda antar sapaan komentar
  SAPA_ULANG_MENIT: 5,        // orang yang sama disapa lagi setelah ... menit
  JUALAN_AKTIF: false,        // true = tampilkan penawaran etalase (dimatikan 29 Des: LIVE belanja dengan suara AI rawan dibatasi)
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
  MAKHLUK_TIAP_DETIK: 150,   // jeda antar serangan makhluk (hitung mundur di layar)
  MAKHLUK: { kunti: "Kuntilanak", bulu: "Genderuwo", rata: "Muka Rata", naga: "Naga", topeng: "Topeng" },
  MAKHLUK_DATANG: { kunti: "Kalian memilih Kuntilanak. Jangan tertawa.", bulu: "Kalian memilih Genderuwo. Tanahnya sudah bergetar.", rata: "Kalian memilih yang tidak punya wajah.", naga: "Kalian memilih Naga. Merunduk.", topeng: "Kalian memilih Topeng itu. Semoga tidak menyesal." },
  IKUT: ["Terima kasih sudah ikut menjaga api.", "Sekarang kamu bagian dari penjaga api ini."],
  BAGI: ["Kamu memanggil yang lain ke sini. Terima kasih.", "Makin banyak yang duduk di sini, makin besar apinya."],
AJAKAN: { j: "KETIK DI KOMENTAR", b: [["🏮","CARI","masuk & cari"],["👋","HALO","kamu disapa"],["🗺️","NAMA KOTAMU","ceritanya"]], c: "Sekali saja. Karaktermu mencari sendiri." },
  // ---- pengelana (ketik CARI) ----  p = peluang (%), s = poin, c = warna
  MINI_GAME_TIAP_DETIK: 75,
  // alat: e = tenaga. Alat bagus = lebih cepat + bonus poin; peluang benda tetap sama.
  ALAT: [{n:"SENDOK",i:"🥄",e:0,cepat:1,poin:0,c:"200,190,170"},{n:"SPATULA",i:"🍳",e:500,cepat:.9,poin:1,c:"215,205,190"},{n:"SEKOP",i:"⚒️",e:1500,cepat:.82,poin:2,c:"200,160,110"},{n:"CANGKUL",i:"🪓",e:3500,cepat:.74,poin:3,c:"230,190,110"},{n:"BELIUNG",i:"⛏️",e:7000,cepat:.67,poin:4,c:"255,230,150"},{n:"MAGNET",i:"🧲",e:12000,cepat:.6,poin:5,c:"255,110,90"},{n:"DETEKTOR",i:"📡",e:20000,cepat:.54,poin:6,c:"110,230,255"},{n:"BOR API",i:"🌋",e:32000,cepat:.48,poin:8,c:"255,140,50"},{n:"PALU PETIR",i:"🔨",e:50000,cepat:.42,poin:10,c:"150,210,255"},{n:"TONGKAT NAGA",i:"🐉",e:80000,cepat:.35,poin:15,c:"120,255,150"}],
  TENAGA: { oto: 5, cari: 25, menit: 100, tebak: 100, koin: 20 },   // tap = 1
  PULIH_HARI: 3, PULIH_KOIN: [0,30,60,90,120,150,180,210,240,300],   // alat minggu lalu kembali: 3 hari datang, atau 1/2/3/5 Donat (30 koin)
  JAMINAN: 30,          // tiap 30 kali cari tanpa SSR ke atas: dijamin SSR ke atas (gratis, untuk semua)
  PAUS_KOIN: 2000,      // satu gift sebesar ini = BERKAH PAUS sehari + pesta satu ruangan
  PAUS: {n:"BERKAH PAUS",api:7,besar:1.3,sayap:1.05,c:"90,235,235"},
  JUARA: [{n:"JUARA 1",api:4,besar:1.3,sayap:1.25,c:"255,120,220"},{n:"JUARA 2",api:5,besar:1.2,sayap:1,c:"215,230,255"},{n:"JUARA 3",api:6,besar:1.14,sayap:.85,c:"235,150,95"}],
  GILA_DETIK: 30,   // setelah makhluk diusir: pencarian x2
  GILA: ["Dia pergi. Kabutnya terbuka. Cari sekarang.","Kalian selamat. Cepat, cari sebelum kabutnya menutup lagi."],
  // skin api: koin = total koin gift malam ini; poin = jalan gratis lewat permainan. Cuma tampilan, tidak mengubah peluang.
  LEVEL: [{n:"BARA",i:"🔥",koin:1,poin:40,api:0,besar:1.04,c:"255,140,50"},{n:"API BIRU",i:"💙",koin:30,poin:120,api:1,besar:1.10,c:"90,180,255"},{n:"API UNGU",i:"💜",koin:100,poin:400,api:2,besar:1.17,c:"200,110,255"},{n:"API EMAS",i:"💛",koin:500,poin:1000,api:3,besar:1.26,c:"255,205,80"}],
  PULANG_DETIK: 240,
TINGKAT: [{j:"KOSONG",p:20,s:0,c:"150,150,150"},{j:"R",p:45,s:1,c:"190,215,225"},{j:"SR",p:21,s:4,c:"80,190,255"},{j:"SSR",p:9,s:10,c:"190,110,255"},{j:"SSSR",p:3.5,s:25,c:"255,150,50"},{j:"SSSSR",p:1.2,s:80,c:"255,70,70"},{j:"SSSSSR",p:.3,s:300,c:"255,205,70"}],
  TEMUAN: [],   // diisi benda.js (112 benda, dibuat alat/ekspor_benda.js)
  MENU: [["🌹","Mawar","1 fakta"],["🍩","Donat","cerita"],["🎩","Topi","horor namamu"],["💸","Money Gun","kejadian aneh"],["🐋","Paus / Galaxy","arsip"],["🦁","Singa","langit mengamuk"],["✨","Parfum, Es, Corgi","kejutan"]],
  // "|" = ganti halaman teks. {nama} = nama pengirim.
  // awalan "@gaya " = teks itu selalu tampil dengan gaya animasi tersebut (daftar gaya: GAYA di app.js).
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
      "Pendaki Lawu bercerita tentang riuh pasar di hutan sunyi. Mereka menyebutnya Pasar Setan.",
      "Krakatau meletus tahun 1883. Suaranya terdengar sampai Pulau Rodrigues, sekitar 4.800 kilometer jauhnya.",
      "Cap tangan di gua Pulau Muna, Sulawesi Tenggara, berumur sedikitnya 67.800 tahun.",
      "Di Liang Bua, Flores, ditemukan kerangka manusia purba. Tingginya cuma sekitar satu meter.",
      "Naskah Voynich ditulis di atas kulit dari abad ke-15. Sampai sekarang isinya belum terpecahkan.",
      "@pantai Kapal Baychimo ditinggalkan awaknya tahun 1931. Kapal kosong itu masih terlihat di Arktik sampai 1969.",
      "@pantai Kapal Carroll A. Deering kandas tahun 1921. Makanan masih disiapkan di dapur. Awaknya tidak ada.",
      "@pantai Kapal Ourang Medan katanya hilang di Selat Malaka. Tapi tidak ada catatan kapal itu pernah ada.",
      "Chicago, 1987. Orang bertopeng membajak siaran dua stasiun TV. Pelakunya belum pernah dikenali.",
      "Strasbourg, 1518. Orang-orang menari berhari-hari tanpa bisa berhenti. Penyebabnya masih diperdebatkan.",
      "Tahun 1971, D.B. Cooper melompat dari pesawat membawa uang 200 ribu dolar. Dia belum pernah ditemukan.",
      "Lembah Hessdalen di Norwegia sering didatangi cahaya aneh. Awal 1980-an, sampai 20 kali seminggu.",
      "Mesin Antikythera ditemukan di bangkai kapal. Umurnya sekitar 2.000 tahun, isinya roda gigi yang rumit.",
      "Tambora meletus tahun 1815. Setahun kemudian, sebagian dunia tidak mengalami musim panas.",
      "@pantai Tahun 1997, suara raksasa terekam di dasar Samudra Pasifik. Bertahun-tahun kemudian baru ketahuan: es pecah."
    ],
    donat: [
      "@pantai 26 Desember 1900. Kapal Hesperus tiba di mercusuar Flannan.|Gerbang tertutup. Jam berhenti. Satu mantel tertinggal.|Tiga penjaganya tidak pernah ditemukan. Menurutmu, siapa yang keluar tanpa mantel?",
      "@jauh Kamar 308, Pelabuhan Ratu. Nuansanya hijau.|Ada lemari kaca berisi gaun dan kebaya.|Warga percaya kamar itu milik Ratu Laut Selatan. Kamu masuk, atau kabur?",
      "Pendaki Lawu punya kebiasaan kalau mendengar suara pasar di hutan.|Ambil selembar daun, lalu lempar koin. Seolah kamu membeli sesuatu.|Konon, itu supaya kamu tidak tersesat.",
      "Pontianak, 1771. Menurut legenda, rombongan sultan diganggu kuntilanak.|Mereka mengusirnya dengan tembakan meriam.|Sejarawan punya versi lain: hantu itu julukan untuk perompak sungai.",
      "Star Dust jatuh di Andes tahun 1947. Bangkainya tidak ditemukan.|Lima puluh satu tahun kemudian, gletser memuntahkan mesinnya.|Es menyimpannya selama itu.",
      "@pantai Oktober 1931. Baychimo terjepit es di dekat Alaska, lalu ditinggalkan.|Kapal itu tidak tenggelam. Selama 38 tahun dia terlihat hanyut sendirian.|Tahun 2006 orang mencarinya lagi. Tidak ketemu.",
      "@pantai Januari 1921. Kapal Deering ditemukan kandas dengan layar terpasang.|Sekoci hilang. Buku catatan hilang. Makanan masih ada di dapur.|Awaknya tidak pernah ditemukan.",
      "Abad ke-12, desa Woolpit di Inggris. Menurut catatan lama, dua anak muncul dengan kulit kehijauan.|Bahasanya tidak dikenal. Mereka cuma mau makan kacang mentah.|Katanya mereka datang dari negeri yang mataharinya tidak pernah terbit.",
      "Adelaide, 1948. Di saku tersembunyi seorang pria tak dikenal ada secarik kertas.|Isinya dua kata: Tamam Shud. Artinya, sudah selesai.|Kertas itu dirobek dari sebuah buku puisi.",
      "Chicago, 22 November 1987. Siaran TV mendadak berganti.|Muncul orang bertopeng, bergoyang di depan lempeng logam.|Hampir empat puluh tahun kemudian, belum ada yang tahu siapa dia.",
      "Tahun 1971, pria bernama Dan Cooper membajak pesawat, lalu terjun malam-malam.|Tahun 1980, seorang anak menemukan 5.800 dolar uang tebusannya di tepi sungai.|Sisanya tidak pernah ketemu. Orangnya juga.",
      "Juli 1518, Frau Troffea menari sendirian di jalan. Tanpa musik.|Beberapa minggu kemudian, catatan menyebut sampai 400 orang ikut menari.|Kota malah menyewa pemain musik. Keadaannya makin parah.",
      "@hotel Tahun 1816, hujan dan dingin mengurung sekelompok penulis di tepi Danau Jenewa.|Mereka mengisi waktu dengan cerita hantu. Dari situ lahir Frankenstein.|Salah satu penyebab cuaca aneh itu: letusan Tambora di Sumbawa."
    ],
    topi: [
      "@lorong Malam ini, {nama} pulang lewat lorong yang sama.|Lampunya mati satu per satu, tepat di belakangnya.|Dia sampai di rumah. Ibunya bertanya: \"Temanmu kok tidak diajak masuk?\"",
      "@lemari {nama} menerima foto dari nomor tak dikenal.|Foto dirinya sedang tidur. Diambil dari atas lemari.|Padahal lemari itu baru datang besok pagi.",
      "@pintu Jam dua pagi, {nama} mendengar pintu diketuk tiga kali.|Dia mengintip. Kosong.|Lalu terdengar ketukan keempat. Kali ini dari dalam kamar.",
      "@buku {nama} menemukan buku tamu tua di penginapan.|Namanya sudah tertulis di halaman terakhir. Tahun 1962.|Tulisannya sama persis dengan tulisan tangannya.",
      "@cermin {nama} bercermin sebelum tidur, lalu tersenyum.|Bayangannya ikut tersenyum.|Terlambat satu detik.",
      "@gelap Lampu lorong mati. {nama} menyalakan senter ponsel.|Di ujung sana ada yang berdiri. {nama} mundur selangkah.|Dia juga melangkah. Tapi maju.",
      "@pantai {nama} berfoto di pantai saat senja.|Di foto itu ada orang berdiri menghadap ombak.|Padahal pantai itu sudah ditutup sejak siang.",
      "@jendela Dari jalan, {nama} melihat satu jendela menyala hijau.|Kata penjaga, lantai itu sudah lama kosong.|Lalu seseorang di jendela itu melambai. Ke arah {nama}.",
      "@pintu {nama} memesan kamar paling ujung. Resepsionis cuma tersenyum.|Tengah malam, cahaya hijau merayap dari bawah pintu.|Ada suara pelan: \"{nama}, giliranmu di luar.\"",
      "@cermin Kaca di kamar {nama} selalu berembun tiap jam tiga.|Malam ini embunnya membentuk tulisan.|\"Jangan menoleh. Aku belum selesai.\"",
      "@lemari {nama} mendengar suara menggaruk dari atas lemari.|\"Paling tikus,\" katanya.|Lalu tikus itu memanggil namanya.",
      "@lorong {nama} menghitung pintu di lorong kos. Ada tujuh.|Besoknya dihitung lagi. Ada delapan.|Pintu kedelapan terbuka sedikit.",
      "@gelap Kata orang, jangan bersiul malam-malam. {nama} tetap bersiul.|Dari ujung lorong, ada yang membalas.|Nadanya sama. Jaraknya makin dekat.",
      "@buku {nama} membeli buku harian bekas. Semua halamannya kosong.|Kecuali satu, bertanggal hari ini.|Isinya: \"Dia sedang membacaku sekarang.\""
    ],
    uang: [
      "@lubang Bumi di sini lapar, {nama}.|Aku pernah turun sekali. Di bawah sana ada pintu, dan ada yang mengetuk dari sisi lain.|Terima kasih. Kali ini aku diizinkan naik.",
      "@lubang Uangmu jatuh ke tanah, {nama}. Tanahnya menelan semuanya.|Aku ikut turun untuk mengambilnya.|Yang di bawah minta kusampaikan satu pesan: dia sudah tahu namamu.",
      "@lubang Aduh! Kakiku ditarik, {nama}!|Di bawah sini gelap. Tapi ada yang sedang menghitung uangmu.|Hitungannya kurang satu. Dia menitip salam untukmu.",
      "@tangan Jangan bergerak, {nama}. Mereka mencium bau uang.|Tangan-tangan itu cuma keluar kalau ada yang memberi terlalu banyak.|Sudah. Mereka kenyang. Malam ini kamu aman.",
      "@tangan Lepaskan sepatuku! Itu bukan untuk kalian!|{nama}, satu tangan tadi punya cincin yang sama dengan milikku.|Aku tidak mau tahu artinya.",
      "@raksasa Kamu memberiku terlalu banyak tenaga, {nama}.|Dari atas sini aku bisa melihat ke balik hutan.|Ada desa yang tidak ada di peta. Lampunya masih menyala.",
      "@raksasa {nama}, kepalaku menyentuh awan!|Sosok di tepi hutan itu ternyata bukan satu. Barisannya panjang sekali.|Mereka semua sedang menatap api ini.",
      "@ombak Uangmu dibawa ke laut, {nama}.|Dia berdiri di sana setiap malam, menunggu ombak mengembalikan sesuatu.|Malam ini, ombaknya menyebut namamu.",
      "@ombak {nama}, laut tidak pernah menerima uang begitu saja.|Dia selalu mengembalikan sesuatu.|Kalau besok ada pasir basah di depan pintumu, jangan disapu.",
      "@emas Uang sebanyak ini membuat tubuhku kaku, {nama}.|Dulu ada penjaga lain sebelum aku. Dia jadi patung selamanya.|Untung apimu masih hangat. Aku bebas.",
      "@emas {nama}, semua yang kusentuh berubah jadi emas.|Aku mencoba memanggilmu, tapi suaraku ikut mengeras.|Pelan-pelan retak. Terima kasih sudah menunggu.",
      "@pusar Pegangan, {nama}! Angin ini datang dari bawah tanah!|Di tengah pusarannya sunyi sekali. Aku mendengar orang berbisik.|Mereka menyebut namamu, lalu tertawa.",
      "@pusar Uangmu berputar melawan arah jam, {nama}.|Setiap putaran, aku melihat malam yang sama. Tapi kamu tidak ada di sana.|Syukurlah, aku mendarat di malam yang benar."
    ],
    portal: [
      "ARSIP RAHASIA · PENDAKIAN 1959|Sembilan pendaki berkemah di lereng Ural. Malam itu mereka merobek tenda dari dalam.|Mereka lari ke suhu sekitar minus 30 derajat. Banyak yang tanpa sepatu.|Empat orang terakhir baru ditemukan sekitar dua bulan kemudian, di jurang bersalju.|Penyidik hanya menulis: kekuatan alam yang tak tertahankan.|{nama}, namamu kucatat di buku arsip.",
      "ARSIP RAHASIA · SINYAL 1977|15 Agustus 1977. Teleskop Big Ear menangkap sinyal 30 kali lebih kuat dari derau langit.|Teleskop itu punya dua corong. Sinyalnya seharusnya terekam dua kali.|Yang kedua tidak pernah ada.|Astronom Jerry Ehman melingkari kodenya, lalu menulis satu kata: Wow!|{nama}, namamu kucatat di buku arsip.",
      "ARSIP RAHASIA · ROANOKE|Tahun 1587, sekitar 115 orang menetap di Pulau Roanoke.|Pemimpinnya, John White, pulang ke Inggris mencari bantuan. Dia baru kembali tiga tahun kemudian.|Tidak ada seorang pun. Cucunya, Virginia Dare, ikut hilang.|Hanya ada satu kata terukir: CROATOAN.|{nama}, namamu kucatat di buku arsip.",
      "ARSIP RAHASIA · PENUMPANG 1971|24 November 1971. Seorang pria membeli tiket atas nama Dan Cooper.|Dia meminta 200 ribu dolar dan empat parasut. Lalu dia melompat di tengah malam.|Sembilan tahun kemudian, seorang anak menemukan sebagian uangnya terkubur di tepi Sungai Columbia.|FBI menghentikan pencarian aktif tahun 2016. Namanya yang asli belum terungkap.|{nama}, namamu kucatat di buku arsip.",
      "ARSIP RAHASIA · NASKAH VOYNICH|Tahun 1912, pedagang buku Wilfrid Voynich membeli naskah tua di dekat Roma.|Isinya tanaman yang tidak dikenal dan huruf yang tidak dipakai bangsa mana pun.|Kulit halamannya berasal dari antara tahun 1404 dan 1438.|Pemecah sandi dari dua perang dunia pernah mencobanya. Belum ada yang berhasil.|{nama}, namamu kucatat di buku arsip.",
      "ARSIP RAHASIA · KRAKATAU 1883|27 Agustus 1883, pukul 10.02 pagi. Krakatau meledak.|Di Pulau Rodrigues, sekitar 4.800 kilometer jauhnya, orang mendengarnya seperti dentuman meriam.|Gelombang tekanannya mengelilingi bumi lebih dari tiga kali.|Tahun 1927, gunung baru muncul dari laut di tempat yang sama. Namanya Anak Krakatau.|{nama}, namamu kucatat di buku arsip.",
      "ARSIP RAHASIA · TOPENG TIMBAL 1966|Agustus 1966, sebuah bukit di Niterói, Brasil.|Dua teknisi ditemukan tidak bernyawa. Mereka memakai jas rapi dan penutup mata dari timbal.|Di dekatnya ada catatan jadwal: jam berapa harus tiba, lalu tunggu tanda.|Tanda apa? Sampai sekarang tidak ada yang tahu.|{nama}, namamu kucatat di buku arsip.",
      "ARSIP RAHASIA · CAHAYA HESSDALEN|Lembah kecil di Norwegia. Mulai Desember 1981, cahaya aneh muncul sampai 20 kali seminggu.|Ada yang diam melayang. Ada yang melesat.|Tahun 1998, stasiun pengamat otomatis dipasang di sana.|Cahayanya masih muncul beberapa kali setahun. Penjelasannya belum disepakati.|{nama}, namamu kucatat di buku arsip."
    ],
    api: [
      "@warna Terima kasih, {nama}. Apiku berubah warna.",
      "@warna {nama}, api ini memilih warnanya sendiri untukmu.",
      "@kembang Lihat ke atas, {nama}. Ini untukmu.",
      "@kembang Malam ini terlalu sunyi. Terima kasih, {nama}!",
      "@kunang Kunang-kunang datang, {nama}. Kata orang tua dulu, jangan ditangkap.",
      "@kunang {nama}, mereka cuma muncul kalau ada orang baik di dekat api.",
      "@naga {nama}, kamu membangunkan penjaga api ini.",
      "@naga Tenang, {nama}. Dia cuma mau melihat siapa yang datang.",
      "@tiang Wah! Pelan-pelan, {nama}. Apinya menyambar langit!",
      "@tiang {nama}, hutan jadi terang. Yang di sana ikut kelihatan…"
    ],
    hati: [
      "@tanda {nama}, lentera ini membalas.",
      "@tanda Hati atau tanda tanya, {nama}? Lenteraku juga bingung.",
      "@balon Api ini jadi lembut karena kamu, {nama}.",
      "@balon {nama}, tangkap satu sebelum sampai ke bulan!",
      "@bara Baranya berkumpul sendiri, {nama}. Aku tidak menyuruhnya.",
      "@bara {nama}, bahkan api ini tahu cara berterima kasih.",
      "@bayang Lihat ke tepi hutan, {nama}. Mereka juga suka kamu.",
      "@bayang {nama}, biasanya mereka cuma menatap. Kamu bikin mereka senang.",
      "@denyut Lentera ini berdetak lagi, {nama}.",
      "@denyut Dengar itu, {nama}? Ternyata aku masih punya jantung."
    ],
    es: [
      "@beku Dingin sekali… terima kasih, {nama}.",
      "@beku {nama}, sarung tanganku membeku. Tapi enak.",
      "@salju Salju di hutan ini? Cuma kamu yang bisa, {nama}.",
      "@salju {nama}, ada jejak kaki di salju. Bukan jejakku.",
      "@hujan Es krimmu mencair jadi hujan, {nama}!",
      "@hujan Jangan sampai apiku padam, {nama}… mereka menunggu itu.",
      "@aurora {nama}, langitnya ikut membeku. Indah, ya?",
      "@aurora Cahaya itu dari utara, {nama}. Tersesat sampai ke sini.",
      "@kristal Apiku membeku di tempat, {nama}. Belum pernah begini.",
      "@kristal {nama}, ada sesuatu yang bergerak di dalam es itu."
    ],
    parfum: [
      "@ungu Wanginya mengusir yang mengintip tadi, {nama}.",
      "@ungu {nama}, asapnya jadi ungu. Mereka tidak suka bau ini.",
      "@melati Bau melati… padahal tidak ada pohonnya di sini, {nama}.",
      "@melati {nama}, jangan menoleh. Dia juga suka wanginya.",
      "@hijau Kabutnya berubah hijau, {nama}. Mata-mata itu mulai mundur.",
      "@hijau {nama}, mereka bangun semua karena wangi ini.",
      "@kupu Kupu-kupu malam datang, {nama}. Katanya, itu tanda ada tamu.",
      "@kupu {nama}, mereka mengira aku ini bunga.",
      "@sosok Asapnya membentuk seseorang, {nama}. Kamu kenal dia?",
      "@sosok {nama}… dia berdiri di belakang api. Jangan disapa dulu."
    ],
    corgi: [
      "@duduk Dia hanya datang kalau dipanggil {nama}.",
      "@duduk {nama}, dia duduk di sini setiap malam. Tapi tidak pernah punya bayangan.",
      "@kawanan Kali ini dia membawa teman, {nama}.",
      "@kawanan Satu, dua, tiga… {nama}, tadi cuma satu, kan?",
      "@gonggong Dia menggonggong ke arah hutan, {nama}. Ada yang berdiri di sana.",
      "@gonggong Pintar! {nama}, yang di balik pohon itu langsung pergi.",
      "@kejar Kejar! {nama}, akhirnya ada yang membuat sosok itu lari!",
      "@kejar {nama}, dia kebalikannya: hantunya yang ketakutan.",
      "@tulang Dia membawakanmu hadiah, {nama}. Semoga itu tulang ayam.",
      "@tulang {nama}, dia menggali itu di bawah pohon beringin…"
    ]
  },
  SAPAAN: ["Halo, {nama}. Api unggun ini juga milikmu.", "{nama}, terima kasih sudah mampir.", "Selamat datang, {nama}. Duduklah dekat api.", "{nama}, aku sudah menyisakan tempat untukmu.", "Ah, {nama}. Aku tahu kamu akan datang.", "{nama}, jangan duduk membelakangi hutan.", "Hangatkan tanganmu, {nama}. Malam masih panjang.", "{nama} datang. Apinya langsung membesar."],
  // diucapkan saat tidak ada gift
  SEPI: [
    "Kalau apiku mengecil… jangan panik. Itu cuma angin. Biasanya.",
    "Pohon beringin itu kemarin tidak sedekat ini.",
    "Hitung siluet di belakangku. Kalau jawabannya beda-beda, jangan dibahas.",
    "Siapa yang menonton sendirian malam ini? Tenang, kamu tidak benar-benar sendirian.",
    "Pernah merasa ada yang memanggil namamu, padahal rumah kosong? Ceritakan.",
    "Cap tangan di gua Muna sudah menunggu 67.800 tahun. Aku baru menunggu semalam.",
    "Pilih satu: kota yang hilang, kapal yang kosong, atau sinyal dari langit?",
    "Tanda tanya di liontinku ini bukan hiasan. Itu pertanyaan yang belum kujawab.",
    "Kalau kamu mendengar ketukan sekarang… itu dari rumahmu, bukan dari sini.",
    "Setiap hadiah punya cerita berbeda. Aku sendiri tidak tahu mana yang keluar.",
    "Bulan malam ini merah. Terakhir kali begini, ada yang tidak pulang.",
    "Tempat paling angker di kotamu apa? Tulis. Siapa tahu masuk arsipku.",
    "Api ini sudah menyala sejak lama… malam ini aku menunggu ceritamu.",
    "Tulis nama kotamu. Kalau aku punya ceritanya, kuceritakan.",
    "Kalau bisa tanya satu misteri malam ini… apa yang kamu tanyakan?",
    "Sebentar… sepertinya ada yang datang.",
    "Kalian dengar itu? Bukan aku yang bersuara barusan.",
    "Jangan lihat ke tepi hutan terlalu lama… nanti dia ikut melihatmu.",
    "Yang baru datang, selamat datang. Follow supaya tidak tersesat.",
    "…Kamu lagi. Sudah tiga malam kamu berdiri di situ.",
    "Kalian lihat siluet itu juga, kan? Ketik 'lihat' kalau iya.",
    "Dia tidak pernah mendekat… kecuali ada yang menyebut namanya.",
    "Lentera ini bukan sekadar cahaya. Setiap nyalanya menyimpan satu cerita.",
    "Dingin sekali malam ini… atau cuma perasaanku saja?",
    "Mau aku buka arsip rahasia? Ada caranya di menu.",
    "Senter yang kubawa ke tempat angker ada di keranjang kuning."
  ],
  // ---- bagian baru 29 Des malam ----
  // nama depan yang bisa diucapkan suaranya; nama akun dicocokkan ke daftar ini
  NAMA_SUARA: "Anes Pasirputih Adi Aditya Agung Agus Ahmad Aini Aisyah Aji Akbar Alex Ali Alya Amanda Amel Amin Ana Andi Andika Andre Anggi Anggun Anisa Anton Ardi Arif Aris Arya Asep Astrid Ayu Azis Bagas Bagus Bambang Bayu Bella Bima Budi Bunga Cahya Candra Cici Cinta Citra Dani Daffa David Deden Dedi Della Deni Desi Dewi Dian Didik Dika Dimas Dina Dinda Dito Doni Dwi Edi Eka Eko Elsa Endang Erik Evan Fajar Farah Farhan Fatimah Febri Feri Fikri Firman Fitri Galang Galih Gilang Gita Hadi Hana Hani Hari Hasan Hendra Hendri Heru Ilham Imam Indah Indra Intan Iqbal Ira Irfan Irma Irwan Iwan Jaka Jessica Joko Joni Kevin Kiki Kurnia Laila Lala Lestari Lia Lina Linda Lisa Lukman Lulu Mala Maman Maria Maya Mega Melati Mila Mira Mega Nadia Nanda Nando Naufal Nia Niko Nina Nita Nova Novi Nur Oki Pandu Prima Putra Putri Raffi Rafi Rahma Rahmat Raka Rangga Rani Ratna Reni Reza Rian Riana Rico Rika Riko Rina Rini Rio Risa Riska Rizal Rizki Robi Roni Rudi Sandi Santi Sari Satria Septi Sinta Siska Siti Slamet Sri Surya Tania Tari Tasya Tika Tina Tini Toni Tono Tri Udin Umar Vina Wahyu Wati Wawan Widi Wira Wulan Yanti Yanto Yoga Yogi Yudi Yuli Yuni Yusuf Zahra Zaki".split(" "),
  // diucapkan setelah nama orangnya
  SAPA_NAMA: ["Duduklah dekat api. Malam ini panjang.","Aku sudah menunggumu dari tadi.","Akhirnya kamu datang juga.","Kamu datang sendirian, atau ada yang ikut di belakangmu?","Pilih tempat dudukmu. Jangan yang paling ujung.","Senang kamu mampir. Ceritakan kotamu.","Apinya langsung membesar waktu kamu masuk.","Pelan-pelan jalannya. Yang di hutan tidak suka suara keras.","Kamu lewat jalan yang mana tadi? Semoga bukan yang gelap.","Selamat datang di api unggun ini.","Aku ingat namamu. Dari mana, ya?","Hangatkan dulu tanganmu.","Kamu orang yang berani. Kebanyakan cuma lewat.","Tulis satu hal yang paling kamu takuti."],
  PANGGIL: ["Kamu memanggilnya. Sekarang dia datang."],
  SEBUT: ["Kamu masih di sana?","Menurutmu siluet tadi mau ke mana?","Jangan tidur dulu. Ceritanya belum selesai.","Kamu diam saja. Ada yang berdiri di belakangmu?","Menurutmu, mana yang lebih seram: hutan, laut, atau rumah kosong?","Giliranmu. Ceritakan satu kejadian aneh."],
  // komentar yang mengandung kata ini dijawab langsung (kata dipisah "|")
  JAWAB: [
    ["halo|hai|hallo|assalamualaikum|permisi", ["Salam juga. Silakan mendekat ke api.","Hai. Suaramu terdengar sampai ke tepi hutan."]],
    ["takut|serem|seram|merinding|ngeri", ["Takut itu wajar. Artinya kamu masih waspada.","Kalau merinding, jangan lihat ke belakang dulu."]],
    ["siapa kamu|siapa kau|kamu siapa|ini siapa", ["Aku hanya menjaga api ini. Dan pertanyaan yang belum terjawab.","Pertanyaan bagus. Aku juga masih mencari jawabannya."]],
    ["hantu|setan|jin|kunti|pocong", ["Jangan sebut keras-keras. Nanti dia kira dipanggil.","Kamu pernah melihatnya? Ceritakan di sini."]],
    ["bohong|hoax|hoaks|gak percaya|ga percaya|tidak percaya", ["Tidak percaya itu bagus. Dari situ penyelidikan dimulai.","Boleh ragu. Fakta kuceritakan sebagai fakta, legenda sebagai legenda."]],
    ["cerita|ceritain|ceritakan", ["Sebut nama kotamu. Siapa tahu aku punya ceritanya.","Cerita dibuka lewat menu di atas. Atau tulis nama kotamu."]],
    ["kepala|lampu|lentera", ["Lentera ini tidak pernah kumatikan. Aku tidak mau tahu akibatnya.","Kepalaku? Tenang, ini tidak panas. Cuma hangat."]],
    ["ngantuk|tidur|mimpi", ["Tidurlah. Kalau nanti bermimpi tentang api unggun, itu aku.","Sebelum tidur, periksa kolong tempat tidurmu. Bercanda. Mungkin."]],
    ["keren|bagus|mantap|suka", ["Terima kasih. Apinya ikut senang.","Kamu baik sekali. Duduk lebih dekat."]],
    ["dimana|di mana|lokasi", ["Tempat ini tidak ada di peta. Tapi kamu sudah menemukannya.","Di tepi hutan. Hutan yang mana, itu rahasia."]]
  ],
  // saat dia berdiri, pergi, mengintip, kembali
  LAKON: {
    pergi:["Sebentar. Aku mendengar sesuatu di sana.","Jaga apiku. Aku tidak lama.","Ada langkah kaki tadi. Biar kuperiksa.","Kakiku pegal. Aku mau berkeliling dulu."],
    intip:["Kalian masih di sana, kan?","Jangan berisik. Dia belum melihatku.","Dari sini kalian kelihatan jelas.","Siapa yang tadi menyentuh apiku?","Hitung sampai tiga. Aku kembali."],
    kembali:["Tidak ada siapa-siapa. Itu yang membuatku khawatir.","Aku cuma menemukan jejak. Menuju ke sini.","Sudah kuperiksa. Dia pergi. Untuk sekarang.","Terima kasih sudah menjaga apiku."],
    usir:["Mundur! Api ini bukan untukmu.","Jangan sentuh mereka!","Kembali ke tempatmu!","Sudah kubilang, jangan mendekat!"],
    selesai:["Sudah kuperiksa. Dia pergi. Untuk sekarang.","Sudah aman. Dia tidak suka cahaya.","Lenteraku agak panas. Tapi kalian selamat."],
    dekat:["Mendekatlah. Yang ini cuma untuk kalian.","Aku mau memastikan kalian masih bernapas.","Lihat baik-baik. Ada sesuatu di dalam lentera ini.","Kalau layar kalian mendadak gelap, itu bukan ulahku."],
    jauh:["Kalian lihat cahayaku dari sana?","Kabutnya tebal sekali di sebelah sini.","Dari jauh, api kalian kelihatan kecil sekali."],
    tegak:["Berdiri di sini lebih hangat.","Malam begini, dulu orang bercerita sampai pagi.","Pohon itu lebih tua dari semua cerita yang kutahu.","Kalau api ini padam, jangan ada yang bergerak."]
  },
  // saat siluet muncul di kejauhan
  SILUET: {
    kembar:["…Kamu lagi. Sudah tiga malam kamu berdiri di situ.","Kalian lihat siluet itu juga, kan? Ketik 'lihat' kalau iya."],
    pintu:["Kalau kamu menemukan pintu di tengah hutan, kamu buka?"],
    apibiru:["Hitung siluet di belakangku. Kalau jawabannya beda-beda, jangan dibahas.","Kalau api ini padam, jangan ada yang bergerak."],
    jangkung:["Yang tinggi itu bukan pohon. Pohon tidak melangkah.","Dia berhenti kalau dilihat. Coba tatap terus."],
    pengamat:["Jangan melambai. Dia cuma mengamati.","Dia muncul lagi di balik hutan. Matanya tidak pernah berkedip bersamaan."],
    buto:["Dalam cerita Jawa, raksasa seperti itu disebut Buto.","Tanahnya bergetar. Ada Buto yang lewat."],
    naga:["Lihat ke langit. Orang dulu menyebutnya Naga.","Dalam banyak cerita Nusantara, naga itu penjaga. Semoga yang ini juga."],
    garuda:["Bayangan sebesar itu… dalam cerita lama namanya Garuda.","Merunduk. Garuda sedang melintas."],
    kunti:["Kalau tawanya terdengar jauh, konon dia justru dekat.","Ada kain putih di dekat pohon. Padahal tidak ada angin."],
    genderuwo:["Di balik pohon itu, ada yang lebih besar dari pohonnya.","Kata orang tua, Genderuwo suka menunggu di pohon besar."],
    kereta:["Dengar suara kudanya? Kereta itu tidak pernah berhenti di sini.","Kereta kencana. Jangan ikut naik kalau ditawari."]
  },
  SEPI_BARU: [
    "Ketik cari. Kabut ini menyimpan banyak benda yang hilang.",
    "Siapa yang berani mencari ke dalam kabut? Ketik cari.",
    "Ketik monster, kalau kalian berani memanggilnya.",
    "Satu pertanyaan malam ini: lebih baik tahu jawabannya, atau tetap penasaran?",
    "Kalau kamu bisa kembali ke satu tahun, tahun berapa? Tulis.",
    "Ada yang pernah tersesat di gunung? Bagaimana kamu pulang?",
    "Kata orang, anjing melolong karena melihat yang tidak kita lihat. Kamu percaya?",
    "Suara apa yang paling mengganggumu di malam hari?",
    "Aku mengumpulkan pertanyaan, bukan jawaban. Punya satu untukku?",
    "Di rumahmu, ruangan mana yang paling jarang dimasuki?",
    "Bayanganku tadi bergerak lebih dulu. Mungkin cuma apinya.",
    "Rumah tua, sekolah kosong, atau rumah sakit lama? Pilih satu.",
    "Kalau ada yang mengetuk jam tiga pagi, kamu buka atau diam?",
    "Ada yang menghitung bintang? Tadi jumlahnya berkurang satu.",
    "Cerita seram dari nenekmu dulu apa? Aku mau dengar.",
    "Kayu ini hampir habis. Untung ceritanya belum.",
    "Kabutnya naik lagi. Biasanya sesudah ini ada yang lewat.",
    "Naskah Voynich sudah berabad-abad tidak terbaca. Kamu mau coba?",
    "Mesin Antikythera umurnya sekitar dua ribu tahun. Siapa yang mengajari pembuatnya?",
    "Sinyal Wow! terdengar sekali di tahun 1977. Menurutmu, siapa yang mengirim?",
    "Danau, gunung, atau laut? Semua punya penunggu versi masing-masing.",
    "Kalau kamu menemukan pintu di tengah hutan, kamu buka?"
  ],
  // komentar yang menyebut kota ini dijawab dengan ceritanya
  KOTA: {
    "semarang":"kotamu punya Lawang Sewu. Ruang bawah tanahnya pernah jadi penjara.",
    "ngawi":"kotamu punya Benteng Pendem. Sengaja dibangun lebih rendah dari tanah di sekitarnya.",
    "banyuwangi":"kotamu punya Alas Purwo. Kata warga, jangan menoleh kalau namamu dipanggil.",
    "pontianak":"kotamu punya legenda kuntilanak yang diusir dengan meriam.",
    "sukabumi":"daerahmu punya kamar 308. Warga percaya itu milik Ratu Laut Selatan.",
    "magetan":"dekat rumahmu ada Lawu. Pendaki bercerita tentang Pasar Setan.",
    "karanganyar":"dekat rumahmu ada Lawu. Pendaki bercerita tentang Pasar Setan.",
    "jakarta":"di Kepulauan Seribu ada Pulau Onrust, dengan legenda Maria van de Velde.",
    "surabaya":"kotamu punya Hotel Majapahit. Tahun 1945, bendera di atas gedung itu dirobek.",
    "makassar":"kotamu punya Benteng Rotterdam. Pangeran Diponegoro pernah ditahan di sana.",
    "bandung":"kotamu punya Gua Jepang dan Gua Belanda di Dago. Lorongnya gelap sekali.",
    "bukittinggi":"kotamu punya Lobang Jepang. Terowongannya sekitar 1.470 meter.",
    "yogyakarta":"kotamu punya Sumur Gumuling, bangunan bawah tanah di kompleks Taman Sari.",
    "jogja":"kotamu punya Sumur Gumuling, bangunan bawah tanah di kompleks Taman Sari.",
    "bali":"di pulaumu ada Desa Trunyan. Di sana ada pemakaman tanpa penguburan, di bawah pohon tua.",
    "manado":"di daerahmu ada waruga. Kubur batu kuno yang bentuknya seperti rumah kecil.",
    "toraja":"daerahmu punya tau-tau. Patung kayu yang menjaga makam di tebing.",
    "cirebon":"kotamu punya Gua Sunyaragi. Dulu keluarga keraton menyepi di sana.",
    "cianjur":"daerahmu punya Gunung Padang. Umur situs batunya masih diperdebatkan.",
    "bogor":"daerahmu pernah dicatat punya 322 hari guntur dalam setahun.",
    "palembang":"kotamu dikaitkan dengan Sriwijaya. Letak pusat kerajaannya masih diperdebatkan.",
    "medan":"tidak jauh darimu ada Danau Toba. Bekas letusan raksasa sekitar 74.000 tahun lalu.",
    "lampung":"dari perairanmu, Anak Krakatau berdiri di bekas letusan tahun 1883."
  },
  FIKSI: ["topi","uang"],
  NAMA_TERLARANG: ["anjing","anjg","bangsat","babi","kontol","memek","ngentot","jancok","goblok","tolol","pepek","fuck","bitch","nigg","porn","bokep","slot","judi","gacor"]
};

{const c=window.CFG;c.NAMA_SUARA=[...new Set(c.NAMA_SUARA)];c.SEPI=c.SEPI.concat(c.SEPI_BARU)}
