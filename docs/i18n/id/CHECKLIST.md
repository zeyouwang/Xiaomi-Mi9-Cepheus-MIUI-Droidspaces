# Penerimaan bertahap dan pemecahan masalah

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

Salin tahap yang diperlukan ke catatan percobaan Anda. Catat bukti keberhasilan dan kondisi yang belum diuji agar pembaca lain dapat membandingkannya. Ubah satu kelompok variabel sekali waktu dan simpan kombinasi terakhir yang berfungsi.

## Sebelum mulai

- [ ] Catat nama kode, wilayah, versi ROM lengkap, Android, dan kernel aktif. Pisahkan `cepheus` dari `crux`.
- [ ] Pastikan Anda berwenang mengoperasikan perangkat. Cadangkan data penting dan siapkan bahan pemulihan sendiri. Tandai tujuan boot pabrik versi yang sama dan salinan yang sekarang masih berfungsi.
- [ ] Verifikasi susunan penyimpanan, header boot, dan jalur pemulihan. ADB nirkabel bisa hilang bila Android gagal menyala. Jika belum ada pemulihan yang sesuai, cukup lakukan percobaan komputer.
- [ ] Catat keadaan awal Wi-Fi, audio, layar, sidik jari, penyimpanan, SIM, dan siaga. Jangan tandai fungsi yang tidak diuji sejak awal sebagai lolos regresi.
- [ ] Catat perbedaan tanda tangan, rantai verifikasi, dan perlindungan saat berjalan. Baca [alur verifikasi boot AOSP](https://source.android.com/docs/security/features/verifiedboot/boot-flow). Jangan berasumsi citra kustom dapat boot dengan bootloader terkunci.

## Kembali ke tahap pertama yang gagal

| Tahap | Syarat berhasil | Periksa dahulu |
| --- | --- | --- |
| A Kernel | Konfigurasi aktif sesuai ruang nama, cgroup, dan sistem berkas | Izin baca, sumber konfigurasi tertanam, arsitektur, dependensi Kconfig dan kecukupan kernel sekarang |
| B Papan | Overlay benar, memori cadangan, penyimpanan dan simpul penting sesuai setelah digabung | ID papan dan susunan asli di samping status keluar alat |
| C Modul | Versi impor hasil kompilasi, indeks, izin, dan waktu pemasangan sesuai | Versi antarmuka, label berkas, dan waktu permintaan pertama secara terpisah |
| D Boot percobaan | Sejumlah penanda identitas cocok, beranda Android tersedia, kunci data dapat dibuka | Nama kernel, konfigurasi hasil ekstraksi, dan ID kompilasi untuk mendeteksi kernel lama |
| E MIUI | Log dibandingkan dengan bawaan dan layanan perangkat keras utama berfungsi | Manifes perangkat, FCM, perbedaan kesalahan pemuatan, pencarian bersyarat, dan peringatan umum |
| F Kontainer | Debian dapat dijalankan dan dihentikan, systemd PID 1, alamat serta DNS tersedia | Versi cgroup, waktu penerapan variabel, ruang citra, dan alamat jaringan |
| G Beban | SSH, Java, baca-tulis volume, dan koneksi bridge berhasil | Identitas login, unduhan, daemon, dan jaringan internal |
| H Desktop | Ponsel dan komputer mencapai sesi yang benar, judul Mandarin dan masukan berfungsi | Pendengar VNC, terowongan, proses desktop, lalu fon |
| I GPU | Perender, akses GPU, dan perubahan piksel konsisten | Lingkungan yang diterima aplikasi dan pembanding perangkat lunak |
| J Mulai ulang | Hentikan kontainer dan mulai ulang ponsel secara normal. Layanan pulih tanpa dijalankan manual. | ID boot, pembukaan kunci pertama, sambungan ulang Wi-Fi, pembatasan aplikasi latar |

## Gejala dan langkah diagnosis

### Android dan driver

| Gejala | Langkah berikutnya |
| --- | --- |
| Sudah mendapat izin Magisk tetapi fitur kurang | Periksa `/proc/1/ns` dan konfigurasi aktif. Bedakan fitur yang tidak dikompilasi dari kegagalan akses proses. |
| `disagrees about version of symbol module_layout` | Bandingkan `Module.symvers` dengan versi simbol modul lama. Pastikan keluaran dua kompilasi tidak tercampur. |
| Berkas modul ada tetapi tidak ditemukan saat boot | Periksa titik kait yang terlihat, dependensi, nama internal, dan log SELinux sebelum permintaan pertama. |
| Beranda terbuka tetapi ada peringatan masalah internal | Cari `Vendor interface is incompatible` dan cocokkan manifes framework serta vendor/ODM pada firmware sama. Jangan menebak dari peringatan umum. |
| Satu pencarian RMNET gagal sementara jalur lain berhasil | Verifikasi versi aktif, jalur yang dimuat dan modul akhir. Di sini jalur tambahan `5.4-gki` gagal, jalur biasa berhasil. Gunakan SIM untuk menguji jaringan seluler. |
| Emulator berhenti di Keymaster | Bandingkan dengan firmware asli versi sama. Bila keduanya berhenti di situ, catat batas simulasi dan uji perangkat keamanan pada ponsel. |

### Debian dan desktop

| Gejala | Langkah berikutnya |
| --- | --- |
| `systemd` tidak stabil | Bandingkan `systemd --version`, `findmnt -t cgroup,cgroup2` dan `/proc/1/cgroup`. Hierarki lama ini tidak dapat langsung digunakan pada systemd 258. |
| `docker info` normal, kontainer gagal | Coba citra lokal ARM64 untuk menyingkirkan masalah unduhan, lalu uji tugas, volume, bridge dan port secara berurutan. |
| SSH pertama kehabisan waktu setelah boot | Tunggu WLAN dan alamat kontainer. Periksa alamat LAN ponsel, sumber yang diizinkan, dan penerusan. Jangan simpulkan dari satu percobaan. |
| AVNC berfungsi tetapi VNC komputer gagal | Verifikasi koneksi SSH dari komputer, port lokal, tujuan terowongan yang diizinkan dan alamat tempat VNC mendengarkan. |
| Isi terbaca, judul masih kotak | Periksa fon judul dan waktu mulai `xfwm4`. Simpan pekerjaan dan mulai lagi seluruh sesi grafis. |
| Desktop hilang setelah izin GPU diaktifkan | Pulihkan pendengar Xvnc lalu berikan lingkungan GPU hanya ke aplikasi. Periksa otorisasi X, grup, ICD dan perender. |
| `hardinfo` terpasang tetapi perintah hilang | [hardinfo](https://packages.debian.org/trixie/hardinfo) di Debian 13 adalah paket transisi. Gunakan `hardinfo2` atau `硬件信息` (Informasi Perangkat Keras). Satu laporan tanpa uji performa memakan sekitar 40 detik. |

## Templat laporan

Sertakan hanya beberapa baris log yang diperlukan. Jangan kirim seluruh paket diagnostik. Hapus nama pengguna, alamat LAN, nomor seri, MAC, IMEI, nama jaringan, kunci dan token. Tampilkan hanya perubahan konfigurasi terkait.

```md
### Lingkungan
- Nama kode / SoC / RAM
- Wilayah dan versi ROM / versi Android / target FCM
- Versi kernel, commit sumber dan ringkasan perubahan
- Metode root / status SELinux
- Versi Droidspaces / arsitektur dan versi rootfs / versi systemd
- Versi driver grafik dan VNC / mode jaringan

### Langkah minimal untuk mengulangi
1. Pemeriksaan terakhir yang berhasil
2. Satu perubahan yang dilakukan
3. Tahap awal kegagalan dan jumlah pengulangan

### Bukti
- Hasil yang diharapkan dan yang diamati
- Konfigurasi terkait dan cuplikan log yang sudah disamarkan
- Ponsel, emulator atau pemeriksaan statis di komputer
- Hasil uji ulang dengan konfigurasi awal
- Bagian yang belum diuji
```

## Pengujian tambahan pada ponsel

Catat model, versi, kondisi, jumlah pengulangan, dan nilai pengukuran. Bukti berikut masih terbatas pada percobaan ini.

- Periksa layanan sebelum dan sesudah membuka kunci pertama kali. Ukur waktu dari mulai ulang sampai bisa login di jaringan yang sama.
- Dengan kondisi layar, jaringan dan pengisian sama, ukur konsumsi dan suhu saat kontainer mati, hanya layanan latar, dan desktop menganggur. Catat durasinya.
- Putus dan sambungkan Wi-Fi. Bedakan perubahan alamat, layanan berhenti, batas latar Android dan terowongan lama yang tidak berlaku.
- Uji panggilan SIM, SMS, data seluler, penerima telepon, pengeras suara, mikrofon, dan audio Bluetooth secara terpisah.
- Periksa ketergantungan aplikasi pada System V IPC, terutama memori bersama dan semafor antarproses.
- Uji pemulihan di perangkat percobaan dengan jalur pemulihan mandiri. Ulangi untuk tiap ROM, peningkatan kernel, atau OTA.

---

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
