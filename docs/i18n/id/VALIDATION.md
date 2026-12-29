# Catatan verifikasi paket sumber RC1

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

| Pemeriksaan | Hasil |
| --- | --- |
| Ubuntu 22.04.5, Clang dan LLD 14 | Pengguna biasa menyelesaikan penautan dengan `build.sh kernel` lalu `build.sh finish`. |
| Konfigurasi | `olddefconfig`, `.config` akhir, dan IKCONFIG tertanam sesuai konfigurasi yang disertakan. |
| Penerapan dari basis bersih | Empat SHA-256 arsip sesuai. Enam kelompok patch mencakup 147 entri. Kernel memiliki 70.841 entri termasuk 45 tautan. WLAN memiliki 2.815 entri. Isi, bit eksekusi, dan target tautan cocok. |
| Modul | Sebanyak 12.744 ekspor, 34 modul terpilih, dan 3.243 impor berversi diperiksa satu per satu. WLAN terpisah `5.2.022.3Y`. |
| Volume driver baca-saja | Pemeriksaan ext4 luring berhasil. Sebanyak 38 berkas, izin direktori, dan label dibaca ulang. Pohon verifikasi sepanjang 266.240 bita yang dibuat mandiri dengan AOSP avbtool beserta hash akarnya cocok. |
| Pohon perangkat dan kernel | Ada 4 DTB, dua versi masing-masing untuk platform 339 dan 361. `wait,avb` vendor tetap ada. Simpul baru cocok dengan hash volume, kedua kelompok properti kecerahan tinggi sidik jari tersedia. |
| Pengemasan lokal | Kernel hasil kompilasi, baris perintah tiruan, dan ramdisk sintetis menguji header v1, penggantian nama, pengisi, dan pembacaan ulang. Footer AVB tanpa tanda tangan diperiksa. Tiga jenis templat tidak sah ditolak. |
| Skrip penerapan | Sintaks Python dan shell diperiksa. Belum ada pemasangan atau mulai ulang pada ponsel baru. |

## Hal yang masih harus diuji

- Kompiler mengeluarkan peringatan dari sumber awal maupun kode adaptasi. Data pengukuran Qualcomm RTIC yang sesuai tidak dibuat. Perilaku rantai boot lain belum diketahui.
- Komputer tidak dapat membuktikan urutan pemuatan nyata MIUI, siaga panjang, penguat audio, panggilan SIM, data seluler, suhu, regresi sidik jari, atau pemulihan gangguan. Citra simulasi tidak membuktikan templat Magisk nyata bisa boot.
- Prototipe dan rilis berbeda pada penanda versi, pembuatan volume driver, dan beberapa pengaturan awal. Templat VNC rilis hanya mendengarkan loopback kontainer. Atur autentikasi SSH, izin Droidspaces, mulai otomatis, rootfs, dan Mesa pada perangkat.
- Kompilasi ulang secara terpisah berhasil. Pengelola sudah menguji boot dan penggunaan harian kernel RC1 yang dirilis pada Mi 9. Hasil biner identik di komputer berbeda serta penulisan oleh pemasang Magisk pada perangkat fisik belum diverifikasi.

## Privasi

Distribusi meliputi sumber, konfigurasi, patch, alat, lisensi, dan panduan. Jangan kirim direktori kerja, cakram WSL, log Android, nomor seri, alamat jaringan, kredensial, jalur pribadi, kunci privat, boot sebenarnya, ramdisk, atau citra hasil. Sertifikat uji publik dan atribusi pengelola pihak ketiga dalam kernel berasal dari sumber asal. Periksa salinan bersih sebelum commit.

---

Berikutnya · [Menjalankan Debian dan Docker dengan Droidspaces sambil mempertahankan MIUI di Mi 9](FIELD.md)

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
