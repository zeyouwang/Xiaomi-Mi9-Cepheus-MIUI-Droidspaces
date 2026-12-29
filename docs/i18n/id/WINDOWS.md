# Membuat citra boot pribadi di Windows

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

[Unduh ZIP Prebuilt](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) · [Daftar SHA-256](../../../releases/v1.0.0-rc1/SHA256SUMS) · [Opsi pemasangan di ponsel](MAGISK.md)

Jika Magisk 31.1 sudah aktif di kernel bawaan, baca opsi pemasangan di ponsel terlebih dahulu. Aplikasi desktop bekerja dengan berkas lokal bagi pengguna yang memiliki templat boot sendiri dan ingin memeriksa hasilnya di komputer.

## Persiapan

- Xiaomi Mi 9 standar dengan bootloader terbuka, MIUI Tiongkok `V12.5.6.0.RFACNXM`, Android 11.
- Citra boot dari kernel bawaan versi yang sama di ponsel sendiri, ditambal dengan Magisk 31.1. Simpan salinan pabrik dan cadangan yang dapat di-boot secara terpisah. Hanya format tertentu diterima. Hindari citra tambalan milik orang lain.
- Windows 64 bit dan .NET Framework 4.x. Aplikasi desktop tidak memerlukan administrator, WSL, atau Python. Program ini tidak ditandatangani secara digital. Berhenti jika sumbernya meragukan atau hash tidak cocok.

## Aplikasi desktop

1. Verifikasi SHA-256 unduhan lalu ekstrak seluruh paket termasuk `dist` dan `third_party`.
2. Buka `Mi9Boot.exe`, pilih citra boot Magisk sendiri dan lokasi keluaran pribadi di luar paket.
3. Folder baru `Mi9-Private-…` akan memuat `trial.img` dan `SHA256SUMS`. Jika templat ditolak, periksa kembali firmware, kernel semula dan asal citra. Jangan mengedit nilai hash.

Jalankan perintah berikut di direktori utama Prebuilt untuk memeriksa alat dan muatannya saja.

```powershell
.\Mi9Boot.exe --verify
```

## Baris perintah Python

Gunakan Python 3.10 atau lebih baru di direktori hasil ekstraksi lengkap. Ganti jalur contoh. Direktori induk harus ada dan subdirektori keluaran belum boleh ada.

```bash
python3 -I make-image.py /private/own-magisk.img /private/new-result
```

Di Windows Anda juga bisa menggunakan `py -3`. Opsi `--with-footer` menghasilkan tambahan `boot-unsigned.img` dan memeriksa data verifikasi internal boot dengan alat AOSP yang disertakan.

| Berkas | Fungsi |
| --- | --- |
| `dist/Image-dtb` | Muatan kernel siap pakai. Jangan tulis langsung ke boot. |
| `dist/build.json` | Versi kompilasi, modul, pohon perangkat, dan hash |
| `trial.img` | Citra boot sementara pribadi. Tidak dapat digunakan sebagai cadangan partisi lengkap. |
| `boot-unsigned.img` | Citra partisi opsional 128 MiB tanpa tanda tangan produsen |

Keluaran dapat memuat informasi pribadi. Jangan masukkan folder keluaran, citra, atau cadangan ke repositori. Verifikasi berkas hanya memastikan pengemasan sesuai. Kemampuan boot memerlukan uji perangkat.

## Membuat ulang dan membandingkan

Gunakan [kode C#](../../../tools/windows/Mi9Boot.cs) dan [skrip kompilasi](../../../tools/windows/build-windows.cmd) di Windows dengan kompiler .NET Framework. Buat `Mi9Boot.exe` dalam salinan kerja terpisah lalu letakkan di direktori utama paket uji. Skrip menolak menimpa keluaran lama.

[Skrip Python](../../../tools/portable/make-image.py) memerlukan `dist/` di sampingnya serta `third_party/avb/` jika menambahkan informasi verifikasi. Keduanya memakai hash tetap dari RC1 Prebuilt. Untuk kernel hasil kompilasi sendiri, gunakan [alat paket sumber](../../../source/deploy/prepare-boot.py) dan [panduannya](DEPLOY.md).

---

Berikutnya · [Menyiapkan penerapan di perangkat sendiri](DEPLOY.md)

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
