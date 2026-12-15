# Pemeriksaan visual dengan kamera tetap

Gunakan satu acuan diam, satu urutan PNG manual bersih dan bila ada satu revisi terdahulu. Peninjauan dapat dilakukan tanpa akses internet. Halaman hasil memuat salinan visual acuan untuk pemeriksaan saja. Pisahkan dari ekspor dan berkas game. Ikuti izin penggunaan sumber jika membagikan halaman ini.

## A. Pisahkan sumber

1. Render dari koordinat dan tabel pose manual ke film/frames. Gunakan ukuran piksel asli, tanpa label, garis bantu, kompresi video atau interpolasi. Beri nomor berurutan dengan nol di depan. Jika meninjau sprite transparan, gunakan warna alas datar yang kontras. Ulangi dengan warna lain.
2. Taruh konsep visual di review/acuan.png. Bila tidak ada, gunakan pose kunci manual atau desain yang sudah disetujui dan sesuaikan refLabel. Catat asal dan batas penggunaan. Untuk pelacakan regresi, pertahankan PNG versi sebelumnya dalam review/take-01.
3. Tulis review/review.json. Contoh berikut menggunakan adegan Senja dan tidak memerlukan take sebelumnya.

~~~json
{
  "title": "Senja di Warung Melati",
  "reference": "acuan.png",
  "refLabel": "Imagegen · acuan saja",
  "frames": "../film/frames/*.png",
  "fps": 12.5,
  "loop": true,
  "key": 0,
  "anchorRef": [0, 0, 1536],
  "anchorScene": [0, 0, 336],
  "landmarks": [
    {"name":"Papan","ref":[1132,372],"scene":[247,81]},
    {"name":"Pijakan awal","ref":[612,874],"scene":[134,191]}
  ],
  "regions": [
    {"name":"Pose awal","rect":[80,103,114,98],"frame":0},
    {"name":"Langkah","rect":[217,146,86,56],"frame":44},
    {"name":"Sapaan","rect":[216,105,112,94],"frame":58}
  ],
  "matte": "#253643",
  "memo": "Bandingkan komposisi pada frame 0. Periksa kontak telapak sebelum dan sesudah sapaan."
}
~~~

Jalur relatif terhadap konfigurasi. frames menerima pola nama yang diurutkan menurut abjad atau daftar jalur eksplisit. Gunakan JSON dari sumber tepercaya. Isi fps untuk interval seragam, atau durationsMs berupa daftar angka positif berurutan. Prioritaskan durasi asli dari design.json untuk jeda tidak seragam. Indeks frame mulai nol. Untuk clip sekali putar, gunakan loop bernilai false. Ukuran semua frame harus sama. Gunakan rangkaian kecil pada ukuran asli, terutama untuk alat dengan RAM terbatas.

Untuk membandingkan revisi, gabungkan properti berikut ke objek utama.

~~~json
{"previous": {"frames":"take-01/*.png","fps":12.5}}
~~~

Gunakan format objek yang sama untuk fps berbeda atau durationsMs terpisah. Pemutar memilih pose sebelumnya berdasarkan waktu berlalu, berhenti membandingkan setelah sumber lama berakhir dan tidak memanjangkan take lama.

## B. Kalibrasi sekali

- anchorRef dan anchorScene berisi [x, y, panjang]. Pilih ujung penggaris yang sama, misalnya batas layar kiri atas dan lebar bidang pandang, atau titik telapak dan tinggi tubuh dalam pose kunci. Semua ukuran positif dalam piksel. Koordinat dihitung dari kiri atas.
- Skala s sama dengan panjang adegan dibagi panjang acuan. Geser sebesar jangkar adegan dikurangi s kali jangkar acuan. Terapkan transformasi seragam hanya pada salinan referensi dalam peninjau. Jaga hasil manual di grid aslinya. Hindari peregangan, deformasi dan penyejajaran ulang setiap frame.
- Catat satu atau lebih titik yang tidak dipakai untuk mengunci kamera. Bandingkan titik acuan hasil proyeksi dengan titik yang ditandai pada hasil manual. Periksa selisih dalam piksel secara visual. Cakupan 100% berarti acuan menutupi seluruh bidang. Ukur keterbacaan, ekspresi dan gaya secara terpisah. Jika sudut pandang berbeda, jelaskan batas perbandingan.
- regions memuat [kiri, atas, lebar, tinggi] pada grid manual dan indeks awal. Kunci setiap potongan saat pemutaran. Utamakan kaki, wajah, tangan, batas objek, cahaya dan ekor efek.

