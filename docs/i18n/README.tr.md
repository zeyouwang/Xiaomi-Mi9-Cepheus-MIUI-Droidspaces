<h1 align="center">MIUI kullanan Xiaomi Mi 9’da Debian</h1>

<p align="center"><strong>Xiaomi Mi 9 (cepheus) · MIUI 12.5 · Droidspaces · Debian ARM64</strong></p>

<p align="center">
  <a href="README.en.md">English</a> ·
  <a href="../../README.md">简体中文</a> ·
  <strong>Türkçe</strong> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.id.md">Bahasa Indonesia</a> ·
  <a href="README.pt-BR.md">Português</a> ·
  <a href="README.fr.md">Français</a>
</p>

Telefon MIUI ile açılır. Debian, Droidspaces içinde arka planda çalışır. Bilgisayardan SSH ile servisleri yönetebilir veya VNC ile Çince XFCE masaüstüne bağlanabilirsiniz. Bu depoda çekirdeğin cihaza uyarlanması, sürücülerin açılışta yüklenmesi, yamalar, derleme araçları ve kurulum notları yer alır.

[RC1 sürümü](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/tag/v1.0.0-rc1) · [Kurulum ve kurtarma (İngilizce)](../../docs/MAGISK.en.md) · [Yardımcı yazılımlar](#yardımcı-yazılımlar) · [Derleme kılavuzu](../../source/docs/BUILD.md) · [Cihaz notları](../../notes/README.md) · [Test sonuçları](../../docs/STATUS.md) · [Yayın öncesi inceleme](../../docs/RELEASE-REVIEW.md)

> [!WARNING]
> **RC1 deneyseldir.** Prototipte Debian, Docker ve Adreno 640 kullanan OpenGL uygulamaları çalıştı. Dağıtılan RC1 çekirdeği ve yükleyicisi yalnızca bilgisayarda sınandı. Fiziksel telefonda açılış ve kurtarma doğrulanmadı. `boot` bölümüne yazmak telefonun açılmasını engelleyebilir. Özel çekirdek kullanıyorsanız, cihaz dışında doğrulanmış bir yedeğiniz yoksa veya USB Fastboot ile kurtarma yapamıyorsanız durun.

## Nereden başlamalı?

**Yalnızca Debian mı istiyorsunuz?** Önce Droidspaces ile çekirdek desteğini kontrol edin. Root erişiminiz ve uyumlu çekirdeğiniz varsa doğrudan [yardımcı yazılımlara](#yardımcı-yazılımlar) geçin. Ayrıntılı teknik belgelerin çoğu Basitleştirilmiş Çince yazılmıştır.

| Amaç | İndirme veya belge | İlk adım |
| --- | --- | --- |
| Çekirdeği telefona kurmak | [Magisk ZIP · 20.70 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) | [Uyumluluğu ve kurtarma yolunu kontrol edin](../../docs/MAGISK.en.md). ZIP dosyasını açmadan seçin. Yükleyici telefondaki boot imajını okur. |
| Çevrimdışı derlemek veya değiştirmek | [Geliştirici ZIP’i · 212.45 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) | Yalnızca dış ZIP’i çıkarın. İçteki kaynak arşivini olduğu gibi bırakın ve paket dizininde `bash build.sh check` çalıştırın. |
| Çalışan Droidspaces ortamını kullanmak | [Debian kurulumu](../../source/docs/DEPLOY.md) · [Masaüstü ve GPU](../../notes/docs/debian-notes.md) | Önce konteyneri ve servisleri denetleyin. |
| Bilgisayarda kişisel imaj hazırlamak | [Windows için hazır paket · 20.71 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) | Bilgisayarda [kendi Magisk şablonunuzu kullanın](../../docs/WINDOWS.md). |

[SHA-256 listesi](../../releases/v1.0.0-rc1/SHA256SUMS) · [Yükleyicinin kaynak kodu](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) · [İsteğe bağlı Windows yedek aktarma aracı](../../tools/magisk/BackupOnly.ps1) · [Dosya doğrulama ve araçlar](../../tools/README.md)

## Magisk yükleyicisinin koşulları

| Öğe | Koşul veya sonuç |
| --- | --- |
| Cihaz | Standart Xiaomi Mi 9 `cepheus`, Snapdragon 855. 9 SE ve 9 Pro 5G desteklenmez. |
| Sistem | Çin sürümü MIUI `V12.5.6.0.RFACNXM`, Android 11, ARM64, önyükleyici kilidi açık |
| Başlangıç | Orijinal `4.14.180-perf-gb24d113` çekirdeği ve etkin resmî Magisk 31.1 |
| Bölümler | A/B olmayan düzen, 128 MiB `boot`. Bilgisayarınızda USB Fastboot erişimini sınayın. |
| Sonuç | RC1 çekirdeği `4.14.190-perf-mi9ds`. MIUI ve cihazın Magisk ramdisk’i korunur. |
| Ayrı edinilecekler | MIUI, kişisel boot imajı, Magisk, Droidspaces, Debian rootfs ve üçüncü taraf APK’lar |

Magisk’in Modüller ekranında ZIP’i seçmek ön denetimi ve yedeklemeyi başlatır. **Modülü etkinleştirmek için yeniden başlatmadan önce `boot-before.img` dosyasını bilgisayara kopyalayın, boyutunu (134217728 bayt) ve SHA-256 değerini doğrulayın.** İlk **Eylem (Action)** dokunuşunda uyarı çıkar. 3 ile 90 saniye arasında tekrar dokunursanız denetimler geçildiğinde `boot` bölümüne yazılır. **Modülü kaldırmak önceki çekirdeği geri getirmez.** Önce [kurtarma kılavuzunu](../../docs/MAGISK.en.md) ve [Çince yönergeleri](../../docs/MAGISK.md) okuyun.

## Yardımcı yazılımlar

Root erişimi ve uyumlu bir çekirdekle Droidspaces ve tek bir Debian imajı yeterlidir. Telefonda XFCE için AVNC ekleyin. Bu APK’lar ve sistem imajları RC1’e dahil değildir. Proje adları kaynak koda, sürüm numaraları geliştiricinin yayın sayfasına gider. **Assets** bölümündeki ilgili dosyayı seçin. Farklı sürümleri ayrıca sınayın.

| Proje | Kaydedilen sürüm ve dosya | Kullanım |
| --- | --- | --- |
| [Droidspaces](https://github.com/ravindu644/Droidspaces-OSS) | [7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) · `Droidspaces-universal-v7.6.0.apk` | Android konteynerlerini yönetir. İzinler ve arka uç kurulumu için [resmî kılavuzu](https://www.droidspaces.org/docs/installation-android.html) izleyin. |
| [Droidspaces rootfs](https://github.com/Droidspaces/Droidspaces-rootfs-builder) | [20261227-045649](https://github.com/Droidspaces/Droidspaces-rootfs-builder/releases/tag/v20261227-045649) · Debian 13 XFCE ARM64 | Bir kez içe aktarın. Mevcut bir Debian konteyneriniz varsa atlayın. |
| [AVNC](https://github.com/gujjwal00/avnc) | [3.3.1](https://github.com/gujjwal00/avnc/releases/tag/v3.3.1) · `AVNC-3.3.1.apk` | Debian’daki TigerVNC’ye bağlanır. Yalnız SSH kullanıyorsanız isteğe bağlıdır. |
| [Magisk](https://github.com/topjohnwu/Magisk) | [31.1](https://github.com/topjohnwu/Magisk/releases/tag/v31.1) · `Magisk-v31.1.apk` | Yükleyici etkin root erişimi ister. APK’yı yüklemek tek başına yetmez. [Koşulları inceleyin](../../docs/MAGISK.md). |
| [Anland](https://github.com/SuperTurtleDev/anland) | [5.24](https://github.com/SuperTurtleDev/anland/releases/tag/5.24) · `Anland-v5.24.apk` | İsteğe bağlı [Wayland kurulumu](https://www.droidspaces.org/docs/anland.html). VNC üzerinden XFCE için gerekmez. |
| [Tessera Linux](https://github.com/daryan044/tessera-linux) | [0.10.0](https://github.com/daryan044/tessera-linux/releases/tag/v0.10.0) · `tessera-v0.10.0.apk` | Ayrı bir Linux ortamıdır. Tek bir Droidspaces Debian sistemi kullanacaksanız atlayın. |

**Repository** bölümünde Debian 13 XFCE (`aarch64`) seçin veya aşağıdaki dosyayı elle içe aktarın. Yalnızca bir yöntemi kullanın. Uygulama kataloğu zamanla değiştiği için aynı ortamı kurmak istiyorsanız şu dosyayı seçin.

```text
Debian-13-XFCE-Droidspaces-rootfs-aarch64-20261227-v20261227-045649.tar.xz
SHA-256  2166d5e4d64c6693c369c1e7b3b93b5271a3078af09d1721b6ca5da011c9c978
```

Konteyner açılınca [Debian kılavuzuyla](../../source/docs/DEPLOY.md) SSH ve masaüstünü yapılandırın. PC’de [OpenSSH](https://www.openssh.com/) ve [TigerVNC Viewer](https://github.com/TigerVNC/tigervnc/releases) kullanabilirsiniz. [Bağlantı notlarına](../../notes/docs/debian-notes.md) bakın.

## Git üzerinden derleme

Ubuntu 22.04 x86_64 veya WSL 2, Clang / LLD 14 ve Python 3.10+ kullanın. [Derleme bağımlılıklarını](../../source/docs/BUILD.md) kurun ve en az 12 GiB boş alan ayırın. Kaynakta sembolik bağlantılar ve `aux.c` gibi Windows’un ayırdığı adlar vardır. Normal kullanıcı olarak Linux dosya sisteminde çalışın. WSL’de Linux ev dizininizi kullanın. Özel depoya erişim izni gerekir.

```bash
cd "$HOME"
git clone --branch v1.0.0-rc1 --depth 1 https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces.git mi9-rc1
cd mi9-rc1
bash build.sh check
JOBS=6 OUT="$HOME/mi9-rc1-out" bash build.sh
```

`check` dosya listesini, bağlantıları, çalıştırma izinlerini ve bağımlılıkları denetler. Tam derleme çekirdeği ve ayrı WLAN sürücüsünü derler, sürücü birimini oluşturur, çekirdeği yeniden bağlar ve yapay bir ramdisk ile paketlemeyi sınar. Telefona bağlanmaz. Çıktı dizini henüz oluşturulmamış olmalıdır. Düzenleme yaptıysanız yeni bir `OUT` seçip `bash build.sh edited` çalıştırın.

**`dist/Image-dtb` dosyasını doğrudan cihaza yazmayın.** Android önyükleme başlığı ve cihazınıza ait ramdisk eksiktir. `dist/build.json` ve `dist/SHA256SUMS` dosyalarını inceleyin. Geliştirici ZIP’i `check`, `extract`, `edited` ve tam derlemeyi destekler. GitHub’ın otomatik Source code ZIP’i farklı yapıdadır.

## Depo rehberi

| Konum | İçerik |
| --- | --- |
| [Çekirdek](../../source/kernel/) · [WLAN](../../source/wlan/) | Uyarlanmış çekirdek ve ayrı derlenen Wi-Fi sürücüsü |
| [Yapılandırma](../../source/configs/cepheus.config) · [Altı yama grubu](../../source/patches/series) · [Kaynaklardan yeniden oluşturma](../../docs/RECONSTRUCT.md) | Konteyner, ses, ekran, modül birimi ve platform değişiklikleri. Yamalar uygulanmış durumda. |
| [Derleme betiği](../../source/scripts/build.sh) · [Birim oluşturucu](../../source/scripts/volume.py) | Derleme, sembol denetimi, erken sürücüler ve aygıt ağaçları |
| [Kurulum araçları](../../source/deploy/) · [SSH örneği](../../source/deploy/ssh-config.example) | Masaüstü servisi, VNC, SSH yönlendirme ve GPU denetimi |
| [Magisk yükleyicisi](../../tools/magisk/) · [Windows](../../tools/windows/) · [Python](../../tools/portable/) | Paket kaynakları ve yeniden oluşturma yönergeleri |
| [Mühendislik notları](../../notes/README.md) · [Test listesi](../../notes/docs/validation.md) | Açılışta sürücü uyumluluğu, MIUI, Debian ve masaüstü testleri |

MIUI ve Debian çekirdeği paylaşır. MIUI’nin yükleme sırasını korumak için aynı derlemeden 34 modül ve 4 dizin dosyası salt okunur bir birime konur. WLAN modül olarak kalır. IPC ad alanları ve POSIX mesaj kuyrukları etkindir. Android uyumluluğu için System V IPC kapalıdır. Buna ihtiyaç duyan uygulamaları ayrıca sınayın.

## Lisanslar ve geri bildirim

[Lisans kapsamı](../../LICENSE.md) · [Kaynak projeler](../../source/docs/SOURCES.md) · [Çekirdek COPYING](../../source/kernel/COPYING) · [Yükleyici bağımlılıkları](../../tools/magisk/licenses/)

`zeyouwang` tarafından yazılan bağımsız özgün araçlar [MIT](../../LICENSES/MIT.txt), özgün belgeler ve çeviriler [CC BY 4.0](../../LICENSES/CC-BY-4.0.txt) lisanslıdır. Çekirdek, türetilmiş yamalar ve üçüncü taraf bileşenler kendi koşullarını korur. Donanım yazılımı ve bir sürücü başlık dosyası için [inceleme sürüyor](../../docs/RELEASE-REVIEW.md).

[Katkı ve hata bildirimi](../../CONTRIBUTING.md). Cihaz kod adını, sistem, çekirdek ve yazılım sürümlerini, sorunlu aşamayı ve kişisel verilerden arındırılmış hata özetini ekleyin. Boot imajlarını, ham günlükleri, parolaları, özel anahtarları veya cihaz kimliklerini paylaşmayın.
