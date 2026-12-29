# MIUI’yi koruyarak Mi 9’da Droidspaces ve Debian çalıştırma

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

Kaynak paketi `cepheus` çekirdeğinin tamamını, ayrı WLAN sürücüsünü, uyarlama yamalarını, çevrimdışı derleme araçlarını ve dağıtım örneklerini içerir. Hedef Çin MIUI `V12.5.6.0.RFACNXM`, Android 11, Magisk 31.1 ve Droidspaces 7.6.0’dır. Bu pakette doğrudan yazılabilir imaj bulunmaz.

**Durum** — `4.14.190-perf-mi9ds` sürümü bilgisayarda derlendi. Modül eşleşmesi, aygıt ağaçları ve yapay açılış imajı paketlemesi kontrol edildi. Önceki geliştirme sürümünde bir cihazda MIUI, Debian ve masaüstü çalıştı. RC1 fiziksel cihazda denenmedi. Başka telefonlar, aynı platformdaki modeller ve diğer yazılımlar için açılış garantisi yoktur.

## Hızlı başlangıç

Linux veya WSL 2 içinde Linux dosya sisteminde açın. Windows’ta yalnız `kit` dizini varsa bu bir inceleme kopyasıdır. Tam kaynaklar, dosya listesi ve izinler aynı düzeydeki `.tar.gz` arşivinde bulunur. Dağıtım arşivinin bulunduğu dizinde başlayın.

```bash
sha256sum -c SHA256SUMS
tar -xzf cepheus-miui-droidspaces-src-rc1.tar.gz -C "$HOME"
cd "$HOME/cepheus-miui-droidspaces-rc1"
python3 -I scripts/verify.py
```

[Derleme kılavuzundaki](BUILD.md) bağımlılıkları hazırlayın. Normal kullanıcıyla henüz oluşturulmamış bir çıktı dizini seçin.

```bash
export OUT="$HOME/cepheus-out"
export JOBS=6
bash scripts/build.sh all
python3 -I tests/boot.py "$OUT/dist"
```

Derleme yalnız paketteki kaynakları kullanır. Testlerde yapay ramdisk kullanılır ve telefona bağlanılmaz. Üretilen `Image-dtb` önyükleme imajının çekirdek kısmıdır. Hiçbir bölüme doğrudan yazmayın.

## Amaca göre belgeler

| Amaç | Başlangıç |
| --- | --- |
| Kodu incelemek | [kernel/](../../../source/kernel/), [wlan/](../../../source/wlan/) |
| Uyarlamayı anlamak | [Kaynaklar ve değişiklikler](SOURCES.md), [yama sırası](../../../source/patches/series), [çekirdek yapılandırması](../../../source/configs/cepheus.config) |
| Bağımsız derleme ve yeniden uygulama | [Derleme kılavuzu](BUILD.md), [derleme betiği](../../../source/scripts/build.sh), [modül birimi oluşturucu](../../../source/scripts/volume.py) |
| Kişisel şablon, SSH, Çince masaüstü ve GPU | [Dağıtım kılavuzu](DEPLOY.md), [yerel paketleme aracı](../../../source/deploy/prepare-boot.py) |
| Doğrulanmış kapsamı görmek | [Test kaydı](VALIDATION.md) |

## Çekirdek neden iki kez bağlanıyor?

MIUI, Android açılırken ses gibi sürücüleri çok erken ister. Yapılandırma değişince stok modüller uyumsuz olabilir. İlk derleme çekirdeği, modülleri ve gerçek sembol tablosunu üretir. Seçilen WLAN sürücüsü bu tabloyla ayrıca derlenir. MIUI’nin kullandığı ad ve bağımlılıklara göre salt okunur birim hazırlanır, doğrulama verileri üretilir ve çekirdek yeniden bağlanır. Aygıt ağacı ve çekirdek aynı birim özetini kullanır. Bilgisayarda yaygın tutarsızlıklar yakalanabilir. Gerçek yükleme sırası ve donanım davranışı telefonda doğrulanmalıdır.

Özgün proje lisansları ve atıfları korunmuştur. [Kaynak ve dağıtım kapsamı](SOURCES.md) ile arşivden sonra kesinleşen [özgün araç ve belge koşullarını](LICENSE.md) inceleyin.

---

Sonraki · [Kaynak koddan derleme](BUILD.md)

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
