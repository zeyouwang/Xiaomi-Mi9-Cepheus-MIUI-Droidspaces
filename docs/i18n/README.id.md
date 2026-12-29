<h1 align="center">Debian di Xiaomi Mi 9 dengan MIUI</h1>

<p align="center"><strong>Xiaomi Mi 9 (cepheus) · MIUI 12.5 · Droidspaces · Debian ARM64</strong></p>

<p align="center">
  <a href="README.en.md">English</a> ·
  <a href="../../README.md">简体中文</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.ja.md">日本語</a> ·
  <strong>Bahasa Indonesia</strong> ·
  <a href="README.pt-BR.md">Português</a> ·
  <a href="README.fr.md">Français</a>
</p>

Saat dinyalakan, ponsel tetap masuk ke MIUI. Debian berjalan di latar belakang melalui Droidspaces. Dari komputer, Anda bisa mengelola layanan lewat SSH atau membuka desktop XFCE berbahasa Mandarin lewat VNC. Repositori ini berisi penyesuaian kernel, cara memuat driver pada awal proses boot, patch, alat kompilasi, dan catatan penerapan.

[Rilis RC1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/tag/v1.0.0-rc1) · [Pemasangan dan pemulihan (Inggris)](../../docs/MAGISK.en.md) · [Unduhan pendamping](#unduhan-pendamping) · [Panduan kompilasi](../../source/docs/BUILD.md) · [Catatan perangkat](../../notes/README.md) · [Hasil pengujian](../../docs/STATUS.md) · [Tinjauan sebelum publikasi](../../docs/RELEASE-REVIEW.md)

> [!WARNING]
> **RC1 masih eksperimental.** Debian, Docker, dan aplikasi OpenGL dengan Adreno 640 berjalan pada perangkat prototipe. Kernel dan pemasang RC1 yang dibagikan di sini baru diuji di komputer. Proses boot dan pemulihan pada ponsel fisik belum diverifikasi. Menulis ke partisi `boot` dapat membuat ponsel gagal menyala. Hentikan proses jika Anda sudah memakai kernel kustom, belum memiliki cadangan terverifikasi di luar ponsel, atau tidak dapat melakukan pemulihan melalui USB Fastboot.

## Pilih langkah awal

**Hanya ingin menjalankan Debian?** Periksa dukungan kernel di Droidspaces terlebih dahulu. Jika akses root dan kernel yang kompatibel sudah tersedia, langsung buka [unduhan pendamping](#unduhan-pendamping). Sebagian besar dokumen teknis terperinci tersedia dalam bahasa Mandarin dengan aksara sederhana.

| Tujuan | Unduhan atau panduan | Langkah pertama |
| --- | --- | --- |
| Memasang kernel di ponsel | [ZIP Magisk · 20.70 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) | [Periksa kompatibilitas dan cara pemulihan](../../docs/MAGISK.en.md). Pilih ZIP tanpa mengekstraknya. Pemasang membaca citra boot milik ponsel ini. |
| Mengompilasi atau mengubah kode secara luring | [ZIP pengembang · 212.45 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) | Ekstrak ZIP terluar saja. Biarkan arsip sumber di dalamnya tetap utuh. Jalankan `bash build.sh check` di direktori paket. |
| Menggunakan Droidspaces yang sudah berjalan | [Penyiapan Debian](../../source/docs/DEPLOY.md) · [Desktop dan GPU](../../notes/docs/debian-notes.md) | Periksa kontainer dan layanan terlebih dahulu. |
| Membuat citra pribadi di komputer | [Paket siap pakai untuk Windows · 20.71 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) | Gunakan [templat Magisk milik Anda sendiri](../../docs/WINDOWS.md) di komputer. |

[Daftar SHA-256](../../releases/v1.0.0-rc1/SHA256SUMS) · [ZIP kode sumber pemasang](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) · [Alat ekspor cadangan Windows (opsional)](../../tools/magisk/BackupOnly.ps1) · [Verifikasi unduhan dan daftar alat](../../tools/README.md)

## Syarat pemasang Magisk

| Komponen | Persyaratan atau hasil |
| --- | --- |
| Perangkat | Xiaomi Mi 9 standar `cepheus`, Snapdragon 855. Tidak mendukung 9 SE dan 9 Pro 5G. |
| Firmware | MIUI versi Tiongkok `V12.5.6.0.RFACNXM`, Android 11, ARM64, bootloader sudah terbuka |
| Kondisi awal | Kernel bawaan `4.14.180-perf-gb24d113` dan Magisk 31.1 resmi yang sudah aktif |
| Partisi | Non-A/B, `boot` berukuran 128 MiB. Pastikan komputer mengenali ponsel melalui USB Fastboot. |
| Hasil | Kernel RC1 `4.14.190-perf-mi9ds` dengan MIUI dan ramdisk Magisk milik ponsel tetap dipertahankan |
| Diperoleh terpisah | MIUI, citra boot pribadi, Magisk, Droidspaces, rootfs Debian, dan APK pihak ketiga |

Memilih ZIP di menu Modul Magisk menjalankan pemeriksaan awal dan pencadangan. **Salin `boot-before.img` ke komputer, lalu verifikasi ukuran (134217728 bita) dan SHA-256 sebelum memulai ulang untuk mengaktifkan modul.** Ketukan pertama pada **Aksi (Action)** menampilkan peringatan. Ketukan kedua dalam selang 3 hingga 90 detik akan menulis ke `boot` jika pemeriksaan lolos. **Menghapus modul tidak memulihkan kernel lama.** Baca [panduan pemulihan](../../docs/MAGISK.en.md) dan [petunjuk asli dalam bahasa Mandarin](../../docs/MAGISK.md) terlebih dahulu.

## Unduhan pendamping

Dengan akses root dan kernel yang sesuai, cukup siapkan Droidspaces dan satu citra Debian. Tambahkan AVNC untuk melihat XFCE di ponsel. RC1 tidak menyertakan APK atau citra sistem berikut. Klik nama proyek untuk membuka kode sumber atau nomor versi untuk membuka halaman rilis pengembang. Pilih berkas yang sesuai di **Assets**. Versi lain perlu diuji secara terpisah.

| Proyek asal | Versi dan berkas yang dicatat | Kegunaan |
| --- | --- | --- |
| [Droidspaces](https://github.com/ravindu644/Droidspaces-OSS) | [7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) · `Droidspaces-universal-v7.6.0.apk` | Mengelola kontainer di Android. Ikuti [panduan resmi](https://www.droidspaces.org/docs/installation-android.html) untuk memberikan izin dan memasang komponen latar belakang. |
| [Droidspaces rootfs](https://github.com/Droidspaces/Droidspaces-rootfs-builder) | [20261227-045649](https://github.com/Droidspaces/Droidspaces-rootfs-builder/releases/tag/v20261227-045649) · Debian 13 XFCE ARM64 | Impor satu kali. Lewati jika Anda sudah memiliki kontainer Debian. |
| [AVNC](https://github.com/gujjwal00/avnc) | [3.3.1](https://github.com/gujjwal00/avnc/releases/tag/v3.3.1) · `AVNC-3.3.1.apk` | Menghubungkan ponsel ke TigerVNC di Debian. Opsional jika hanya memakai SSH. |
| [Magisk](https://github.com/topjohnwu/Magisk) | [31.1](https://github.com/topjohnwu/Magisk/releases/tag/v31.1) · `Magisk-v31.1.apk` | Akses root harus aktif. Memasang APK saja belum cukup. Lihat [persyaratan](../../docs/MAGISK.md). |
| [Anland](https://github.com/SuperTurtleDev/anland) | [5.24](https://github.com/SuperTurtleDev/anland/releases/tag/5.24) · `Anland-v5.24.apk` | Pilihan untuk [Wayland](https://www.droidspaces.org/docs/anland.html). Tidak diperlukan untuk XFCE melalui VNC. |
| [Tessera Linux](https://github.com/daryan044/tessera-linux) | [0.10.0](https://github.com/daryan044/tessera-linux/releases/tag/v0.10.0) · `tessera-v0.10.0.apk` | Lingkungan Linux terpisah. Lewati jika hanya ingin satu Debian di Droidspaces. |

Pilih Debian 13 XFCE (`aarch64`) di **Repository** atau impor berkas di bawah ini secara manual. Pilih satu cara saja. Katalog aplikasi dapat berubah. Gunakan berkas berikut untuk mereproduksi lingkungan acuan.

```text
Debian-13-XFCE-Droidspaces-rootfs-aarch64-20261227-v20261227-045649.tar.xz
SHA-256  2166d5e4d64c6693c369c1e7b3b93b5271a3078af09d1721b6ca5da011c9c978
```

Setelah kontainer aktif, ikuti [panduan Debian](../../source/docs/DEPLOY.md) untuk menyiapkan SSH dan desktop. Di komputer Anda dapat menggunakan [OpenSSH](https://www.openssh.com/) dan [TigerVNC Viewer](https://github.com/TigerVNC/tigervnc/releases). Lihat [catatan koneksi](../../notes/docs/debian-notes.md).

## Kompilasi dari Git

Gunakan Ubuntu 22.04 x86_64 atau WSL 2 dengan Clang / LLD 14 dan Python 3.10+. Pasang [dependensi kompilasi](../../source/docs/BUILD.md) dan sediakan ruang kosong setidaknya 12 GiB. Gunakan akun biasa di sistem berkas Linux karena ada tautan simbolis dan nama khusus Windows seperti `aux.c`. Di WSL, gunakan direktori home Linux. Repositori privat membutuhkan hak akses.

```bash
cd "$HOME"
git clone --branch v1.0.0-rc1 --depth 1 https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces.git mi9-rc1
cd mi9-rc1
bash build.sh check
JOBS=6 OUT="$HOME/mi9-rc1-out" bash build.sh
```

`check` memeriksa manifes, tautan simbolis, izin eksekusi, dan dependensi. Kompilasi penuh membangun kernel dan driver WLAN terpisah, membuat volume driver, menautkan ulang kernel, lalu menguji pengemasan menggunakan ramdisk simulasi. Proses ini tidak terhubung ke ponsel. Tentukan direktori keluaran yang belum ada. Setelah mengubah kode, pilih `OUT` baru dan jalankan `bash build.sh edited`.

**Jangan pernah menulis `dist/Image-dtb` langsung ke partisi.** Berkas ini tidak memiliki header boot Android maupun ramdisk ponsel. Periksa `dist/build.json` dan `dist/SHA256SUMS`. ZIP pengembang mendukung `check`, `extract`, `edited`, serta kompilasi penuh. Struktur ZIP Source code otomatis dari GitHub berbeda.

## Isi repositori

| Lokasi | Isi |
| --- | --- |
| [Kernel](../../source/kernel/) · [WLAN](../../source/wlan/) | Kernel yang disesuaikan dan driver Wi-Fi yang dikompilasi terpisah |
| [Konfigurasi](../../source/configs/cepheus.config) · [Enam kelompok patch](../../source/patches/series) · [Rekonstruksi dari hulu](../../docs/RECONSTRUCT.md) | Perubahan untuk kontainer, audio, layar, volume modul, dan platform. Semuanya sudah diterapkan. |
| [Skrip kompilasi](../../source/scripts/build.sh) · [Pembuat volume](../../source/scripts/volume.py) | Kompilasi, pemeriksaan simbol, volume driver awal, dan device tree |
| [Alat penerapan](../../source/deploy/) · [Contoh SSH](../../source/deploy/ssh-config.example) | Layanan desktop, VNC, penerusan SSH, dan pemeriksaan GPU |
| [Pemasang Magisk](../../tools/magisk/) · [Windows](../../tools/windows/) · [Python](../../tools/portable/) | Sumber paket dan petunjuk pembuatan ulang |
| [Catatan teknis](../../notes/README.md) · [Daftar pemeriksaan](../../notes/docs/validation.md) | Kompatibilitas driver saat boot, MIUI, Debian, dan pengujian desktop |

MIUI dan Debian memakai kernel yang sama. Volume hanya-baca menyimpan 34 modul dan 4 indeks dari kompilasi yang sama agar urutan pemuatan driver MIUI tetap terjaga. WLAN tetap berupa modul. Namespace IPC dan antrean pesan POSIX diaktifkan. System V IPC dinonaktifkan demi kompatibilitas Android. Uji aplikasi yang membutuhkannya secara terpisah.

## Lisensi dan masukan

[Cakupan lisensi](../../LICENSE.md) · [Asal kode dan patch](../../source/docs/SOURCES.md) · [COPYING kernel](../../source/kernel/COPYING) · [Dependensi pemasang](../../tools/magisk/licenses/)

Alat mandiri orisinal karya `zeyouwang` menggunakan [MIT](../../LICENSES/MIT.txt). Dokumentasi orisinal dan terjemahan menggunakan [CC BY 4.0](../../LICENSES/CC-BY-4.0.txt). Kernel, patch turunan, dan komponen pihak ketiga mengikuti ketentuan masing-masing. Syarat distribusi ulang firmware perangkat keras dan satu header driver masih [ditinjau](../../docs/RELEASE-REVIEW.md).

[Laporkan masalah atau berkontribusi](../../CONTRIBUTING.md). Sertakan nama kode perangkat, versi firmware, kernel dan perangkat lunak, tahap yang gagal, serta ringkasan galat yang sudah dibersihkan dari data pribadi. Jangan unggah citra boot, log mentah, kata sandi, kunci privat, atau identitas perangkat.
