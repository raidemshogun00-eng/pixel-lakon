
# Kontrak ekspor 1.0

## Masukan

Gunakan Python 3.10+ dengan Pillow 9.1+ dan satu folder sumber berisi design.json serta PNG. Semua jalur PNG relatif ke direktori design.json. Simpan warna sebagai #RRGGBB. Contoh struktur minimal ini memerlukan dua gambar berbeda dengan dimensi dan palet yang tercantum.

~~~json
{
  "id": "tokoh",
  "size": [80,80],
  "pivot": [40,74],
  "facing": "right",
  "palette": ["#251E35","#EC9267","#FFF1CB","#235769"],
  "clips": [
    {
      "name": "idle",
      "loop": true,
      "speed": 0,
      "frames": [
        {"file":"idle/tokoh_idle_00.png","ms":480},
        {"file":"idle/tokoh_idle_01.png","ms":260}
      ]
    }
  ]
}
~~~

Gunakan nama internal idle, walk, run bila ketiganya diminta. Tulis ID dan nama clip dalam huruf kecil ASCII dengan angka atau garis bawah, awali dengan huruf. Urutan array adalah urutan tayang. Nilai speed opsional menunjukkan laju gerak yang menyelaraskan tumpuan dalam piksel sumber per detik. Pemindahan karakter dikendalikan kode game. Gunakan loop false untuk clip sekali main.

- Gunakan satu dimensi dan satu pivot per paket. Koordinat dihitung dari kiri atas, positif ke kanan dan bawah. Pivot berada pada batas piksel.
- Gunakan PNG RGBA atau PNG terindeks dengan alpha 0 atau 255. Pertahankan kanvas penuh, tanpa bayangan tanah dan garis bantu. Batasi warna buram hingga 255 untuk GIF. Hindari duplikasi kode warna.
- Pilih bilangan bulat kelipatan 10 ms antara 20 dan 655350 agar waktu setiap GIF tepat. Gabungkan pose identik berurutan menjadi satu durasi. Beri folder tujuan baru setiap proses.
- Jalankan perintah dalam SKILL.md. Jika Pillow belum terpasang, gunakan lingkungan proyek atau lingkungan virtual dengan Pillow. Paket hanya memerlukan Pillow untuk pengemasan.

## Berkas hasil

| Jalur | Arti |
|---|---|
| frames/idle/tokoh_idle_00.png | Cel asli berukuran penuh. Angka berbasis nol. |
| tokoh.png | Satu baris tiap clip sesuai input. Lebar mengikuti jumlah frame terpanjang. Sel sisa transparan dan tidak dirujuk. |
| tokoh.json | Atlas array. Baca frames, meta.frameTags, meta.pivot, meta.cell, meta.palette. Rentang from sampai to inklusif dan berbasis nol. duration dalam ms. |
| gif/tokoh_idle.gif | Pratinjau transparan. Opsi --zoom 1 sampai 8 berlaku hanya untuk GIF. |
| palette.hex | Daftar RGB heksadesimal tanpa tanda pagar. |
| qa.json | Ukuran, palet, durasi, jumlah pose unik, jarak kaki terendah ke lantai, peringatan dan hasil pemeriksaan. |
| engine | Pembaca runtime untuk Godot 4 dan Unity. Sertakan folder assets dari paket saat menjalankan skrip. |

Atlas memakai persegi panjang utuh, tanpa trim atau rotasi. Gunakan pembaca pendamping saat impor otomatis. Pengeditan satu gambar memerlukan ekspor ulang agar atlas, GIF dan frame individual tetap sinkron. Jika QA mendeteksi crop, perluas semua sel dan sesuaikan pivot secara seragam. Jika gerak hanya translasi, gambar ulang pose. Tinjau tiap peringatan dan tulis hasil ulasan visual terpisah dari pemeriksaan otomatis.

## Godot 4

