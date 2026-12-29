# Tinjauan sebelum memublikasikan RC1

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

[Beranda Indonesia](../README.id.md) · [Kompilasi ulang dan simulasi](STATUS.md) · [Rekonstruksi](RECONSTRUCT.md) · [Cakupan lisensi](LICENSE.md)

**Per 29 Desember 2026, sebaiknya tunda membuka repositori lengkap dan lampiran biner hingga tinjauan distribusi selesai.** Pertimbangkan edisi patch tanpa pohon sumber asal lengkap atau kernel jadi. Keputusan membuka kode terpisah dari penetapan pemasang sebagai rilis stabil. Penulisan dan penerjemahan dokumen tidak memerlukan perubahan partisi.

## Temuan dan tindak lanjut

| Lingkup | Yang diperiksa | Sebelum publikasi |
| --- | --- | --- |
| Karya asli | Alat mandiri asli memakai MIT. Dokumentasi dan terjemahan asli memakai CC BY 4.0. Kernel, patch, dan pihak ketiga mengikuti ketentuan masing-masing. | Sertakan [penjelasan lisensi](LICENSE.md), teks lengkap yang berlaku, pemberitahuan dan atribusi pihak ketiga pada paket berikut. Catatan keputusan tertunda di RC1 menggambarkan waktu pengemasan. |
| Berkas dan riwayat | Pemindaian pola pada 70.458 objek berkas Git unik dari 3 commit sebelum tinjauan tidak menemukan pola jalur pribadi, identitas perangkat, kunci privat atau token umum yang dipilih. Alamat privasi GitHub kontributor diperiksa. | Periksa lagi commit akhir, cabang, tag, aset dan riwayat kolaborasi. Pemindaian terbatas pada pola terpilih. |
| Asal dan rekonstruksi | Empat arsip asli lolos. Enam kelompok patch mencakup 147 entri. Hasil 70.841 entri kernel dan 2.815 WLAN cocok dengan pohon acuan. | Pastikan asal, lisensi, tanda perubahan dan tanggal tiap berkas. Pertahankan [tabel asal](SOURCES.md) dan sumber terkait. |
| Lampiran | Ukuran dan SHA-256 enam aset cocok dengan GitHub. Daftar internal empat ZIP lolos. Paket Developer setelah diekstrak cocok dengan Git. | Pertahankan hubungan tag, [daftar hash](../../../releases/v1.0.0-rc1/SHA256SUMS), dan lampiran asli. Jangan mengganti isi di balik tautan unduhan lama. |
| Pemasang | Rekonstruksi luring dari Installer-Source dan Prebuilt tetap menghasilkan ZIP Magisk yang identik. | Deskripsi ringkas dan pemeriksaan awal berbeda dalam waktu pencadangan. Ikuti [panduan](MAGISK.md) dan verifikasi salinan luar sebelum mulai ulang pertama. Selaraskan deskripsi dan uji lagi pada paket berikut. |
| Perangkat fisik | Pengelola mengonfirmasi bahwa MIUI menyala dan berfungsi normal pada Mi 9 dengan kernel RC1. Penulisan dan pemulihan otomatis oleh pemasang revisi 2 baru diuji lewat simulasi. | Pertahankan penanda percobaan. Dokumentasikan pemasangan, boot dingin, pemulihan dan regresi perangkat keras versi yang sama dengan [daftar pemeriksaan](CHECKLIST.md). |

## Kompilasi dari paket patch terpisah

Kami mulai dari calon paket patch mandiri di cakram RAM tanpa salinan kernel atau WLAN yang sudah diekstrak. Dua arsip GitHub diperiksa dengan hash penuh dan dua arsip AOSP diambil ulang. Kami menjalankan [alat rekonstruksi](../../../tools/reconstruct.py), `bash build.sh check` lalu kompilasi lengkap tanpa menyambungkan ponsel.

