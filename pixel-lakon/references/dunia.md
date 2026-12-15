# Dunia dan aset pendukung

## Latar samping dan bangunan

1. Kunci kanvas logis, arah cahaya dan jalur kaki. Untuk contoh 336 × 224, taruh batas telapak di y 191 dan karakter setinggi 65 px. Cek tinggi pintu, bangku dan roda dengan membandingkannya terhadap tubuh. Gambar siluet utama dahulu. Kosongkan ruang di belakang wajah.
2. Pisahkan langit, siluet jauh, permukiman, lantai jalan, bangunan, vegetasi, objek interaksi dan elemen depan. Kurangi kontras gunung jauh. Gunakan rentang paling terang dan gelap secara selektif untuk jendela, lampu, dan fokus karakter. Pastikan tulisan benar dan tetap terbaca pada 1×.
3. Pertahankan benda yang bisa disentuh pada laju kamera yang sama dengan lantai. Untuk paralaks coba langit 0,05, gunung 0,2, kampung jauh 0,45, area interaksi 1, latar depan 1,1. Geser posisi render relatif terhadap kamera dan bulatkan ke piksel pada langkah terakhir. Lebarkan lapisan sebesar jarak gerak kamera yang diperlukan atau buat sambungan yang berulang mulus. Periksa kedua ujung kamera agar tidak muncul celah.
4. Gunakan contoh klaster berbasis koordinat ini untuk memahami susunan klaster manual. Contoh adalah satu layar tetap. Nilai paralaks dalam metadata merupakan parameter awal untuk pengembangan kamera.

~~~sh
python "SKILL_ROOT/assets/melati.py" "warung"
python "SKILL_ROOT/scripts/layers.py" "warung/scene.json" "cek_warung"
~~~

Contoh menghasilkan sembilan lapisan RGBA, PNG gabungan, scene.json, lokasi awal dan tiga titik interaksi. Skrip kedua menyusun ulang dari belakang ke depan dan membuat composite.png serta layout.json. Bandingkan piksel gabungan dengan melati.png.

## Kontrak lapisan, tileset, dan variasi

Simpan susunan gambar versi pengguna dalam JSON. Tentukan semua jalur relatif terhadap berkas tersebut. Semua PNG harus memakai ukuran yang sama. Gunakan nilai fx benar hanya untuk transparansi sebagian yang direncanakan, misalnya pantulan atau cahaya.

~~~json
{
  "size": [32,16],
  "layers": [
    {"image":"dasar.png","parallax":1},
    {"image":"cahaya.png","parallax":1,"fx":true}
  ]
}
~~~

Untuk tileset 16 × 16, bentangkan 2 kolom di kanvas contoh 32 × 16, kemudian jalankan perintah berikut.

~~~sh
python "SKILL_ROOT/scripts/layers.py" ubin.json hasil_ubin --tile 16 16
~~~

Periksa setiap sel pada repeat_3x3.png. Perbaiki garis tepi berulang dan pola terlalu teratur. Untuk sambungan rumput ke jalan, uji kombinasi tetangga utara, timur, selatan dan barat, termasuk sudut cekung dan cembung. Pratinjau 3 × 3 hanya mengulang tiap sel secara terpisah. Uji aturan sambungan antarjenis di peta percobaan. File layout.json mencantumkan indeks dan persegi sel. Siapkan aturan autotile dan collision secara terpisah di engine.

Untuk kostum atau pembuat karakter, gambar lapisan belakang rambut, benda jauh, tubuh, pakaian, rambut depan, tangan dekat dan aksesori pada registrasi yang sama. Ubah urutan jika oklusi berubah. Buat satu susunan per kombinasi dan per pose. Gunakan hasil composite.png per pose sebagai input ekspor sprite. Uji poni dengan topi, tangan dengan tas, jas panjang dengan lari dan pembalikan sisi. Sertakan data kombinasi, batas kompatibilitas dan titik sambungan. Jika diminta UI pengubah kostum, implementasikan pilihan lapisan di engine atau pemutar terpisah.

## Vegetasi, cuaca, air, pencahayaan, efek

| Elemen | Cara menggambar dan menguji |
|---|---|
| Pohon dan rumput | Jaga pangkal tetap, gambar ulang klaster daun pada 3–5 fase. Pohon besar melambat di ujung ayunan. Tunda daun kecil satu pose. |
| Hujan dan angin | Pisahkan rintik jauh dan dekat. Atur arah angin yang sama pada bendera, dedaunan dan rambut. Buat percikan 3–4 pose hanya pada permukaan penerima. |
| Kabut | Gambar bentuk lebar berkontras rendah di antara lapisan jauh. Uji di latar gelap dan terang. Jaga siluet, dialog dan jalur pemain. |
| Genangan, kolam atau sungai | Tautkan pantulan ke sumber dan pakai mask air. Gambar 4–8 fase garis horizontal yang pecah, geser puncak cahaya 1–2 px. Pertahankan tepi batu dan pantulan objek tetap. |
| Jam dan lampu | Petakan ulang warna per bahan untuk siang, senja dan malam. Pisahkan cahaya lampu dari objek. Cek warna kulit dan teks di semua waktu. |
| Debu dan percikan | Bedakan frame awal, sebar, puncak, pecah dan hilang. Kaitkan ke momen kontak atau dorong. Untuk efek sekali putar gunakan loop false. Hapus objek setelah frame terlihat terakhir. |

Ekspor efek dan siklus terpisah menggunakan export_sprites.py dengan nama clip yang sesuai. Setiap pose berisi piksel terlihat dan area transparan. Simpan efek yang sengaja memakai alpha parsial sebagai urutan PNG RGBA berlapis melalui layers.py, karena perekam sprite GIF mensyaratkan alpha biner.

## Potret, antarmuka dan adegan cerita

- **Potret dialog** — kunci identitas pada tampak depan dan sudut tiga perempat. Pisahkan mata, alis dan mulut. Gambar mata terbuka, setengah dan tertutup serta beberapa bentuk mulut. Bedakan emosi dengan alis dan ketegangan pipi. Tes ukuran di kotak dialog.
- **UI** — siapkan ikon 16 atau 24 px pada ukuran yang dipakai proyek, versi normal, fokus, aktif dan nonaktif. Buat panel sembilan bagian dengan sudut tetap dan tengah yang dapat diulang. Uji teks bahasa Indonesia yang panjang pada lebar ponsel. Pastikan teks final di-render oleh game jika perlu dilokalkan.
- **Cutscene** — buat daftar shot dengan durasi, blocking, arah pandang, langkah, jeda dan pemicu dialog. Kunci hubungan kamera dengan lantai. Susun aset independen dan pose asli per tokoh. Hindari menggerakkan tubuh dengan membengkokkan gambar datar. Kirim lembar waktu dan pratinjau sesuai cakupan.
- Nyatakan hasil yang benar-benar dibuat. Bedakan panduan menggambar, file siap pakai, scene demo dan sistem engine yang sudah dapat dimainkan.
