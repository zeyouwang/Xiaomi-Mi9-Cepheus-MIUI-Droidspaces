# Sürüm paketleri ve karşılık gelen kaynaklar

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

Bütün araçlar [RC1 sürümüne](RELEASE.md) aittir. Git deposunda kaynaklar açılmış hâlde bulunur. İndirilen paketlerde gerekli dizin yapısı hazırdır. Kişisel boot imajlarını depoya veya geçmişe eklemeyin.

## İndirilen dosyaları denetleyin

Depo kökünde bir veya daha fazla dosya yolu verin ve özgün dosya adlarını koruyun. Araç Python 3.10+ standart kitaplığıyla önce [depodaki özet listesini](../../../releases/v1.0.0-rc1/SHA256SUMS), ardından her ZIP’in içindeki dosya listesini kontrol eder. Dosyaları değiştirmez.

```bash
python3 -I tools/check-downloads.py "$HOME/Downloads/Mi9-Cepheus-RC1-Magisk.zip"
```

Windows’ta `py -3 -I tools\check-downloads.py` sonuna yolları yazabilir veya `Get-FileHash` sonucunu listeyle karşılaştırabilirsiniz. Dosyanın kaynağını ve fiziksel cihazdaki davranışı ayrıca doğrulayın.

## Kaynak projelerle karşılaştırma

Tam Git kopyası doğrudan derlenebilir. Yamaları baştan uygulamak veya AOSP arşivinde yalnızca zaman damgaları değiştiğinde durumu incelemek için [çevrimdışı yeniden oluşturma kılavuzuna](RECONSTRUCT.md) bakın. [Yeniden oluşturma betiği](../../../tools/reconstruct.py) içeriği, dosya listesini ve çalıştırma izinlerini denetler. Yeni hedef dizin ister ve mevcut `source/` dizinine dokunmaz.

## Araç seçimi

| Amaç | Kaynak | Girdi |
| --- | --- | --- |
| Git kopyasını derlemek | [Ana betik](../../../build.sh), [çekirdek ve WLAN derlemesi](../../../source/scripts/build.sh) | Tam depo, Linux derleme ortamı |
| Çevrimdışı geliştirici ZIP’i | [Geliştirici betiği](../../../tools/developer/build.sh) | `cepheus-miui-droidspaces-src-rc1.tar.gz` betikle aynı yerde kalmalı |
| Windows’ta paketleme | [C# kaynağı](../../../tools/windows/Mi9Boot.cs), [derleme komutu](../../../tools/windows/build-windows.cmd) | .NET Framework derleyicisi, Prebuilt içindeki `dist` ve kendi şablonunuz |
| Python ile paketleme | [Python betiği](../../../tools/portable/make-image.py) | Prebuilt içindeki `dist`, isteğe bağlı `third_party/avb` |
| Telefon yükleyicisini yeniden oluşturmak | [Yükleyici kaynak kılavuzu](INSTALLER.md) | Doğrulanmış Prebuilt ZIP, ARM64 çapraz derleyicisi ve statik bağımlılıklar |
| Mevcut yedeği dışa aktarmak | [İsteğe bağlı Windows betiği](../../../tools/magisk/BackupOnly.ps1) | Ön denetimi geçen telefon, USB ADB ve özel yedek dizini |
| Debian servislerini kurmak | [Dağıtım betikleri](../../../source/deploy/) | Droidspaces içinde çalışan ARM64 Debian |

### Geliştirici ZIP’i ile Git kopyasının farkı

ZIP içindeki `build.sh extract` sabit arşivi ve listesini kontrol ederek kaynakları açar. Git’te [source](SOURCE.md) zaten açık olduğu için `extract` gerekmez. İki yol da `source/scripts/build.sh` ile aynı [önyükleme imajı paketleme testini](../../../source/tests/boot.py) kullanır.

Masaüstü araçlarının kaynakları geliştirici paketinin dış ZIP’indedir. Magisk yükleyicisinin ayrı bir kaynak ZIP’i vardır. Yükleyici önceden derlenen çekirdeğin sabit özetine bağlıdır. Modül birimi üst verisi yeniden derlemede değişebilir. Kendi çıktılarınızı [dağıtım araçlarıyla](DEPLOY.md) işleyin. ZIP içindeki çekirdeği doğrudan değiştirmeyin.

---

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
