# Hangi RC1 dosyasını indirmeliyim?

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

Bu sürüm, Çin için dağıtılan MIUI `V12.5.6.0.RFACNXM` ve Android 11 kullanan standart Xiaomi Mi 9 (`cepheus`) içindir. Paketteki çekirdek `4.14.190-perf-mi9ds` sürümüdür.

Geliştirici bu RC1 çekirdeğini bir Mi 9’da denedi. MIUI normal açıldı. Parmak iziyle kilit açma, hücresel sinyal alımı, Wi-Fi bağlantısı ve sesli aramalar sorunsuz çalıştı. Günlük kullanımda sorun görülmedi.

> [!WARNING]
> Magisk yükleyicisi deneyseldir. Yazma ve hatadan sonra geri alma işlemleri yalnızca benzetimde sınandı. Harici yedekten kurtarma telefonda denenmedi. Modeli, yazılım sürümünü ve telefon dışında sakladığınız yedeği doğrulayın. Özel çekirdek kullanıyorsanız doğrudan yükleme paketini çalıştırmayın. Modülü kaldırmak eski `boot` bölümünü geri yüklemez.

## Dosyalar

| Dosya | Kullanım amacı |
| --- | --- |
| [Mi9-Cepheus-RC1-Magisk.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) | Telefondan kurulum için yükleyicinin 2. revizyonu. Stok `4.14.180-perf-gb24d113` çekirdeği ve çalışan resmî Magisk 31.1 gerekir. Telefonun boot bölümünü kendisi okur. |
| [Mi9-Cepheus-RC1-Developer.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) | Linux veya WSL 2 için geliştirici paketi. Çekirdek ve ayrı WLAN kaynaklarının tamamı, altı yama grubu, dağıtım araçları, Windows kaynakları ve çevrimdışı derleme betiği. |
| [Mi9-Cepheus-RC1-Prebuilt.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) | Kendi Magisk şablonunuzla bilgisayarda kişisel imaj oluşturmak için Windows uygulaması ve Python aracı. |
| [Mi9-Cepheus-RC1-Installer-Source.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) | Yükleyici kaynakları ve statik derleme bağımlılıkları. Prebuilt ZIP ile birlikte kullanılır. Telefona yazılmaz. |
| [BackupOnly.ps1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/BackupOnly.ps1) | Mevcut ADB kurulumuyla modülün hazırladığı yedeği USB üzerinden okuyan isteğe bağlı Windows betiği. |
| [SHA256SUMS](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/SHA256SUMS) | Yukarıdaki beş dosyanın SHA-256 değerleri. Bir [kopyası depoda](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/blob/v1.0.0-rc1/releases/v1.0.0-rc1/SHA256SUMS) bulunur. |

## Başlamadan önce

- **Telefonda** önce [kurulum, yedekleme ve kurtarma kılavuzunu](MAGISK.md) okuyun. Magisk Modüller ekranında yalnızca Magisk ZIP dosyasını seçin. İlk aşama ön denetim ve yedekleme yapar. Yedeği dışarı alıp doğruladıktan sonra modülü etkinleştirmek için yeniden başlatın. Eylem düğmesine ilk dokunuş uyarı gösterir. 3 ile 90 saniye arasında tekrar dokunur ve kontrolleri geçerseniz boot bölümüne yazılır.
- **Geliştirme için** Developer ZIP dosyasının yalnızca dış katmanını açın. İçteki kaynak arşivini olduğu gibi bırakıp `bash build.sh check` çalıştırın. GitHub’ın otomatik Source code ZIP dosyasının dizin yapısı farklıdır.
- **Linux kullanmak için** Droidspaces, Debian ve masaüstünü ayrıca kurun. [Debian kurulumu](DEPLOY.md) ve [cihaz notlarına](FIELD.md) bakın.

[Test kapsamı](STATUS.md) · [Kaynaklar ve yamalar](SOURCE.md) · [Kaynak projeler ve lisanslar](SOURCES.md) · [GitHub’daki özgün sürüm açıklaması (Çince)](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/tag/v1.0.0-rc1)

---

Sonraki · [Xiaomi Mi 9 için Magisk ile RC1 kurulumu ve kurtarma](MAGISK.md)

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
