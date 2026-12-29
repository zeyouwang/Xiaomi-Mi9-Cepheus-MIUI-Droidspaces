# Catatan konfigurasi dan kompilasi kernel

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

Catatan ini menjelaskan perbedaan yang memengaruhi `cepheus` agar Anda dapat merancang uji banding sendiri. Tabel diambil dari empat konfigurasi nyata. **Jangan menyalinnya langsung ke defconfig.** Satu opsi dapat mengubah opsi lain, tata letak struktur, versi modul, dan hasil pemeriksaan kompatibilitas Android.

## 59 opsi pada empat tahap

| Kolom | Asal nilai |
| --- | --- |
| Bawaan | `/proc/config.gz` dari MIUI `V12.5.6.0.RFACNXM`, sesuai konfigurasi tertanam pada boot pabrik versi sama |
| Kompilasi awal | Hasil pertama setelah Kconfig memproses `cepheus_defconfig`. Hanya dikompilasi di komputer. |
| Uji 1 | Konfigurasi setelah boot sementara pertama di ponsel, identik dengan `.config` kandidat pertama |
| Uji 2 | Konfigurasi setelah boot sementara kedua, identik dengan `.config` hasil akhir. Identitas kernel diperiksa lagi setelah pemasangan permanen. |

`y` berarti tertanam, `m` modul, `n` dinonaktifkan secara eksplisit, dan `—` tidak tercantum. Konfigurasi pabrik tidak mencantumkan `QCA_CLD_WLAN` walaupun ponsel memuat `wlan`. Periksa kompilasi eksternal sebelum menafsirkan sel kosong sebagai ketiadaan dukungan. `SYSVIPC_COMPAT` dan `SYSVIPC_SYSCTL` menghilang bersama dependensinya pada uji kedua.

### Ruang nama dan panggilan sistem

| Opsi tanpa `CONFIG_` | Bawaan | Kompilasi awal | Uji 1 | Uji 2 |
| --- | :---: | :---: | :---: | :---: |
| `NAMESPACES` | y | y | y | y |
| `PID_NS` | n | n | y | y |
| `IPC_NS` | — | — | y | y |
| `USER_NS` | n | n | y | y |
| `UTS_NS` | y | y | y | y |
| `NET_NS` | y | y | y | y |
| `POSIX_MQUEUE` | n | n | y | y |
| `SYSVIPC` | n | n | y | n |
| `SYSVIPC_COMPAT` | — | — | y | — |
| `SYSVIPC_SYSCTL` | — | — | y | — |
| `SECCOMP` | y | y | y | y |
| `SECCOMP_FILTER` | y | y | y | y |

### Grup kontrol dan sumber daya

| Opsi tanpa `CONFIG_` | Bawaan | Kompilasi awal | Uji 1 | Uji 2 |
| --- | :---: | :---: | :---: | :---: |
| `CGROUPS` | y | y | y | y |
| `CGROUP_PIDS` | n | n | y | y |
| `CGROUP_DEVICE` | n | n | y | y |
| `CGROUP_FREEZER` | y | y | y | y |
| `CGROUP_CPUACCT` | y | y | y | y |
| `CGROUP_NET_PRIO` | n | n | y | y |
| `CGROUP_BPF` | y | y | y | y |
| `CPUSETS` | y | y | y | y |
| `MEMCG` | y | y | y | y |
| `MEMCG_SWAP` | y | y | y | y |
| `CGROUP_SCHED` | y | y | y | y |
| `FAIR_GROUP_SCHED` | y | y | y | y |
| `CFS_BANDWIDTH` | — | — | — | — |
| `SCHED_WALT` | y | y | y | y |

### Penyimpanan dan perangkat

| Opsi tanpa `CONFIG_` | Bawaan | Kompilasi awal | Uji 1 | Uji 2 |
| --- | :---: | :---: | :---: | :---: |
| `BLK_DEV_LOOP` | y | y | y | y |
| `BLK_DEV_DM` | y | y | y | y |
| `DM_VERITY` | y | y | y | y |
| `EXT4_FS` | y | y | y | y |
| `OVERLAY_FS` | y | y | y | y |
| `TMPFS_XATTR` | y | y | y | y |
| `DEVTMPFS` | n | n | n | n |
| `EXFAT_FS` | — | — | m | m |
| `TRUSTY` | y | — | y | y |
| `SECURITY_SELINUX` | y | y | y | y |

### Jaringan dan Docker

