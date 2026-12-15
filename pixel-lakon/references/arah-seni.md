# Panduan seni, karakter dan dunia

## Buat satu acuan proyek yang dapat diuji

Pakai assets/raras.json sebagai contoh struktur model. Untuk proyek baru, salin ke direktori kerja dengan nama berbeda. Buat satu berkas per karakter atau kostum. Gunakan sumber desain yang sudah dipilih sebagai dasar. Catat semua keputusan sebelum menggambar satu set pose.

| Hal yang dikunci | Catatan produksi |
|---|---|
| Lingkungan | Sudut, grid logis, unit tinggi penghuni, lantai, jarak pintu, garis atap, bidang jauh, tengah, dekat |
| Cahaya | Arah utama, warna langit, warna pantulan, sumber praktis seperti lampu meja, aturan pendekatan malam dan hujan |
| Tubuh | Ukuran sel, pivot, tinggi, rentang bahu dan pinggul, panjang anggota tubuh dalam proyeksi samping |
| Identitas | Bentuk siluet, ciri wajah, arah belahan rambut, sisi aksesori, tangan dominan, ekspresi dan titik yang boleh tertutup |
| Palet | Warna dasar tiap bahan, bayangan dan aksen. Pakai kelompok warna yang jelas. roles berisi indeks awal dan akhir inklusif dalam palette |
| Gerak | Durasi, fase kaki, kontak, jarak dunia per pose, efek susulan dan transisi yang tersedia |
| Persetujuan | Simpan satu pose utama, dua ekstrem dan gambar suasana sebagai acuan manual terkunci. Pertahankan versi sebelumnya |

Dalam contoh Raras, tinta plum membentuk rambut, merah bata untuk jaket, biru kehijauan untuk rok dan kuning untuk tas. Arah cahaya utama dari kiri atas. Ukuran sel 80 × 80 px. Posisi telapak pada batas y 74. Arah kiri memperlihatkan bagian rambut tanpa jepit, selempang silang dan sisi jauh tas. Bangun sisi tersembunyi dengan peta baru sebelum memantulkan koordinat konstruksi. Tinjau siluet di kedua arah. Jangan membalik atlas arah kanan kemudian menambah satu aksesori di tempat yang salah.

## Kunci detail yang stabil

Berkas model mengunci ukuran, pivot dan warna dasar. Setiap entri marks menentukan nama, pasangan offset piksel dan daftar warna yang diterima pada titik itu. Gunakan anchor bernama untuk merujuk pada posisi [x, y] di poses.json, atau hilangkan anchor untuk titik tetap dari kiri atas. Gunakan mirrorX untuk membalik tanda offset mendatar pada arah kiri. Batasi aturan dengan side bernilai left atau right, atau clips berupa daftar nama gerak, jika ada oklusi. Pilih titik berbeda untuk mata terbuka dan tertutup atau izinkan kedua warna. Hindari mengunci kontur rambut yang sengaja bergerak.

Contoh ini menguji satu aksen pada arah kanan. Ganti warna, posisi dan nama landmark sesuai gambar pilihan.

~~~json
{"name":"jepit","side":"right","anchor":"head","mirrorX":true,"offset":[-3,7],"colors":["#ffec81"]}
~~~

Kunci setidaknya satu ciri bentuk secara visual dan satu detail warna untuk tiap sisi. Periksa pula keliling wajah, desain jari tangan dan panjang kaki. Sampel beberapa piksel tidak membuktikan identitas seluruh tubuh. Jika titik gagal, periksa perubahan bentuk, koordinat dan oklusi. Jangan otomatis mengganti standar agar tes lulus.

## Kebersihan piksel

Jalankan dalam direktori kerja. Ganti model, sumber dan tujuan sesuai proyek.

~~~sh
python SKILL_ROOT/scripts/audit.py gambar SKILL_ROOT/assets/raras.json audit_01
python SKILL_ROOT/scripts/audit.py gambar SKILL_ROOT/assets/raras.json audit_02 --repair
~~~

