# Menjalankan Droidspaces dan Debian di Mi 9 sambil mempertahankan MIUI

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

Paket sumber RC1 memuat seluruh kernel `cepheus`, sumber WLAN terpisah, patch penyesuaian, alat kompilasi luring, dan contoh penerapan. Targetnya MIUI Tiongkok `V12.5.6.0.RFACNXM`, Android 11, Magisk 31.1, dan Droidspaces 7.6.0. Paket sumber tidak menyertakan citra siap tulis.

**Status** — Kernel rilis `4.14.190-perf-mi9ds` berhasil dikompilasi di komputer. Pemeriksaan modul, pohon perangkat, dan pengemasan boot simulasi berhasil. Versi pengembangan terdahulu menjalankan MIUI, Debian, dan desktop pada satu ponsel. RC1 ini belum diuji pada perangkat fisik. Model lain, ponsel dengan platform serupa, dan firmware lain memerlukan pengujian tersendiri.

## Mulai cepat

Ekstrak di sistem berkas Linux pada Linux atau WSL 2. Jika hanya terlihat direktori `kit` di Windows, itu salinan untuk dibaca. Arsip `.tar.gz` di sebelahnya memuat sumber lengkap, inventaris, dan hak akses. Mulai di direktori tempat arsip rilis berada.

```bash
sha256sum -c SHA256SUMS
tar -xzf cepheus-miui-droidspaces-src-rc1.tar.gz -C "$HOME"
cd "$HOME/cepheus-miui-droidspaces-rc1"
python3 -I scripts/verify.py
```

Siapkan dependensi sesuai [panduan kompilasi](BUILD.md), lalu jalankan sebagai pengguna biasa. Pilih direktori keluaran yang belum ada.

```bash
export OUT="$HOME/cepheus-out"
export JOBS=6
bash scripts/build.sh all
python3 -I tests/boot.py "$OUT/dist"
```

Kompilasi cukup memakai sumber dalam paket. Uji menggunakan ramdisk simulasi tanpa terhubung ke ponsel. `Image-dtb` hanya bagian kernel dari citra boot. Jangan tulis langsung ke partisi mana pun.

## Panduan menurut tujuan

| Tujuan | Rujukan |
| --- | --- |
| Membaca kode lengkap | [kernel/](../../../source/kernel/), [wlan/](../../../source/wlan/) |
| Memahami penyesuaian | [Asal dan perubahan](SOURCES.md), [urutan patch](../../../source/patches/series), [konfigurasi kernel](../../../source/configs/cepheus.config) |
| Mengulangi kompilasi dan penerapan patch | [Panduan kompilasi](BUILD.md), [skrip kompilasi](../../../source/scripts/build.sh), [pembuat volume modul](../../../source/scripts/volume.py) |
| Templat pribadi, SSH, desktop Mandarin, GPU | [Penerapan](DEPLOY.md), [alat pengemasan lokal](../../../source/deploy/prepare-boot.py) |
| Memeriksa batas uji | [Catatan verifikasi](VALIDATION.md) |

## Mengapa penautan dilakukan dua kali?

MIUI meminta driver seperti audio sejak awal boot Android. Modul bawaan belum tentu cocok setelah konfigurasi kernel berubah. Kompilasi pertama menghasilkan kernel, modul, dan tabel simbol yang sebenarnya. Driver WLAN terpilih dikompilasi terpisah terhadap tabel itu. Skrip menyusun volume baca-saja berdasarkan nama berkas dan dependensi MIUI, membentuk data verifikasi, lalu menautkan kernel lagi. Pohon perangkat dan kernel memakai hash volume yang sama. Komputer dapat menangkap kesalahan umum. Urutan awal dan perilaku perangkat keras tetap perlu diuji di ponsel.

Lisensi dan atribusi asal dipertahankan. Periksa [asal kode dan cakupan distribusi](SOURCES.md) serta [ketentuan karya asli](LICENSE.md) yang diputuskan setelah pengemasan RC1.

---

Berikutnya · [Kompilasi dari kode sumber](BUILD.md)

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
