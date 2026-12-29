# Kompilasi dari kode sumber

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

Disarankan menggunakan sistem berkas Linux asli pada Ubuntu 22.04 x86_64. Pada WSL 2 gunakan direktori home Linux agar kapitalisasi, tautan simbolis, dan izin tidak terpengaruh oleh NTFS. Sediakan sekitar 12 GiB untuk kompilasi dan tambahan 2 GiB untuk mengulangi patch. Periksa juga sisa ruang volume Windows yang memuat cakram virtual.

## Lingkungan

`configs/ubuntu-packages.txt` mencatat versi utama pada lingkungan uji. Administrator memasang dependensi terlebih dahulu. Kompilasi dapat berjalan luring.

```bash
sudo apt update
sudo apt install build-essential bc bison flex libssl-dev libelf-dev libncurses-dev python3 python-is-python3 gcc-aarch64-linux-gnu gcc-arm-linux-gnueabi clang-14 lld-14 clang lld llvm make device-tree-compiler libfdt-dev lz4 file patch cpio xz-utils unzip zip zlib1g-dev kmod e2fsprogs git openssl
clang --version
ld.lld --version
```

Gunakan akun biasa dari direktori utama paket sumber dengan jalur keluaran baru, pribadi, dan tepercaya. Pakai huruf atau angka ASCII dan `_-.` untuk tiap nama, dengan garis miring sebagai pemisah direktori.

```bash
export OUT="$HOME/cepheus-out"
export JOBS=6
bash scripts/build.sh all
```

Untuk memisahkan tahapan, jalankan `bash scripts/build.sh kernel` dengan tujuan baru, lalu `bash scripts/build.sh finish` memakai `OUT` yang sama. Hindari mencampur keluaran sementara dari kompilasi berbeda.

1. Salin sumber, buat masukan sementara, jalankan `olddefconfig`, dan bandingkan konfigurasi bita demi bita. Tahap pertama menghasilkan kernel, DTBO, modul, dan `Module.symvers`. Volume modul belum dibuat.
2. Kompilasi WLAN terpisah terhadap tabel simbol pertama. Pohon kernel juga memiliki salinan driver, tetapi volume memakai versi dalam `wlan/`. Berkas keluarannya `qca_cld3_wlan.ko`, dengan nama internal `wlan`.
3. Ikuti `configs/modules.json` untuk menghapus bagian debug dan memeriksa nama internal, vermagic, dependensi, serta CRC simbol impor. Masukkan 34 driver dan 4 indeks ke ext4 32 MiB. Baca ulang berkas dan label SELinux lalu buat pohon dm-verity dan data terkompresi.
4. Tautkan ulang dan bandingkan modul dalam volume dengan modul hasil tahap ini. Periksa konfigurasi, ID platform, parameter pemasangan vendor, dan simpul baru pada 4 DTB. Simpul awalnya dinonaktifkan dan ditangani driver awal setelah pemeriksaan berhasil. Jalur pemasangan dan pemetaan khusus untuk firmware ini.
5. Periksa `$OUT/dist/build.json` dan `$OUT/dist/Image-dtb`. Berkas kedua adalah muatan kernel Xiaomi tanpa header boot Android dan ramdisk. Jangan tulis berkas sementara dalam `obj/` ke ponsel.

UUID ext4 dan penanda waktu dapat berubah setiap kompilasi sehingga pohon hash dan data terkompresi ikut berubah. Yang diuji ialah kesesuaian sumber dan antarmuka. Reproduksi biner secara persis perlu diuji tersendiri. Jangan gunakan volume terkompresi atau header buatan dari kompilasi lain.

## Penerapan ulang secara luring (opsional)

Empat arsip asal tidak diperlukan untuk kompilasi langsung. Untuk audit patch, siapkan arsip yang nama dan SHA-256-nya sesuai `configs/upstream.sha256`. Arsip kernel serta WLAN memiliki direktori teratas. Dua arsip AOSP berawal di akar proyek. Jika pengemasan ulang mengubah hash, baca [panduan rekonstruksi](RECONSTRUCT.md) tanpa melewati verifikasi.

```bash
bash scripts/replay.sh "$HOME/cepheus-archives" "$HOME/cepheus-replayed"
```

Skrip memeriksa arsip, menerapkan patch mengikuti `patches/series`, lalu membandingkan daftar jalur, isi, bit eksekusi, dan tautan simbolis. Kelompok `01` hingga `06` saling bergantung. Jangan terapkan ulang ke pohon yang sudah digabung. Bila ada berkas hilang, periksa ekstraksi atau penyalinan di Windows serta aturan pengabaian Git.

---

Berikutnya · [Asal kode, patch, dan cakupan distribusi](SOURCES.md)

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
