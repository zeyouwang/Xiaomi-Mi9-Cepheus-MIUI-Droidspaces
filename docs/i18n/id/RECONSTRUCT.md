# Merekonstruksi sumber RC1 dari arsip asal

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)

[Enam kelompok patch](../../../source/patches/series) · [Revisi tetap](SOURCES.md) · [Daftar arsip](../../../source/configs/upstream.sha256) · [Skrip rekonstruksi](../../../tools/reconstruct.py) · [Dependensi kompilasi](BUILD.md)

**Lewati bagian ini jika sudah memiliki repositori Git lengkap.** Gunakan untuk meninjau asal penyesuaian atau memulihkan kode lengkap dari paket patch dan alat kompilasi. Skrip tidak mengunduh, memasang perangkat lunak, atau terhubung ke ponsel. Baca lisensi masing-masing proyek lalu unduh empat arsip berikut ke komputer.

## Sumber resmi dan nama berkas

Simpan keempat berkas di satu direktori dengan nama persis seperti di tabel. Arsip GitHub mempertahankan direktori teratas. Arsip AOSP dimulai dari akar proyek. Hindari cabang yang terus berubah dan jangan mengganti nama versi lain atau melewati pemeriksaan.

| Komponen | Arsip asal | Pemeriksaan |
| --- | --- | --- |
| SM8150 | [`kernel-073dc077f092daafa947b85fd87b0a5516339098.tar.gz`](https://codeload.github.com/kmou424/android_kernel_xiaomi_sm8150/tar.gz/073dc077f092daafa947b85fd87b0a5516339098) | SHA-256 asli |
| AOSP dtc | [`dtc-b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz`](https://android.googlesource.com/platform/external/dtc/+archive/b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz) | 280 entri |
| AOSP libufdt | [`libufdt-f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz`](https://android.googlesource.com/platform/system/libufdt/+archive/f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz) | 106 entri |
| MiCode WLAN | [`wlan-31ccc834535a82eaa9ef7134a8ee1d9eeafe8129.tar.gz`](https://codeload.github.com/MiCode/vendor_qcom_opensource_wlan/tar.gz/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) | SHA-256 asli |

Contoh unduhan manual ini bersifat opsional. Jalankan di Bash pada Linux atau WSL 2 dengan direktori baru tiap kali dan hentikan jika satu unduhan gagal. Anda juga bisa menyimpan melalui peramban dengan nama di tabel. Simpan arsip di luar repositori yang akan dikirim.

```bash
(
  set -eu
  mkdir "$HOME/mi9-inputs"
  cd "$HOME/mi9-inputs"
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'kernel-073dc077f092daafa947b85fd87b0a5516339098.tar.gz' 'https://codeload.github.com/kmou424/android_kernel_xiaomi_sm8150/tar.gz/073dc077f092daafa947b85fd87b0a5516339098'
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'dtc-b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz' 'https://android.googlesource.com/platform/external/dtc/+archive/b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz'
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'libufdt-f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz' 'https://android.googlesource.com/platform/system/libufdt/+archive/f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz'
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'wlan-31ccc834535a82eaa9ef7134a8ee1d9eeafe8129.tar.gz' 'https://codeload.github.com/MiCode/vendor_qcom_opensource_wlan/tar.gz/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129'
)
```

## Rekonstruksi luring

Gunakan akun Linux biasa, Python 3.10+, GNU tar, dan Git. Sisakan minimal 2 GiB untuk rekonstruksi dan 12 GiB lagi untuk kompilasi penuh. Jalankan dari direktori yang berisi `tools/reconstruct.py` dan `source/`. Pilih jalur Linux baru di luar paket, repositori, dan direktori masukan. Di WSL 2 hindari drive Windows yang dipasang.

```bash
python3 -I -B tools/reconstruct.py "$HOME/mi9-inputs" "$HOME/mi9-rc1-restored"
```

Tunggu `OK: 73648 files, 45 symlinks, 404 executables` lalu siapkan [dependensi kompilasi](BUILD.md). Pemeriksaan berikut tidak mengompilasi kernel atau menghubungi ponsel.

```bash
cd "$HOME/mi9-rc1-restored" && bash build.sh check
```

Untuk kompilasi lengkap, tetap di direktori hasil rekonstruksi dan pilih jalur keluaran baru. Sesuaikan jumlah pekerjaan paralel dengan memori yang ada.

```bash
JOBS=6 OUT="$HOME/mi9-rc1-out" bash build.sh
```

Jangan gunakan hasil sebagian jika terjadi kesalahan. Periksa asal masukan dan ulangi di direktori baru. Rekonstruksi lokal tidak memberikan hak untuk mendistribusikan semua berkas asal. Jangan tulis `dist/Image-dtb` langsung ke ponsel.

## Mengapa SHA-256 arsip AOSP bisa berubah?

Pada pemeriksaan 2026-12-29, dua unduhan Gitiles pada commit sama dan arsip asli memiliki `mtime` entri tar berbeda. Nama, jenis, mode, panjang, dan isi sesuai. `source/scripts/replay.sh` asli RC1 memeriksa hash penuh keempat arsip, sehingga memerlukan salinan persis. Jalur alternatif ini mempertahankan skrip dan daftar semula.

- Arsip kernel serta WLAN tetap harus cocok dengan SHA-256 yang ditetapkan.
- Untuk dua arsip kecil AOSP, skrip hanya menerima berkas biasa dan direktori yang jalurnya sesuai. Jalur ganda, tautan, dan izin tidak wajar ditolak. Rekaman diurutkan dan diperiksa seluruhnya dalam memori. Hanya entri terverifikasi yang ditulis. Penanda waktu dikecualikan dari perbandingan isi.
- Tiap rekaman berupa `[path, kind, mode, size, sha256]`. Bidang terakhir untuk direktori berupa string kosong. Izin menggunakan 12 bit terbawah. Rekaman diurutkan menurut jalur, ditulis sebagai JSON ASCII ringkas tanpa spasi, satu baris berakhir LF, lalu digabung dan dihitung SHA-256-nya. Acuan berasal dari arsip asli.
- Hasil akhir diperiksa terhadap `MANIFEST.sha256` dan `configs/tree.json` RC1. Jalur tambahan, berkas hilang, perubahan izin atau tujuan tautan ditolak. Kesamaan sumber dan reproduksi biner identik perlu diverifikasi secara terpisah.

| Arsip | SHA-256 daftar entri |
| --- | --- |
| dtc | `0c90cff570ad99b5a282590f936dcb343142146ef667c0049a9024a4537021ac` |
| libufdt | `0c62149fec8fb0fa6588a07b3586ddaa357df0f17d31968026acf4f3951456e0` |

---

Berikutnya · [Membuat ulang pemasang Magisk Mi 9 RC1](INSTALLER.md)

[Beranda Indonesia](../README.id.md) · [Daftar panduan](INDEX.md)