1. Salin PNG sheet dan JSON berdampingan ke proyek, lalu tambahkan pixel_lakon.gd. Pilih impor tekstur tanpa mipmap dan tanpa kompresi lossy.
2. Pasang skrip pada AnimatedSprite2D. Isi Atlas File dengan JSON dan Start Clip dengan idle atau nama clip lain. Jalankan scene. Gunakan play("walk") dan play("run") pada node untuk berganti animasi.
3. Saat mengekspor game, sertakan *.json dan pertahankan PNG yang dimuat dinamis. Skrip memakai AtlasTexture, offset pivot negatif dan Nearest. Dengan kecepatan dasar 100, bobot durasi adalah ms dibagi 10.

## Unity

1. Salin PixelLakonPlayer.cs, sheet PNG utuh, dan JSON ke Assets. Untuk PNG gunakan Default, sRGB, alpha dari input, Point, Wrap Clamp, mipmap mati, Compression None, Non Power of 2 None. Pilih Max Size setidaknya sebesar sisi terpanjang.
2. Pasang PixelLakonPlayer pada objek dengan SpriteRenderer. Isi Sheet dan Atlas. Pilih Start Clip serta Pixels Per Unit sesuai proyek. Jalankan dan panggil Play("walk") atau Play("run"). Gunakan Face Left bila pembalikan cocok dengan desain.
3. Pembaca mengubah koordinat Y ke tinggi gambar dikurangi y dan h. Pivot normalisasi Unity adalah (px/w, 1−py/h). Untuk gerak dunia dengan skala 1, bagi nilai speedPxPerSec dengan Pixels Per Unit. Uji ukuran tampil, filter, timing dan pijakan dalam proyek tujuan.

## Uji data dan uji editor

Gunakan scripts/engine_check.py untuk mengecek persegi panjang, batas, posisi pivot, nama, urutan clip, rentang sel, keberadaan piksel, dan durasi di atlas Pixel Lakon. Pilih nama keluaran baru.

~~~sh
python SKILL_ROOT/scripts/engine_check.py film/game/raras/raras.json uji_data
python SKILL_ROOT/scripts/engine_check.py film/game/raras/raras.json uji_godot --engine godot --exe "PATH_GODOT_4"
python SKILL_ROOT/scripts/engine_check.py film/game/raras_kiri/raras_kiri.json uji_unity --engine unity --exe "PATH_UNITY_EDITOR"
~~~

Ganti jalur contoh dengan berkas executable yang benar-benar tersedia. Menyebut --engine tanpa --exe hanya menyiapkan proyek uji baru tanpa memulai editor. Gunakan folder proyek terpisah. Jangan mengubah proyek aktif pengguna tanpa kebutuhan. Untuk Unity, gunakan editor berlisensi yang sesuai. Penguji terpisah assets/LakonCheck.cs memuat data di memori, menguji pembuatan sprite, memilih awal setiap clip dan memeriksa pivot di Editor. Untuk Godot, skrip menyiapkan proyek sementara, mengimpor aset, memuat AnimatedSprite2D dan membandingkan jumlah dan durasi setiap frame.

Baca status.json. dataCheck bernilai passed membuktikan pemeriksaan data yang dijalankan. editorProbe hanya bernilai passed bila proses editor berhasil dan menghasilkan penanda kelulusan. Nilai prepared berarti hanya persiapan, not_run berarti uji editor tidak dijalankan, blocked_or_failed mengharuskan pemeriksaan log. Skrip mengembalikan kode 2 bila peluncuran yang diminta tidak lulus. Jangan meneruskan berkas log lokal mentah yang mungkin memuat jalur atau data pribadi.

Sesudah uji tersebut, periksa pergantian clip, kecepatan, kontak dan warna di layar engine. Uji juga perangkat target bila diminta dan tersedia. Pada contoh dua arah, gunakan paket raras_kiri untuk tampak kiri dan raras untuk tampak kanan. Pertahankan Face Left dalam keadaan mati bila sudah memakai atlas kiri. Jangan menerapkan flip tambahan. Geometri atlas dasar juga berlaku untuk sheet cahaya bernama sama. Salin pasangan JSON dasar dan PNG varian yang diinginkan ke folder tujuan yang sama.
