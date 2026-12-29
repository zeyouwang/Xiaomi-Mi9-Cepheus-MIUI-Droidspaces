# RC1 yayın öncesi incelemesi

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

[Türkçe ana sayfa](../README.tr.md) · [Derleme ve benzetim](STATUS.md) · [Yeniden oluşturma](RECONSTRUCT.md) · [Lisans kapsamı](LICENSE.md)

**29 Aralık 2026 itibarıyla tam depoyu ve hazır ikili paketleri herkese açmadan önce dağıtım koşullarının incelenmesi öneriliyor.** İlk adım olarak özgün kaynak ağaçlarını ve derlenmiş çekirdeği dışarıda bırakan yama sürümü düşünülebilir. Kaynakları yayımlamak ve yükleyiciyi kararlı saymak ayrı kararlardır. Belge hazırlamak veya çevirmek için telefona yazmak gerekmez.

## Bulgular ve yapılacaklar

| Alan | Denetim | Yayından önce |
| --- | --- | --- |
| Özgün araç ve belgeler | Bağımsız araçlar MIT, özgün belgeler ve çeviriler CC BY 4.0 kullanır. Çekirdek, yamalar ve üçüncü taraf kodları kendi koşullarını korur. | Yeni pakete [lisans açıklaması](LICENSE.md), ilgili tam metinler, üçüncü taraf bildirimleri ve atıfları ekleyin. RC1’deki bekleme ifadesi eski durumu yansıtır. |
| Dosyalar ve geçmiş | Bu inceleme öncesindeki 3 kaydın 70.458 farklı Git dosya nesnesi tarandı. Seçilen kişisel yol, cihaz bilgisi, özel anahtar ve yaygın belirteç kalıpları bulunmadı. GitHub gizlilik e-postası doğrulandı. | Son kayıtları, dalları, etiketleri, ekleri ve ortak çalışma geçmişini kontrol edin. Tarama yalnız belirli kalıpları kapsar. |
| Kaynaklar | Dört arşiv doğrulandı. Altı gruptaki 147 yama öğesiyle yeniden oluşturulan 70.841 çekirdek ve 2.815 WLAN öğesi sabit ağaçla eşleşti. | Her dosyanın kökenini, lisansını, değişiklik bildirimini ve tarihini doğrulayın. [Kaynak tablosunu](SOURCES.md) ve ilgili kodu koruyun. |
| Ekler | Altı dosyanın boyutları ve SHA-256 değerleri GitHub ile aynı. Dört ZIP’in iç listesi geçti. Açılan geliştirici paketi Git ile eşleşti. | Etiket, [sağlama listesi](../../../releases/v1.0.0-rc1/SHA256SUMS) ve özgün dosyalar arasında bağı koruyun. Eski bağlantıların hedefini değiştirmeyin. |
| Yükleyici | Installer-Source ve sabit Prebuilt ZIP’inden çevrimdışı üretilen Magisk ZIP birebir aynı. | Kısa açıklama ile ön denetimde yedekleme zamanı farklı. [Kurulum kılavuzuna](MAGISK.md) göre ilk yeniden başlatmadan önce dışa aktarıp doğrulayın. Gelecek pakette kısa açıklamayı düzeltip tekrar sınayın. |
| Telefon | RC1 çekirdeğiyle Mi 9’da MIUI normal açıldı ve günlük kullanımda sorun görülmedi. Yükleyicinin 2. revizyonunda yazma ve geri alma işlemleri yalnızca benzetimde sınandı. | Deneysel etiketi koruyun. Aynı sürümle kurulum, soğuk açılış, kurtarma ve donanım kaydını [kontrol listesine](CHECKLIST.md) ekleyin. |

## Ayrı yama paketinden derleme

RAM diskinde önceden alınmış çekirdek veya WLAN ağacı olmadan bağımsız yama adayından başladık. İki GitHub arşivini tam özetleriyle, iki AOSP arşivini yeniden alınmış kopyalarıyla kontrol ettik. Telefona bağlanmadan [geri yükleme aracını](../../../tools/reconstruct.py), `bash build.sh check` ve tam derlemeyi sırayla çalıştırdık.

