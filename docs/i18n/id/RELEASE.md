# Memilih berkas RC1 untuk Mi 9

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

Rilis ini untuk Xiaomi Mi 9 standar (`cepheus`) dengan MIUI Tiongkok `V12.5.6.0.RFACNXM` dan Android 11. Versi kernel dalam paket adalah `4.14.190-perf-mi9ds`.

Pengelola menguji kernel RC1 ini pada Mi 9. MIUI menyala dengan normal. Buka kunci dengan sidik jari, penerimaan sinyal seluler, koneksi Wi-Fi, dan panggilan suara berfungsi normal. Tidak ada kendala dalam penggunaan sehari-hari.

> [!WARNING]
> Pemasang Magisk masih eksperimental. Penulisan dan pemulihan otomatis baru diuji lewat simulasi. Pemulihan dari cadangan eksternal belum diuji pada ponsel. Periksa model, versi firmware, dan cadangan yang disimpan di luar ponsel. Jangan gunakan pemasang langsung jika sudah memakai kernel kustom. Menghapus modul tidak akan mengembalikan partisi `boot` sebelumnya.

## Daftar unduhan

| Berkas | Kegunaan |
| --- | --- |
| [Mi9-Cepheus-RC1-Magisk.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) | Pemasang di ponsel, revisi 2. Memerlukan kernel bawaan `4.14.180-perf-gb24d113` dan Magisk 31.1 resmi yang sudah aktif. Pemasang membaca boot ponsel secara langsung. |
| [Mi9-Cepheus-RC1-Developer.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) | Paket pengembang untuk Linux atau WSL 2. Berisi sumber kernel dan WLAN terpisah secara lengkap, enam kelompok patch, alat penerapan, sumber aplikasi Windows, dan skrip kompilasi luring. |
| [Mi9-Cepheus-RC1-Prebuilt.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) | Aplikasi Windows dan alat baris perintah Python untuk membuat citra pribadi di komputer dari templat Magisk milik sendiri. |
| [Mi9-Cepheus-RC1-Installer-Source.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) | Sumber pemasang Magisk serta dependensi statis. Gunakan bersama ZIP Prebuilt untuk membuat ulang pemasang. Jangan tulis berkas ini ke perangkat. |
| [BackupOnly.ps1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/BackupOnly.ps1) | Skrip Windows opsional untuk mengekspor cadangan modul lewat USB menggunakan ADB yang sudah ada. |
| [SHA256SUMS](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/SHA256SUMS) | Nilai SHA-256 kelima berkas di atas. Tersedia juga [salinan di repositori](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/blob/v1.0.0-rc1/releases/v1.0.0-rc1/SHA256SUMS). |

## Sebelum menggunakan paket

- **Di ponsel**, baca [pemasangan, pencadangan, dan pemulihan](MAGISK.md). Hanya pilih ZIP Magisk pada halaman Modul. Tahap awal memeriksa perangkat dan membuat cadangan. Ekspor dan verifikasi salinannya sebelum menyalakan ulang untuk mengaktifkan modul. Ketukan pertama pada Aksi menampilkan peringatan. Ketukan kedua setelah 3 hingga 90 detik menulis ke boot jika pemeriksaan berhasil.
- **Untuk pengembangan**, ekstrak hanya ZIP luar paket Developer. Biarkan arsip sumber di dalamnya utuh lalu jalankan `bash build.sh check`. ZIP Source code otomatis dari GitHub memiliki susunan berbeda.
- **Untuk Linux**, pasang sendiri Droidspaces, Debian, dan desktop. Lihat [penerapan Debian](DEPLOY.md) serta [catatan perangkat](FIELD.md).

[Hasil pengujian](STATUS.md) · [Sumber dan patch](SOURCE.md) · [Asal kode dan lisensi](SOURCES.md) · [Halaman rilis asli GitHub dalam bahasa Mandarin](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/tag/v1.0.0-rc1)

---

Berikutnya · [Memasang RC1 lewat Magisk dan memulihkan Xiaomi Mi 9](MAGISK.md)

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