## C. Buat pemutar dan laporan

~~~sh
python -m pip install Pillow numpy
python "SKILL_ROOT/scripts/compare.py" "review/review.json" "cek/v01.html"
~~~

Pakai nama tujuan baru. Buka v01.html di peramban dan v01.json untuk hasil pengukuran. Pembanding mendukung satu gambar atau rangkaian PNG, termasuk gambar transparan di atas alas. Gunakan PNG asli sebelum enkode MP4. Untuk memeriksa data alpha, jalankan juga export_sprites.py.

| Tampilan | Pertanyaan pemeriksaan |
|---|---|
| Manual, Acuan, Sejajar | Apakah siluet, skala, ritme bidang dan kedalaman terbaca pada ukuran target? |
| Geser, Baur | Di frame kunci, apakah sudut dan jangkar cocok? Gunakan penggeser untuk mengatur batas atau porsi acuan. |
| Gerak | Area mana berubah dibanding pose sebelumnya? Periksa wajah yang berkedip tak sengaja, latar yang bergeser, kaki dan ujung kain. |
| Sebelumnya, Revisi | Apakah perbaikan menyentuh area yang dimaksud? Latar hitam pada mode selisih berarti kanal warnanya sama. |

Gunakan Spasi, panah kiri/kanan, penggeser waktu dan kecepatan ¼× hingga 2×. Pilih fokus untuk kembali ke pose yang ditandai. Tombol Awal memulihkan gambar manual penuh pada frame kunci. Lingkaran kuning menunjukkan proyeksi acuan dan hijau menunjukkan titik manual. Titik tetap saat gambar bergerak. Simpan catatan sebelum menutup halaman dengan Unduh .md. Unduh JSON menyalin hasil pengukuran.

## D. Baca laporan dan lakukan perbaikan

- Periksa ukuran gambar, waktu setiap frame, panjang clip, posisi jangkar, cakupan dan selisih titik. Periksa repeatFrames beserta konteks gerak. Pada loop, frame 0 dibandingkan dengan frame terakhir. Pada clip sekali putar, selisih awal kosong.
- Perubahan adalah proporsi piksel dengan selisih absolut di atas 8 pada minimal satu kanal RGB. Pengulangan persis memakai kesamaan semua kanal RGB setelah komposit alas. revisionPct dihitung terhadap versi sebelumnya. Selisih pada layar tetap menampilkan perbedaan sekecil satu nilai kanal.
- Di setiap frame, periksa rata-rata dan persentil 95 dari Y = 0,2126 R + 0,7152 G + 0,0722 B. Area terang memakai Y ≥ 210. Warna kuat memakai kanal maksimal ≥ 128 dan saturasi HSV ≥ 50%. Angka berlaku untuk seluruh frame. Angka ini membantu menemukan kedipan atau perubahan mendadak. Jangan menggunakannya sebagai nilai estetika.
- Catat contoh spesifik, misalnya “F44, kaki jauh bergeser 1 px. Perbaiki posisi pivot, lalu cek F43–F46.” Tinjau 10, 11, 0, 1 untuk siklus 12 pose, kontak, jeda, akhir dan awal loop. Buat render bersih berikutnya dan ulangi dengan registrasi tetap.
- Jika alat tidak tersedia, buat lembar frame, bandingkan secara manual dan sebutkan pengukuran yang belum dilakukan. Jangan menilai gerakan dari satu ilustrasi.

## Asal pendekatan

Prinsip kamera tetap, pembanding waktu dan detail wilayah terinspirasi oleh [panduan ulasan Stylized Niagara VFX](https://github.com/yorusd1/yoruskills/blob/main/skills/stylized-niagara-vfx/references/review.md) dan [contoh alat ulasan](https://github.com/yorusd1/yoruskills/blob/main/skills/stylized-niagara-vfx/scripts/review.py). Implementasi ini ditulis khusus untuk PNG pixel art 2D, lengkap dengan laporan dan catatan per frame. Semua pemeriksaan berjalan tanpa Unreal Engine.
