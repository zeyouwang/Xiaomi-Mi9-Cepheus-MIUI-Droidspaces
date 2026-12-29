# Xiaomi Mi 9 için Magisk ile RC1 kurulumu ve kurtarma

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

[Telefonda seçilecek ZIP](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) · [Sağlama toplamları](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/SHA256SUMS) · [Yükleyici kaynakları](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) · [Çekirdeğin tüm kaynakları](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) · [Yayın öncesi inceleme](REVIEW.md)

> [!WARNING]
> **RC1 çekirdeğiyle Mi 9’da MIUI açılışı ve günlük kullanım sorunsuzdu.** Magisk yükleyicisi deneyseldir. Yazma ve geri alma yalnızca benzetimde sınandı. Yalnızca USB Fastboot ile kurtarma yapabiliyorsanız devam edin. Özel çekirdek kullanıyorsanız burada durun. Yalnızca Linux istiyorsanız önce mevcut çekirdeğin Droidspaces gereksinimlerini karşılayıp karşılamadığını denetleyin.

Yükleyici mevcut boot bölümünü okur, Magisk ramdisk’ini korur, çekirdeği `4.14.190-perf-mi9ds` ile değiştirir ve başlıkla doğrulama verilerini günceller. Kişisel boot imajınızı ayıklamanız, yamalamanız veya yüklemeniz gerekmez. Droidspaces, Debian ve masaüstü [ayrı kurulur](DEPLOY.md).

## Tüm koşulları kontrol edin

| Öğe | Gereken |
| --- | --- |
| Telefon | Standart Xiaomi Mi 9 `cepheus`. 9 Pro 5G ve 9 SE dâhil diğer modeller kapsam dışıdır. |
| Sistem | Çin MIUI `V12.5.6.0.RFACNXM`, Android 11, ARM64, kilidi açık önyükleyici |
| Çalışan sürüm | Stok `4.14.180-perf-gb24d113` üzerinde resmî Magisk 31.1 yaması ve etkin root erişimi |
| Bölüm | A/B olmayan düzen, 128 MiB boot. Bölüm adı, aygıt yolu ve imaj biçimi kontrollerden geçmelidir. |
| Hazırlık | Pil %50’nin üzerinde olmalı. Veri bölümünde en az 1 GiB boş alan önerilir. Önemli verileri yedekleyin ve bilgisayarın telefonu USB Fastboot modunda tanıdığını doğrulayın. |

