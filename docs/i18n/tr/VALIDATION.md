# RC1 kaynak paketi doğrulama kaydı

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

| Denetim | Sonuç |
| --- | --- |
| Ubuntu 22.04.5, Clang ve LLD 14 | Normal kullanıcıyla `build.sh kernel` ve `build.sh finish` aşamalarında bağlama tamamlandı. |
| Yapılandırma | `olddefconfig`, son `.config` ve gömülü IKCONFIG paketle eşleşti. |
| Temiz kaynaktan tekrar | Dört arşivin SHA-256 değeri doğrulandı. Altı grupta 147 öğe. Çekirdek ağacında 45 bağlantı dâhil 70.841 öğe ve WLAN’da 2.815 öğe. İçerik, çalıştırma bitleri ve bağlantı hedefleri aynı. |
| Modüller | 12.744 dışa aktarım, seçilen 34 modül ve 3.243 sürümlü içe aktarım tek tek kontrol edildi. Ayrı WLAN sürümü `5.2.022.3Y`. |
| Salt okunur birim | Çevrimdışı ext4 testi geçti. 38 dosya, dizin izinleri ve etiketler geri okundu. AOSP avbtool ile bağımsız üretilen 266.240 baytlık doğrulama ağacı ve kök özet eşleşti. |
| Aygıt ağacı ve çekirdek | 339 ve 361 platformları için ikişer DTB, toplam 4. vendor için `wait,avb` korundu. Yeni düğüm birim özetiyle eşleşti. İki parmak izi yüksek parlaklık özellik grubu mevcut. |
| Yerel paketleme | Yeni çekirdek, yapay komut satırı ve ramdisk ile v1 başlığı, yeniden adlandırma, dolgu ve geri okuma sınandı. İmzasız AVB alt bilgisi kontrol edildi. Üç geçersiz şablon türü reddedildi. |
| Dağıtım betikleri | Python ve kabuk sözdizimi doğrulandı. Yeni bir telefonda kurulum veya yeniden başlatma yapılmadı. |

## Doğrulanmayı bekleyenler

- Hem özgün hem uyarlanmış kod derleyici uyarıları üretiyor. Uyumlu Qualcomm RTIC ölçümleri oluşturulmadı. Başka açılış zincirlerinin davranışı belirsizdir.
- Bilgisayarda gerçek MIUI yükleme sırası, uzun bekleme, ses yükselteci, SIM araması, mobil veri, ısı yönetimi, parmak izi gerilemeleri veya hata sonrası kurtarma doğrulanamaz. Yapay paketleme, gerçek Magisk şablonuyla açılışı kanıtlamaz.
- İlk çalışma ile dağıtım sürümünün sürüm adı, birim üretimi ve varsayılanları farklıdır. VNC şablonu yalnız kapsayıcının geri döngü adresinde dinler. SSH kimlik doğrulaması, Droidspaces izni, otomatik başlatma, rootfs ve Mesa yönetimi cihazda yapılır.
- Bağımsız derleme başarılı oldu. Geliştirici, yayımlanan RC1 çekirdeğinin Mi 9’da normal açıldığını ve çalıştığını doğruladı. Farklı bilgisayarlarda aynı ikili çıktıyı üretme ve Magisk yükleyicisinin gerçek cihaza yazma işlemi henüz doğrulanmadı.

## Gizlilik

Dağıtım kaynakları, yapılandırmayı, yamaları, araçları, lisansları ve açıklamaları kapsar. Geliştirme dizinlerini, WSL diskini, Android günlüklerini, seri numaralarını, ağ adreslerini, kimlik bilgilerini, kişisel yolları, özel anahtarları, gerçek boot, ramdisk ve üretilmiş imajları kaydetmeyin. Özgün çekirdekteki genel test sertifikaları ve üçüncü taraf atıfları kaynağa aittir. Göndermeden önce temiz bir kopyayı tekrar inceleyin.

---

Sonraki · [MIUI’yi koruyarak Xiaomi Mi 9’da Droidspaces, Debian ve Docker kullanımı](FIELD.md)

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
