
# Lembar model dan pengarahan animasi

## Kunci bentuk

Tentukan sifat karakter melalui pose. Coba ubah kemiringan dagu, jarak kedua kaki dan bukaan bahu, lalu bandingkan tiga siluet pada ukuran asli. Pakai perbedaan massa yang jelas, misalnya bob berujung miring, jaket pendek, dan tas selempang. Cari ruang kosong antara wajah dan tangan, serta di antara kaki. Pastikan proporsi sesuai peran. Gunakan tinggi kepala dari puncak tengkorak sampai dagu tanpa volume rambut sebagai satuan.

| Patokan | Rancangan contoh untuk karakter dewasa bergaya ilustrasi |
|---|---|
| Sel dan lantai | 80 × 80. Batas lantai y = 74. Piksel paling bawah saat menapak ada di baris 73. |
| Kepala | 13–14 px, tinggi total sekitar 5 kepala. Tambahkan rambut yang membentuk siluet. |
| Bahu dan pinggul | Bahu y sekitar 27, pinggul y sekitar 42. Jaga jarak selama condong dan berputar. |
| Lengan | Panjang bagian atas sekitar 10 px, bawah 9 px. Ujung tangan saat rileks berada di paha atas. |
| Kaki | Paha dan betis sekitar 15 px per ruas. Lutut y sekitar 57 dan pergelangan y sekitar 71. |
| Titik tetap | Jarak alis ke dagu, panjang tangan, ukuran sepatu, letak aksesori. |

Ubah ukuran contoh menurut tubuh karakter. Simpan marker pada layer bantu yang tidak ikut diekspor. Ukur ruas dengan jarak Euclidean. Selisih 1–2 piksel dapat muncul karena pembulatan dan pemendekan perspektif. Selidiki perubahan mendadak dalam tampak yang sama. Gambar sendi sebagai bidang bertumpuk dan arahkan lutut ke depan ketika kaki tertekuk.

## Palet dan penyelesaian

1. Coba 16–32 warna buram dan satu indeks transparan. Kelompokkan 3–5 warna per bahan. Pakai warna bayangan bersama jika nilai terang-gelapnya cocok.
2. Susun tiga nilai utama dalam versi abu-abu. Bedakan rambut, wajah, torso dan kaki. Atur fokus terang di wajah atau satu aksesori. Geser bayangan ke ungu atau biru lembut dan cahaya ke warna hangat bila sesuai suasana.
3. Bedakan bahan dengan luas pantulan. Gunakan pita pendek di rambut, bidang lebar di kain, lipatan tajam di sendi dan satu atau dua piksel pada logam. Hindari menaruh kilau di setiap pinggir.
4. Pisahkan tepi yang saling menutupi memakai warna lokal lebih gelap selebar satu piksel. Putus garis di sisi terang. Hilangkan piksel lepas tanpa fungsi. Uji rambut pada latar gelap serta tangan dan sepatu pada latar terang.
5. Untuk latar Indonesia, pilih detail dari kegiatan dan tempat yang ditetapkan dalam brief. Gunakan atribut secara selektif agar siluet tidak sesak.

## Ritme per siklus

Gunakan angka berikut sebagai awal dan sesuaikan karakter. Indeks dimulai dari 0. Frame 6–11 menukar peran kaki dan lengan pada gait 12 frame. Pertahankan letak benda di sisi tubuhnya.

| Gerak | Pose dan timing yang dapat dicoba |
|---|---|
| Idle | Gunakan 8–12 pose selama 2,4–4 detik. Pusatkan berat di satu sisi. Naikkan dada 1 px, ikuti dengan bahu, baru ujung rambut. Diamkan kaki. Sisipkan mata setengah tertutup, tertutup 60–100 ms, lalu terbuka. Gunakan hold untuk jeda. |
| Walk | Coba 12 × 80 ms. Frame 0 kontak tumit depan dan ujung kaki belakang. 1–2 serap beban, tekuk lutut dan turunkan panggul. 3 kaki ayun melintas. 4–5 angkat tumit dan dorong. 6 kontak sisi lain. Selalu sisakan telapak yang menyentuh lantai. |
| Run | Coba 12 × 60 ms. Frame 0 mendarat, 1 serap beban, 2–3 dorong dengan ujung kaki, 4–5 melayang, 6 mendarat sisi lain. Tekuk siku mendekati sudut siku-siku dan pulihkan tumit ke belakang. Condongkan tubuh sedikit dari pergelangan, jaga kepala seimbang. |

Gunakan ayunan berlawanan antara tangan dekat dan kaki dekat. Beri putaran ringan pada bahu dan panggul. Buat langkah lari lewat perubahan sudut pinggul, lutut, tumit dan siku. Tunda ujung jaket, rok, tas dan rambut sekitar satu pose mengikuti perubahan arah. Gambar ulang bagian tubuh yang muncul dari balik badan. Saat tangan menutup pipi, ubah lintasan agar ekspresi tetap terbaca.

## Pemeriksaan gerak

- Putar urutan 10, 11, 0, 1. Periksa lonjakan kepala, panjang telapak, ketebalan pergelangan, perubahan arah tas dan frame akhir ganda.
- Untuk langkah di tempat, tandai satu titik pada telapak selama fase datar. Pada gerak ke kanan, nilai x lokal titik itu ditambah kecepatan dunia × waktu dalam detik harus hampir tetap. Targetkan selisih maksimal sekitar 1 px. Ganti titik penopang dari tumit ke ujung saat sepatu berputar.
- Contoh langkah di tempat dengan perubahan x telapak −3 px setiap 80 ms memerlukan laju 37,5 px/detik. Perubahan −6 px setiap 60 ms memerlukan 100 px/detik. Ukur kembali bila mengganti pose, skala atau waktu.
- Jika hanya rambut berubah sementara pose jalan tetap kaku, ulangi gambar kunci tanpa detail. Jika ada bagian memendek mendadak, perbaiki koordinat lutut atau siku lalu pulihkan volume. Jika satu bingkai terlalu ramai, sederhanakan lipatan dan aksen tanpa menghapus gerak.

## Uji tumpuan pada panggung

Contoh Senja menyertakan posisi sendi dan jadwal per frame. Jalankan pemeriksaan dari direktori kerja yang memuat film/.

~~~sh
python "SKILL_ROOT/scripts/check_contacts.py" "film/gambar" "film/game/panggung/adegan.json" "cek/kontak.json"
~~~

Gunakan design.json untuk pivot lokal dan poses.json untuk entri clip_00, clip_01 dan seterusnya. Tiap entri berisi leg_near dan leg_far dengan [pinggul, lutut, pergelangan, jenisSepatu]. Tiga posisi pertama masing-masing berupa [x,y] lokal. Jadwal berisi frames berurutan dengan n, pivot layar [x,y], clip dan pose bernomor dari nol. Isi camera dengan [x,y] offset dunia bila kamera bergerak. Tandai cut bernilai true pada frame pemutusan adegan.

Untuk setiap segmen dengan jenisSepatu bernilai flat selama minimal dua sampel, skrip memeriksa rentang posisi pergelangan dalam koordinat dunia. Gunakan --tolerance 1 bila proyek mengizinkan pergeseran satu piksel. Nilai awal nol. Jika jumlah segmen nol, uji ini belum memberi bukti. Periksa sendiri bentuk telapak di gambar, kontak sesaat, pergantian dari tumit ke ujung, fase lepas tanah, pergantian kamera dan sambungan loop.
