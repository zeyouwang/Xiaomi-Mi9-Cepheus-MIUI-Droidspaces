# Paket rilis dan sumbernya

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

Semua jalur mengacu pada [RC1](RELEASE.md). Sumber di repositori Git sudah diekstrak. Paket unduhan menyertakan susunan direktori yang diperlukan saat dijalankan. Jauhkan boot pribadi dari repositori dan riwayat commit.

## Memeriksa unduhan

Di direktori utama repositori, masukkan satu atau beberapa jalur berkas. Pertahankan nama aslinya. Alat baca-saja ini memakai pustaka standar Python 3.10+ untuk memeriksa [daftar hash di repositori](../../../releases/v1.0.0-rc1/SHA256SUMS), lalu daftar berkas di dalam tiap ZIP.

```bash
python3 -I tools/check-downloads.py "$HOME/Downloads/Mi9-Cepheus-RC1-Magisk.zip"
```

Di Windows gunakan `py -3 -I tools\check-downloads.py` diikuti jalur, atau bandingkan hasil `Get-FileHash` dengan daftar. Kecocokan hash memeriksa isi unduhan. Verifikasi sumber dan uji perangkat tetap diperlukan.

## Membandingkan dengan sumber asal

Salinan Git lengkap dapat langsung dikompilasi. Untuk mengulang pemasangan patch, terutama jika AOSP membuat ulang arsip dengan penanda waktu berbeda, lihat [rekonstruksi luring](RECONSTRUCT.md). [Skrip rekonstruksi](../../../tools/reconstruct.py) memeriksa isi sumber, daftar berkas, dan izin eksekusi. Skrip memerlukan direktori baru dan membiarkan `source/` yang ada tetap utuh.

## Memilih alat

| Tujuan | Sumber | Masukan |
| --- | --- | --- |
| Kompilasi dari Git | [Skrip utama](../../../build.sh), [kompilasi kernel dan WLAN](../../../source/scripts/build.sh) | Repositori lengkap dan lingkungan kompilasi Linux |
| ZIP Developer luring | [Skrip pengembang](../../../tools/developer/build.sh) | Simpan `cepheus-miui-droidspaces-src-rc1.tar.gz` di samping skrip bawaan |
| Pengemasan di Windows | [Sumber C#](../../../tools/windows/Mi9Boot.cs), [perintah kompilasi](../../../tools/windows/build-windows.cmd) | Kompiler .NET Framework, `dist` Prebuilt, dan templat sendiri |
| Pengemasan dengan Python | [Skrip Python](../../../tools/portable/make-image.py) | `dist` Prebuilt, serta `third_party/avb` bila perlu |
| Membuat ulang ZIP untuk ponsel | [Panduan sumber pemasang](INSTALLER.md) | ZIP Prebuilt terverifikasi, kompiler silang ARM64, dan pustaka statis bawaan |
| Ekspor cadangan yang ada | [Skrip Windows opsional](../../../tools/magisk/BackupOnly.ps1) | Ponsel yang lolos pemeriksaan awal, ADB USB, direktori pribadi |
| Menyiapkan layanan Debian | [Skrip penerapan](../../../source/deploy/) | Debian ARM64 yang sudah berjalan dalam Droidspaces |

### ZIP Developer dan salinan Git

Dalam paket ZIP, jalankan `build.sh extract` untuk memeriksa arsip dan daftar berkas sebelum mengekstrak. [Direktori source](SOURCE.md) di Git sudah terbuka sehingga tahap `extract` dilewati. Keduanya menggunakan `source/scripts/build.sh` dan [uji pengemasan boot](../../../source/tests/boot.py) yang sama.

Sumber aplikasi desktop ada di ZIP luar paket Developer. Sumber pemasang Magisk tersedia sebagai ZIP terpisah. Pemasang memerlukan hash kernel Prebuilt yang sudah ditetapkan. Metadata volume modul bisa berubah saat kompilasi ulang. Gunakan [alat penerapan](DEPLOY.md) untuk hasil Anda sendiri dan jangan langsung mengganti kernel dalam ZIP.

---

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