| Opsi tanpa `CONFIG_` | Bawaan | Kompilasi awal | Uji 1 | Uji 2 |
| --- | :---: | :---: | :---: | :---: |
| `VETH` | y | y | y | y |
| `BRIDGE` | y | y | y | y |
| `BRIDGE_NETFILTER` | m | y | y | y |
| `NETFILTER_XT_MATCH_ADDRTYPE` | n | n | y | y |
| `NETFILTER_XT_MATCH_CONNTRACK` | y | y | y | y |
| `IP_NF_NAT` | y | y | y | y |
| `IP_NF_TARGET_MASQUERADE` | y | y | y | y |
| `NF_TABLES` | n | n | y | y |
| `IP6_NF_NAT` | n | n | y | y |
| `MACVLAN` | n | n | y | y |
| `VXLAN` | n | n | y | y |
| `TUN` | y | y | y | y |

### Modul, layar, dan pembacaan dari ponsel

| Opsi tanpa `CONFIG_` | Bawaan | Kompilasi awal | Uji 1 | Uji 2 |
| --- | :---: | :---: | :---: | :---: |
| `MODULES` | y | n | y | y |
| `MODVERSIONS` | y | — | y | y |
| `MODULE_UNLOAD` | y | — | y | y |
| `MODULE_FORCE_LOAD` | n | — | n | n |
| `MODULE_FORCE_UNLOAD` | n | — | n | n |
| `MODULE_SIG` | n | — | n | n |
| `QCA_CLD_WLAN` | — | y | m | m |
| `QCOM_KGSL` | y | y | y | y |
| `DRM_MSM` | y | y | y | y |
| `IKCONFIG` | y | y | y | y |
| `IKCONFIG_PROC` | y | y | y | y |

## Masukan yang harus ditetapkan bersama

| Masukan | Pilihan kami | Periksa lagi pada ponsel lain |
| --- | --- | --- |
| Kernel | [kmou424, miui-r-base](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) `073dc077f092` | defconfig model, panel, antarmuka papan, kombinasi DTB/DTBO, argumen boot |
| Nirkabel | [MiCode WLAN, vayu-r-oss](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) `31ccc834535a` | Syarat kompilasi platform, rilis, permintaan firmware, konfigurasi dan kalibrasi perangkat sendiri |
| Acuan kontainer | [Droidspaces v7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) `863eed3ccdef` | Periksa fitur wajib dan opsional dengan CLI versi yang sama |
| Alat kompilasi | Ubuntu 22.04, Clang/LLD 14, GNU AArch64 dan ARM untuk kompilasi silang, DTC, libufdt, kmod, e2fsprogs | Dependensi host, ID kompilasi, skrip penggabungan, urutan patch, dan hasil kompilasi terpisah |
| Android | Paket MIUI versi sama dan manifes perangkat, libvintf Android 11 `android-11.0.0_r48` | Tingkat API awal, target FCM, kelengkapan manifes sistem dan vendor/ODM |

### Menghasilkan konfigurasi efektif

Contoh **pemrosesan konfigurasi** berikut memerlukan lingkungan kompilasi Linux yang sudah siap. Jalankan di akar sumber kernel dengan direktori keluaran baru untuk menghindari pengaruh objek lama. Contoh ini hanya menghasilkan konfigurasi dasar. Kompilasi kernel proyek membutuhkan tahap lain.

```bash
set -eu
out=$(mktemp -d)
export ARCH=arm64 SUBARCH=arm64
export CROSS_COMPILE=aarch64-linux-gnu-
export CROSS_COMPILE_ARM32=arm-linux-gnueabi-
export CROSS_COMPILE_COMPAT=arm-linux-gnueabi-
export CLANG_TRIPLE=aarch64-linux-gnu-
make O="$out" CC=clang LD=ld.lld HOSTCC=gcc HOSTCXX=g++ PYTHON=python3 cepheus_defconfig
make O="$out" CC=clang LD=ld.lld HOSTCC=gcc HOSTCXX=g++ PYTHON=python3 olddefconfig
printf 'Resolved configuration at %s/.config\n' "$out"
```

Setelah tiap kelompok perubahan, jalankan lagi `olddefconfig` dan bandingkan keluarannya. Jika opsi menghilang, periksa `depends on`, `select`, dan keberadaan implementasi terkait. Versi awal juga memerlukan perbaikan DTC lama, skrip pengemasan, dan pemilihan konfigurasi tertanam berdasarkan model. Simpan pohon awal dan selisih tiap tahap secara terpisah agar pengaruh setiap perubahan mudah dilacak.

