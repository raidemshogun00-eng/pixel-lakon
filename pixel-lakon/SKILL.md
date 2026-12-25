---
name: pixel-lakon
description: Buat, revisi dan periksa aset game pixel art 2D orisinal dengan Manual Pixel Art. Gunakan untuk desain karakter, art bible, proporsi, konsistensi wajah dan aksesori, idle, jalan, lari, transisi anatomi, clean-up, latar Indonesia, NPC, tile, cuaca, pencahayaan, efek dan cutscene. Bandingkan frame dan koreksi dengan kunci manual. Ekspor PNG, spritesheet, GIF dan atlas JSON untuk Godot atau Unity. Imagegen hanya sebagai acuan. Use for pixel art production, sprite animation and visual QA.
---

# Pixel Lakon V4

Jawab dalam bahasa pengguna. Hasilkan gambar orisinal yang terbaca pada ukuran permainan. Pakai referensi untuk memahami suasana, komposisi dan kedalaman warna. Pertahankan identitas aset pengguna. Untuk desain baru, ciptakan wajah, busana, bangunan dan ornamen sendiri.

## Pilih cakupan

- Untuk karakter, kostum atau proyek baru, mulai dari [panduan seni dan ciri tetap](references/arah-seni.md). Kunci model sebelum menyusun seluruh animasi.
- Untuk idle, berjalan, berlari, gestur atau revisi gerak, gunakan [anatomi dan kontak](references/gerak.md) serta [peralihan pose](references/transisi.md).
- Untuk detail wajah, perubahan ekspresi, gerak seluruh tubuh, dialog atau lompatan, ikuti [contoh Sekar dan audit gerak](references/ekspresi.md). Pisahkan kunci gerak dari gambar, periksa ekspresi pada sprite asli, lalu periksa ulang maksud pose dalam siluet.
- Untuk tileset, bangunan, potret, UI, objek, air, hujan, pencahayaan dan cutscene, gunakan [dunia 2D](references/dunia.md) dan bagian lingkungan di panduan seni.
- Untuk membandingkan konsep, menelaah hasil lama atau meninjau perubahan, pakai [pemeriksaan visual](references/perbandingan.md). Dalam audit saja, laporkan temuan lebih dahulu dan jaga sumber tetap utuh.
- Untuk pengemasan dan uji engine, ikuti [kontrak ekspor](references/ekspor.md). Bedakan hasil uji data, kompilasi, pengujian di editor dan pengujian pada perangkat.

## 1. Kunci model dan pisahkan masukan

Rangkum fungsi, proyeksi kamera, grid logis, skala, pivot, garis tanah, proporsi kepala dan tubuh, warna, cahaya utama, gerak, waktu dan target. Gunakan brief dan file yang sudah tersedia. Pilih asumsi wajar untuk detail terbuka dan sebutkan. Bila pengguna meminta rancangan terlebih dahulu, tampilkan rancangan, lalu lanjutkan kecuali diminta menunggu.

**Semua piksel produksi disusun secara manual.** Pakai pena piksel, masker buatan sendiri, baris warna, klaster dan tabel sendi per pose. Kode boleh menempatkan piksel, membangun geometri dari koordinat, mengulang motif yang dirancang, menerapkan palet per bahan, mengatur gerak dan mengekspor. Serahkan sumber yang dapat diedit. Jelaskan bila menggunakan kode. Hindari klaim karya seorang ilustrator manusia.

Gunakan Imagegen hanya sebagai referensi opsional bila dibutuhkan dan diizinkan. Dahulukan acuan yang tersedia. Pisahkan acuan di review/. Catat sifat yang ingin dipertahankan, misalnya arah cahaya, garis pandang atau ritme siluet. Dilarang menggunakan gambar generatif sebagai sumber piksel produksi melalui potongan, tracing otomatis, tekstur, ekstraksi palet otomatis, pengecilan, filter, inpainting, latar campuran atau frame perantara. Build harus tetap berfungsi tanpa gambar konsep. Hanya alat pemeriksaan yang boleh menampilkan acuan.

