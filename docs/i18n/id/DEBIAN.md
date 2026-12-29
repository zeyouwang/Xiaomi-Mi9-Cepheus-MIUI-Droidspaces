# Catatan penggunaan Debian

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

Panduan ini mengasumsikan Android sudah dapat boot dengan stabil dan seluruh pemeriksaan wajib Droidspaces berhasil. Tiap bagian dapat digunakan sendiri. **Perhatikan tempat menjalankan perintah.** `mi9` adalah nama contoh. Ganti `PHONE_LAN_IP`, `DEBIAN_NAT_IP`, `LINUX_USER`, dan penanda sejenis dengan nilai dari lingkungan Anda.

## 1. Mulai dengan konfigurasi sederhana

**Di aplikasi Droidspaces pada Android**, ikuti [panduan resmi](https://www.droidspaces.org/docs/installation-android.html) untuk memberikan izin root dan memeriksa komponen latar. Mulai ulang jika diminta. Buat satu rootfs sesuai arsitektur ponsel. Kami hanya memakai satu Debian 13 ARM64 berisi XFCE dan TigerVNC, dengan AVNC di ponsel.

| Opsi | Pilihan kami | Alasan |
| --- | --- | --- |
| Nama kontainer dan host | Keduanya `mi9` | Layanan dan profil koneksi mudah dikenali |
| Jaringan | NAT, alamat tetap belakangan | Pastikan DNS dan akses keluar berfungsi sebelum menyediakan koneksi masuk |
| Penyimpanan | Citra sparse ext4 8 GiB pada penyimpanan internal | Bedakan batas citra dan pemakaian sebenarnya. Beban Docker memerlukan ruang tambahan. |
| Mode operasi | Kontainer berhak istimewa bawaan, SELinux Enforcing | Hanya jalankan perangkat lunak tepercaya. Seluruh layanan belum diuji tanpa hak istimewa. |
| Penyimpanan Android dan akses perangkat keras umum | Keduanya nonaktif | Hanya izinkan GPU pada tahap grafik |
| Hierarki sumber daya | cgroup v1 pada ponsel ini | Tentukan sesuai host dan versi systemd |
| Mulai otomatis | Nonaktif sampai stabil | Pastikan kontainer dapat dimulai, dihentikan, dan dimasuki kembali |

Berikut **cuplikan konfigurasi 7.6.0**. Jangan timpa seluruh `container.config` dengannya. Utamakan aplikasi atau CLI versi yang sesuai dan pertahankan jalur, alamat, serta bidang lain yang dibuat aplikasi. Tiap rootfs bisa membawa perangkat lunak berbeda.

```ini
net_mode=nat
use_sparse_image=1
sparse_image_size_gb=8
force_cgroupv1=1
enable_android_storage=0
enable_hw_access=0
selinux_permissive=0
```

Setelah memeriksa pengendali v1 cpu, cpuset, memory, dan freezer, kami mengarahkan `env_file` ke berkas lingkungan kontainer. Masukkan `SYSTEMD_CGROUP_ENABLE_LEGACY_FORCE=1` pada baris tersendiri. Simpan pekerjaan dan konfigurasi lalu mulai ulang kontainer. Pengaturan ini menggunakan systemd 257. [Catatan rilis systemd 258](https://github.com/systemd/systemd/releases/tag/v258) menyatakan dukungan hierarki lama dihapus.

**Di terminal Debian**, jalankan pemeriksaan baca-saja berikut. Jika dijalankan dari shell Android, PID 1 akan tetap berupa init Android.

```sh
cat /etc/os-release
dpkg --print-architecture
ps -p 1 -o comm=
systemd --version | head -n 1
systemctl is-system-running
systemctl --failed --no-pager
cat /proc/1/cgroup
findmnt -t cgroup,cgroup2
df -h /
ip -4 -br addr show dev eth0
ip -4 route show default
getent hosts deb.debian.org
```

Kami mendapatkan `arm64`, `systemd`, `running` dan 0 unit gagal. Bedakan alamat kontainer pada `eth0` dari alamat `docker0` yang dibuat Docker belakangan. Jika SSH atau VNC bermasalah, periksa dahulu apakah alamat jaringan telah diperoleh.

## 2. Memilih repositori sesuai jaringan

**Di terminal root Debian**, periksa berkas aktif pada `/etc/apt/sources.list` dan `/etc/apt/sources.list.d/`. Kami memakai `debian.sources` dengan format deb822. Lihat [manual sources.list Debian](https://manpages.debian.org/trixie/apt/sources.list.5.en.html) untuk setiap bidang.

1. Pastikan versi distribusi, arsitektur, dan berkas kunci tanda tangan. Cadangkan berkas asli di luar direktori konfigurasi repositori. Pertahankan komponen, `Signed-By` dan pembaruan keamanan.
2. Bandingkan **rilis, arsitektur dan berkas yang sama**. Ukur waktu transfer paket dan periksa tanggal `InRelease`. Biarkan APT memverifikasi tanda tangan dan hash paket. Ping saja tidak cukup.
3. Kami memilih [cermin Debian Tsinghua, panduan berbahasa Mandarin](https://mirrors.tuna.tsinghua.edu.cn/help/debian/) untuk paket utama dan `trixie-updates`. Pembaruan keamanan tetap dari Debian resmi. Ukur ulang sesuai lokasi dan operator Anda.
4. Tunggu pemasangan lain selesai kemudian perbarui indeks dan periksa sumber kandidat. Contoh berikut tidak melakukan peningkatan versi.

```sh
apt-get -o APT::Update::Error-Mode=any update
apt-cache policy hardinfo2 fastfetch
apt-get --simulate install hardinfo fastfetch
```

Pasangan URI ini hanya untuk Debian 13. Hindari mencampurkan rilis.

| Suites | URIs |
| --- | --- |
| `trixie trixie-updates` | `https://mirrors.tuna.tsinghua.edu.cn/debian` |
| `trixie-security` | `https://deb.debian.org/debian-security` |

Ketika mengganti repositori, kami memastikan transfer masih berlangsung dan dpkg belum membongkar paket. Dengan izin pengguna, transfer dihentikan. Setelah kunci dilepas, hanya satu berkas parsial dihapus. Sebanyak 20 paket lengkap tetap utuh. Kait `docker-clean` pada rootfs ini membersihkan tembolok saat pembaruan. Kami mengecualikannya hanya selama penyegaran indeks itu, lalu mempertahankan perilaku normal setelah pemasangan. **Jangan hapus berkas kunci APT secara manual atau memutus daya ketika dpkg sedang mengonfigurasi paket.**

## 3. Uji layanan latar terlebih dahulu

**Di terminal Debian**, periksa dahulu perangkat lunak dan versi paket yang ada. Perhatikan dependensi Mesa dan desktop, terutama pada rootfs yang menyediakan driver grafik kustom.

| Kegunaan | Paket atau perintah | Pengujian minimal |
| --- | --- | --- |
| SSH | `openssh-server` | Pengguna biasa masuk dengan kunci sendiri dan memperoleh terminal UTF-8 |
| Grafik | `xfce4-session`, `tigervnc-standalone-server`, `fonts-wqy-microhei` | Desktop muncul, masukan berfungsi, judul Mandarin terbaca |
| Java | `openjdk-21-jre-headless` | Aplikasi nyata menjawab beberapa permintaan |
| Docker | `docker.io` | Tugas ARM64, data volume persisten, akses ke port loopback yang dipetakan |
| Informasi sistem | `hardinfo`, `fastfetch` | Menu `硬件信息` (Informasi Perangkat Keras), terminal menampilkan kernel dan CPU |

```sh
java -version
systemctl is-active ssh
systemctl is-active docker
systemctl --failed --no-pager
```

**Di terminal Debian yang sudah memiliki izin administrasi Docker**, perintah berikut hanya menanyakan status daemon tanpa mengunduh citra. Jika pengguna biasa tidak bisa mengakses soket, gunakan terminal administrator untuk memastikan keadaan dan pertahankan izin soket yang terbatas.

```sh
docker version
docker info --format '{{.Architecture}} {{.Driver}} {{.CgroupDriver}} {{.CgroupVersion}}'
```

Hasil kami `aarch64 overlay2 cgroupfs 1`. Untuk memisahkan akses registri dari kemampuan eksekusi, kami membuat citra lokal sementara dengan BusyBox ARM64 statis terverifikasi. Tugas pertama menulis penanda ke volume bernama, tugas kedua membacanya. Terakhir, layanan HTTP sementara memakai bridge dengan port yang hanya terikat ke loopback Debian. Setelah verifikasi kami menghapus hanya sumber daya uji sendiri. Lihat [opsi Docker run](https://docs.docker.com/engine/containers/run/).

Layanan Java juga hanya mendengarkan loopback. Klien memeriksa arsitektur, versi utama Java, dan nomor permintaan. Ini membantu mendeteksi layanan yang berhenti atau dimulai ulang setelah respons pertama berhasil.

## 4. Mengenali tiga alamat untuk satu desktop

Bagian ini menjelaskan prototipe. Untuk templat rilis yang hanya mendengarkan loopback dan memakai port `15901` pada komputer, ikuti [penerapan RC1](DEPLOY.md).

| Alamat | Dapat diakses langsung dari | Pemakaian |
| --- | --- | --- |
| `PHONE_LAN_IP` | Perangkat LAN rumah yang memiliki jalur ke ponsel | Komputer menghubungi port penerusan SSH di ponsel |
| `DEBIAN_NAT_IP` | Android dan proses yang memiliki rute ke kontainer | Tujuan AVNC dan tujuan penerusan VNC dari server SSH |
| `127.0.0.1` | Perangkat atau ruang nama jaringan tempat proses berjalan | Penampil VNC di komputer terhubung ke penerusan SSH lokal komputer |

**Di Droidspaces dan terminal administrator Debian**, kami menetapkan alamat NAT tetap dan `port_forwards=2222:22/tcp`. Batasi sumber ke LAN tepercaya dan koneksi ponsel yang diperlukan. Buat pengguna biasa dan masukkan kunci publik Anda ke `authorized_keys` miliknya. Uji koneksi baru sebelum memperketat kebijakan login. Pertahankan terminal pengelolaan yang dapat digunakan di ponsel. Login root jarak jauh tidak diaktifkan.

**Di komputer**, buat kunci khusus mengikuti [panduan OpenSSH Windows](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_keymanagement). Periksa nama duplikat sebelum menambahkan bagian host terpisah ke `.ssh/config` di direktori home. `mi9_ed25519` merupakan contoh nama kunci privat. Simpan kunci privat pada klien dan daftarkan kunci publik saja pada server.

```sshconfig
Host mi9
    HostName PHONE_LAN_IP
    Port 2222
    User LINUX_USER
    IdentityFile ~/.ssh/mi9_ed25519
    IdentitiesOnly yes
    ServerAliveInterval 30
```

Pada koneksi pertama, cocokkan sidik jari kunci host yang ditampilkan dengan hasil pembacaan independen untuk algoritma sama di ponsel. Untuk Ed25519, jalankan `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` dari terminal administrator Debian. Jika sidik jari berubah, periksa alamat, riwayat pemasangan ulang, dan identitas host.

```sh
ssh mi9
```

Di FinalShell, buat sesi SSH dengan alamat ponsel, port penerusan, dan pengguna Debian biasa. Pilih autentikasi kunci publik lalu impor kunci klien pada bidang kunci privat. Nama sesi FinalShell dan alias OpenSSH dikelola terpisah. [Contoh tampilan FinalShell dalam bahasa Mandarin](https://docs.dmit.io/zh/guide/instance/connect/finalshell)

### Pastikan server VNC mendengarkan

**Di terminal Debian**, kami memakai sesi XFCE pengguna biasa dan nomor tampilan TigerVNC `:1` dengan port eksplisit `5901`. Layanan terikat hanya ke alamat internal kontainer dengan pembatasan sumber ke gateway ponsel dan jalur loopback lokal, serta autentikasi VNC tersendiri. Jangan buka port ini pada router.

```sh
ss -ltn | grep -E ':(22|5901)[[:space:]]'
pgrep -x Xtigervnc
pgrep -x xfce4-session
pgrep -x xfwm4
```

- **Ponsel** — Hubungkan AVNC langsung ke `DEBIAN_NAT_IP` port `5901`. Gunakan sandi berbeda untuk desktop dan akun Debian.
- **Komputer** — Pastikan server SSH mengizinkan penerusan lokal ke port `5901` di alamat kontainer tersebut. Ganti `DEBIAN_NAT_IP` dan biarkan terowongan di bawah tetap aktif di terminal komputer tersendiri. Hubungkan penampil VNC ke `127.0.0.1` pada port standar 5900. Server SSH yang membuka koneksi tujuan. Jika VNC hanya terikat di alamat internal, alamat loopback kontainer tidak dapat menggantikannya.

```sh
ssh -N -T -o ExitOnForwardFailure=yes -L 127.0.0.1:5900:DEBIAN_NAT_IP:5901 mi9
```

Menutup penampil, menghentikan terowongan SSH, keluar dari XFCE dan menghentikan Debian adalah empat tindakan berbeda. Putuskan penampil saja bila ingin meninggalkan aplikasi terbuka. Keluar dari XFCE akan menutup aplikasi grafisnya. Layanan terpisah yang dikelola systemd dapat tetap aktif.

## 5. Huruf Mandarin tampil sebagai kotak

**Di terminal pengguna biasa dalam XFCE**, periksa locale, pemilihan fon, dan proses yang menggambar teks. Sebagian proses mungkin sudah berjalan sebelum fon dipasang.

```sh
locale
fc-list :lang=zh family | head
fc-match 'sans-serif:lang=zh-cn'
fc-match 'monospace:lang=zh-cn'
xfconf-query -c xsettings -p /Gtk/FontName
xfconf-query -c xfwm4 -p /general/title_font
```

Kami memakai `zh_CN.UTF-8`, WenQuanYi Micro Hei 10, versi monospace 10, dan judul tebal 9. Jika pencocokan fon sudah benar, buka ulang aplikasi, lalu segarkan komponen desktop terkait. Terakhir, simpan pekerjaan dan masuk lagi ke XFCE jika perlu. Uji kata yang sama pada judul, isi jendela, dan terminal. Metode masukan Mandarin diatur tersendiri.

## 6. Memeriksa tampilan virtual dan akselerasi aplikasi secara terpisah

**Di pengaturan Droidspaces, layanan Debian, dan terminal desktop**, kami mengaktifkan `enable_gpu_mode=1` sambil mempertahankan `enable_hw_access=0`. Pastikan pengguna desktop masuk grup yang dapat mengakses simpul GPU. Setelah mengubah grup, buat sesi login baru. Jangan membuat perangkat dapat ditulis semua pengguna. Baca [panduan tampilan dan GPU Droidspaces](https://www.droidspaces.org/docs/graphics-and-audio.html).

**Pertama, pastikan tampilan virtual aktif.** Hanya proses Xtigervnc yang menerima `LIBGL_ALWAYS_SOFTWARE=1` dan `GALLIUM_DRIVER=llvmpipe` bersama `-rendernode ""`. Di [versi TigerVNC yang dipakai](https://manpages.debian.org/trixie/tigervnc-standalone-server/Xtigervnc.1.en.html), jalur kosong mematikan pemilihan otomatis simpul DRI3. Pertahankan parameter autentikasi, alamat dengar, dan sesi lainnya.

**Kedua, periksa susunan grafik di terminal pengguna desktop.** Rootfs ini menyediakan Mesa dengan KGSL. Versi pada catatan paket bisa berbeda dari driver yang dimuat. Periksa `apt-mark showhold`, berkas ICD, izin perangkat, dan perender sebelum mengubah paket Mesa.

```sh
id
ls -l /dev/kgsl-3d0
ls /usr/share/vulkan/icd.d/
apt-mark showhold
glxinfo -B
```

**Ketiga, batasi percobaan pada proses turunan terminal ini.** Nama berkas ICD Vulkan berikut khusus untuk sistem ini. Jika tidak ditemukan, periksa opsi kompilasi driver dan jalur pemasangannya. Variabel lingkungan tidak dapat menambahkan dukungan KGSL yang belum tersedia di Debian biasa.

```sh
(
    unset LIBGL_ALWAYS_SOFTWARE
    export MESA_LOADER_DRIVER_OVERRIDE=zink
    export GALLIUM_DRIVER=zink
    export LIBGL_KOPPER_DRI2=true
    export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/freedreno_icd.aarch64.json
    export MESA_VK_WSI_DEBUG=sw
    glxinfo -B
)
```

[Mesa Zink](https://docs.mesa3d.org/drivers/zink.html) memetakan OpenGL ke Vulkan dan [Turnip](https://docs.mesa3d.org/drivers/freedreno.html) menjalankan Vulkan pada Adreno. Penyajian melalui memori bersama dan perenderan GPU bisa digunakan bersamaan. Kami menguji pengaturan ini pada driver dengan teks OpenGL `Mesa 27.0.0-devel`. Versi lain mungkin menerima parameter berbeda.

**Keempat, singkirkan perenderan perangkat lunak dan gambar kosong.** Kami memeriksa perender dengan batas waktu sebelum XFCE dimulai. Jika gagal, desktop tetap menggunakan perangkat lunak agar bisa dimasuki. Jika berhasil, XFCE dan aplikasi baru mewarisi variabel di atas. Berikut sampel RGB dari akun biasa setelah ponsel dimulai ulang.

| Bingkai | Pembacaan OpenGL | Pembacaan jendela X11 | Latar |
| --- | --- | --- | --- |
| 1 | (55, 209, 166) | (55, 209, 166) | (20, 37, 57) |
| 2 | (243, 157, 59) | (243, 157, 59) | (20, 37, 57) |

Untuk mengulanginya, gambar dua segitiga berurutan dengan warna berbeda pada jendela kecil. Ambil sampel di dalam segitiga dan latar setelah setiap pengiriman gambar. Bandingkan `glReadPixels` dengan pembacaan sistem jendela. Rekam perender, status `Accelerated`, dan akses KGSL milik proses itu. Kueri Vulkan langsung juga mengenali Turnip Adreno 640. Enkode video, kualitas melalui jaringan, dan laju bingkai VNC perlu dinilai terpisah.

## 7. Aktifkan mulai otomatis paling akhir

`run_at_boot=1` memulai kontainer setelah Android menyala. Di dalam kontainer, SSH, Docker, dan desktop harus diatur sendiri-sendiri. Desktop dijalankan sebagai layanan pengguna biasa dengan direktori runtime dan berkas otorisasi X tersendiri. Layanan menunggu sekitar 45 detik paling lama sampai `eth0` memperoleh IPv4 yang diharapkan dan rute bawaan. Jumlah percobaan ulang dibatasi. `mi9-desktop` adalah layanan yang kami buat dan tidak ada otomatis pada instalasi resmi baru.

Untuk uji akhir kami menghentikan kontainer secara normal lalu memulai ulang ponsel secara normal. Periksa ID boot berubah, Droidspaces mencatat mulai otomatis, dan komputer dapat masuk lewat SSH tanpa membuka kontainer secara manual. Lalu periksa layanan, VNC dan GPU. Kami memverifikasi ketersediaan setelah kunci layar pertama kali dibuka. Operasi tanpa campur tangan sebelum pembukaan pertama belum teruji.

---

Berikutnya · [Penerimaan bertahap dan pemecahan masalah](CHECKLIST.md)

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
