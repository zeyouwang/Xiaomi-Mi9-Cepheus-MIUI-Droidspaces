# Berkontribusi pada proyek

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

[Beranda bahasa Indonesia](../README.id.md) · [Dokumentasi](INDEX.md) · [Cakupan lisensi](LICENSE.md) · [Tinjauan rilis](REVIEW.md)

## Melaporkan masalah

Baca dahulu [catatan pengujian](STATUS.md) dan [daftar periksa](CHECKLIST.md). Gejala serupa bisa muncul pada tahap yang berbeda. Tentukan langkah terakhir yang benar-benar berhasil. Jangan mengulangi proses flash atau penulisan yang gagal hanya untuk membuat laporan.

| Informasi | Yang perlu dicantumkan |
| --- | --- |
| Versi | Nama kode perangkat, wilayah dan versi lengkap MIUI, versi Android dan kernel yang sedang berjalan |
| Sumber | Commit atau nama paket, tag rilis, revisi pemasang dan versi alat terkait |
| Tahap | Pemeriksaan, kompilasi, pencadangan, konfirmasi pertama, pembacaan ulang hasil tulis, boot dingin, kontainer atau desktop |
| Perilaku | Langkah minimal, hasil yang diharapkan dan yang terjadi, beberapa baris galat yang sudah disamarkan serta keadaan terakhir yang berfungsi |
| Bukti | Komputer, simulasi, ponsel pengembangan atau pengujian rilis yang persis sama pada perangkat fisik. Tandai bagian yang belum diuji. |

**Jangan bagikan** citra boot, ramdisk, salinan partisi, log mentah, nomor seri, IMEI, MAC dan alamat jaringan, kode QR, kata sandi, kunci atau tangkapan layar dengan jalur pribadi. Jika ragu, berikan ringkasan berkas saja. Hindari memublikasikan rincian keamanan yang dapat dimanfaatkan untuk serangan atau data pribadi asli pada laporan terbuka.

## Kode dan dokumentasi

1. Jelaskan alasan perubahan dan cara mengujinya. Cantumkan proyek asal, commit yang tepat, cakupan dan pemberitahuan yang berlaku. Pertahankan atribusi dan lisensi. Tandai perubahan kernel beserta tanggalnya. Hanya kirim karya yang berhak Anda sumbangkan.
2. Periksa berkas yang belum dilacak dan perubahan yang siap di-commit. Simpan hasil kompilasi, arsip asli dan berkas perangkat di luar repositori. Untuk perubahan yang menulis ke perangkat, dokumentasikan kegagalan dan cara memeriksa pemulihan. Bedakan hasil simulasi dari hasil pada perangkat fisik.
3. Perbarui halaman pengantar dan panduan bahasa Mandarin sederhana, Inggris, Turki, Jepang, Indonesia, Portugis dan Prancis secara bersamaan. Pertahankan perintah, model perangkat, checksum, peringatan dan cakupan. Pastikan tautan seperti [pemasangan dan pemulihan](MAGISK.md) tetap dalam bahasa pilihan pembaca.
4. Jalankan pemeriksaan luring berikut dari salinan repositori lengkap. Pemeriksaan mencakup tautan proyek dan nilai penting dalam semua bahasa. Periksa ketersediaan tautan luar secara terpisah.

```bash
python3 -I -B tools/check-docs.py
git diff --check
```

Untuk sumber RC1 yang belum diubah, jalankan `bash build.sh check` di Linux. Untuk perubahan, gunakan direktori baru dan `bash build.sh edited`, lalu tinjau perubahan secara terpisah. Pertahankan manifes dan tag asli RC1. Saat membuat rilis baru, perbarui sumber, patch, checksum dan cakupan pengujian secara bersamaan.

---

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
