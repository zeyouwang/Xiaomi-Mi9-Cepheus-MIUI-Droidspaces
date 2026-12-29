# Kaynak projeler, değişiklikler ve dağıtım kapsamı

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

`kernel/` dizini, değişikliklerin birleştirildiği 4.14.190 kaynaklarını ve tamamlanmış iki derleme aracı alt dizinini içerir. `wlan/` ayrıca derlenen sürücünün kaynağıdır. Birleşik ağaca yamaları tekrar uygulamayın. Özgün yazarlar, telif hakları, e-posta adresleri ve lisans bildirimleri korunmuştur.

| Bileşen | Sabit sürüm | Kullanım |
| --- | --- | --- |
| [kmou424 SM8150](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) | `073dc077f092daafa947b85fd87b0a5516339098` | Temel çekirdek ve cepheus desteği |
| [AOSP dtc](https://android.googlesource.com/platform/external/dtc/+/b9548b70742ac3557a5dd3f71a18da5650c5dbed/) | `b9548b70742ac3557a5dd3f71a18da5650c5dbed` | `scripts/dtc-aosp/dtc` |
| [AOSP libufdt](https://android.googlesource.com/platform/system/libufdt/+/f8f692c41cf84097412c22ea4820b3a11f81facc/) | `f8f692c41cf84097412c22ea4820b3a11f81facc` | `scripts/ufdt/libufdt` |
| [MiCode WLAN](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) | `31ccc834535a82eaa9ef7134a8ee1d9eeafe8129` | fw-api, qca-wifi-host-cmn ve qcacld-3.0. Ayrı utils dizini alınmadı. |
| [MiCode Android R](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/0c9888aa2373958ae38787ed84b803701f73f0a1) | `0c9888aa2373958ae38787ed84b803701f73f0a1` | Seçili Trusty, platform arayüzü, IIO ve ekran değişiklikleri |
| [MiCode audio-kernel](https://github.com/MiCode/vendor_qcom_opensource_audio-kernel/tree/157b7d8774cd439ec1f45d02dd9c889e3c330d40) | `157b7d8774cd439ec1f45d02dd9c889e3c330d40` | Aynı platform için seçilen ses kaynakları |
| [linux-exfat-oot](https://github.com/namjaejeon/linux-exfat-oot/tree/68072a2dc3bf9d73e8bda9b82fa3f93a7e9ff0a5) | `68072a2dc3bf9d73e8bda9b82fa3f93a7e9ff0a5` | exFAT uyumluluk dalı |
| [AOSP AVB](https://android.googlesource.com/platform/external/avb/) | avbtool 1.2.0 · SHA-256 `1f1fddd2764eba76dc659415406062251edcf2eb6b4e83b0f01d0224cd631281` | İsteğe bağlı yerel paketleme ve testler. Özgün dosya ve lisans korunur. |

## Yama gruplarını sırayla inceleme

Temiz temel ile son ağaç arasındaki farklar dizinlere göre gruplandı. Geçmişte yapılmış gibi yeni kayıtlar veya yazarlar oluşturulmadı. Bir grupta birkaç değişiklik olabilir. Her grup tek başına derlenmeyebilir.

| Sıra | Öğe | Başlıca değişiklik |
| --- | ---: | --- |
| 01 | 7 | Derleme araçları, bağlama ve derleme kuralları |
| 02 | 23 | cpuset önek uyumu, çekirdek arayüzleri ve exFAT |
| 03 | 49 | Ses sürücüleri ve ilgili Kbuild |
| 04 | 5 | DSI paneli, parmak izi için yüksek parlaklık ve görüntü yolu |
| 05 | 9 | Salt okunur sürücü birimi, aygıt eşleme ve erken yükleme gözlemi |
| 06 | 54 | Kart DTS, Trusty, sensörler, platform ve diğer uyarlamalar |

`configs/cepheus.config` ayrıdır. Sürücü adları, bağımlılıklar ve takma adlar yapılandırılmış listede tutulur. Betikler ikinci bağlama için derleme dizininde modülleri, sıkıştırılmış birimi, C başlıklarını ve assembly verilerini üretir.

## Lisans ve yayın kontrolleri

[Çekirdeğin COPYING dosyasını](../../../source/kernel/COPYING), SPDX kimliklerini, istisnaları, yazarları, üçüncü taraf bildirimlerini ve [AVB lisansını](../../../source/third_party/avb/LICENSE) koruyun. Yamalardaki mevcut kodun kendi koşulları sürer. Paket hazırlanırken beklemede olan özgün katkılar için [güncel lisanslara](LICENSE.md) bakın.

Yayın öncesi taşınan ve eklenen kodun lisanslarını, atıfları ve üçüncü taraf sınırlarını inceleyin. İkili dağıtıyorsanız aynı sürümün tam kaynaklarını, yapılandırmasını ve üretim araçlarını belirtin. Kişisel şablonları, cihaz yazılımlarını, kalibrasyon verilerini, MIUI, Magisk, rootfs, APK, günlük ve oturum bilgilerini eklemeyin. [Gömülü verilerle ilgili incelemeyi](REVIEW.md) okuyun.

Özgün ağaçta `.gitignore` ve `.gitattributes` vardır. İlk içe aktarmada yalnız varsayılan kurallara güvenmeyin. Linux dosya sisteminde temiz dizinde bütün dosya ve sembolik bağlantıları listeyle karşılaştırın. Yeni kopyada `scripts/verify.py` çalıştırıp yeniden derleyin. Derleme çalışma dizinini olduğu gibi yayımlamayın.

---

Sonraki · [RC1 kaynaklarını özgün arşivlerden yeniden oluşturma](RECONSTRUCT.md)

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
