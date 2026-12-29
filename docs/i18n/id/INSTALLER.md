# Membuat ulang pemasang Magisk Mi 9 RC1

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

Sumber ini menghasilkan ZIP untuk ponsel. **Jangan memasang ZIP sumber melalui Magisk.** Kompilasi dan audit dilakukan di komputer. Kernel RC1 sudah diuji pada ponsel, sedangkan penulisan dan pemulihan oleh pemasang baru diuji lewat simulasi.

## Membuat ulang dari paket RC1

Gunakan akun biasa di Linux atau WSL 2. Lingkungan acuan memakai Ubuntu 22.04, Python 3.10.12, zlib 1.2.11, AArch64 GCC 11.4.0, dan binutils 2.38. Siapkan Bash, Python 3.10+, coreutils, dpkg, gcc-aarch64-linux-gnu, binutils-aarch64-linux-gnu, serta linux-libc-dev-arm64-cross. Ekstrak pada sistem berkas Linux dengan akhir baris LF. Letakkan `Mi9-Cepheus-RC1-Prebuilt.zip` yang masih utuh satu direktori di atasnya.

```bash
sha256sum -c SHA256SUMS
python3 -I -B pack.py ../Mi9-Cepheus-RC1-Prebuilt.zip ../rebuilt.zip
sha256sum ../rebuilt.zip
```

Skrip hanya menerima jalur keluaran baru dan menolak menimpa berkas. Pilih jalur ASCII tanpa spasi untuk direktori sementara alat kompilasi. Skrip memeriksa hash pustaka statis lalu mengekstraknya ke lokasi sementara. Akses jaringan dan pemasangan paket ARM64 tidak diperlukan. Nilai acuan berikut dapat berubah bila versi kompiler atau pustaka kompresi berbeda.

| Berkas | SHA-256 |
| --- | --- |
| Mi9-Cepheus-RC1-Prebuilt.zip | `0c829093a3c0ee82c0933a3f0c955365ae03a207468286870384481da3c79545` |
| dist/Image-dtb | `ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8` |
| Mi9-Cepheus-RC1-Magisk.zip | `751cabb0969f8e219a7b84a434587acb0679d1b57f5449a1e4dc438dbd65bf99` |
| Mi9-Cepheus-RC1-Developer.zip | `500355c4a8d188b1393f4543279306ce792219d938df6ebe870c14c4e1cee576` |

`Mi9-Cepheus-RC1-Developer.zip` dari rilis yang sama memuat panduan kompilasi kernel dan driver lengkap serta arsip `cepheus-miui-droidspaces-src-rc1.tar.gz`. Alat kompilasi dan metadata sistem berkas memengaruhi hasil kompilasi ulang. Pemasang hanya memakai muatan Prebuilt yang sudah diverifikasi. Kernel lain berada di luar cakupan rilis ini.

## Audit luring

`boot.c` memproses format Android v1 di memori. Alat audit Linux memakai header pengembangan OpenSSL dan `libcrypto`. Alat ini hanya membaca dua berkas lokal biasa tanpa menautkan kode akses perangkat. Berikan citra lengkap 128 MiB milik sendiri sebelum pemasangan, lalu `dist/Image-dtb` dari Prebuilt. Gunakan direktori lokal pribadi. Bandingkan perkiraan SHA-256 seluruh partisi keluaran dengan baris kedua `ready.sha256` di ponsel. Audit tidak menghasilkan citra pribadi.

```bash
cc -DHOST_AUDIT -O2 -Wall -Wextra -Wno-deprecated-declarations boot.c audit.c -lcrypto -o ../mi9-audit
../mi9-audit /private/boot-before.img /private/dist/Image-dtb
```

## Cara kerja dan batasannya

- `module/customize.sh` menilai lingkungan dan memanggil `runner prepare` tanpa membuka partisi untuk ditulis. `guard.sh` membatasi target dan memeriksa hash program. `module/action.sh` hanya dijalankan melalui tindakan pengguna. Tidak ada skrip penulisan saat boot.
- `boot.c` memeriksa kernel bawaan, parameter MIUI, init Magisk 31.1, dan struktur CPIO. Ramdisk dipertahankan. Hanya metadata internal tanpa tanda tangan dengan format tertentu yang diterima. Header Android v1, kernel, panjang, dan hash diperbarui. Pemasang tidak membuat tanda tangan Xiaomi atau mengubah vbmeta eksternal.
- `device.c` menentukan identitas, ukuran, dan jalur partisi. Cadangan dibuat sekali. Setiap operasi memeriksa partisi saat ini, cadangan pribadi, dan hash target. Setelah dua konfirmasi dalam sesi boot yang sama, awal transaksi dicatat, blok yang berbeda diperbarui, lalu halaman header ditulis terakhir. Seluruh partisi disinkronkan dan dibaca ulang. Jika gagal, pemasang mencoba memulihkan. Jika pemulihan gagal, status dipertahankan dan proses berhenti. Putus daya bisa mengganggu transaksi.
- Alat Windows opsional `BackupOnly.ps1` memakai klien ADB USB tepercaya yang ditentukan untuk membaca cadangan dan catatan verifikasi. Alat ini terpisah dari ZIP Magisk. Jangan bagikan hasil ekspor atau log pribadi.
- `deps` memuat dependensi Debian ARM64 `libmd-dev 1.1.0-2+b1` dan `musl-dev 1.2.5-3.1~deb13u1`. Nilai hash ditetapkan di `compile.sh`. Lihat `licenses` untuk ketentuan kernel dan pihak ketiga serta [lisensi terkini](LICENSE.md) untuk karya asli yang masih tertulis menunggu keputusan dalam arsip lama.
- Baca [persyaratan, penggunaan dan pemulihan](MAGISK.md), [panduan pengembangan modul Magisk](https://topjohnwu.github.io/Magisk/guides.html), serta [skrip pemasangan v31.1](https://github.com/topjohnwu/Magisk/blob/v31.1/scripts/util_functions.sh).

---

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
