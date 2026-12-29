# Asal kode, patch, dan cakupan distribusi

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

`kernel/` memuat sumber 4.14.190 yang sudah terintegrasi, termasuk dua subdirektori alat kompilasi. `wlan/` berisi sumber driver yang dikompilasi terpisah. Jangan terapkan patch lagi pada pohon ini. Nama penulis, hak cipta, alamat surel, dan pemberitahuan lisensi asli dipertahankan.

| Komponen | Revisi tetap | Kegunaan |
| --- | --- | --- |
| [kmou424 SM8150](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) | `073dc077f092daafa947b85fd87b0a5516339098` | Basis kernel dan dukungan cepheus |
| [AOSP dtc](https://android.googlesource.com/platform/external/dtc/+/b9548b70742ac3557a5dd3f71a18da5650c5dbed/) | `b9548b70742ac3557a5dd3f71a18da5650c5dbed` | `scripts/dtc-aosp/dtc` |
| [AOSP libufdt](https://android.googlesource.com/platform/system/libufdt/+/f8f692c41cf84097412c22ea4820b3a11f81facc/) | `f8f692c41cf84097412c22ea4820b3a11f81facc` | `scripts/ufdt/libufdt` |
| [MiCode WLAN](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) | `31ccc834535a82eaa9ef7134a8ee1d9eeafe8129` | fw-api, qca-wifi-host-cmn, dan qcacld-3.0. Direktori utils terpisah tidak diambil. |
| [MiCode Android R](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/0c9888aa2373958ae38787ed84b803701f73f0a1) | `0c9888aa2373958ae38787ed84b803701f73f0a1` | Perubahan terpilih pada Trusty, antarmuka platform, IIO, dan layar |
| [MiCode audio-kernel](https://github.com/MiCode/vendor_qcom_opensource_audio-kernel/tree/157b7d8774cd439ec1f45d02dd9c889e3c330d40) | `157b7d8774cd439ec1f45d02dd9c889e3c330d40` | Berkas sumber audio pilihan untuk platform yang sama |
| [linux-exfat-oot](https://github.com/namjaejeon/linux-exfat-oot/tree/68072a2dc3bf9d73e8bda9b82fa3f93a7e9ff0a5) | `68072a2dc3bf9d73e8bda9b82fa3f93a7e9ff0a5` | Cabang kompatibilitas exFAT |
| [AOSP AVB](https://android.googlesource.com/platform/external/avb/) | avbtool 1.2.0 · SHA-256 `1f1fddd2764eba76dc659415406062251edcf2eb6b4e83b0f01d0224cd631281` | Hanya pengemasan lokal opsional dan pengujian. Berkas asli serta lisensi tetap ada. |

## Urutan kelompok patch

Patch dikelompokkan menurut direktori dari selisih antara basis bersih dan pohon akhir. Riwayat commit dan identitas penulis tidak direka. Satu kelompok bisa memuat beberapa perubahan dan belum tentu dapat dikompilasi sendiri.

| Urutan | Entri | Fokus |
| --- | ---: | --- |
| 01 | 7 | Alat kompilasi, penautan, dan aturan kompilasi |
| 02 | 23 | Kompatibilitas awalan cpuset, antarmuka kernel, dan exFAT |
| 03 | 49 | Driver audio dan Kbuild terkait |
| 04 | 5 | Panel DSI, kecerahan tinggi untuk sidik jari, dan jalur tampilan |
| 05 | 9 | Volume driver baca-saja, pemetaan perangkat, dan pemantauan pemuatan awal |
| 06 | 54 | DTS papan, Trusty, sensor, platform, dan perubahan lain |

`configs/cepheus.config` disediakan tersendiri. Nama driver, dependensi, dan alias tercatat di daftar terstruktur. Skrip menghasilkan modul, volume terkompresi, header C, dan data assembly di direktori kompilasi untuk penautan kedua.

## Lisensi dan pemeriksaan sebelum distribusi

Pertahankan [COPYING kernel](../../../source/kernel/COPYING), pengenal SPDX, pengecualian, penulis, pemberitahuan pihak ketiga, dan [lisensi AVB](../../../source/third_party/avb/LICENSE). Kode asal di dalam patch tetap mengikuti ketentuannya. Lihat [lisensi terkini](LICENSE.md) untuk karya asli yang masih menunggu keputusan saat arsip RC1 dibuat.

Tinjau lisensi, atribusi dan batas pekerjaan pihak ketiga pada kode tambahan maupun hasil adaptasi. Jika mendistribusikan biner, tunjukkan sumber lengkap, konfigurasi, dan alat yang menghasilkan versi itu. Jangan sertakan templat pribadi, firmware perangkat, kalibrasi, MIUI, Magisk, rootfs, APK, log, atau kredensial. Periksa [tinjauan data yang tertanam di sumber](REVIEW.md).

Sumber asal berisi `.gitignore` dan `.gitattributes`. Saat impor, jangan hanya mengandalkan aturan pengabaian bawaan. Cocokkan semua berkas biasa dan tautan simbolis dengan daftar di direktori Linux bersih. Jalankan `scripts/verify.py` dari salinan baru lalu kompilasi ulang. Jangan jadikan direktori kerja kompilasi sebagai paket rilis.

---

Berikutnya · [Merekonstruksi sumber RC1 dari arsip asal](RECONSTRUCT.md)

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