Gunakan [model Raras](assets/raras.json) sebagai contoh kontrak. Buat model baru sesuai brief. Untuk tokoh samping naratif, titik awal yang wajar adalah sel 80 × 80, pivot (40, 74), tinggi sekitar 65 px. Pilih 2–3 siluet, bandingkan pada 1×, lalu kunci satu model dengan pose netral dan dua ekstrem. Tetapkan warna per bahan, bagian yang tertutup, sisi tas dan jepit, tangan dominan, serta kondisi landmark saat berkedip atau menoleh.

## 2. Gambar dan animasikan

1. Bentuk massa gelap, bidang lokal dan aksen cahaya. Pakai tepi berwarna seperlunya. Bersihkan tangga diagonal, celah, bintik dan titik singgung. Hindari outline hitam tebal, blur, antialiasing dan tekstur yang berkedip.
2. Untuk tiap arah yang diminta, atur kelompok depan dan belakang. Gambar ulang bagian rambut, tali dan aksesori yang tampak dari sisi berlawanan. Tinjau dua sisi sebelum memakai pencerminan. Pelajari [konstruksi Raras](assets/raras.py) untuk urutan gambar dan peta warna.
3. Pisahkan posisi dunia dari gerak sendi. Kunci pivot dan cahaya. Atur bahu, siku, pergelangan, pinggul, lutut dan tumit. Gambar ulang tangan, lipatan, sepatu dan bagian yang tertutup per pose. Jangan menjadikan pergeseran, rotasi atau distorsi satu gambar sebagai animasi.
4. Buat idle dengan napas dan kedipan, walk dengan tumpuan berganti, dan run dengan fase melayang untuk paket lengkap. Gunakan ayunan lengan berlawanan. Tunda rambut, tepi kain dan tas saat arah gerak berubah. Gunakan milidetik, pisahkan laju dunia dan refresh layar. Hindari menambah salinan frame untuk mengejar angka fps.
5. Untuk pergantian gerak, pilih fase keluar dan masuk. Gambar pose peralihan sebelum menilai jarak sendi. Periksa tangan di depan muka, peralihan dari tumit ke ujung, kaki ayun dan tumpuan dunia.
6. Untuk lingkungan, pisahkan lapisan, NPC dan efek. Kunci warna dasar sebelum menerapkan cahaya. Beri lampu, jendela, langit dan permukaan basah perlakuan berbeda. Cek apakah tokoh masih jelas dalam gelap. Gunakan [latar Melati](assets/melati.py) dan [suasana dan Bu Sari](assets/suasana.py) sebagai contoh.

## 3. Tinjau, koreksi dan uji kembali

