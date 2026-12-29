# Menjalankan Debian dan Docker dengan Droidspaces sambil mempertahankan MIUI di Mi 9

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

Mi 9 dengan RAM 6 GB ini tetap masuk ke MIUI untuk kegiatan sehari-hari. Ketika perlu Linux, kami membuka AVNC di ponsel dan kembali ke desktop XFCE berbahasa Mandarin. Dari komputer di Wi-Fi rumah kami bisa masuk lewat SSH untuk menulis kode dan menjalankan layanan. Debian tetap berjalan setelah penampil ditutup. Aplikasi OpenGL yang kompatibel bisa menggunakan Adreno 640.

Bagian tersulit terjadi sebelum Debian mulai berjalan. Kernel bawaan tidak memiliki ruang nama PID dan IPC. Mengganti kernel membuat driver bawaan tidak cocok. Setelah driver dapat dimuat, Android masih menampilkan peringatan masalah internal perangkat. **Mempertahankan antrean pesan POSIX dan ruang nama IPC serta menonaktifkan System V IPC** akhirnya memenuhi matriks kompatibilitas MIUI dan kebutuhan aplikasi Linux yang diuji.

> **Cakupan** — Catatan ini berasal dari ponsel pengembangan. RC1 memiliki [sumber dan patch lengkap](SOURCE.md), [panduan pemasangan Magisk](MAGISK.md), dan [hasil pengujian](STATUS.md) tersendiri. Jika kontainer sudah bisa dimulai, lanjutkan ke [catatan Debian](DEBIAN.md).

| Bagian | Lingkungan |
| --- | --- |
| Ponsel | Mi 9 standar, `cepheus`, Snapdragon 855 / SM8150, Adreno 640, RAM 6 GB |
| Android | MIUI Tiongkok `V12.5.6.0.RFACNXM`, Android 11, bootloader terbuka, Magisk 31.1, SELinux Enforcing |
| Kernel | Bawaan `4.14.180-perf-gb24d113` lalu `4.14.190-perf` hasil kompilasi sendiri dengan akhiran khusus, ARM64, non-GKI |
| Linux | Droidspaces 7.6.0, satu kontainer Debian 13.8 ARM64, systemd 257.13, citra sparse ext4 8 GiB |
| Aplikasi | XFCE 4.20, TigerVNC 1.15, OpenSSH, OpenJDK 21, Docker 26.1.5, HardInfo 2, Fastfetch |
| Tanggal | 27–29 Desember 2026 waktu Beijing. Satu ponsel, beberapa putaran uji komputer, dua boot sementara, dan satu penulisan permanen ke `boot`. |

## Memilih bagian yang relevan

