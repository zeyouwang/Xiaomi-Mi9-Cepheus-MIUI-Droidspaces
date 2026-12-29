# Menyiapkan penerapan di perangkat sendiri

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

Pembuatan berkas boot dan konfigurasi Debian dapat dilakukan terpisah. Jika Debian sudah berjalan, langsung ke bagian 2. Ganti `LINUX_USER`, `PHONE_LAN_IP`, dan semua contoh jalur dengan nilai sebenarnya. Alat ini tidak menghubungi ponsel, mengubah partisi, atau memberikan izin root untuk Anda.

## 1. Menyiapkan berkas boot di komputer Linux

Pastikan perangkat Xiaomi Mi 9 `cepheus` dengan MIUI Tiongkok `V12.5.6.0.RFACNXM`. Ponsel pengembangan memakai bootloader terbuka dan Magisk 31.1. Sistem, header, versi, dan ramdisk lain memerlukan pemeriksaan terpisah. Cadangkan data, simpan boot pabrik versi yang sama dan boot Magisk yang masih berfungsi, serta siapkan jalur pemulihan USB. Simpan cadangan di luar pohon sumber dan lampiran publik.

Selesaikan [kompilasi sumber](SOURCE.md) terlebih dahulu. Perintah berikut hanya membuat berkas lokal. Argumen terakhir harus berupa direktori pribadi baru di luar paket.

```bash
python3 -I tests/boot.py "$OUT/dist"
python3 -I deploy/prepare-boot.py "$OUT/dist" "$HOME/private/own-magisk.img" "$HOME/private/cepheus-trial"
```

Skrip memeriksa hash kernel, header v1, halaman 4096 bita, bidang versi sistem, pola argumen boot, dan aturan initramfs Magisk. Ramdisk dan baris perintah templat dipertahankan. Nama satu-satunya parameter `skip_initramfs` di kernel baru diganti menjadi `want_initramfs`, lalu ID header dihitung ulang untuk menghasilkan `trial.img`. Kesesuaian templat tidak membuktikan identitas perangkat atau keaslian ramdisk. Jika masukan ditolak, periksa kembali firmware dan templat.

Hanya untuk penelitian format partisi, gunakan `--with-footer` dengan direktori keluaran baru. Opsi ini juga menghasilkan `boot-unsigned.img` sepanjang 128 MiB dengan urutan properti firmware yang sama. Alat AOSP membuat dan membaca ulang footer SHA-256. Algoritmanya NONE tanpa tanda tangan produsen. Pemeriksaan mandiri hanya membuktikan konsistensi internal. Kedua citra dapat memuat data pribadi. Jangan ikut mendistribusikannya.

**Kapan harus berhenti** — Jangan lanjut ke operasi partisi jika jalur pemulihan belum jelas, model atau versi berbeda, cadangan asli tidak ada, atau kernel aktif belum diperiksa. Paket sumber tidak menyediakan perintah otomatis untuk menulis partisi, mengubah vbmeta, atau menulis dtbo. Setelah masuk Android, periksa `uname -r` untuk memastikan `4.14.190-perf-mi9ds`. Lanjutkan dengan `cat /proc/modules`, `cat /proc/mounts`, `getenforce`, peringatan boot, dan log driver. Beranda MIUI saja tidak membuktikan versi kernel. Catat sidik jari, kecerahan, panggilan, data seluler, Wi-Fi, Bluetooth, rekaman dan pemutaran audio, pengisian daya, serta siaga secara terpisah. Tandai yang belum diuji.

## 2. Mengatur Debian dalam Droidspaces

Di Android, selesaikan izin dan pemeriksaan komponen latar Droidspaces. Konfigurasi acuan menggunakan versi 7.6.0, satu Debian 13 ARM64, systemd, NAT, dan citra khusus. Pastikan ponsel dan kontainer dapat dinyalakan serta DNS dan repositori berfungsi sebelum mengaktifkan mulai otomatis. Lewat aplikasi, teruskan TCP 2222 ke port kontainer 22 hanya dari sumber tepercaya. Jangan petakan 5901 ke luar. Untuk GPU, aktifkan `enable_gpu_mode` dan biarkan akses perangkat keras umum nonaktif. Driver Mesa harus mendukung KGSL. Paket distribusi biasa mungkin tidak menyediakannya.

