# Mi 9 RC1 yükleyicisini kaynak koddan oluşturma

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

Bu paket telefonda kullanılan Magisk ZIP dosyasını üretir. **Kaynak ZIP’ini Magisk ile kurmayın.** Derleme ve denetim bilgisayarda yapılır. RC1 çekirdeği gerçek bir telefonda denendi. Yükleyicinin yazma ve kurtarma işlevleri yalnızca benzetimde sınandı.

## RC1 paketlerinden derleme

Linux veya WSL 2’de normal kullanıcıyla çalışın. Referans ortamı Ubuntu 22.04, Python 3.10.12, zlib 1.2.11, AArch64 GCC 11.4.0 ve binutils 2.38 içeriyordu. Bash, Python 3.10+, coreutils, dpkg, gcc-aarch64-linux-gnu, binutils-aarch64-linux-gnu ve linux-libc-dev-arm64-cross gerekir. Kaynakları Linux dosya sistemine LF satır sonlarını koruyarak açın. `Mi9-Cepheus-RC1-Prebuilt.zip` dosyasını açmadan bu dizinin bir üstüne koyun.

```bash
sha256sum -c SHA256SUMS
python3 -I -B pack.py ../Mi9-Cepheus-RC1-Prebuilt.zip ../rebuilt.zip
sha256sum ../rebuilt.zip
```

Betik yalnızca yeni çıktı yolunu kabul eder. Araç zincirinin geçici dizininde boşluksuz ASCII yol kullanın. Paketteki statik kitaplıkların özeti doğrulanır ve geçici dizine açılır. İnternet veya ARM64 paket kurulumu gerekmez. Aşağıdaki değerler referans ortamına aittir. Araç zinciri ya da sıkıştırma kitaplığı farklıysa ZIP baytları değişebilir.

| Dosya | SHA-256 |
| --- | --- |
| Mi9-Cepheus-RC1-Prebuilt.zip | `0c829093a3c0ee82c0933a3f0c955365ae03a207468286870384481da3c79545` |
| dist/Image-dtb | `ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8` |
| Mi9-Cepheus-RC1-Magisk.zip | `751cabb0969f8e219a7b84a434587acb0679d1b57f5449a1e4dc438dbd65bf99` |
| Mi9-Cepheus-RC1-Developer.zip | `500355c4a8d188b1393f4543279306ce792219d938df6ebe870c14c4e1cee576` |

Aynı sürümün `Mi9-Cepheus-RC1-Developer.zip` dosyasında çekirdeğin ve sürücülerin derleme açıklamaları ile `cepheus-miui-droidspaces-src-rc1.tar.gz` arşivi bulunur. Tam çekirdek derlemesi araç zincirinden ve dosya sistemi üst verilerinden etkilenir. Yükleyici yalnızca doğrulanmış hazır çekirdeği kullanır.

## Çevrimdışı inceleme

`boot.c` bellekte Android v1 biçimini işler. Linux inceleme sürümü OpenSSL geliştirme başlıklarını ve `libcrypto` kullanır. Aygıta erişim kodu bağlanmaz, yalnız iki normal yerel dosya okunur. Önce kendi kurulum öncesi 128 MiB tam imajınızı, sonra Prebuilt içindeki `dist/Image-dtb` dosyasını verin. Özel dizinde çalışın. Öngörülen bölümün SHA-256 değerini telefondaki `ready.sha256` dosyasının ikinci satırıyla karşılaştırın. Kişisel imaj üretilmez.

```bash
cc -DHOST_AUDIT -O2 -Wall -Wextra -Wno-deprecated-declarations boot.c audit.c -lcrypto -o ../mi9-audit
../mi9-audit /private/boot-before.img /private/dist/Image-dtb
```

## Uygulama sınırları

- `module/customize.sh` ortamı kontrol edip `runner prepare` çağırır, bölüm yazma amacıyla açılmaz. `guard.sh` hedefi sınırlar ve program özetini doğrular. `module/action.sh` sadece kullanıcının açık eylemiyle çalışır. Açılış betiği yoktur.
- `boot.c` stok çekirdeği, MIUI parametrelerini, Magisk 31.1 init dosyasını ve CPIO yapısını denetler. Ramdisk korunur. Yalnız belirtilen imzasız iç üst veriler kabul edilir. Android v1 başlığı, çekirdek, uzunluklar ve özetler güncellenir. Xiaomi imzası oluşturulmaz, dış vbmeta değişmez.
- `device.c` bölüm kimliğini, boyutunu ve yolunu sabitler. Yedek bir kez alınır. Her işlemde mevcut bölüm, özel yedek ve hedef özetleri yeniden karşılaştırılır. Aynı açılış içinde iki açık onayın ardından işlem başlangıcı kaydedilir, değişen bloklar yazılır ve başlık sayfası sona bırakılır. Eşitlemeden sonra bölümün tamamı geri okunur. Hata olursa kurtarma denenir. Başarısızsa durum korunur ve işlem durur. Güç kesintisinde işlemin bütünlüğü garanti edilemez.
- Ayrı sunulan Windows aracı `BackupOnly.ps1` belirtilen güvenilir USB ADB istemcisi üzerinden yalnızca mevcut yedeği ve denetim kaydını okur. Magisk ZIP’ine eklenmez. Çıktıları ve günlükleri paylaşmayın.
- `deps` dizininde Debian ARM64 için `libmd-dev 1.1.0-2+b1` ve `musl-dev 1.2.5-3.1~deb13u1` bulunur. Özetler `compile.sh` içinde sabittir. Üçüncü taraf ve çekirdek koşulları `licenses` altındadır. Eski arşivlerde beklemede görünen özgün çalışmalar için [güncel lisans kapsamına](LICENSE.md) bakın.
- [Uyumluluk, kurulum ve kurtarma](MAGISK.md), [Magisk modül geliştirme kılavuzu](https://topjohnwu.github.io/Magisk/guides.html) ve [v31.1 kurulum betiği](https://github.com/topjohnwu/Magisk/blob/v31.1/scripts/util_functions.sh) diğer başvuru kaynaklarıdır.

---

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
