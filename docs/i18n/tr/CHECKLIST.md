# Aşamalı kabul ve sorun giderme listesi

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

Her aşamayı kendi deney notlarınıza ayrı kopyalayabilirsiniz. Başarıyı nasıl doğruladığınızı ve nelerin denenmediğini yazın. Bir kerede tek değişken grubunu düzenleyin. Son çalışan birleşimi saklayın.

## Başlamadan önce

- [ ] Donanım kod adı, bölge, tam ROM sürümü, Android sürümü ve çalışan çekirdeği belirleyin. `cepheus` ile `crux` ayrı kaydedilmeli.
- [ ] İşlem yetkinizi doğrulayın. Önemli verileri yedekleyin. Aynı sürümden stok açılış imajı ve çalışan kopyayı amaçlarını belirterek saklayın.
- [ ] Depolama düzeni, açılış başlığı ve kurtarma yolunu kontrol edin. Android açılmazsa kablosuz ADB kullanılamayabilir. Kurtarma yolunuz yoksa bilgisayar deneylerinde durun.
- [ ] İlk Wi-Fi, ses, ekran, parmak izi, depolama, SIM ve bekleme durumunu yazın. Önce sınamadığınız özelliği sonradan gerileme testini geçti diye işaretlemeyin.
- [ ] İmza, doğrulama zinciri ve çalışma zamanı koruması farklarını kaydedin. [AOSP doğrulanmış açılış akışını](https://source.android.com/docs/security/features/verifiedboot/boot-flow) inceleyin. Özel imajın kilitli durumda açılacağını varsaymayın.

## Sorunun başladığı aşamaya dönün

| Aşama | Başarı koşulu | Önce incelenecekler |
| --- | --- | --- |
| A Çekirdek | Çalışan yapılandırma ad alanları, cgroup ve dosya sistemleriyle uyumlu | Okuma izni, gömülü yapılandırmanın kaynağı, mimari, Kconfig bağımlılıkları ve mevcut çekirdeğin yeterliliği |
| B Kart | Doğru kaplama, birleşim sonrası ayrılmış bellek, depolama ve kritik düğümler | Birleştirme çıkış kodu yanında kart kimliği ve ilk düzen |
| C Modüller | Derlenmiş içe aktarım sürümleri, dizinler, izinler ve bağlama zamanı doğru | Arayüz sürümleri, dosya etiketleri, ilk isteğin zamanı |
| D Açılış | Birden fazla çekirdek kimliği eşleşiyor, Android açılıyor ve veri kilidi çözülüyor | Eski çekirdeği elemek için ad, çıkarılmış yapılandırma ve derleme kimliği |
| E MIUI | Stokla karşılaştırıldığında günlükler ve temel donanım servisleri normal | Cihaz bildirimi ve FCM, gerçek yükleme hatası, koşullu arama ve genel uyarı ayrımı |
| F Kapsayıcı | Debian başlayıp duruyor, systemd PID 1, adres ve DNS çalışıyor | cgroup sürümü, ortamın uygulanma zamanı, imaj boşluğu, ağ adresi |
| G İş yükü | SSH, Java, birim okuma ve yazma, köprü istekleri çalışıyor | Kullanıcı kimliği, indirme, hizmet süreci ve iç ağ ayrı ayrı |
| H Masaüstü | Telefon ve bilgisayar beklenen oturumda, Çince başlık ve giriş doğru | VNC dinleyicisi, tünel, masaüstü süreçleri ve yazı tipleri |
| I GPU | İşleyici, GPU erişimi ve değişen pikseller birbirini doğruluyor | Uygulamanın aldığı ortam ve yazılıma dönüş karşılaştırması |
| J Yeniden başlatma | Kapsayıcı durdurulduktan ve telefon yeniden başlatıldıktan sonra servisler kendiliğinden geliyor | Açılış kimliği, ilk kilit açma, Wi-Fi bağlantısı ve arka plan kısıtlamaları |

## Belirtiye göre kontrol

### Android ve sürücüler

| Belirti | Sonraki kontrol |
| --- | --- |
| Magisk izni var ama yetenek eksik | `/proc/1/ns` ile çalışan ayarları karşılaştırın. Derlenmemiş işlevi erişim reddinden ayırın. |
| `disagrees about version of symbol module_layout` | `Module.symvers` ile eski modül sembol sürümlerini karşılaştırın. İki derlemenin dosyaları karışmış mı bakın. |
| Modül var ama açılışta bulunamıyor | İlk istek öncesi görünen bağlamaları, bağımlılıkları, iç adı ve SELinux günlüklerini inceleyin. |
| Sistem açılıyor ama dâhilî sorun bildiriliyor | `Vendor interface is incompatible` kaydını arayın. Aynı yazılımın framework ve vendor/ODM bildirimlerini karşılaştırın. Uyarıdan tek başına sonuç çıkarmayın. |
| RMNET bir yolda başarısız, diğerinde çalışıyor | Çekirdeği, gerçek yolu ve etkin modülleri doğrulayın. Bu cihazda ek `5.4-gki` araması başarısızdı, olağan yol çalıştı. Hücresel bağlantıyı SIM ile sınayın. |
| Benzetim Keymaster’da duruyor | Değiştirilmemiş aynı sürüm de orada duruyorsa benzetimin sınırını kaydedip güvenlik donanımını gerçek telefona bırakın. |

### Debian ve masaüstü

| Belirti | Sonraki kontrol |
| --- | --- |
| `systemd` kararlı duruma geçmiyor | `systemd --version`, `findmnt -t cgroup,cgroup2` ve `/proc/1/cgroup` değerlerini karşılaştırın. Bu eski düzen systemd 258’e doğrudan taşınamaz. |
| `docker info` normal fakat görev başlamıyor | Yerel ARM64 imajıyla indirmeyi dışlayın. Görevleri, birimleri, köprüyü ve portları tek tek sınayın. |
| İlk SSH denemesi zaman aşımına uğruyor | WLAN ve kapsayıcı adresini bekleyin. Telefonun LAN adresi, izin verilen kaynaklar ve yönlendirmeyi denetleyin. |
| AVNC çalışıyor, bilgisayardaki VNC bağlanmıyor | Önce bilgisayardan SSH’yi doğrulayın. Sonra yerel port, izin verilen hedef ve VNC dinleme adresini kontrol edin. |
| Metin doğru, başlık kare | `xfwm4` başlık yazı tipini ve başlama zamanını inceleyin. İşi kaydedip grafik oturumunu tamamen yeniden açın. |
| GPU erişimi açılınca ekran kayboluyor | Önce Xvnc dinleyicisini geri getirin. GPU ortamını yalnız uygulamalara verin. X yetkisi, gruplar, ICD ve işleyiciyi inceleyin. |
| `hardinfo` kurulu ama komut yok | Debian 13 [hardinfo](https://packages.debian.org/trixie/hardinfo) geçiş paketidir. `hardinfo2` veya `硬件信息` (Donanım Bilgisi) menüsünü deneyin. Bir rapor performans testi olmadan yaklaşık 40 saniye sürdü. |

## Geri bildirim şablonu

Tanı için gereken az sayıda satırı ekleyin. Tam tanı paketini göndermeyin. Kullanıcı adı, ağ adresi, seri numarası, MAC, IMEI, ağ adı, anahtar ve erişim belirteçlerini çıkarın. Yalnız ilgili ayar farklarını belirtin.

```md
### Ortam
- Cihaz kod adı / SoC / bellek
- ROM bölgesi ve sürümü / Android sürümü / hedef FCM
- Çekirdek sürümü, kaynak kaydı ve değişiklik özeti
- Root yöntemi / SELinux durumu
- Droidspaces sürümü / rootfs mimarisi ve sürümü / systemd sürümü
- Grafik sürücüsü ve VNC sürümü / ağ kipi

### En küçük tekrar adımları
1. Son başarılı denetim
2. Bu defa yapılan tek değişiklik
3. Hatanın başladığı aşama ve tekrarlanma sayısı

### Kanıt
- Beklenen ve gerçek sonuç
- İlgili ayarlar ve kişisel bilgilerden arındırılmış günlük
- Telefon, benzetim veya bilgisayarda statik kontrol
- İlk ayarlarla tekrar deneme sonucu
- Henüz denenmemiş maddeler
```

## Ek fiziksel deneyler

Model, sürüm, koşul, tekrar sayısı ve ölçümleri birlikte yazın. Aşağıdaki konularda bu çalışmanın verisi sınırlıdır.

- İlk kilit açılmadan önce ve sonra erişimi deneyin. Aynı ağda yeniden başlatmadan ilk oturuma kadar geçen süreyi ölçün.
- Ekran, ağ ve şarjı sabit tutun. Kapsayıcı kapalıyken, yalnız servisler çalışırken ve masaüstü boşta iken güç ve sıcaklığı süreyle birlikte ölçün.
- Wi-Fi’ı kesip geri bağlayın. Adres değişikliğini, servis çıkışını, Android arka plan sınırlarını ve eski tünelin düşmesini ayırın.
- SIM araması, SMS, mobil veri, ahize, hoparlör, mikrofon ve Bluetooth sesini ayrı sınayın.
- Özellikle paylaşımlı bellek ve süreçler arası semafor kullanan hedeflerin System V IPC bağımlılığını inceleyin.
- Bağımsız kurtarma yolu olan test telefonunda geri yüklemeyi sınayın. ROM, çekirdek yükseltmesi ve OTA için ayrı tekrarlayın.

---

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
