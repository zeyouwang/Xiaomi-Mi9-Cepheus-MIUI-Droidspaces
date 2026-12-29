# Memasang RC1 lewat Magisk dan memulihkan Xiaomi Mi 9

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

[ZIP yang dipilih di ponsel](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) · [Nilai pemeriksaan](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/SHA256SUMS) · [Sumber pemasang](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) · [Sumber kernel lengkap](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) · [Tinjauan sebelum publikasi](REVIEW.md)

> [!WARNING]
> **MIUI berhasil dijalankan dengan kernel RC1 pada Mi 9 dan penggunaan sehari-hari berjalan lancar.** Pemasang Magisk masih eksperimental. Penulisan dan pemulihan otomatis baru diuji lewat simulasi. Lanjutkan hanya jika Anda dapat memulihkan perangkat melalui USB Fastboot. Berhenti jika Anda sudah memakai kernel kustom. Bila hanya memerlukan Linux, periksa apakah kernel saat ini sudah mendukung Droidspaces.

Pemasang membaca boot yang sedang digunakan, mempertahankan ramdisk Magisk, mengganti kernel dengan `4.14.190-perf-mi9ds`, serta memperbarui header dan data verifikasi. Anda tidak perlu mengekstrak, menambal, atau mengunggah boot pribadi. Droidspaces, Debian, dan desktop memiliki [prosedur terpisah](DEPLOY.md).

## Periksa seluruh persyaratan

| Bagian | Syarat |
| --- | --- |
| Model | Xiaomi Mi 9 standar `cepheus`. Model lain, termasuk 9 Pro 5G dan 9 SE, tidak termasuk. |
| Sistem | MIUI Tiongkok `V12.5.6.0.RFACNXM`, Android 11, ARM64, bootloader sudah dibuka kuncinya |
| Kondisi awal | Kernel bawaan `4.14.180-perf-gb24d113` dengan Magisk 31.1 resmi yang berfungsi dan akses root aktif |
| Partisi | Non-A/B, boot 128 MiB. Nama partisi, jalur perangkat, dan struktur citra harus sesuai. |
| Persiapan | Baterai di atas 50%, sebaiknya tersedia minimal 1 GiB di partisi data. Cadangkan data pribadi dan pastikan komputer mengenali ponsel dalam mode Fastboot melalui USB. |