- 73.648 normal dosya, 45 sembolik bağlantı ve 404 çalıştırma izni doğrulandı. Mevcut dizin, yanlış konum, içerik ve izin değişikliği, yinelenen yol, bağlantı, kapsam dışı yol, arşiv ve yama değişikliği olmak üzere 9 geçersiz girdi sınıfı reddedildi.
- Ubuntu 22.04, Clang / LLD 14 ve `JOBS=9` ile tam derleme 555 saniye sürdü. 34 modül ve 4 dizin özetleri Prebuilt ile aynıydı. 3.243 içe aktarım, 12.744 dışa aktarım, 4 DTB ve yapay imaj paketleme testi geçti.
- Günlükte tekrarlarla birlikte 847 kez `warning:` vardı. Tekilleştirme ve önem sınıflandırması yapılmadı. Sürücü birimi ile `Image-dtb` özeti hazır sürümden farklıydı. Birebir ikili tekrar ve gerçek açılış kanıtlanmadı. Sabit yükü değiştirmeyin. [Derleme kaydına](STATUS.md) bakın.

| Karşılaştırma | SHA-256 |
| --- | --- |
| Yerel yama adayı ZIP, RC1’e eklenmedi | `7ccf88bbe7610da19c7eb288ca7a484c3cf5392a3cdb2bdac453307d04bf6a4f` |
| Bu adaydan üretilen `Image-dtb` | `96637b1edb36a38a454e0b8d6c8917f41895510c55b0e1f80c2f4f152718500f` |
| Hazır RC1 `Image-dtb` | `ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8` |

## Yama incelemesine nereden başlamalı?

[147 dosyanın karşılaştırması](../../../docs/PATCHES.tsv) sabit temele göre eklenen ve değişen yolları, ilk ve son özetleri ve diğer kaynaklardaki aynı dosyaları gösterir. `kernel` SM8150 temelini, `dtc` ve `libufdt` iki AOSP alt ağacını gösterir. Diğerleri [sabit sürüm tablosundaki](SOURCES.md) MiCode Android R, MiCode audio-kernel ve linux-exfat-oot projeleridir.

| Yama grubu | Eklenen | Değişen | Başka kaynakla birebir aynı |
| --- | ---: | ---: | ---: |
| 01 · Derleme | 0 | 7 | 0 |
| 02 · Kapsayıcı ve dosya sistemi | 16 | 7 | 16 |
| 03 · Ses | 32 | 17 | 33 |
| 04 · Ekran | 1 | 4 | 0 |
| 05 · Sürücü birimi | 7 | 2 | 0 |
| 06 · Platform | 37 | 17 | 42 |
| Toplam | 93 | 54 | 91 |

- Son dosyanın tamamı karşılaştırıldı. Aynı Makefile içeriğinin birden çok dizinde bulunması hâlinde aday yollar birlikte yazıldı. Eşleşme olmaması özgün yazarlığı kanıtlamaz. SPDX sütunu yalnız tanımlayıcının varlığını kaydeder.
- Dört yeni dosyada aynı ad veya yol ancak farklı içerik bulundu. exFAT Kconfig, tas256x Kbuild, ses ileti kuyruğu ve yakınlık algılayıcısı değişiklikleriyle özgün bildirimleri kontrol edin. Örneğin [MiCode xlogchar.c](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/0c9888aa2373958ae38787ed84b803701f73f0a1/drivers/char/xlogchar.c) yazar bilgisi içerir. [Bu projedeki uygulama](../../../source/kernel/drivers/char/xlogchar.c) farklıdır ve GPL-2.0-only işaretlidir. Ek atıf gerekip gerekmediğini uyarlama kayıtlarından inceleyin.
- Diğer 8 yeni dosya ağırlıkla sürücü birimi, erken yükleme ve parmak izi görüntüsüyle ilgilidir. Çekirdekle birlikte inceleyin ve bağımsız MIT araçlarına katmayın.
- 2026-12-29 inceleme ve RC1 hazırlama tarihidir. Her dosyanın gerçek değişiklik tarihini ayrıca kaydedin.

## Dağıtım kapsamını etkileyen dosyalar

Bunlar dağıtım koşullarıyla ilgili açık sorulardır. Hak ihlali tespiti yapılmadı. Kaynak [kmou424 SM8150 `073dc077f092`](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) sürümüdür. Şu dosyalar özgün arşivle birebir aynıdır ve altı yama grubu tarafından değiştirilmemiştir.