Di terminal administrator Debian, pastikan ada pengguna biasa dan layanan SSH. Periksa paket Mesa serta paket yang ditahan versinya. Tinjau perubahan yang direncanakan dan pasang hanya dependensi yang belum ada. Contoh berikut untuk lingkungan baru.

```bash
dpkg --print-architecture
systemctl is-system-running
apt-mark showhold
apt update
apt install openssh-server xfce4 dbus-x11 tigervnc-standalone-server tigervnc-tools xauth x11-utils x11-xserver-utils fonts-noto-cjk fontconfig mesa-utils python3 iproute2
fc-cache -f
```

Sebagai pengguna biasa Debian, buat sandi VNC tersendiri. Jangan gunakan kembali sandi SSH atau akun sistem.

```bash
umask 077
mkdir -p "$HOME/.config/mi9-vnc"
tigervncpasswd "$HOME/.config/mi9-vnc/passwd"
```

Letakkan `deploy/debian` di direktori yang dikendalikan administrator di dalam kontainer. Periksa isinya lalu jalankan sebagai root kontainer. Pemasang memerlukan NAT Droidspaces, ARM64, systemd, dan pengguna biasa. Jika ada berkas dengan nama sama, pemasang berhenti. Bandingkan dengan desktop yang sudah ada sebelum melakukan perubahan. Hindari instalasi ulang pada konfigurasi yang berfungsi.

```bash
cd deploy/debian
bash install.sh LINUX_USER
systemctl cat mi9-desktop.service
systemctl start mi9-desktop.service
sh check.sh
```

Setelah desktop berfungsi, administrator kontainer dapat menjalankan `systemctl enable mi9-desktop.service`. Droidspaces mengatur apakah kontainer dimulai saat Android menyala. Untuk menonaktifkan desktop jalankan `systemctl disable --now mi9-desktop.service`. Periksa masalah dengan `journalctl -u mi9-desktop.service -b`. Jika judul jendela tetap berupa kotak setelah mengganti fon, simpan pekerjaan dan buka ulang sesi XFCE secara penuh.

## 3. Mengakses lewat SSH dari komputer

Pastikan nama berkas belum dipakai. Buat kunci khusus untuk perangkat ini di komputer.

```bash
ssh-keygen -t ed25519 -f ~/.ssh/mi9_lab_ed25519
```

Tambahkan hanya satu baris dari `.pub` ke `~/.ssh/authorized_keys` milik pengguna biasa dalam kontainer. Direktori dan berkas harus dimiliki pengguna itu dengan izin masing-masing 700 dan 600. Sebelum menjalankan SSH, periksa `sshd -t`, sidik jari kunci host, pengguna yang diizinkan, dan metode autentikasi. Cocokkan sidik jari saat masuk. sshd harus mengizinkan penerusan lokal ke `127.0.0.1:5901`. Paket tidak menulis ulang kebijakan autentikasi yang ada.

Salin `deploy/ssh-config.example` ke direktori home komputer. Ganti host dan nama pengguna lalu gabungkan ke `~/.ssh/config`. Pertahankan koneksi `ssh mi9-lab`. Di penampil VNC komputer, gunakan `127.0.0.1` port `15901`. Di Xshell gunakan alamat LAN ponsel, port 2222, akun biasa, dan kunci privat Anda lalu tambahkan penerusan lokal yang sama. Templat rilis hanya mendengarkan alamat loopback kontainer sehingga AVNC di ponsel pun memerlukan terowongan lokal. Sambungan langsung ke alamat kontainer pada perangkat pengembangan tidak termasuk templat ini.

Sebagai pengguna biasa jalankan `mi9-gpu` untuk melihat perender dan `mi9-gpu-check` untuk uji shader dan pembacaan piksel singkat. Pastikan KGSL dapat diakses, Mesa mendukungnya, dan perender menampilkan Adreno 640 sebelum menyimpulkan akselerasi perangkat keras aktif. Gunakan `mi9-software glxinfo -B` sebagai pembanding perangkat lunak. Server VNC selalu menggunakan tampilan perangkat lunak. Aplikasi kembali ke perender perangkat lunak bila deteksi gagal. Jangan berikan izin tulis untuk semua pengguna pada simpul GPU.

---

Berikutnya · [Paket rilis dan sumbernya](TOOLS.md)

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