Tek başına Magisk APK’sı root erişimi sağlamaz. Gerekirse [resmî kurulum kılavuzunu](https://topjohnwu.github.io/Magisk/install.html) izleyin. Stok boot imajını ayrı tutun. Aynı modelden bile olsa başka bir telefon için yamalanmış imajı kullanmayın. Denetimleri geçmek için özellikleri veya özet değerlerini değiştirmeyin, durum dosyalarını silmeyin ve güvenlik ayarlarını gevşetmeyin.

## 1. ZIP dosyasını seçin ve yedeği oluşturun

Yalnızca 2. revizyonu (`versionCode=2`) kullanın. İlk revizyon stok çekirdeği yanlış tanıyordu.

1. Dosyayı güvenilir kaynaktan alın, açmayın ve yeniden sıkıştırmayın. Windows’ta `Get-FileHash .\Mi9-Cepheus-RC1-Magisk.zip -Algorithm SHA256` sonucunu aşağıdaki değerle karşılaştırın. Fark varsa durun.
2. **Magisk → Modüller → Depolamadan yükle** yoluyla `Mi9-Cepheus-RC1-Magisk.zip` dosyasını seçin. MIUI güncelleyicisini, kurtarma modunu veya imaj yamalama ekranını kullanmayın.
3. `预检通过` (ön denetim başarılı) iletisini bekleyin. Bu aşamada modül dosyaları ve yedek hazırlanır. **Boot bölümüne henüz yazılmamıştır.** Hata görürseniz devam etmeyin.

```text
751cabb0969f8e219a7b84a434587acb0679d1b57f5449a1e4dc438dbd65bf99  Mi9-Cepheus-RC1-Magisk.zip
```

## 2. İlk yeniden başlatmadan önce bilgisayarda doğrulayın

Modülün kısa açıklamasında yeniden başladıktan sonra dışa aktarmadan söz edilir. Ön denetimdeki yönlendirmeyi izleyin ve **ilk yeniden başlatmadan önce** yedeği telefondan çıkarıp doğrulayın.

Dosyalar modülün dışında `/data/adb/mi9-cepheus-rc1/` altında tutulur. `boot-before.img` bu cihazın işlemden hemen önce kullandığı **Magisk yüklü boot bölümüdür**. Değiştirilmemiş fabrika imajını da ayrıca saklayın.

- **Elle kopyalama** için root erişimi olan güvenilir bir dosya yöneticisiyle `boot-before.img` ve `ready.sha256` dosyalarını bilgisayardaki özel, eşitlenmeyen bir klasöre alın. İmaj `134217728` bayt olmalı ve SHA-256 değeri `ready.sha256` içindeki `boot-before.img` satırıyla eşleşmelidir. `candidate.img` satırı beklenen çıktının özetidir. Kopyalanacak böyle bir dosya yoktur.
- **İsteğe bağlı Windows aracı** için [Android Platform-Tools](https://developer.android.com/tools/releases/platform-tools) ile [BackupOnly.ps1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/BackupOnly.ps1) kullanın. Çalıştırmadan önce betiğin SHA-256 değerini [RC1 özet listesiyle](../../../releases/v1.0.0-rc1/SHA256SUMS) karşılaştırın. USB ile yalnızca bu telefonu bağlayın. USB hata ayıklamaya ve kabuğun root isteğine yalnızca güvendiğiniz bilgisayarda izin verin. PowerShell’i betik klasöründe açın ve iki yolu mevcut ADB dosyanız ve özel yedek dizininizle değiştirin. Eşitlenmeyen yerel dizinde en az 1.5 GiB boş alan bırakın. İmzasız betik çalıştırılamıyorsa elle kopyalayın.

```powershell
.\BackupOnly.ps1 -AdbPath 'C:\platform-tools\adb.exe' -Directory 'D:\PrivateBackups'
```

Betik model ve sürümü denetler, modülün yedeğini ve kayıtlarını okur. Boot blok aygıtını doğrudan açmaz. Başarılı olursa `mi9-private-…` içinde `boot-before.img` ve yalnız bu imajın `SHA256SUMS` dosyası bulunur. `UNVERIFIED.part` kullanılamaz. **Yedeği doğrulayamıyorsanız yazmayın.**

Doğrulamadan sonra modülü etkinleştirmek için bir kez normal şekilde yeniden başlatın. Eski çekirdeğin çalışması beklenir. Bu açılışta sorun varsa durun.

## 3. Eylem düğmesini kullanmadan önce

1. Açılış tamamlanınca Magisk Modüller bölümünde `小米 9 RC1 内核` (Mi 9 RC1 çekirdeği) modülünü bulun. `操作` (Eylem) düğmesine ilk dokunuş denetim yapar, uyarı gösterir ve bu açılışa özgü bir onay kaydı bırakır. `尚未刷写。再次操作将直接修改 boot 分区` uyarısı henüz yazılmadığını ve bir sonraki eylemin boot bölümünü değiştireceğini belirtir.
2. Yalnızca gerçekten yazmak istiyorsanız, dış yedeğiniz doğrulanmışsa ve geri yüklemeyi biliyorsanız uyarıdan **3 ile 90 saniye sonra** düğmeye bir kez daha dokunun. Denetimler geçerse hemen boot bölümüne yazılır. Gücü kesmeyin, çıkmayın ve yeniden başlatmayın. İptal için 90 saniyeden uzun süre dokunmayın. Sonraki dokunuş yeniden uyarı verir. Art arda basmayın.
3. Yalnızca `boot 写入和读回一致，尚未重启。` (yazılan ve geri okunan veriler eşleşti, henüz yeniden başlatılmadı) iletisini **ve** başarılı çıkış durumunu gördüğünüzde elle yeniden başlatın. MIUI içinde `uname -r` çıktısının `4.14.190-perf-mi9ds` olduğunu doğrulayın. Magisk, Wi-Fi, kamera, mobil veri ve kapsayıcıları deneyin. Ana ekranın açılması tek başına çekirdeği doğrulamaz.

## Hata ve kurtarma

| Durum veya ekrandaki ileti | Yapılacak işlem |
| --- | --- |
| Ön denetim başarısız veya ilk eylemden sonra vazgeçtiniz | Düğmeye tekrar dokunmayın. Yazma girişimi olmadığından eminseniz modülü kaldırabilirsiniz. Yedeği koruyun. |
| `写入失败。已恢复原 boot 并读回确认。` | Yazma başarısız oldu. Yükleyici eski boot bölümünü geri yükleyip okuduğunu bildiriyor. Durun, iletiyi kaydedin ve kurtarma koşullarını inceleyin. |
| `危险：恢复未验证。`, `读回一致但关闭异常。`, kesinti veya belirsiz sonuç | Kurtarma doğrulanmadı veya kapatma sırasında hata oldu. **Normal yeniden başlatma ya da tekrar deneme yapmayın.** Gücü koruyun, dış yedeği saklayın ve USB Fastboot ile kurtarmaya hazırlanın. |
| Telefon açılmıyor veya eski çekirdeğe dönmek istiyorsunuz | Önyükleyicinin Fastboot modunda ürün adının `cepheus` olduğunu kontrol edin. Bu telefona ait `boot-before.img` dosyasının dış kopyadaki SHA-256 değerini doğrulayın. Yalnızca bu tam yedeği aynı cihazın `boot` bölümüne geri yükleyin. Kimlik, yedek veya cihaz durumu belirsizse durun. |

**Modülü kaldırmak yazılan bölümü geri almaz.** Tekrarlı yazma engellenir. İşlem kayıtlarını silmeyin. ZIP veya `Image-dtb` dosyasını doğrudan yazmayın. Verileri silmeyin, başka bölümleri değiştirmeyin ve önyükleyiciyi yeniden kilitlemeyin.

## Test kapsamı

- [Prebuilt sürümüyle](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) aynı çekirdeği kullanır. MIUI imajı, kişisel boot ve Magisk içermez. Otomatik yeniden başlatma veya açılışta yazma görevi yoktur. Onay için [Magisk modül eylemi](https://topjohnwu.github.io/Magisk/guides.html) kullanılır.
- ARM64 QEMU, sanal GPT, taklit Android özellikleri ve yapay ramdisk ile test edildi. Tam geri okuma yapıldı. AOSP araçları imzasız iç tanımlayıcıyı, özetleri, çekirdeği ve ramdisk’i doğruladı. Sanal bölümün iki yanındaki veriler değişmedi. Üretici imzası yoktur.
- Tek seferlik hata denemesinde 128 MiB’lık ilk içerik birebir geri geldi. Sürekli hatada kurtarma doğrulanamadı ve yeniden deneme engellendi. Güç kesintisi, işlem sonlandırma veya donanım arızası telefonun açılmasını önleyebilir. Windows dışa aktarma aracı çevrimdışı aktarım benzetimiyle denendi.
- Gerçek Magisk arayüzü, izinler, UFS yazımı, RC1 soğuk açılışı ve dış yedekten kurtarma henüz sınanmadı. [Test sonuçlarını](STATUS.md) inceleyin. Bu paket deneysel aşamadadır.

---

Sonraki · [Windows’ta kişisel önyükleme imajı hazırlama](WINDOWS.md)

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