1. [QCA6390 başlık dosyası](../../../source/kernel/drivers/staging/fw-api/hw/qca6390/v1/tlv_tag_def.h) hem kopyalama ve dağıtım izni hem açıklamayı sınırlayan bir bildirim içeriyor. [Özgün dosyada](https://github.com/kmou424/android_kernel_xiaomi_sm8150/blob/073dc077f092daafa947b85fd87b0a5516339098/drivers/staging/fw-api/hw/qca6390/v1/tlv_tag_def.h) da ikisi mevcut. Uygulanacak koşulları kaynak projeye sorun veya dosya ve geçmişini dağıtmayacak bir düzen seçin. Bildirimi silmek sorunu çözmez.
2. [Dokunmatik ekran yazılımı dizininde](../../../source/kernel/firmware/) `st_fts_f1.ftb.ihex`, `goodix_gt9886_cfg_f11.bin.ihex` ve `goodix_gt9886_fw_f11.bin.ihex` bulunuyor. [Derleme kuralları](../../../source/kernel/firmware/Makefile) ve [yapılandırma](../../../source/configs/cepheus.config) ST FTS’yi etkinleştiriyor, Goodix GTX8 kapalı. Intel HEX adreslerine göre oluşturulan 109.012 baytlık ST verisinin tamamı Magisk ve Prebuilt’in ortak `Image-dtb` dosyasında bulundu. SHA-256 değeri `d36f5b2eee2b2a5faa2720f41ba187cc42933ed88f86392f135891089dc77dc6`. İki Goodix dizisinin tamamı kesintisiz biçimde bulunmadı. İlk dizinde bu üç veri için ayrı dağıtım koşulu belirtilmemişti.
3. [FTS aygıt yazılımı dizisi](../../../source/kernel/drivers/input/touchscreen/fts_521/fts_fw.h), [dokunmatik test verileri](../../../source/kernel/drivers/input/touchscreen/fts_521/fts_limits.h) ve [kablosuz şarj denetleyicisi verileri](../../../source/kernel/drivers/power/supply/rx1618.h) gibi gömülü içerikleri de inceleyin. MIUI ROM ve kişisel boot içermeyen bir paket donanım yazılımı barındırabilir.

[Çekirdek lisans kuralları](https://docs.kernel.org/process/license-rules.html) ile [GPL sürüm 2](https://spdx.org/licenses/GPL-2.0-only.html) madde 2 ve 3 uyarınca değişiklik işaretlerini, tarihleri, ikili dosyaların kaynak ve derleme malzemelerini gözden geçirin. Bağımsız araçların MIT izni bu içerikleri kapsamaz. Kapsam için her dosyanın koşullarına ve hak sahiplerinin açıklamasına başvurun.

## Yayın seçenekleri

**Önce incelenmiş yamalar ve araçlar.** Boş dizinde listeyle oluşturun. Git geçmişini, RC1 etiketlerini, tam çekirdek ve WLAN ağaçlarını, ikili paketleri ve yerel verileri dışarıda bırakın. Yapılandırma, yamalar, geri yükleme araçları, lisanslar, kaynaklar ve listeleri ekleyin. Kullanıcılar girdileri kendileri alıp [yeniden oluşturma kılavuzunu](RECONSTRUCT.md) izler. Yamalardaki kodu, koşulları ve değişiklik bildirimlerini denetleyin. Son arşivi bağımsız inceleyin. Mevcut depoyu doğrudan açmak bu incelemenin yerini tutmaz.

**Tam depoyu açmak için** dosyaların dağıtım dayanağını netleştirin veya içeriği ve geçmişini dışarıda bırakan yeni bir sürüm hazırlayıp kaynak ve ikilileri tekrar sınayın. Son kayıttan silmek geçmişteki dosyaları ve ekleri kaldırmaz. [GitHub görünürlük açıklamasını](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility) okuyun.

**Kararlı yükleyici için** dağıtılacak çekirdek ve yükleyicinin tam sürümüyle gerçek ön denetim, dış yedek, yazma ve geri okuma, soğuk açılış, MIUI sürücüleri, kapsayıcı ve dışarıdan kurtarmayı kaydedin. O zamana dek deneysel uyarıyı koruyun. Yalnız belge tamamlamak için günlük telefonunuza yazmayın.

---

Sonraki · [Lisans kapsamı](LICENSE.md)

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