- Periksa alpha pecahan, sel kosong, warna asing, posisi detail, kontak klip dalam planted dan piksel tunggal tanpa tetangga di delapan arah. contentBox memakai [kiri, atas, kanan eksklusif, bawah eksklusif]. Dokumentasikan titik tunggal yang disengaja dalam keepSingle sebagai pasangan [x,y].
- Tinjau tanda dark_rim_review pada bayangan tepi yang sangat gelap. Heuristik mencari tepi yang didominasi warna di bawah blackLimit dan memuat blok 2 × 2 gelap. Periksa outline berwarna tebal dan rambut secara visual.
- Tanpa --repair skrip hanya melaporkan. Dengan --repair skrip membuat candidate/ baru. Atur cleanup.maxRGB dari 0 sampai 4 untuk membatasi jarak setiap kanal. Warna opak diperbaiki hanya jika tepat satu warna sah berada di dalam batas dan titiknya tidak terkunci. Nilai 0 menonaktifkan koreksi warna.
- cleanup.eraseSinglesOutside bernilai true hanya untuk model dengan batas yang benar-benar disepakati. Hapus otomatis hanya titik tunggal di luar kotak yang tidak dilindungi. Perlakukan debu, kelopak, anting, hujan dan efek lepas sebagai kasus khusus. Jangan gunakan aturan tubuh pada lapisan efek.
- Kandidat dengan status needs_review tetap memerlukan keputusan artistik. Jangan merilisnya. Perbaiki sumber pose atau klaster, periksa kembali, lalu ekspor dari sumber final. Jika program menggambar ulang tiap kali dijalankan, terapkan koreksi yang diterima di sumber program juga.
- Skrip memakai nama clip_00, clip_01 dan seterusnya untuk pose. Tetapkan satu PNG sumber per pose untuk --repair. Gunakan hold berupa ms bila pose sama perlu tampil lebih lama.

## Susun lingkungan dan cahaya

Gunakan references/dunia.md untuk struktur aset. Pelajari assets/suasana.py untuk contoh pemisahan bidang. Tempatkan NPC pada bidang yang sesuai, gambar ulang bagian tubuh yang terkena meja atau etalase, kemudian periksa apakah warna kulit dan gestur masih terbaca. Bu Sari memiliki sepuluh cel khusus dengan lengan, pergelangan, sendok, mata dan kepala. Kucing memiliki sembilan cel, kain bendera delapan. Simpan atlas terpisah bila hanya satu elemen berubah.

1. Kunci geometri, ukuran layar, pandangan dan elevasi lantai. Gambar bidang langit, gunung dan siluet pohon pada koordinat asli. Bedakan material, lalu buat palet warna per suasana dari master manual.
2. Pagi memakai cahaya langit sejuk dan bidang atap hangat. Senja mempertahankan langit jingga dan cahaya toko. Malam memakai palet nila, bulan, bintang, jendela berpendar dan batas cahaya bertingkat. Saat hujan kurangi kontras gunung, tambahkan butir miring, tetesan atap dan cincin di genangan. Hindari kebisingan baru setiap frame.
3. Kunci ruang lampu dalam koordinat panggung. Pisahkan karakter dari latar dan perlakukan warnanya secara lebih ringan. Pastikan tangan, mata, ujung rambut dan siluet kaki tetap terbaca dalam gelap. Warna dasar karakter diperiksa sebelum pencahayaan. Simpan atlas variasi dengan posisi sel yang sama.
4. Gunakan langkah waktu yang membagi durasi loop agar tetesan, gerak benda dan pantulan menyambung. Simpan satu urutan tanpa perubahan waktu untuk pembanding revisi, dan satu film pergantian suasana untuk menunjukkan kemampuan artistik.
5. Ekspor koordinat efek dan atlas terpisah. Jangan masukkan gambar konsep ke ekspor engine. Pisahkan garis pandu, nama pose, teks pengukur dan catatan dari render bersih.

### Kontrak contoh Warung Melati

assets/senja.py membuat game/melati, game/raras, game/raras_kiri, game/panggung dan game/suasana. Di game/suasana, tiap folder berisi komposit, sembilan lapisan, dua atlas warna dan dua PNG contoh. Gunakan geometri dari JSON aktor utama masing-masing sisi. Urutan posisi dan waktu ada pada game/panggung/adegan.json. Pilih page efek dengan indeks frame dibagi 21 dibulatkan ke bawah, lalu gunakan indeks lokal modulo 21. Ambil posisi sel dari columns dan cell. Gambar panggung, bendera, kucing, Bu Sari, bayangan, aktor, udara, lalu efek suasana. Jangan menambahkan ulang objek ke latar statis yang sudah memuatnya.

scripts/showcase.py khusus untuk struktur adegan contoh ini. Gunakan skrip compare.py untuk urutan PNG proyek lain. Pada hasil HTML panggung, mode Adegan lengkap memakai koreografi asli menghadap kanan. Clip terpisah dapat diputar berulang ke kiri dan kanan untuk inspeksi. Opsi tersebut tidak mengubah flag loop pada atlas game.