- Hasil rekonstruksi lolos pemeriksaan 73.648 berkas biasa, 45 tautan simbolis dan 404 izin eksekusi. Sembilan jenis masukan salah ditolak sesuai harapan, meliputi direktori yang sudah ada, lokasi salah, perubahan isi dan izin, jalur ganda, tautan, jalur di luar batas, arsip berubah dan patch berubah.
- Di Ubuntu 22.04 dengan Clang / LLD 14 dan `JOBS=9`, kompilasi penuh memerlukan 555 detik. Hash 34 modul dan 4 indeks cocok dengan Prebuilt. Pemeriksaan 3.243 impor, 12.744 ekspor, 4 DTB serta pengemasan boot simulasi lolos.
- Log memuat 847 kemunculan `warning:` termasuk pengulangan. Belum ada pengelompokan menurut tingkat keparahan atau penghapusan duplikat. Hash volume driver dan `Image-dtb` berbeda dari versi siap pakai. Hasil ini belum membuktikan reproduksi biner identik atau boot ponsel. Jangan langsung mengganti muatan tetap. Lihat [hasil kompilasi](STATUS.md).

| Perbandingan | SHA-256 |
| --- | --- |
| ZIP calon paket patch lokal, tidak dilampirkan pada RC1 | `7ccf88bbe7610da19c7eb288ca7a484c3cf5392a3cdb2bdac453307d04bf6a4f` |
| `Image-dtb` hasil kompilasi dari calon tersebut | `96637b1edb36a38a454e0b8d6c8917f41895510c55b0e1f80c2f4f152718500f` |
| `Image-dtb` bawaan RC1 Prebuilt | `ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8` |

## Memeriksa asal patch

[Tabel perbandingan 147 berkas](../../../docs/PATCHES.tsv) memuat penambahan dan perubahan terhadap basis tetap, hash awal dan akhir, serta berkas identik di proyek rujukan lain. `kernel` menandai basis SM8150. `dtc` dan `libufdt` adalah dua subpohon AOSP. Sumber lainnya adalah MiCode Android R, MiCode audio-kernel, dan linux-exfat-oot pada [tabel revisi](SOURCES.md).

| Kelompok patch | Baru | Diubah | Identik dengan rujukan lain |
| --- | ---: | ---: | ---: |
| 01 · Kompilasi | 0 | 7 | 0 |
| 02 · Kontainer dan sistem berkas | 16 | 7 | 16 |
| 03 · Audio | 32 | 17 | 33 |
| 04 · Layar | 1 | 4 | 0 |
| 05 · Volume driver | 7 | 2 | 0 |
| 06 · Platform | 37 | 17 | 42 |
| Jumlah | 93 | 54 | 91 |

- Kecocokan membandingkan isi akhir seluruh berkas. Beberapa Makefile identik ditemukan pada banyak jalur sehingga tabel mencantumkan kandidatnya. Tidak adanya kecocokan tidak membuktikan kepengarangan. Kolom SPDX hanya mencatat apakah pengenal tersedia.
- Empat berkas baru memiliki nama atau jalur terkait di sumber rujukan namun isinya berbeda. Periksa Kconfig exFAT, Kbuild tas256x, antrean pesan audio, sensor jarak dan pemberitahuan aslinya. Contohnya, [xlogchar.c MiCode](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/0c9888aa2373958ae38787ed84b803701f73f0a1/drivers/char/xlogchar.c) mencantumkan penulis awal. [Implementasi lokal](../../../source/kernel/drivers/char/xlogchar.c) berbeda dan bertanda GPL-2.0-only. Periksa riwayat adaptasi untuk menentukan perlunya atribusi tambahan.
- Delapan berkas baru lainnya terutama terkait volume driver, pemuatan awal dan tampilan sidik jari. Tinjau bersama perubahan kernel dan pisahkan dari alat MIT mandiri.
- 2026-12-29 merupakan tanggal tinjauan dan perakitan RC1. Catat tanggal perubahan sebenarnya untuk tiap berkas secara terpisah.

## Berkas yang memengaruhi cakupan distribusi

Hal-hal ini memerlukan klarifikasi ketentuan distribusi dan tidak menyimpulkan adanya pelanggaran. Sumber asal adalah [kmou424 SM8150 `073dc077f092`](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098). Berkas berikut identik dengan arsip asli dan tidak berubah oleh keenam kelompok patch.

