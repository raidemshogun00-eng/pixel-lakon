# Transisi gerak dan revisi terkendali

## Rancang berdasarkan kontak

Pilih titik keluar yang masuk akal dari clip asal dan pose awal yang mendukung berat di clip tujuan. Pisahkan kaki dekat dan jauh. Tandai bagian sepatu yang menahan beban, lalu gambar kaki yang masih melangkah. Atur putaran bahu, tekukan siku, pergelangan, kepala dan rambut setelah lintasan pinggul benar. Uji ujung gerak dan posisi diam di kedua sisi.

- Untuk berhenti, kurangi jarak gerak akar secara bertahap. Biarkan bahu dan tas meneruskan gerak singkat setelah pinggul melambat. Turunkan kaki ayun sampai ikut menapak. Hindari langsung menempelkan pose netral.
- Untuk berangkat, pindahkan pusat berat ke kaki tumpu, tekuk lutut dan angkat tumit kaki ayun dahulu. Pertahankan arah pandang. Beri keterlambatan satu pose pada ujung rambut, pakaian dan tas.
- Untuk tangan, kunci bahu dan panjang lengan. Bentuk lintasan pergelangan dengan mengubah siku. Gambarkan ibu jari serta orientasi telapak untuk sudut penting. Periksa ruang antara pipi dan tangan. Gunakan jeda singkat pada puncak sapaan.
- Untuk walk ke run, pilih fase kaki yang sama ketika tumpuan berubah. Perpendek waktu tumpuan sebelum memulai fase melayang. Buat kunci penghubung bila sudut badan berubah jauh. Jangan menempelkan transisi contoh untuk gait dengan fase berbeda.

## Jalankan uji sebelum dan sesudah

Butuhkan model design.json, poses.json serta jadwal frame dari references/gerak.md. Jadwal setiap sampel memuat n, ms dalam milidetik sejak awal, pivot layar, clip dan pose. Untuk kamera bergerak, tambahkan camera sebagai offset dunia. Tandai cut pada frame pertama setelah pindah adegan. Pisahkan jendela di kedua sisinya. Tentukan jendela berdasarkan peralihan yang penting. Nilai di bawah adalah contoh adegan senja. Kalibrasikan pada kecepatan, ukuran dan desain proyek.

~~~json
{
  "contactTolerance": 0,
  "checks": [{
    "name": "mengerem",
    "from": 42, "to": 46,
    "sampleMs": 80, "ankleY": 3, "wristDistance": 6,
    "patch": [[43,"brake",0,0,0],[44,"brake",1,-1,0],[45,"brake",2,0,0]]
  }]
}
~~~

from dan to inklusif dan bernomor dari nol. Dalam jendela tersebut, ukur perubahan vertikal pergelangan kaki serta jarak pergelangan tangan dalam dua dimensi. Normalisasi ke sampleMs agar langkah dengan durasi berbeda sebanding. Gerakan cepat yang disengaja boleh diberi batas artistik lain. Jarak setiap titik dihitung di ruang dunia. Ambang gerak tubuh terpisah dari toleransi selisih pergelangan pada segmen flat.

Setiap usulan patch berisi [nomor frame, nama clip, nomor pose, delta X pivot, delta Y pivot]. Sediakan hanya kunci yang sudah digambar. Jangan mengganti ujung jendela, menggunakan indeks yang sama dua kali atau mengubah waktu diam-diam. Hilangkan patch untuk diagnosis saja. Kirim jadwal yang menyimpan keputusan aktor. Bangun ulang efek dan metadata turunan seperti bayangan setelah mengganti pose.

~~~sh
python SKILL_ROOT/scripts/retake.py film/gambar film/qa/transisi/rough.json film/qa/transisi/bridges.json audit_gerak
~~~

1. Periksa before, candidate dan final pada report.json. Untuk jendela yang gagal, skrip mencoba pose penghubung yang ditentukan. Catat at, rawPx, peak dan limit tiap anggota tubuh. Ulangi uji kontak pada jadwal penuh. Periksa juga ujung sepatu pada gambar.
2. Status accepted memakai usulan hanya bila semua batas lulus, masih ada tumpuan terukur dan bagian tumpuan yang semula stabil di luar perubahan tetap tertutup. Status unchanged mempertahankan jadwal awal yang lolos. Status needs_review mengembalikan jadwal awal dan kode keluar 2. Gambar ulang usulan, lalu coba lagi di folder baru. Tidak ada penggantian pose otomatis tanpa kunci eksplisit.
3. Hasil yang dipilih selalu disimpan ke timeline.json. candidate.json hanya berisi percobaan. Jaga versi lama untuk pembanding. Periksa ulang awal dan akhir secara visual, berikan perhatian pada gerak kamera, tabrakan aksesori, fase kaki dan jeda. Gunakan pemeriksa pada references/perbandingan.md.

## Contoh yang bisa direproduksi

Raras mengakhiri walk pada pose 6 saat kaki jauh menyentuh lantai. Clip brake berisi tiga cel masing-masing 80 ms pada F43–45. Clip wave berjalan pada F46–77 dengan 14 pose selama 2.560 ms. Clip depart berada di F78–80. Sambung kembali pada walk pose 9. Jadwal ini sengaja mempertahankan kaki jauh di x 269 selama rentang F43–82. Kamera dan kecepatan panorama tetap.

Ukur jendela F42–46 dan F77–81. Kedua jendela mencakup pose sebelum dan sesudah penggantian. Periksa langkah, bentuk anggota tubuh dan oklusi secara terpisah. Catat jika kaki menapak datar tidak terdeteksi. Uji sendi tidak menghitung kontak lengkung telapak dari gambar dan tidak menilai rasa gerak.
