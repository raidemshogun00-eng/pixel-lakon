# Sekar — pengarahan ekspresi dan tubuh

Buka `index.html` di browser. Pilih gerak, tekan **Putar** bila animasi
dijeda, lalu pilih frame untuk berhenti. Bandingkan arah pada frame yang sama.
**Sendi** memperlihatkan anggota tubuh dekat (biru) dan jauh (merah muda).
**Siluet** menyembunyikan warna untuk memeriksa gestur. **Latar** mengganti
warna panggung. Nomor di penampil dimulai dari 1, indeks di PNG, JSON dan
panduan ini dari 0.

## Kunci sebelum membuat rangkaian baru

1. Tetapkan sifat tokoh dan tindakan yang harus terbaca pada ukuran asli.
   Sekar adalah kurir bunga dewasa dari Yogyakarta. Ciri sisi kanannya:
   bunga kamboja, tahi lalat, saku paha dan kantong pinggang. Di sisi kiri,
   rambut menutup sebagian telinga dan hanya ujung kantong yang tampak.
   Pita dan kuncir harus terbaca di kedua arah. Rancang ulang ciri tersebut
   untuk setiap karakter baru.
2. Buat satu pose netral, satu pose dengan wajah aktif dan satu pose dengan
   tekukan tubuh ekstrem. Tinjau siluet, ruang antaranggota tubuh dan kontak
   sepatu. Periksa pada 1×. Sekar memakai sel 160 × 160 dan pivot (80,150).
   Saat berdampingan dengan Raras 80 × 80, sesuaikan skala dunia dan kecepatan.
   Perbesar Raras dengan kelipatan bulat agar detail wajah Sekar tetap utuh.
3. Pisahkan bagian stabil (tengkorak, pangkal telinga, panggul, ukuran sepatu)
   dari gerakan (alis, arah pandang, kelopak, bibir, bahu, lipatan dan ujung
   kuncir). Tetapkan panjang proyeksi setiap ruas dari pose yang sudah diterima.
4. Pada pose bicara, tandai bunyi terbuka, bulat, lebar dan jeda. Ubah tangan
   seiring frasa, beri ruang antara tangan dan wajah. Saat terkejut, dahului
   dengan kedipan singkat, dorong bahu ke belakang, naikkan telapak lalu
   biarkan pinggul dan ujung rambut menyusul. Periksa ulang tanpa detail wajah.
   Bila maksud pose menghilang, revisi garis tubuh terlebih dahulu.

## Contoh produksi

| Klip | Kunci yang diperiksa | Penggunaan |
| --- | --- | --- |
| `idle` | Tarikan napas, perubahan tatapan, kelopak 08–10 | Berulang |
| `talk` | Empat bentuk mulut, lengan menyambut, telapak menghadap atas | Berulang, tanpa sinkronisasi audio |
| `surprise` | Persiapan 01–02, mata terbuka, tubuh mundur dan tangan ke dada 03–07 | Sekali putar |
| `walk` | Kaki datar 01–04 dan 07–10, lengan berlawanan | Berulang, 75 px/detik |
| `run` | Tubuh condong, tangan mengepal, fase melayang 04–05 dan 10–11 | Berulang, 166⅔ px/detik |
| `jump` | Tekuk lutut 02, melayang 05–07, menyerap beban 09 | Sekali putar, loncatan di tempat |

Setiap klip mempunyai 12 pose per arah. Busur `jump` sudah digambar dalam
sel dengan pivot tetap di lantai. Untuk karakter dengan fisika lompat,
pisahkan fase lepas, melayang dan mendarat serta kompensasikan perpindahan
vertikal di dalam sprite. Tidak ada perpindahan horizontal otomatis.

`game/right` dan `game/left` berisi atlas PNG + JSON, PNG terpisah, palet, GIF
dan pembaca engine. Gunakan pasangan `sekar` untuk kanan, `sekar_kiri` untuk
kiri. Matikan flip horizontal tambahan. Terapkan kecepatan dengan tanda sesuai
arah. Atur penyaringan nearest/point dan matikan mipmap. `source` memuat
kontrak, PNG asli, `poses.json` dan `design.json`. Panduan integrasi lebih
lanjut ada di `references/ekspor.md` dalam paket skill.

## Reproduksi dan QA

Dari akar repo, dengan Python 3.10+ dan Pillow (diuji dengan 3.12 dan Pillow
13), pilih folder keluaran baru:

```sh
python pixel-lakon/scripts/sekar_study.py dist/Sekar
python -m unittest discover -s tests -v
```

Untuk menyusun ulang satu arah saja:

```sh
python pixel-lakon/assets/sekar.py gambar_sekar --left
python pixel-lakon/scripts/audit.py gambar_sekar pixel-lakon/assets/sekar.json cek_tanda
python pixel-lakon/scripts/audit_motion.py gambar_sekar pixel-lakon/assets/sekar.json cek_gerak
```

`sekar_motion.py` berisi kunci gerak, `sekar.py` menyusun bidang dan klaster,
`pixel_grid.py` menyediakan koordinat lokal dan pita mengikuti ruas. Untuk
mengubah ekspresi, edit `expression` dan jalur `lid`, `gaze`, `brow`, `mouth`.
Bandingkan dua frame di masing-masing sisi revisi. Jangan memperlebar batas
model hanya untuk meloloskan pose.

Pada `sekar.json`, `motion.bones` berisi batas panjang setiap ruas dalam
piksel, `motion.flight` berisi indeks saat seluruh gambar meninggalkan lantai.
`motion.features` membandingkan wilayah piksel relatif terhadap titik acuan
untuk membedakan label ekspresi. Batas kanan dan bawah `box` eksklusif. Pilih
area yang tidak tertutup tangan atau dipengaruhi aksesori. Gunakan aturan ini
pada karakter lain dengan format sendi, nama jalur dan ukuran yang disesuaikan.

`summary.json` merangkum pemeriksaan. Lihat `qa/<arah>/action/motion.json`
untuk rincian. Uji tumpuan memakai koordinat pergelangan pada fase `flat`,
dua siklus untuk klip berulang dan satu siklus untuk klip sekali putar.
Tinjau sendiri perpindahan dari tumit ke ujung kaki, keterbacaan ekspresi,
dan sambungan antar-klip. Pemeriksaan atlas tidak menjalankan editor.

**Asal aset:** lembar konsep dibuat dengan Nano Banana 3 melalui Gemini Web,
sebagai acuan desain visual terpisah. Seluruh piksel sprite disusun dengan
kode Python dari koordinat, palet dan pose yang ditulis untuk Sekar dengan
bantuan AI. Proses build tidak membaca lembar konsep. Referensi tidak disertakan
dalam paket game.