Memasang APK Magisk saja belum cukup. Jika perlu, ikuti [panduan resmi Magisk](https://topjohnwu.github.io/Magisk/install.html). Simpan boot pabrik yang belum diubah secara terpisah. Jangan memakai citra hasil tambalan ponsel lain meskipun modelnya sama. Jangan mengubah properti, mengganti nilai hash, menghapus berkas status, atau melonggarkan keamanan untuk melewati pemeriksaan.

## 1. Pilih ZIP dan buat cadangan

Gunakan revisi 2 (`versionCode=2`). Revisi 1 memeriksa versi kernel bawaan yang keliru.

1. Unduh dari sumber tepercaya. Jangan ekstrak atau kompres ulang ZIP. Di Windows, bandingkan hasil `Get-FileHash .\Mi9-Cepheus-RC1-Magisk.zip -Algorithm SHA256` dengan nilai di bawah. Hentikan jika berbeda.
2. Buka **Magisk → Modul → Pasang dari penyimpanan** dan pilih `Mi9-Cepheus-RC1-Magisk.zip`. Hindari pembaruan MIUI, recovery, dan menu penambalan citra.
3. Tunggu `预检通过` (pemeriksaan awal berhasil). Tahap ini menyiapkan modul dan cadangan. **Belum ada penulisan ke partisi boot.** Berhenti jika muncul kesalahan.

```text
751cabb0969f8e219a7b84a434587acb0679d1b57f5449a1e4dc438dbd65bf99  Mi9-Cepheus-RC1-Magisk.zip
```

## 2. Periksa cadangan di komputer sebelum memulai ulang

Deskripsi singkat modul menyebut ekspor setelah ponsel dimulai ulang. Ikuti petunjuk saat pemeriksaan awal dan **selesaikan penyalinan serta verifikasi sebelum memulai ulang untuk pertama kalinya**.

Cadangan ada di `/data/adb/mi9-cepheus-rc1/`, terpisah dari modul. `boot-before.img` berisi partisi boot ponsel ini tepat sebelum pemasangan, **dengan Magisk yang sudah terpasang**. Pertahankan juga citra pabrik yang belum diubah.

- **Ekspor manual** menggunakan pengelola berkas tepercaya dengan akses root. Salin `boot-before.img` dan `ready.sha256` ke folder pribadi yang tidak disinkronkan di komputer. Ukuran citra harus `134217728` bita. SHA-256 harus sama dengan baris `boot-before.img` dalam `ready.sha256`. Baris `candidate.img` adalah perkiraan hash hasil akhir. Tidak ada berkas kandidat yang perlu disalin.
- **Ekspor opsional di Windows** menggunakan [Android Platform-Tools](https://developer.android.com/tools/releases/platform-tools) dan [BackupOnly.ps1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/BackupOnly.ps1). Sebelum menjalankannya, cocokkan SHA-256 skrip dengan [daftar checksum RC1](../../../releases/v1.0.0-rc1/SHA256SUMS). Hubungkan hanya ponsel ini melalui USB. Izinkan proses debug USB dan permintaan root untuk shell hanya pada komputer tepercaya. Buka PowerShell di folder skrip dan ganti kedua contoh jalur dengan jalur ADB dan folder cadangan yang sudah ada. Sediakan setidaknya 1.5 GiB di folder pribadi lokal tanpa sinkronisasi. Jika kebijakan sistem menolak skrip tanpa tanda tangan, gunakan ekspor manual.

```powershell
.\BackupOnly.ps1 -AdbPath 'C:\platform-tools\adb.exe' -Directory 'D:\PrivateBackups'
```

Skrip memeriksa model dan firmware lalu membaca cadangan serta catatan verifikasi modul. Skrip tidak membuka perangkat blok boot secara langsung. Ekspor yang berhasil menghasilkan folder `mi9-private-…` dengan `boot-before.img` dan `SHA256SUMS` untuk citra itu saja. Jangan gunakan `UNVERIFIED.part`. **Jika salinan tidak dapat diverifikasi, jangan menulis ke boot.**

Setelah verifikasi, mulai ulang ponsel secara normal satu kali untuk mengaktifkan modul. Kernel lama seharusnya masih berjalan. Berhenti jika muncul masalah saat boot ini.

## 3. Pahami tombol Aksi

1. Setelah boot selesai, temukan `小米 9 RC1 内核` (kernel Mi 9 RC1) di halaman Modul Magisk. Ketukan pertama pada `操作` (Aksi) menjalankan pemeriksaan, menampilkan peringatan, dan menyimpan status konfirmasi untuk sesi boot ini. Pesan `尚未刷写。再次操作将直接修改 boot 分区` berarti penulisan belum dilakukan dan aksi berikutnya akan mengubah partisi boot.
2. Hanya jika Anda benar-benar hendak menulis, memiliki salinan terverifikasi di komputer, dan tahu cara memulihkannya, ketuk lagi **3 hingga 90 detik setelah peringatan**. Penulisan boot dimulai segera setelah pemeriksaan berhasil. Jaga daya tetap tersambung. Jangan keluar atau memulai ulang. Untuk membatalkan, biarkan tombol selama lebih dari 90 detik. Ketukan berikutnya akan menampilkan peringatan lagi. Jangan mengetuk berulang kali.
3. Mulai ulang secara manual hanya jika `boot 写入和读回一致，尚未重启。` (hasil penulisan dan pembacaan ulang cocok, ponsel belum dimulai ulang) muncul **dan** modul selesai dengan sukses. Di MIUI, pastikan `uname -r` menunjukkan `4.14.190-perf-mi9ds`. Uji Magisk, Wi-Fi, kamera, data seluler, dan kontainer. Layar beranda saja belum membuktikan kernel baru berjalan.

## Kegagalan dan pemulihan

| Kondisi atau pesan asli | Tindakan |
| --- | --- |
| Pemeriksaan gagal atau berhenti setelah ketukan pertama | Jangan ketuk lagi. Modul boleh dihapus hanya jika Anda yakin belum ada percobaan penulisan. Simpan cadangan. |
| `写入失败。已恢复原 boot 并读回确认。` | Penulisan gagal. Pemasang melaporkan boot semula sudah dipulihkan dan dibaca ulang. Berhenti, simpan pesan, dan tinjau cara pemulihan. |
| `危险：恢复未验证。`, `读回一致但关闭异常。`, interupsi, atau hasil tidak jelas | Pemulihan belum terverifikasi atau terjadi kesalahan saat menutup perangkat. **Jangan memulai ulang secara normal atau mencoba lagi.** Pertahankan daya, amankan cadangan eksternal, dan siapkan USB Fastboot. |
| Ponsel gagal boot atau ingin kembali ke kernel lama | Masuk ke Fastboot bootloader. Pastikan nama produk `cepheus` dan cocokkan SHA-256 salinan `boot-before.img` dari ponsel yang sama. Pulihkan hanya cadangan lengkap itu ke partisi `boot` ponsel ini. Berhenti jika identitas, cadangan, atau keadaan perangkat meragukan. |

**Menghapus modul tidak membatalkan penulisan partisi.** Pemasang memblokir pengulangan penulisan. Jangan hapus catatan transaksi, menghapus data, menulis ZIP atau `Image-dtb` langsung ke partisi, mengubah partisi lain, atau mengunci kembali bootloader.

## Batas pengujian

- Kernel sama dengan [paket Prebuilt](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip). Tidak berisi citra MIUI, boot pribadi, atau Magisk. Tidak ada mulai ulang otomatis ataupun tugas menulis saat boot. Konfirmasi memakai [aksi modul Magisk](https://topjohnwu.github.io/Magisk/guides.html).
- Pengujian dilakukan dengan QEMU ARM64, GPT virtual, properti Android tiruan, dan ramdisk sintetis. Setelah seluruh partisi dibaca ulang, alat AOSP memeriksa deskriptor internal tanpa tanda tangan, hash, kernel, dan ramdisk. Data di kedua sisi partisi virtual tetap sama. Tidak ada tanda tangan produsen.
- Saat terjadi satu kesalahan penulisan, seluruh 128 MiB berhasil dikembalikan persis seperti semula. Pada kegagalan berulang, pemulihan tetap belum terverifikasi dan percobaan ulang ditolak. Putus daya, proses terhenti, atau kerusakan perangkat dapat menghalangi pemulihan. Ekspor Windows diuji lewat simulasi luring.
- Antarmuka Magisk sebenarnya, izin sistem, penulisan UFS, boot dingin RC1, dan pemulihan dari cadangan eksternal belum diuji. Periksa [hasil pengujian](STATUS.md) sebelum menggunakan rilis percobaan ini.

---

Berikutnya · [Membuat citra boot pribadi di Windows](WINDOWS.md)

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
