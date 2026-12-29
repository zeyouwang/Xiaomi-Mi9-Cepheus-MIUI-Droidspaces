# Windows’ta kişisel önyükleme imajı hazırlama

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

[Prebuilt ZIP dosyası](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) · [SHA-256 listesi](../../../releases/v1.0.0-rc1/SHA256SUMS) · [Telefondan kurulum](MAGISK.md)

Stok çekirdek üzerinde Magisk 31.1 çalışıyorsa önce telefondan kurulum seçeneğine bakabilirsiniz. Masaüstü uygulaması yerel dosyalarla çalışır. Kendi boot şablonunuz varsa çıktıyı bilgisayarda inceleyebilirsiniz.

## Gerekenler

- Kilidi açık standart Xiaomi Mi 9, Çin MIUI `V12.5.6.0.RFACNXM` ve Android 11.
- Aynı sürümün stok çekirdeğiyle bu telefonda Magisk 31.1 tarafından yamalanmış boot imajı. Stok imajı ve çalışır yedeği ayrı tutun. Yalnızca belirtilen biçim kabul edilir. Başkasının imajını kullanmayın.
- 64 bit Windows ve .NET Framework 4.x. Yönetici izni, WSL veya Python gerekmez. Uygulama imzasızdır. Kaynak belirsizse veya doğrulama başarısızsa durun.

## Masaüstü uygulaması

1. İndirilen dosyanın SHA-256 değerini doğrulayın. `dist` ve `third_party` dâhil tüm dizinleri çıkarın.
2. `Mi9Boot.exe` dosyasını açın. Kendi Magisk imajınızı ve paket dışında özel bir çıktı konumu seçin.
3. Yeni `Mi9-Private-…` klasöründe `trial.img` ve `SHA256SUMS` oluşturulur. Şablon reddedilirse cihaz yazılımını, ilk çekirdeği ve imajın kaynağını kontrol edin. Özet değerlerini elle değiştirmeyin.

Prebuilt paketinin kökünde yalnızca aracı ve yükü doğrulamak için şu komutu kullanın.

```powershell
.\Mi9Boot.exe --verify
```

## Python ile

Python 3.10 veya daha yenisini kullanın. Tamamen açılmış paket dizininde yolları değiştirerek çalıştırın. Üst dizin var olmalı, hedef alt dizin henüz oluşturulmamış olmalıdır.

```bash
python3 -I make-image.py /private/own-magisk.img /private/new-result
```

Windows’ta `py -3` de kullanabilirsiniz. `--with-footer` eklenirse `boot-unsigned.img` oluşturulur ve birlikte gelen AOSP aracı imajın iç doğrulama verilerini kontrol eder.

| Dosya | İşlev |
| --- | --- |
| `dist/Image-dtb` | Hazır çekirdek yükü. Doğrudan boot bölümüne yazmayın. |
| `dist/build.json` | Derleme sürümü, modüller, aygıt ağaçları ve özetler |
| `trial.img` | Kişisel geçici açılış imajı. Tam bölüm yedeği olarak kullanılamaz. |
| `boot-unsigned.img` | İsteğe bağlı 128 MiB bölüm imajı. Üretici imzası yoktur. |

Çıktılar kişisel bilgiler içerebilir. Üretilen dizini, imajları ve yedekleri depoya eklemeyin. Dosya doğrulaması başarılı olsa bile gerçek açılış ayrıca sınanmalıdır.

## Yeniden derleme ve karşılaştırma

.NET Framework derleyicisi olan Windows’ta [C# kaynağını](../../../tools/windows/Mi9Boot.cs) ve [derleme betiğini](../../../tools/windows/build-windows.cmd) kullanın. Ayrı çalışma kopyasında `Mi9Boot.exe` derleyip deneme paketinin köküne koyun. Betik var olan dosyanın üzerine yazmaz.

[Python betiğinin](../../../tools/portable/make-image.py) yanında `dist/`, ek doğrulama bilgileri için de `third_party/avb/` gerekir. İki araç da sabit RC1 Prebuilt özetlerini bekler. Kendi çekirdeğiniz için [kaynak paketindeki aracı](../../../source/deploy/prepare-boot.py) ve [kurulum kılavuzunu](DEPLOY.md) kullanın.

---

Sonraki · [Kendi cihazınız için dağıtım hazırlığı](DEPLOY.md)

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