- Simpan pengambilan awal tanpa garis bantu. Gunakan kamera tetap, satu transformasi seragam pada salinan acuan dan sedikitnya satu titik pengujian terpisah. Pertahankan komposisi saat membandingkan iterasi. Hindari pelacakan ulang yang menutupi kesalahan tumpuan.
- Jalankan scripts/audit.py dengan model karakter yang cocok. Periksa ukuran, alpha, warna, piksel terpencil, tepi gelap, lantai dan detail terkunci. Gunakan --repair hanya untuk koreksi yang diizinkan dalam model. Tinjau hasil candidate/ dan laporan. Jangan menimpa master. Bila koreksi berasal dari kode, perbaiki juga sumber penggambar.
- Gunakan scripts/check_contacts.py untuk memeriksa kaki menapak, lalu scripts/retake.py pada jendela transisi. Uji perubahan vertikal kaki dan perjalanan tangan. Terapkan hanya kandidat yang lulus dan telah ditinjau. Jika gagal, pertahankan versi sebelumnya, gambar ulang kunci yang bermasalah lalu jalankan kembali. Jangan melonggarkan batas hanya untuk meluluskan tes.
- Bila model mendefinisikan `motion`, jalankan `scripts/audit_motion.py SUMBER MODEL.json TUJUAN_BARU`. Periksa rentang ruas, fase melayang dan perbedaan piksel mata/mulut sesuai spesifikasi karakter. Gunakan [model Sekar](assets/sekar.json) sebagai contoh.
- Tinjau 1×, pembesaran bulat, siluet, latar terang dan gelap, kedua orientasi, tempo normal, lambat dan satu frame per langkah. Periksa awal, akhir, jeda, sambungan serta klip sekali putar. Sertakan contoh sebelum dan sesudah untuk revisi penting. Periksa ulang pose yang terkena edit beserta dua tetangganya.
- Jalankan scripts/compare.py pada PNG asli dengan kamera dan waktu sejajar. Bandingkan gerak dalam pencahayaan tetap. Tinjau perubahan warna dan suasana secara terpisah. Metrik bersifat diagnostik. Hindari memberi skor estetika atau deteksi AI.
- Verifikasi ekspor dan buka hasil akhir. Cantumkan nomor frame, masalah, koreksi, bukti uji ulang dan keterbatasan. Saat masukan tidak memuat pose atau titik yang diperlukan, lakukan pemeriksaan yang masih mungkin dan jelaskan cakupan bukti.

## 4. Perintah dan hasil

Ganti SKILL_ROOT dengan direktori paket yang berisi SKILL.md. Gunakan Python 3.10+, Pillow 9.1+, NumPy untuk pembanding dan FFmpeg dengan libx264 untuk MP4. Gunakan keluaran baru di luar paket. Pilih perintah yang sesuai.

~~~sh
python SKILL_ROOT/assets/raras.py gambar
python SKILL_ROOT/assets/raras.py gambar_kiri --left
python SKILL_ROOT/scripts/audit.py gambar SKILL_ROOT/assets/raras.json cek_model
python SKILL_ROOT/scripts/export_sprites.py gambar/design.json hasil --zoom 4
python SKILL_ROOT/scripts/engine_check.py hasil/raras.json cek_atlas
~~~

Untuk membangun kedua arah Sekar beserta animasi wajah dan tubuh, atlas, laporan QA dan penampil offline, gunakan `python SKILL_ROOT/scripts/sekar_study.py hasil_sekar` lalu buka `hasil_sekar/index.html`.

Untuk mereproduksi demonstrasi lengkap, gunakan perintah pertama di bawah di tempat kosong. Hilangkan --movie bila FFmpeg tidak tersedia. Perintah kedua khusus untuk skema panggung contoh. Perintah ketiga membutuhkan konfigurasi dan acuan yang disiapkan sesuai panduan perbandingan.

~~~sh
python SKILL_ROOT/assets/senja.py film --movie
python SKILL_ROOT/scripts/showcase.py film/game panggung.html
python SKILL_ROOT/scripts/compare.py review/review.json periksa/hasil.html
~~~

[Pengarah panggung senja](assets/senja.py) membuat sumber, dua paket sprite, karakter pendukung, latar, atlas efek, empat suasana, jadwal, laporan transisi dan 168 PNG senja. MP4 menampilkan pergantian suasana. Gunakan scripts/layers.py untuk merakit ulang lapisan atau menguji ubin. Rancang aset baru sesuai pengguna. Hindari mengganti warna contoh sebagai satu-satunya perubahan.

Serahkan hasil yang relevan. Untuk paket karakter lengkap sertakan PNG transparan per pose, sheet, GIF, JSON, palet, model, sumber, QA, pembaca engine dan instruksi impor. Laporkan ukuran, pivot, arah, jumlah pose, durasi dan batas uji. Jika eksekusi tidak tersedia, berikan rancangan, tabel pose, peta warna, kode yang dapat dijalankan dan daftar hasil yang belum terbentuk.