1. Awal [header QCA6390](../../../source/kernel/drivers/staging/fw-api/hw/qca6390/v1/tlv_tag_def.h) memuat izin penyalinan dan distribusi sekaligus pernyataan pembatasan pengungkapan. [Berkas asal](https://github.com/kmou424/android_kernel_xiaomi_sm8150/blob/073dc077f092daafa947b85fd87b0a5516339098/drivers/staging/fw-api/hw/qca6390/v1/tlv_tag_def.h) juga memuat keduanya. Konfirmasikan ketentuan dengan pengelola asal atau pilih distribusi yang mengecualikan berkas dan riwayatnya. Menghapus pemberitahuan tidak menyelesaikan masalah.
2. [Direktori firmware layar sentuh](../../../source/kernel/firmware/) berisi `st_fts_f1.ftb.ihex`, `goodix_gt9886_cfg_f11.bin.ihex` dan `goodix_gt9886_fw_f11.bin.ihex`. [Aturan kompilasi](../../../source/kernel/firmware/Makefile) dan [konfigurasi](../../../source/configs/cepheus.config) mengaktifkan ST FTS, sedangkan Goodix GTX8 nonaktif. Setelah Intel HEX disusun sesuai alamat, seluruh 109.012 bita data ST ditemukan di `Image-dtb` yang sama pada paket Magisk dan Prebuilt. SHA-256-nya `d36f5b2eee2b2a5faa2720f41ba187cc42933ed88f86392f135891089dc77dc6`. Urutan lengkap kedua data Goodix tidak ditemukan secara bersebelahan. Direktori asal tidak memuat ketentuan distribusi terpisah untuk ketiganya.
3. Tinjau pula [larik firmware FTS](../../../source/kernel/drivers/input/touchscreen/fts_521/fts_fw.h), [data uji sentuh](../../../source/kernel/drivers/input/touchscreen/fts_521/fts_limits.h) dan [data pengendali pengisian nirkabel](../../../source/kernel/drivers/power/supply/rx1618.h) di sumber. Paket tanpa ROM MIUI atau boot pribadi tetap dapat membawa firmware perangkat keras.

Rujuk [aturan lisensi kernel](https://docs.kernel.org/process/license-rules.html) dan pasal 2 serta 3 [GPL versi 2](https://spdx.org/licenses/GPL-2.0-only.html) saat memeriksa tanda perubahan, tanggal, sumber yang sesuai dengan biner dan bahan kompilasi. MIT untuk alat mandiri tidak meluas ke sumber pihak ketiga. Ikuti ketentuan berkas dan klarifikasi pemegang hak.

## Opsi penerbitan

**Dahulukan patch dan alat yang sudah ditinjau.** Susun di direktori kosong menurut inventaris. Kecualikan riwayat Git saat ini, tag RC1, pohon kernel serta WLAN lengkap, paket biner dan bahan pribadi. Sertakan konfigurasi, patch, alat rekonstruksi, lisensi, asal dan daftar berkas. Pengguna mengambil masukan yang ditetapkan secara terpisah lalu mengikuti [panduan rekonstruksi](RECONSTRUCT.md). Periksa kembali kode dalam patch, syarat dan catatan modifikasi. Periksa arsip akhir secara independen sebelum membuka akses.

**Untuk menerbitkan repositori lengkap**, dapatkan dasar distribusi yang jelas atau susun edisi baru tanpa isi yang dipertanyakan beserta riwayatnya, lalu ulangi pengujian sumber dan biner. Menghapus dari commit terkini masih menyisakan riwayat lama dan lampiran. Periksa [panduan visibilitas GitHub](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility) sebelum mengubah akses.

**Untuk pemasang stabil**, pakai versi kernel dan pemasang yang benar-benar akan dirilis. Catat pemeriksaan fisik, cadangan eksternal, penulisan dan pembacaan ulang, boot dingin, driver MIUI, kontainer, serta pemulihan dari luar. Pertahankan label percobaan sampai selesai. Jangan menulis ke ponsel harian hanya untuk melengkapi dokumen.

---

Berikutnya · [Cakupan lisensi](LICENSE.md)

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