- **Menggunakan ponsel lama** — [Nilai apakah perlu mengganti kernel](#preflight). Perangkat lunak yang ada mungkin cukup untuk baris perintah.
- **Mengadaptasi kernel** — Mulai dari [driver awal](#drivers) dan [peringatan boot](#vintf). Urutan pengerjaan sering lebih berguna daripada konfigurasi akhir saat mengadaptasi perangkat lain.
- **Kontainer sudah berjalan** — Periksa [layanan, desktop, dan GPU](#userspace), lalu [hasil penerimaan](#verification).

### Susunan yang benar-benar berjalan

```mermaid
flowchart TD
    K["Satu kernel Linux 4.14 ARM64 bersama"] --> A["MIUI 12.5 / Android 11"]
    K --> M["Volume modul baca-saja yang cocok"]
    M --> I["MIUI init memuat driver sesuai urutan awal"]
    A --> D["Magisk memulai komponen latar Droidspaces"]
    D --> C["Kontainer Debian 13 ARM64 · systemd PID 1"]
    C --> T["XFCE + TigerVNC"]
    C --> S["OpenSSH"]
    C --> J["Java 21 / Docker"]
    V["AVNC di ponsel"] -->|"Jaringan internal kontainer"| T
    P["Komputer"] -->|"Wi-Fi rumah / SSH"| S
    S -->|"Penerusan port lokal"| T
    T --> G["Aplikasi OpenGL memakai Adreno 640 lewat Zink dan Turnip"]
```

Android dan Debian berbagi kernel. MIUI tetap mengelola layar, panggilan, dan aplikasi harian. Droidspaces menyiapkan lingkungan proses, titik kait, dan jaringan untuk Debian. WSL 2 di komputer dipakai untuk kompilasi dan QEMU untuk uji banding. Keduanya boleh dimatikan saat pemakaian harian.

<a id="preflight"></a>

## 1. Menentukan apakah kernel perlu diganti

Kami ingin mempertahankan MIUI sambil menggunakan pengelola paket, SSH, Java, bahkan Docker. Kebutuhan kernelnya berbeda-beda.

| Tujuan | Coba dahulu | Dasar keputusan selanjutnya |
| --- | --- | --- |
| Baris perintah, skrip, layanan kecil | Termux atau chroot bila memiliki izin | Apakah aplikasi memerlukan PID 1, titik kait, atau jaringan tersendiri? |
| Distribusi lengkap, systemd dan layanan mandiri | Periksa kernel lewat Droidspaces dan coba lingkungan pengguna ARM64 yang sesuai | Bedakan opsi kompilasi, izin akses, dan pengaturan kontainer. |
| Docker dalam kontainer | Uji cgroup, overlay2, jaringan bridge, dan pemetaan port | Keberadaan `docker` atau daemon aktif saja belum membuktikan beban kerja dapat berjalan. |
| Akses langsung Linux ke radio atau kamera | Teliti driver, firmware, Android HAL, dan izin perangkat | Mengganti rootfs tidak mengubah driver kernel induk. |

### Pemeriksaan awal baca-saja

Jalankan dari terminal Android yang sudah diizinkan atau melalui `adb shell` di komputer. Sebagian berkas memerlukan root. Bedakan akses ditolak dari fitur yang tidak ada. Perintah berikut tidak mengubah partisi.

```sh
getprop ro.product.device
getprop ro.build.version.incremental
uname -r
su -c 'ls -1 /proc/1/ns'
su -c 'cat /proc/cgroups'
su -c 'grep -E "cgroup| /data " /proc/mounts'
su -c 'cat /proc/modules | cut -d " " -f1'
su -c 'zcat /proc/config.gz' | grep -E '^(# )?CONFIG_(NAMESPACES|PID_NS|IPC_NS|SYSVIPC|POSIX_MQUEUE|USER_NS|VETH|OVERLAY_FS|MODULES|MODVERSIONS)(=| )'
```

Jika `/proc/config.gz` tidak tersedia, cari konfigurasi yang sesuai dengan kernel berjalan atau periksa konfigurasi tertanam dalam citra boot Anda. Catat opsi yang sama sekali tidak muncul secara terpisah dari baris eksplisit `# CONFIG_… is not set`.

Magisk sudah memberi root, tetapi `/proc/1/ns` hanya berisi `cgroup`, `mnt`, `net`, dan `uts`. Konfigurasi bawaan menonaktifkan `PID_NS`, `SYSVIPC` dan `POSIX_MQUEUE` serta tidak memuat `IPC_NS`. Mengganti pengelola root tidak akan mengubahnya. Sebaliknya `VETH`, `BRIDGE`, `OVERLAY_FS`, dan `UTS_NS` sudah tersedia.

**Kami memilih kompilasi sendiri** karena memerlukan systemd mandiri dan Docker bertingkat, sedangkan firmware ini kehilangan fitur penting. Jika ponsel lain lolos [pemeriksaan kernel Droidspaces](https://www.droidspaces.org/docs/kernel-configuration.html) dan menjalankan beban kerja yang dibutuhkan, pekerjaan kernel berikut dapat dilewati.

## 2. Memastikan hasil kompilasi dapat dipercaya

Kami tidak menemukan sumber publik dan tabel versi simbol yang sepenuhnya sesuai dengan firmware Android 11 Tiongkok ini. Kami memulai dari [commit tetap SM8150 milik kmou424](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) dengan Ubuntu 22.04 di WSL 2, Clang 14, LLD 14, dan kompiler silang ARM64. Kami mengompilasi `cepheus_defconfig` dahulu agar selisih dari bawaan dapat dipisahkan dari penyesuaian kontainer.

1. **Acuan tampak dekat tetapi hasilnya berbeda jauh.** Hanya ada 7 selisih antara konfigurasi acuan dan ponsel. Hasil pemrosesan Kconfig berbeda 230 opsi, menghitung gabungan nama dan entri yang hilang. Putaran kompatibilitas pertama menurunkannya ke 92. Angka ini untuk versi antara sebelum fitur kontainer ditambahkan.
2. **Konfigurasi yang dilaporkan kernel bisa keliru.** Logika model menanam acuan model lain untuk `cepheus`. Kami menanam `KCONFIG_CONFIG` dari kompilasi aktual, mengekstrak konfigurasi itu dari keluaran, lalu membandingkannya bita demi bita dengan `.config` di direktori hasil. Kami kemudian bisa memeriksa identitas kernel pada ponsel.
3. **Overlay berhasil digabung meskipun ada deskripsi perangkat yang hilang.** Versi pertama kekurangan simpul Trusty dan reservasi XBL 1 MiB. Setelah dilengkapi, empat pohon dasar versi antara identik dengan bawaan. Versi akhir menambah deskripsi pemasangan volume modul sehingga kecocokan persis tadi hanya berlaku pada tahap antara.

Kami juga memperbaiki definisi ganda `yylloc` pada DTC lama, kompatibilitas pengemasan Python 3 dan posisi objek status SELinux yang berada di batas area pengosongan BSS setelah pergantian penaut. Perbaikan terakhir diperiksa melalui asersi saat penautan dan pemeriksaan rentang simbol. Tujuannya memastikan sistem membaca hasil yang benar-benar baru dibuat.

<a id="drivers"></a>

## 3. Mengapa driver tetap berupa modul saat versi pabrik tidak cocok?

Sistem pabrik memuat 29 modul aktif dan memiliki 34 berkas modul di direktori terkait. `CONFIG_MODVERSIONS` aktif. Pada kernel kandidat, versi `module_layout` dari seluruh 34 modul lama tidak cocok. Mengembalikan teks versi kernel saja tidak akan menyamakan antarmuka. [Dokumentasi Kbuild](https://docs.kernel.org/kbuild/modules.html) menjelaskan tabel versi simbol.

Kami juga melacak waktu setiap permintaan dalam firmware.

| Pemicu MIUI | Peristiwa | Dampak |
| --- | --- | --- |
| `early-init` | 23 permintaan audio, 22 nama berbeda, 26 modul beserta dependensi | Seluruh berkas harus tersedia sebelum permintaan pertama. |
| `post-fs` | Memuat exFAT | Menunggu data pengguna tersedia sudah terlambat. |
| Properti pengendali USB siap | Meminta `qca_cld3_wlan.ko` yang bernama `wlan` saat aktif | Pertahankan sebagai modul dan biarkan MIUI menentukan waktunya. |
| Properti jaringan berubah | Modul RMNET dapat dilepas dan dimuat ulang | Pengujian pemuatan pertama saja melewatkan jalur ini. |

Menanam driver dalam kernel mengubah waktu inisialisasi. Penggantian tiap berkas melalui Magisk terkena penolakan akses pada kebijakan pabrik. Pemasangan modul biasa juga terlambat untuk permintaan audio pertama. [Pengalaman Mi 9 Pro 5G crux dalam bahasa Mandarin](https://github.com/Zihao-Wu/android_kernel_xiaomi_crux/blob/v3.1.1/crux-droidspaces/README.md) mengingatkan kami untuk mempertahankan WLAN sebagai modul dan memeriksa kernel aktif setelah boot percobaan. Perbaikan Wi-Fi perangkat itu hanya menangani satu modul.

### Menyediakan driver yang sesuai pada waktu semula

Kami mengompilasi kernel dan modul dengan konfigurasi akhir yang sama, lalu mengemas **34 modul dan 4 indeks** dalam volume ext4 baca-saja. Kernel membawa volume terkompresi dan menyiapkan pemetaan baca-saja terpisah beserta verifikasi integritas saat boot. Bila pohon perangkat, data, dan pemetaan sesuai, mekanisme pemasangan awal Android mengaitkan volume ke `/vendor/lib/modules`. MIUI menggunakan init dan pemuat aslinya.

Cara ini melibatkan perubahan kernel, pohon perangkat, dan alat pengemasan. Menyalin berkas ke direktori ponsel saja tidak cukup. Isi partisi vendor dipertahankan, sementara isi yang terlihat di direktori itu saat berjalan berubah. Jika volume gagal dipasang, driver lama bisa tidak cocok dengan kernel baru. **Pemulihan otomatis tidak dijamin.**

Untuk Wi-Fi kami memilih [sumber WLAN MiCode](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) dengan `CONFIG_QCA_CLD_WLAN=m`. Cabangnya berasal dari model berbeda, tetapi nomor rilis `5.2.022.3Y` sesuai acuan. Kami memeriksa 429 impor dan jalur pencarian konfigurasi lalu mencoba Wi-Fi, SSH dan unduhan paket. Data kalibrasi dan alamat perangkat tetap berasal dari ponsel itu sendiri.

Bedakan kemampuan memuat modul dari waktu ketersediaannya. Untuk yang pertama periksa versi simbol, dependensi, alias, dan izin. Untuk yang kedua telusuri mundur dari permintaan pertama.

## 4. Mempersempit masalah melalui komputer

Dua jenis percobaan QEMU ARM64 dilengkapi pembanding kegagalan.

| Uji | Metode | Yang dapat dinilai |
| --- | --- | --- |
| Tahap awal MIUI | init, vendor, kebijakan versi sama, empat pohon perangkat, data pengguna kosong dan pembanding bawaan serta Magisk | Saat volume terlihat, permintaan audio, pemuatan exFAT. Semua berhenti menunggu Keymaster. |
| Beban Linux | CLI resmi Droidspaces ARM64 menjalankan Debian, desktop, Java, SSH, dan Docker bertingkat | PID 1, layanan, pemakaian ulang volume, ketergantungan pada panggilan sistem yang dinonaktifkan |
| Pembanding gagal | Memakai modul lama yang tidak cocok atau membiarkan syarat pemasangan tidak terpenuhi | Kemampuan mendeteksi kesalahan. Dengan driver lama semua 23 permintaan audio gagal karena versi. |

Dalam empat pengulangan akhir, pemasangan selesai sekitar **15,3–15,9 detik waktu simulasi** sebelum pemuatan audio. Semuanya memuat 26 modul audio dan exFAT. QEMU tidak memiliki perangkat keamanan ponsel sehingga pembukaan data pengguna, desktop MIUI, radio, dan konsumsi daya masih memerlukan ponsel. Urutan terlihat jelas tetapi selisih waktu nyata belum diketahui.

### Temuan RTIC

Citra pabrik dan Magisk yang sebelumnya berfungsi memuat rekaman Qualcomm RTIC yang sesuai. Kami tidak memiliki alat dan masukan produsen yang sama. Rekaman tidak dibuat ulang dan data lama tidak dipindahkan. Dua boot sementara dan boot normal berikutnya berhasil pada ponsel dengan bootloader terbuka ini. Hasil tersebut hanya menunjukkan boot saat itu tidak terhalang. Kesetaraan perlindungan integritas saat berjalan serta perilaku model atau bootloader lain belum terbukti.

<a id="vintf"></a>

## 5. Menelusuri penyebab peringatan saat boot

Boot sementara pertama mencapai MIUI dengan Wi-Fi dan layanan audio aktif. Android tetap memperingatkan adanya masalah internal perangkat. Baris log berikut lebih membantu daripada peringatan umum.

```text
Vendor interface is incompatible, error=1
```

Manifes ponsel menunjukkan tingkat matriks kompatibilitas framework 3. Berdasarkan aturan Linux 4.14 terkait, 192 dari 193 persyaratan kernel terpenuhi. Satu-satunya konflik ialah `CONFIG_SYSVIPC`. Firmware mewajibkannya nonaktif sedangkan kami mengaktifkannya untuk kontainer. Lihat [aturan pencocokan Android VINTF](https://source.android.com/docs/core/architecture/vintf/match-rules).

Kami juga ingin mengubah akhiran nama kernel. Untuk mengisolasi pengaruh kedua variabel, empat konfigurasi diperiksa dengan manifes MIUI yang sama.

| Konfigurasi | Akhiran awal | Akhiran kustom |
| --- | --- | --- |
| `CONFIG_SYSVIPC=y` | 192/193, konflik luring dan peringatan pada uji ponsel pertama | 192/193, konflik luring |
| `CONFIG_SYSVIPC=n` | 193/193, lulus luring | 193/193, lulus luring, peringatan tidak muncul pada uji kedua |

Kconfig memproses keempatnya. Hanya kombinasi akhiran awal dengan SysV aktif dan akhiran kustom dengan SysV nonaktif yang dikompilasi penuh dan dicoba pada ponsel. Awalnya hanya tersedia 39 XML. Kurangnya berkas framework membuat hasil keseluruhan `-19`. Kami melengkapinya dari paket firmware identik lalu memakai libvintf Android 11 untuk 14 berkas sistem dan 36 berkas vendor/ODM. Konfigurasi pabrik juga lolos. Jumlah 193 hanya merujuk pada persyaratan kernel dan tidak dapat dikonversi menjadi persentase kelulusan CTS atau VTS.

### Ruang nama IPC tanpa System V IPC

[Dependensi Kconfig](https://github.com/torvalds/linux/blob/v4.14/init/Kconfig#L835-L844) Linux 4.14 mengizinkan SYSVIPC atau POSIX_MQUEUE untuk memenuhi kebutuhan mekanisme IPC pada IPC_NS. Ini hasil akhirnya.

```text
CONFIG_NAMESPACES=y
CONFIG_PID_NS=y
CONFIG_IPC_NS=y
CONFIG_POSIX_MQUEUE=y
# CONFIG_SYSVIPC is not set
```

Dalam simulasi panggilan memori bersama System V menghasilkan `ENOSYS`. Pada uji lain, proses induk dan anak di ruang nama IPC berbeda berhasil bertukar pesan secara terpisah dengan antrean POSIX bernama sama. Kemudian Debian dan layanan sasaran dijalankan. **Program yang memerlukan memori bersama, semafor, atau antrean pesan SysV mungkin gagal.** Pertimbangkan kembali pilihan ini jika firmware mengizinkan SYSVIPC atau aplikasi Anda memerlukannya.

Walaupun hanya akhiran dan IPC yang tampak berubah, setelah dependensi diproses ada empat opsi berubah. Dari 3.243 impor modul, 1.664 nilai pemeriksaan versi berubah di antara kedua putaran. Volume driver juga dibuat ulang.

## 6. Membuktikan kernel yang benar berjalan di ponsel

Kami menyimpan dua salinan terpisah, `boot` pabrik versi sama dan `boot` Magisk yang berfungsi sebelumnya. Di komputer kami mencocokkan berkas, versi firmware, ukuran partisi, dan pengenalan USB Fastboot. Kedua cadangan memiliki tujuan pemulihan berbeda. Kami belum mencoba menulis ulang cadangan ke perangkat. ADB nirkabel bisa hilang jika ponsel gagal boot.

1. **Dua boot sementara.** Setiap kali kami memeriksa identitas dan izin, memulai citra percobaan satu kali, lalu mencocokkan `uname -r`, `/proc/config.gz` dan `/sys/kernel/notes` dengan hasil kompilasi terkait. Respons Fastboot `OKAY` saja belum cukup.
2. **Fungsi harian.** Kami memeriksa pembukaan data, Magisk, SELinux, Wi-Fi, kartu suara, modul aktif, dan log kompatibilitas. Peringatan pertama muncul setelah beranda dapat dibuka.
3. **Penerapan permanen terpisah.** Setelah uji kedua berhasil, kami memeriksa isi citra uji, header, ramdisk sebelumnya, dan metadata ujung partisi. Kami menulis satu kali ke `boot` ponsel ini. Dua pembacaan penuh sesuai target. Hash `dtbo` dan `vbmeta` tidak berubah. Citra sementara, `Image-dtb`, dan citra seluruh partisi memiliki fungsi berbeda.

Ukuran boot ponsel ini 128 MiB dan header-nya v1. Model lain bisa berbeda. Citra kustom tidak memiliki tanda tangan Xiaomi. Android dapat menulis data pengguna bahkan selama boot sementara. Jika pemulihan belum jelas, berhenti pada pemeriksaan baca-saja dan uji komputer.

<a id="userspace"></a>

## 7. Mulai Debian sendiri sebelum menambahkan desktop

Kami menggunakan [Droidspaces 7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) dan [rootfs ARM64 Droidspaces](https://github.com/Droidspaces/Droidspaces-rootfs-builder). Magisk dipertahankan. Kami mengikuti [panduan resmi](https://www.droidspaces.org/docs/installation-android.html) untuk menjalankan komponen latar, lalu mengimpor satu Debian. Klien desktop lain di ponsel tidak membuat sistem kedua.

Kami memulai dengan NAT, citra sparse ext4 8 GiB, dan menonaktifkan mulai otomatis, berbagi penyimpanan Android, serta akses perangkat keras. Setelah memastikan systemd menjadi PID 1, kami menguji repositori paket, Java, dan Docker. Penerusan SSH, akses khusus GPU, dan mulai otomatis baru ditambahkan setelah desktop stabil. Citra sparse tumbuh saat ditulisi. Periksa ruang kosong di Android dan di dalam kontainer ketika menambah banyak citra Docker.

### Kernel lama dengan lingkungan pengguna baru

MIUI menggunakan beberapa pengendali cgroup v1 dan titik kait v2 `/dev/cg2_bpf` yang tidak menyediakan pengendali lengkap. Android masih membutuhkan nama berkas cpuset lama. Di kernel kami mempertahankan berkas tanpa awalan dan menambahkan alias berawalan untuk aplikasi lain. Dengan `force_cgroupv1=1`, Droidspaces meneruskan `SYSTEMD_CGROUP_ENABLE_LEGACY_FORCE=1` sebelum memulai systemd.

[systemd 258 telah menghapus dukungan cgroup v1](https://github.com/systemd/systemd/releases/tag/v258). Periksa versi systemd dan hierarki host sebelum mengganti citra. Menjalankan `export` setelah masuk ke shell tidak dapat mengubah PID 1 yang sudah berjalan.

### Menguji layanan

- **Java** — Layanan Java 21 yang hanya mendengarkan loopback memberikan tiga tanggapan benar berturut-turut dengan urutan 1 sampai 3. Layanan dihentikan setelah uji.
- **Docker** — Tugas ARM64 memakai `overlay2` dan `cgroupfs` v1. Kami membaca dan menulis volume bersama dari dua tugas serta mengirim HTTP melalui bridge ke port yang hanya terikat pada loopback. Sesudah pembersihan, jumlah tugas, citra, dan volume sementara semuanya nol. Orkestrasi dan mode jaringan lain perlu diuji tersendiri.
- **Mulai otomatis** — Setelah ponsel dimulai ulang secara normal, Droidspaces mencatat 1 kontainer dimulai dan 0 kegagalan. SSH, Docker, dan desktop aktif. Ada 0 unit systemd gagal. Koneksi SSH pertama sempat kehabisan waktu, lalu berhasil beberapa detik kemudian. Layanan desktop menunggu alamat dan rute bawaan di samping `network-online.target`.

## 8. Tiga masalah desktop yang berbeda

### Judul jendela tetap berupa kotak

Setelah `fonts-wqy-microhei` terpasang, isi jendela terbaca tetapi judul masih berupa kotak dengan angka heksadesimal. `xfwm4` yang menggambar judul telah berjalan sebelum pemasangan fon. Menyegarkan panel dan ikon tidak memperbaruinya. Kami memilih WenQuanYi Micro Hei untuk antarmuka dan judul, menyimpan pekerjaan dan masuk lagi ke sesi penuh XFCE. Jendela uji bertuliskan `传感器查看器` (Penampil Sensor) pada judul dan isi membuktikan tampilan Mandarin berfungsi. Metode masukan bahasa Mandarin belum diuji terpisah.

### Ponsel dan komputer mengakses desktop yang sama

Pada prototipe AVNC langsung terhubung ke alamat internal Debian di port `5901`. Komputer hanya memerlukan port SSH LAN ponsel. Kami memakai `2222 → 22`, kunci publik khusus pengguna biasa dan pembatasan sumber. Login SSH dengan sandi dan login root jarak jauh dinonaktifkan. Penampil VNC komputer mengakses terowongan SSH yang hanya terikat di `127.0.0.1`. Port `5901` tidak dibuka ke LAN rumah. [Templat rilis](DEPLOY.md) hanya mendengarkan loopback di kontainer.

`mi9` pada `ssh mi9` adalah alias OpenSSH di komputer yang menyimpan alamat, port, nama pengguna, dan jalur kunci. FinalShell dapat memakai sesi tersendiri bernama sama. Pemakaian harian lewat Wi-Fi tidak memerlukan USB maupun ADB nirkabel. Jika IP berubah, perbarui alamat dan periksa sidik jari host secara independen dari ponsel saat pertama terhubung atau setelah terjadi perubahan.

### Membuktikan GPU benar-benar menggambar

Awalnya ketika GPU diizinkan, Xtigervnc otomatis memilih simpul render dan port desktop lama tidak mulai mendengarkan. Kami memisahkan tampilan virtual dari perenderan aplikasi.

| Tahap | Cara | Bukti |
| --- | --- | --- |
| Tampilan virtual | Xtigervnc dengan `-rendernode ""` dan tampilan perangkat lunak | Port `5901` mendengarkan. AVNC dan komputer menampilkan desktop. |
| Grafik aplikasi | Mesa dengan KGSL, Zink memetakan OpenGL ke Vulkan, lalu Turnip mengakses Adreno 640 | `Accelerated: yes`, perender memuat `Turnip Adreno (TM) 640` dan proses membuka `/dev/kgsl-3d0`. |
| Piksel | Gambar segitiga dua warna dalam dua bingkai pada desktop yang sama | `glReadPixels` dan `XGetImage` X11 membaca warna yang sama pada titik yang sama di kedua bingkai. |

Simpul GPU saja tidak membuktikan aplikasi memakainya. Segitiga yang terlihat bisa saja digambar perangkat lunak. Kami memeriksa identitas perender sekaligus hasil layar lalu mengulang kedua bingkai sesudah ponsel dimulai ulang di lingkungan XFCE sebenarnya. **Bukti ini mencakup gambar aplikasi OpenGL.** Enkode perangkat keras VNC, dekode video peramban dan kompatibilitas seluruh aplikasi belum dibuktikan.

## 9. Temuan saat pemakaian sehari-hari

Unduhan `hardinfo` dan `fastfetch` sebesar 27,5 MB belum selesai setelah beberapa menit. Kami mengukur paket ARM64 yang sama di ponsel yang sama melalui Tsinghua dan Alibaba. Keduanya memberi berkas yang benar. Saat itu indeks pembaruan biasa Tsinghua lebih mendekati sumber resmi. Kami memilih HTTPS Tsinghua untuk paket utama dan pembaruan biasa serta HTTPS Debian resmi untuk pembaruan keamanan. Indeks keamanan Tsinghua tertinggal sekitar empat jam. Lihat [catatan sinkronisasi Tsinghua dalam bahasa Mandarin](https://mirrors.tuna.tsinghua.edu.cn/help/debian/).

Rootfs ini memiliki skrip pembersih tembolok setelah pemasangan. Kami memastikan tahapnya masih mengunduh, menunggu kunci dilepas setelah penghentian, lalu menghapus hanya satu berkas parsial. Saat menyegarkan indeks kami sementara mengecualikan skrip penghapus tembolok, memverifikasi bahwa 20 paket lengkap tetap utuh, dan hanya mengunduh sisa 20,7 MB. APT mencatat sekitar dua detik untuk transfer tersebut, ditambah puluhan detik untuk ekstraksi dan konfigurasi. Kecepatan itu hanya mewakili koneksi saat uji.

Di Debian 13, `hardinfo` adalah paket transisi. Nama programnya `hardinfo2`, dengan menu Mandarin `硬件信息` (Informasi Perangkat Keras). `fastfetch` mendeteksi SM8150 delapan inti dan kernel kustom. Kernel bersama dan izin kontainer menentukan bagian yang dapat dibaca.

<a id="verification"></a>

## 10. Hasil yang dapat disimpulkan

| Pemeriksaan | Status | Cakupan bukti |
| --- | --- | --- |
| Dua sistem berdampingan | Diuji | Beranda dan kunci MIUI, Magisk, SELinux Enforcing |
| Modul sesuai | Diuji | 34 modul dan 4 indeks diperiksa. Ada 29 modul aktif. Kartu suara dan layanan audio tersedia, beberapa jalur audio belum diuji. |
| Akses ponsel dan komputer | Diuji | AVNC, terowongan VNC, SSH Wi-Fi, SSH USB cadangan, dan SFTP Wi-Fi |
| Desktop dan grafik | Diuji | Judul Mandarin, desktop 1280 × 720, OpenGL, dua bingkai piksel |
| Layanan dan mulai ulang | Diuji | Permintaan Java, tugas dan bridge Docker, kontainer dan layanan otomatis setelah satu kali mulai ulang normal |
| Seluler | Laporan pemilik setelahnya | Awalnya tanpa SIM. SIM, panggilan, dan data kemudian dilaporkan berfungsi. Tidak ada pengukuran independen. |
| Jangka panjang | Laporan penggunaan | Suhu, daya dan penggunaan normal menurut pemilik. Belum ada kurva kuantitatif, periode pengamatan seragam, atau latihan pemulihan OTA. |
| Kesetaraan keamanan dan latihan pemulihan | Belum terbukti | Tidak ada tanda tangan produsen, RTIC yang sesuai, CTS/VTS penuh, atau uji pemulihan fisik. |

Droidspaces 7.6.0 juga dapat mengubah batas proses latar Android serta memengaruhi mode diam ringan dan dalam saat dimulai. Pengaturan awal telah dikembalikan setelah uji dan mungkin berubah lagi pada penggunaan berikutnya. Android dan kontainer berhak istimewa bawaan berbagi kernel. Walaupun SELinux Enforcing, jangan gunakan susunan ini sebagai satu-satunya batas isolasi untuk tugas tidak tepercaya.

**Saran untuk perangkat lain** — Catat fitur yang kurang pada sistem pabrik, kapan Android memerlukan driver tertentu, dan tolok ukur keberhasilan beban kerja. Ketiga catatan ini membantu memilih antara mengubah kernel, menyesuaikan lingkungan pengguna, atau mengakhiri pekerjaan.

## Bacaan lanjutan

| Tujuan | Panduan |
| --- | --- |
| Membandingkan konfigurasi dan memeriksa volume | [Catatan kernel dan kompilasi](KERNEL.md) |
| Menyiapkan Debian, SSH, VNC, dan GPU | [Catatan penggunaan Debian](DEBIAN.md) |
| Mengadaptasi perangkat lain atau membuat laporan | [Pemeriksaan bertahap dan pemecahan masalah](CHECKLIST.md) |

Laporan keberhasilan maupun kegagalan berguna. Cantumkan nama kode, firmware, cabang kernel, versi Droidspaces dan systemd, serta pemeriksaan terakhir yang berhasil. Jangan kirim citra boot lengkap, berkas kalibrasi, akun, kunci, alamat jaringan, atau log mentah.

---

Berikutnya · [Catatan konfigurasi dan kompilasi kernel](KERNEL.md)

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
