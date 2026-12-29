# Hasil pengujian RC1

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

[Berkas rilis](RELEASE.md) · [Daftar hash](../../../releases/v1.0.0-rc1/SHA256SUMS) · [Catatan ponsel pengembangan](FIELD.md)

**Kernel RC1 sudah diuji pada Xiaomi Mi 9.** Pengelola proyek menguji kernel rilis `4.14.190-perf-mi9ds` pada Mi 9 versi Tiongkok (`cepheus`) dengan MIUI `V12.5.6.0.RFACNXM`. MIUI menyala dengan normal. Buka kunci dengan sidik jari, penerimaan sinyal seluler, koneksi Wi-Fi, dan panggilan suara berfungsi normal. Tidak ada kendala dalam penggunaan sehari-hari.

Kompilasi dari salinan Git yang bersih berhasil. Citra boot dikemas dan diperiksa di komputer. Pemasang Magisk masih eksperimental. Penulisan dan pemulihan otomatis baru diuji lewat simulasi. Pemulihan dari cadangan eksternal belum diuji pada ponsel.

## Hasil kompilasi ulang

| Bagian | Hasil |
| --- | --- |
| Basis sumber | Pohon `source` pada [commit sumber pertama](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/commit/63005fd8082f09fea0e7b992f17022c29094ad52) adalah `04c7e8939c4ad2249dda894231aad4817ce750f9`. |
| Kelengkapan | 73.648 berkas biasa dan 45 tautan simbolis terverifikasi, termasuk pemeriksaan 404 izin eksekusi. Daftar itu sendiri dihitung terpisah. |
| Lingkungan | Ubuntu 22.04 x86_64, WSL 2, Clang 14.0.0, LLD 14, akun biasa. `build.sh` di akar salinan baru dengan `JOBS=9`. |
| Kernel dan driver | `4.14.190-perf-mi9ds`, 34 modul terpilih, 12.744 ekspor dan 3.243 impor berversi diperiksa. |
| Perbandingan | SHA-256 dari 34 modul dan 4 indeks hasil kompilasi ulang cocok dengan `dist/build.json` Prebuilt. Empat DTB, volume tertanam, dan konfigurasi lolos. |
| Citra | Penautan kedua dan uji pengemasan boot simulasi berhasil. Hash keseluruhan `Image-dtb` berbeda dari Prebuilt sehingga belum ada bukti reproduksi biner persis. |
| Windows | `Mi9Boot.exe` bawaan dan hasil kompilasi kode C# sama-sama lolos `--verify`. Skrip USB opsional menjalani 9 uji transfer tiruan luring. |
| Pemasang | Pembuatan ulang luring dari Installer-Source dan Prebuilt dengan hash tetap menghasilkan ZIP Magisk yang identik dengan lampiran. |

Ada peringatan kompiler. UUID ext4 dan waktu dapat memengaruhi volume, pohon hash, dan hash citra akhir. Modul, indeks, konfigurasi, dan pohon perangkat sudah diperiksa, namun belum semua perbedaan biner ditelusuri penyebabnya. Jangan mengganti muatan pemasang dengan hash tetap dengan kernel sendiri. Lihat [catatan verifikasi awal](VALIDATION.md) dan [panduan kompilasi](BUILD.md).

## Pemasang Magisk revisi 2

Revisi 1 keliru mengharapkan `4.14.190-perf` sebagai kernel pabrik sehingga menolak perangkat asli. Revisi 2 memakai `4.14.180-perf-gb24d113` berdasarkan citra pabrik, cadangan Magisk yang sesuai, dan hasil pembacaan ponsel. Versi masukan simulasi diperoleh secara independen dari kernel pabrik terverifikasi. Versi keliru dan kernel yang sudah diganti juga diuji. Hanya `versionCode=2` yang didistribusikan.

QEMU ARM64 dijalankan tanpa jaringan atau akses langsung ke perangkat fisik. Uji menggunakan GPT virtual, properti Android tiruan, ramdisk sintetis, dan cakram data virtual terpisah. Antarmuka Magisk dan sebagian titik masuk panggilan sistem disimulasikan. Citra boot pribadi lengkap tidak digunakan sebagai cakram uji.

| Skenario | Pengamatan |
| --- | --- |
| Alur normal | Pemeriksaan awal menyimpan cadangan. Ketukan pertama tidak menulis boot. Konfirmasi kedua menulis lalu membandingkan pembacaan seluruh 128 MiB. |
| Pemeriksaan independen | Alat AOSP memeriksa deskriptor internal tanpa tanda tangan dan hash. Kernel serta ramdisk diekstrak dan diperiksa. Data di kedua sisi partisi tetap sama. |
| Masukan salah | Semua 16 uji penolakan jalur normal lolos. Alat audit baca-saja juga menolak 12 jenis kerusakan termasuk header, hash, muatan keliru, dan berkas terpotong. |
| Ketukan tak sengaja | Penanda dari sesi boot lain tidak berlaku. Setelah 90 detik hanya peringatan yang diulang. Catatan transaksi yang diubah ditolak. |
| Satu kesalahan penulisan | Pemulihan dan pembacaan ulang dilakukan. Pembandingan luring atas 128 MiB data asli cocok persis dan penulisan ulang diblokir. |
| Kesalahan terus-menerus | Pemasang melaporkan pemulihan belum terverifikasi, mempertahankan status dan menolak percobaan ulang. Tidak ada jaminan pemulihan jika daya putus, proses dihentikan, atau perangkat rusak. |

Pengujian pada perangkat mencakup proses boot normal dan penggunaan sehari-hari. Antarmuka dan izin Magisk, penulisan ke UFS, regresi perangkat keras, serta pemulihan dari cadangan eksternal masih perlu diuji secara terpisah. Pengukuran Qualcomm RTIC yang sesuai tidak dibuat. Verifikasi internal tidak memberikan tanda tangan produsen. Penghapusan modul tidak membatalkan penulisan. Baca [pencadangan dan pemulihan](MAGISK.md).

## Ponsel pengembangan

Proyek awal mempertahankan MIUI pada satu Mi 9 dan menjalankan Debian, Docker, serta XFCE berbahasa Mandarin di Droidspaces. Wi-Fi, SSH, VNC, mulai otomatis layanan dan pembacaan piksel GPU diuji. Pemilik kemudian melaporkan Bluetooth, sidik jari, kamera, audio, panggilan SIM, data seluler, dan pemakaian harian berjalan normal. Belum ada pengukuran daya, suhu, atau kestabilan jangka panjang dengan beban, durasi dan lingkungan seragam.

RC1 mengubah akhiran versi kernel, pengemasan, dan beberapa pengaturan awal. Hasil perangkat pengembangan tidak menjamin perangkat lain dapat boot dengan rilis ini. Gunakan [daftar penerimaan bertahap](CHECKLIST.md) untuk setiap model atau versi.

---

Berikutnya · [Catatan verifikasi paket sumber RC1](VALIDATION.md)

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