### Menilai dua patch non-GKI

[Panduan konfigurasi Droidspaces](https://www.droidspaces.org/docs/kernel-configuration.html) menjadi titik awal. Kami memeriksa dua patch yang berkaitan dengan versi 7.6.0.

- Perbaikan `xt_qtaguid` menyasar `net/netfilter/xt_qtaguid.c` yang tidak ada dalam sumber pilihan kami. Kami menandainya tidak berlaku dan tidak menambahkan implementasi baru hanya agar patch bisa dipasang.
- cpuset Android lama memakai `noprefix`. Sebagian klien mencari `cpus`, aplikasi lain mencari `cpuset.cpus`. Kami mempertahankan nama asli dan menyediakan alias berawalan per pengendali, termasuk pembersihan ketika pembuatan gagal atau entri dihapus. Kami menguji pemasangan, pembacaan, pelepasan, dan pembuatan ulang. Alias hanya menyesuaikan nama tanpa menambah pengendali yang hilang.

Kernel akhir mempertahankan `DEVTMPFS=n`. Pada versi ini dan cara penyiapan simpul perangkat tersebut, simulasi lolos pemeriksaan wajib Droidspaces. Fitur opsional yang masih kurang mencakup devtmpfs, API mount baru, bind mount dengan pemetaan ID, dan kuota CPU. Jangan langsung meniru pengaturan tersebut. Kami belum menguji semua pembatasan sumber daya.

## Mengapa volume driver perlu dua kali penautan?

Menanamkan modul setelah kompilasi pertama memicu penautan ulang kernel. Kernel akhir, modul pendamping, dan tabel simbol untuk pemeriksaan harus tetap sesuai.

1. **Inventarisasi firmware tujuan.** Pisahkan nama berkas, nama internal, nama yang diminta dan pemicunya. Berkas `qca_cld3_wlan.ko` menjadi `wlan` saat aktif. Telusuri dependensi dari skrip dan indeks pabrik termasuk modul opsional yang belum aktif.
2. **Kompilasi penuh lalu periksa simbol.** Buat ekspor kernel dan modul dengan konfigurasi nyata. Bandingkan nama, penyedia, serta versi tiap impor. Kedua putaran mengekspor 12.744 simbol, tetapi 8.656 nilai pemeriksaan versi berubah. Nama, jumlah atau teks versi kernel saja tidak cukup. `modules_prepare` tidak menghasilkan tabel lengkap untuk MODVERSIONS. Lihat [dokumentasi modul Kbuild](https://docs.kernel.org/kbuild/modules.html).
3. **Susun sistem berkas.** Tempatkan 26 modul audio dan 8 modul lain dalam volume baca-saja. Periksa `modules.dep`, `modules.alias`, `modules.softdep`, `modules.load`, mode, pemilik, dan label SELinux. Kesalahan direktori atau label bisa menghalangi pemuatan sebelum pemeriksaan simbol.
4. **Tanam dan tautkan ulang.** Masukkan volume terkompresi ke kernel, lalu bandingkan ekspor dan berkas modul setelah penautan. Jika antarmuka atau isi modul berubah, ulangi kompilasi agar komponennya sesuai. Terakhir kami mengulangi pemeriksaan dengan kompilasi independen.
5. **Periksa mundur dari citra jadi.** Keluarkan kernel, empat DTB, dan ramdisk dari citra boot, lalu keluarkan volume dari kernel. Periksa 8.192 blok data, 65 blok pohon hash, 38 berkas, dan 3.243 rekaman impor. Ini membuktikan konsistensi internal volume. Tanda tangan produsen tetap tidak ada.

Jika sudah punya `.ko` di komputer Linux, arahkan `KO` ke modul dan `OUT` ke direktori keluaran kernel yang sesuai. Perintah ini hanya membaca berkas.

```bash
modinfo -F name "$KO"
modinfo -F vermagic "$KO"
modinfo -F depends "$KO"
modprobe --dump-modversions "$KO" | grep -w module_layout
awk '$2 == "module_layout" {print $1, $2, $3}' "$OUT/Module.symvers"
```

Dua baris terakhir hanyalah pemeriksaan cepat. Untuk hasil kosong, periksa `CONFIG_MODVERSIONS`, versi alat, dan asal berkas. Meski satu simbol cocok, semua impor dan dependensi lintas modul perlu diperiksa. [Manual modprobe Debian kmod](https://manpages.debian.org/trixie/kmod/modprobe.8.en.html) menjelaskan mode baca-saja ini.

## Menyediakan volume sebelum permintaan pertama

Kami menambahkan simpul `/firmware/android/fstab/cepheusmods` yang awalnya nonaktif ke setiap pohon dasar tanpa mengubah simpul atau properti lama. DTBO pabrik dipertahankan karena punya 20 entri sedangkan hasil kompilasi sendiri hanya satu. Keduanya tidak dapat saling menggantikan.

- Saat boot, cocokkan platform dengan metadata volume. Perangkat blok baca-saja menyediakan isi tanpa memuat modul.
- Buat pemetaan dm-verity baca-saja terpisah. Pastikan tidak bertabrakan dengan pemetaan yang ada sebelum menampilkan entri mount baru. Nomor pemetaan khusus untuk perangkat ini.
- Android memasang volume awal ke `/vendor/lib/modules` dengan `ro,nosuid,nodev,noexec`. Lihat [kode fstab Android 11](https://android.googlesource.com/platform/system/core/+/refs/heads/android11-release/fs_mgr/fs_mgr_fstab.cpp) dan [tahapan startup Magisk](https://topjohnwu.github.io/Magisk/guides.html) untuk memahami urutannya.
- Catat saat modul memasuki atau meninggalkan keadaan aktif. Pencatat tidak memicu penyisipan modul. Tanpa pemetaan yang diharapkan, entri mount tidak ditampilkan. Pada uji pembanding ini memunculkan konflik modul lama. Siapkan jalur pemulihan tersendiri.

Volume akhir berukuran sekitar 5,17 MiB terkompresi dan 32,25 MiB setelah dibuka, ditambah kebutuhan kernel dan pemetaan. Bedakan ukuran penyimpanan, memori pemuatan yang dinyatakan kernel ARM64 dan penggunaan aktual setelah boot. Ukuran `boot.img` hanya memperlihatkan yang pertama.

## Membaca empat catatan simulasi

Pengujian ketat diulangi setelah mengekstrak keluaran akhir dan memakai overlay pabrik yang sama. Waktu dari serial QEMU hanya dipakai untuk membandingkan urutan dalam satu percobaan.

| Pohon dasar | Volume siap | Skrip audio asli mulai | Selisih | Audio / termasuk exFAT |
| --- | ---: | ---: | ---: | ---: |
| SM8150P v1 | 14.04 s | 29.64 s | 15.60 s | 26 / 27 |
| SM8150 v1 | 14.65 s | 29.94 s | 15.29 s | 26 / 27 |
| SM8150P v2 | 14.21 s | 29.50 s | 15.29 s | 26 / 27 |
| SM8150 v2 | 14.49 s | 30.41 s | 15.92 s | 26 / 27 |

Pemuat uji khusus mengajukan 67 permintaan per papan dan menghasilkan 34 modul aktif berbeda. Percobaan ini tidak melalui seluruh pemicu MIUI. Sampel dari ponsel memiliki 29 modul aktif. Ketiga angka mengukur hal berbeda.

Pada catatan awal terdapat dua pesan pembacaan pertama. Pemeriksaan ketat menandai kegagalan. Kami mempertahankan catatan asli lalu mengulangi keempat kelompok dengan kondisi sama. Sebelum menyimpulkan modul dimuat dua kali, periksa jumlah pemasangan, peristiwa registrasi setiap modul dan status keluar proses.

## Kebutuhan kompilasi ulang mandiri

Catatan awal ini masih memerlukan seri patch yang telah ditinjau, versi alat yang ditetapkan, kode khusus papan, alat pembuat dan pemeriksa volume, antarmuka masukan firmware yang dapat diganti, aturan pengemasan boot serta petunjuk kompilasi mandiri. Menyalin sumber asal lalu menyesuaikan tabel saja tidak akan menghasilkan mekanisme mount awal. Periksa materi terbaru di [paket sumber RC1](SOURCE.md) dan [panduan kompilasi](BUILD.md).

Pekerjaan tersisa meliputi peringatan kompiler, perbedaan antarmuka penjadwal privat MIUI, regresi penguat audio dan tampilan jangka panjang, data RTIC yang belum tersedia dan latihan pemulihan perangkat fisik.

---

Berikutnya · [Catatan penggunaan Debian](DEBIAN.md)

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
