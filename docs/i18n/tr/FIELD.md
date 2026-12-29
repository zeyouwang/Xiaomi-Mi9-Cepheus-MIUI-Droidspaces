# MIUI’yi koruyarak Xiaomi Mi 9’da Droidspaces, Debian ve Docker kullanımı

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

6 GB belleğe sahip Mi 9 günlük kullanımda yine MIUI ile açılıyor. Linux gerektiğinde telefonda AVNC’yi açıp Çince XFCE masaüstüne dönüyoruz. Evdeki Wi-Fi’a bağlı bilgisayardan SSH ile kod yazmak ve servis çalıştırmak mümkün. Görüntüleyici kapandığında Debian arka planda çalışmaya devam ediyor. Uyumlu OpenGL uygulamaları Adreno 640’ı kullanabiliyor.

İşin çoğu Debian açılmadan önceydi. Stok çekirdekte PID ve IPC ad alanları eksikti. Çekirdeği değiştirince stok sürücüler uyumsuz kaldı. Sürücüler yüklenmeye başlayınca bu kez Android açılışta cihazda dâhilî sorun olduğunu bildirdi. **POSIX ileti kuyruklarını ve IPC ad alanlarını koruyup System V IPC’yi kapatmak**, bu telefonun MIUI uyumluluk matrisi ile denediğimiz Linux uygulamalarının gereksinimlerini birlikte karşıladı.

> **Kapsam** — Bunlar ilk geliştirme cihazının kayıtlarıdır. RC1’in [tam kaynakları ve yamaları](SOURCE.md), [Magisk kurulum kılavuzu](MAGISK.md) ve [test kapsamı](STATUS.md) ayrı tutuluyor. Kapsayıcı çalışıyorsa [Debian kullanım notlarına](DEBIAN.md) geçebilirsiniz.

| Öğe | Deneme ortamı |
| --- | --- |
| Telefon | Standart Mi 9, `cepheus`, Snapdragon 855 / SM8150, Adreno 640, 6 GB bellek |
| Android | Çin MIUI `V12.5.6.0.RFACNXM`, Android 11, kilidi açık önyükleyici, Magisk 31.1, SELinux Enforcing |
| Çekirdek | Stok `4.14.180-perf-gb24d113`, ardından özel son ekli `4.14.190-perf`, ARM64, GKI olmayan çekirdek |
| Linux | Droidspaces 7.6.0, tek Debian 13.8 ARM64 kapsayıcısı, systemd 257.13, 8 GiB seyrek ext4 imajı |
| Uygulamalar | XFCE 4.20, TigerVNC 1.15, OpenSSH, OpenJDK 21, Docker 26.1.5, HardInfo 2, Fastfetch |
| Tarih | Pekin saatiyle 27–29 Aralık 2026. Tek cihaz, bilgisayarda birden fazla deney, iki geçici açılış ve `boot` bölümüne bir kalıcı yazma |

## Nereden başlamalı?

- **Eski telefonunu değerlendirmek isteyenler** önce [çekirdeği değiştirmenin gerekli olup olmadığına](#preflight) baksın. Komut satırı için mevcut seçenekler yeterli olabilir.
- **Çekirdek uyarlayanlar** [erken sürücü yükleme](#drivers) ve [açılış uyarısı](#vintf) bölümlerinden başlayabilir. Başka cihaza taşırken işlem sırası son yapılandırmadan daha öğreticidir.
- **Kapsayıcısı açılanlar** [servisler, masaüstü ve GPU](#userspace) ile [kabul sonuçlarını](#verification) inceleyebilir.

### Çalışan bileşenler

```mermaid
flowchart TD
    K["Ortak ARM64 Linux 4.14 çekirdeği"] --> A["MIUI 12.5 / Android 11"]
    K --> M["Çekirdekle uyumlu salt okunur modül birimi"]
    M --> I["MIUI init sürücüleri özgün sırada yükler"]
    A --> D["Magisk, Droidspaces arka plan bileşenini başlatır"]
    D --> C["Debian 13 ARM64 kapsayıcısı · systemd PID 1"]
    C --> T["XFCE + TigerVNC"]
    C --> S["OpenSSH"]
    C --> J["Java 21 / Docker"]
    V["Telefonda AVNC"] -->|"Kapsayıcı iç ağı"| T
    P["Bilgisayar"] -->|"Ev Wi-Fi ağı / SSH"| S
    S -->|"Yerel port yönlendirme"| T
    T --> G["OpenGL uygulamaları Zink ve Turnip üzerinden Adreno 640 kullanır"]
```

Android ile Debian aynı çekirdeği kullanır. Ekranı, aramaları ve günlük uygulamaları MIUI yönetir. Droidspaces Debian için süreç, bağlama ve ağ ortamlarını hazırlar. Bilgisayardaki WSL 2 derleme, QEMU karşılaştırma deneyleri içindir. Günlük kullanımda ikisi de kapatılabilir.

<a id="preflight"></a>

## 1. Çekirdeği değiştirmek gerekiyor mu?

MIUI’yi korurken paket yöneticisi, SSH, Java ve hatta Docker kullanabilmek istiyorduk. Bunların çekirdek gereksinimleri farklıdır.

| Amaç | İlk deneme | Sonraki adımı belirleyen soru |
| --- | --- | --- |
| Komut satırı, betikler, küçük servisler | Termux veya yetkili ortamda chroot | Uygulama ayrı PID 1, bağlama veya ağ gerektiriyor mu? |
| Tam dağıtım, systemd, bağımsız servis yönetimi | Mevcut çekirdeği Droidspaces ile denetleyip uyumlu ARM64 kullanıcı alanını denemek | Eksik olan derleme seçeneği, çalışma izni veya kapsayıcı ayarı mı? |
| Kapsayıcı içinde Docker | cgroup, overlay2, ağ köprüsü ve port eşlemeyi sınamak | `docker` komutunun bulunması ya da hizmetin açılması gerçek yük için yeterli kanıt mı? |
| Radyo ve kameranın Linux’tan doğrudan yönetimi | Sürücü, aygıt yazılımı, Android HAL ve izinleri ayrı araştırmak | rootfs değişse de ana çekirdekteki sürücüler aynı kalır. |

### İlk salt okunur kontroller

İzin verilmiş Android terminalinde veya bilgisayardan `adb shell` içinde çalıştırın. Bazı dosyalar root gerektirir. Erişim reddiyle işlev eksikliğini ayırın. Bu komutlar bölüm değiştirmez.

```sh
getprop ro.product.device
getprop ro.build.version.incremental
uname -r
su -c 'ls -1 /proc/1/ns'
su -c 'cat /proc/cgroups'
su -c 'grep -E "cgroup| /data " /proc/mounts'
su -c 'cat /proc/modules | cut -d " " -f1'
su -c 'zcat /proc/config.gz' | grep -E '^(# )?CONFIG_(NAMESPACES|PID_NS|IPC_NS|SYSVIPC|POSIX_MQUEUE|USER_NS|VETH|OVERLAY_FS|MODULES|MODVERSIONS)(=| )'
```

`/proc/config.gz` yoksa çalışan sürüme uygun derleme yapılandırmasını bulun veya kendi açılış imajınızdaki gömülü yapılandırmayı inceleyin. Hiç görünmeyen seçenekleri açıkça `# CONFIG_… is not set` yazanlardan ayrı kaydedin.

Magisk root sağladığı hâlde `/proc/1/ns` yalnız `cgroup`, `mnt`, `net` ve `uts` gösteriyordu. Stok yapılandırma `PID_NS`, `SYSVIPC` ve `POSIX_MQUEUE` seçeneklerini kapatmıştı. `IPC_NS` listede yoktu. Root yöneticisi değiştirmek bunu çözmezdi. Öte yandan `VETH`, `BRIDGE`, `OVERLAY_FS` ve `UTS_NS` zaten açıktı.

**Derleme kararının nedeni** ayrı bir systemd ile iç içe Docker’a ihtiyacımız olması ve yazılımın gerekli yetenekleri sunmamasıydı. Telefonunuz [Droidspaces çekirdek kontrollerini](https://www.droidspaces.org/docs/kernel-configuration.html) geçiyor ve gerçek iş yükünüzü çalıştırıyorsa aşağıdaki uyarlamaya ihtiyacınız yoktur.

## 2. Kapsayıcı özelliklerini eklemeden önce derlemeyi doğrulama

Çin Android 11 stok derlemesine tam uyan açık kaynak ve sembol sürüm tablosu bulamadık. [kmou424 SM8150 ağacında sabit bir kaydı](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) temel aldık. WSL 2 üzerinde Ubuntu 22.04, Clang 14, LLD 14 ve ARM64 çapraz araçları kullandık. İlk olarak `cepheus_defconfig` derledik ve stoktan farkları kapsayıcı için yapılan değişikliklerden ayrı tuttuk.

1. **Referans yakın olsa da sonuç farklıydı.** Referans ile telefondaki ayarlar arasında 7 fark vardı. Kconfig tarafından çözümlenen gerçek yapılandırmada, eksik anahtarları da birleşime katarak 230 fark bulduk. İlk uyumluluk turunda 92’ye indi. Bu sayı kapsayıcı özelliklerinden önceki ara sürüme aittir.
2. **Çekirdeğin bildirdiği yapılandırma yanlış olabiliyordu.** Model seçimi `cepheus` için başka telefonun referansını gömüyordu. Geçerli `KCONFIG_CONFIG` dosyasını gömdük, son üründen çıkarıp çıktıdaki `.config` ile bayt bayt karşılaştırdık. Böylece telefonda hangi çekirdeğin çalıştığını kontrol edebildik.
3. **Aygıt ağacının birleşmesi bütün donanımın tanımlı olduğunu göstermiyordu.** İlk sürüm stok kaplamayı kabul ediyor, fakat Trusty düğümü ve 1 MiB XBL ayrılmış alanı eksikti. Tamamlandıktan sonra ara sürümde dört temel ağaç stokla birebir eşleşti. Son sürüm modül birimi bağlama tanımı eklediği için bu eşleşme yalnız ara sürüme aittir.

Eski DTC’nin çift `yylloc` tanımını, Python 3 paketleme uyumunu ve bağlayıcı değişince SELinux durum nesnesinin BSS sıfırlama sınırında kalmasını da düzelttik. Son düzeltmede bağlama anındaki koşulları ve sembol aralıklarını doğruladık. Böylece sistemin gerçekten ürettiğimiz içeriği okuduğunu kontrol edebildik.

<a id="drivers"></a>

## 3. Stok sürücüler uyumsuzken neden hepsini çekirdeğe gömmedik?

Başlangıçta 29 etkin modül ve diskte 34 dosya vardı. `CONFIG_MODVERSIONS` açıktı. Aday çekirdekte 34 eski modülün de `module_layout` sürümü farklıydı. Eski sürüm adını geri getirmek arayüzleri eşleştirmez. [Kbuild belgeleri](https://docs.kernel.org/kbuild/modules.html) sembol sürüm tablosunu açıklar.

Yükleme zamanını belirlemek için gerçek yazılımdaki istekleri izledik.

| MIUI olayı | İşlem | Gereksinim |
| --- | --- | --- |
| `early-init` | 23 ses isteği, 22 ayrı ad ve bağımlılıklarla 26 modül | İlk istekten önce tüm dosyalar erişilebilir olmalı |
| `post-fs` | exFAT yüklenir | Kullanıcı verisinin hazır olmasını beklemek geç kalır |
| USB denetleyicisi özelliği hazır | `qca_cld3_wlan.ko` istenir, içeride `wlan` olarak çalışır | Modül biçimini koruyup zamanı MIUI’ye bırakmak |
| Ağ özellikleri değişir | RMNET modülleri kaldırılıp tekrar yüklenebilir | Yalnız ilk yüklemeyi sınamak bu yolu kaçırır |

Sürücüleri çekirdeğe gömmek başlatma zamanını değiştirdi. Magisk ile tek tek dosya değiştirme denemesi stok ilkede erişim engeline takıldı ve normal modül bağlama ilk ses isteklerine yetişemedi. [Mi 9 Pro 5G crux deneyimi (Çince)](https://github.com/Zihao-Wu/android_kernel_xiaomi_crux/blob/v3.1.1/crux-droidspaces/README.md), WLAN’ı modül olarak korumayı ve geçici açılıştan sonra gerçek çekirdeği doğrulamayı hatırlattı. O cihazdaki Wi-Fi düzeltmesi yalnız bir modülü ele alıyordu.

### Uyumlu sürücüleri MIUI’nin beklediği anda sunma

Aynı son yapılandırmayla çekirdeği ve modülleri derleyip **34 modülü ve 4 dizin dosyasını** salt okunur ext4 birimine yerleştirdik. Sıkıştırılmış birimi çekirdekle taşıdık. Açılışta ayrı salt okunur eşleme ve bütünlük doğrulaması hazırlanır. Aygıt ağacı, veri ve eşleme uygunsa Android’in erken bağlama kodu birimi `/vendor/lib/modules` üzerine bağlar. MIUI kendi init ve modül yükleyicisini kullanır.

Bunun için çekirdek, aygıt ağacı ve paketleme araçlarında değişiklik gerekir. Dosyaları bir dizine kopyalamak aynı sonucu vermez. vendor bölümü korunur, çalışma anında görünen modüller değişir. Bağlama başarısızsa eski sürücüler yeni çekirdekle çakışabilir. **Otomatik kurtarma garantisi yoktur.**

Wi-Fi için [MiCode’un WLAN kaynağını](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) seçip `CONFIG_QCA_CLD_WLAN=m` bıraktık. Başka modelin dalı olmasına rağmen `5.2.022.3Y` sürümü referansla eşleşti. 429 içe aktarımı, yapılandırma arama yollarını ve ardından Wi-Fi, SSH, paket indirmeyi kontrol ettik. Kalibrasyon ile aygıt adresleri yine telefondan geldi.

Modülün yüklenebilirliğini sembol sürümleri, bağımlılıklar, takma adlar ve izinlerle inceleyin. Ne zaman erişilebilir olduğunu ise sistemin ilk isteğinden geriye giderek ayrıca doğrulayın.

## 4. Bilgisayarda olasılıkları daraltma

ARM64 QEMU’da iki deney kurduk, ardından kontrollü hata durumlarını ekledik.

| Deney | Yöntem | Gözlenen |
| --- | --- | --- |
| Erken MIUI açılışı | Aynı sürüm init, vendor ve izin ilkesi, dört aygıt ağacı, boş kullanıcı verisi, stok ve Magisk karşılaştırmaları | Birimin görünmesi, ses istekleri, exFAT yüklenmesi. Hepsi Keymaster beklerken durdu. |
| Linux iş yükü | Resmî Droidspaces ARM64 komut satırıyla Debian, masaüstü, Java, SSH ve iç içe Docker | PID 1, servisler, kalıcı birimler ve kapalı sistem çağrılarına bağımlılık |
| Hata karşılaştırması | Uyumsuz modüllere dönmek veya yeni bağlama koşullarını sağlamamak | Denetimin hatayı yakalaması. Eski sürücülerle 23 ses isteğinin tamamı sürüm hatası verdi. |

Son dört tekrarda birim ses yüklemesinden yaklaşık **15,3–15,9 benzetim saniyesi** önce hazırdı. Dördünde de 26 ses modülü ve exFAT yüklendi. Benzetimde güvenlik donanımı olmadığı için kullanıcı verisini açma, MIUI masaüstü, radyo ve güç tüketimi burada doğrulanamaz. Önce bağlama sonra istek sırası görüldü. Gerçek telefondaki aralık bilinmiyor.

### RTIC hakkında öğrendiklerimiz

Stok imaj ve daha önce çalışan Magisk imajında uygun Qualcomm RTIC kayıtları vardı. Özel derlemede üreticinin araç ve girdileri yoktu. Yeni kayıt oluşturmadık ve eski ölçümleri taşımadık. Kilidi açık bu cihazda iki geçici açılış ve sonraki normal açılışlar başarılıydı. Bu yalnızca söz konusu açılışların engellenmediğini gösterir. Eşdeğer çalışma zamanı bütünlük koruması veya başka cihaz ve önyükleyicilerin davranışı kanıtlanmış değildir.

<a id="vintf"></a>

## 5. Açılış uyarısına yol açan seçeneği bulma

İlk geçici açılışta MIUI, Wi-Fi ve ses servisleri çalışıyordu. Yine de Android dâhilî sorun uyarısı gösterdi. Günlükte daha ayırt edici bilgi şuydu.

```text
Vendor interface is incompatible, error=1
```

Cihaz bildirim dosyasından framework uyumluluk matrisinin 3. seviye olduğunu doğrulayıp Linux 4.14 kurallarını inceledik. Geçerli 193 gereksinimin 192’si geçti. Tek uyuşmazlık `CONFIG_SYSVIPC` idi. MIUI kapalı olmasını istiyor, biz ise kapsayıcı için açmıştık. [Android VINTF eşleştirme kurallarına](https://source.android.com/docs/core/architecture/vintf/match-rules) bakın.

Çekirdeğin son ekini de değiştirmek istediğimiz için iki değişkeni aynı MIUI dosyaları üzerinde dört yapılandırmayla ayırdık.

| Yapılandırma | İlk son ek | Özel son ek |
| --- | --- | --- |
| `CONFIG_SYSVIPC=y` | 192/193, çevrimdışı çakışma ve ilk cihaz denemesinde uyarı | 192/193, çevrimdışı çakışma |
| `CONFIG_SYSVIPC=n` | 193/193, çevrimdışı başarılı | 193/193, çevrimdışı başarılı, ikinci denemede uyarı çıkmadı |

Kconfig dördünü de çözümledi. Tam derleme ve telefon denemesi yalnız ilk son ekle açık ve özel son ekle kapalı durumlarda yapıldı. Başta yalnız 39 XML vardı. Framework tarafı eksik olduğundan genel denetim `-19` döndürdü. Aynı sürümün tam paketinden eksikleri tamamlayıp Android 11 libvintf ile 14 sistem ve 36 vendor/ODM dosyasını karşılaştırdık. Stok yapılandırma da geçti. Bu 193 çekirdek koşulu, cihazın CTS veya VTS geçiş oranına çevrilemez.

### System V IPC olmadan IPC ad alanı

Linux 4.14 [Kconfig bağımlılıkları](https://github.com/torvalds/linux/blob/v4.14/init/Kconfig#L835-L844), IPC_NS için gereken IPC mekanizmasını SYSVIPC veya POSIX_MQUEUE ile sağlayabiliyor. Son yapılandırmamız şöyleydi.

```text
CONFIG_NAMESPACES=y
CONFIG_PID_NS=y
CONFIG_IPC_NS=y
CONFIG_POSIX_MQUEUE=y
# CONFIG_SYSVIPC is not set
```

Benzetimde System V paylaşımlı bellek çağrısı `ENOSYS` verdi. Başka bir deneyde farklı IPC ad alanlarındaki üst ve alt süreçler aynı adlı POSIX kuyruklarında bağımsız ileti alışverişi yaptı. Ardından Debian’ı ve hedef servisleri denedik. **SysV paylaşımlı bellek, semafor veya ileti kuyruğu kullanan yazılımlar çalışmayabilir.** Cihaz yazılımınız SYSVIPC’ye izin veriyorsa veya uygulamanız gerektiriyorsa bu kararı yeniden değerlendirin.

Yalnız son ek ve IPC değişmiş görünse de bağımlılıkların çözümünden sonra dört ayar değişti. İki denemedeki 3.243 modül içe aktarımının 1.664 sürüm sağlama değeri farklıydı. Bu yüzden ikinci turda sürücü birimini de yeniden oluşturduk.

## 6. Telefonda yeni çekirdeğin çalıştığını kanıtlama

Aynı sürümün stok `boot` imajı ile değişiklik öncesi çalışan Magisk `boot` imajını ayrı sakladık. Dosyaları, yazılım sürümünü, bölüm boyutunu ve USB Fastboot tanımasını bilgisayarda doğruladık. Yedeklerin kurtarma amaçları farklıdır. Gerçek geri yazma denemesi yapılmadı. Telefon açılmazsa kablosuz ADB’ye güvenilemez.

1. **İki geçici açılış.** Her seferinde kimlik ve yetkiyi kontrol edip deneme imajını bir kez başlattık. MIUI’de `uname -r`, `/proc/config.gz` ve `/sys/kernel/notes` değerlerini ilgili çıktılarla karşılaştırdık. Fastboot’un `OKAY` yanıtı tek başına yeterli değildir.
2. **Günlük donanım.** Veri kilidi, Magisk, SELinux, Wi-Fi, ses kartı, etkin modüller ve uyumluluk kayıtlarını denetledik. İlk uyarı masaüstüne ulaştıktan sonra görülmüştü.
3. **Kalıcı dağıtım.** İkinci deneme geçince imaj gövdesini, başlığı, eski ramdisk’i ve bölüm sonu bilgilerini kontrol edip bu telefonun `boot` bölümüne bir kez yazdık. İki tam geri okuma eşleşti. `dtbo` ve `vbmeta` özetleri değişmedi. Deneme imajı, `Image-dtb` ve tam bölüm imajı üç ayrı çıktıdır.

Bu cihazın boot bölümü 128 MiB, başlığı v1’dir. Başka cihazlarda aynı olacağını varsaymayın. Özel imaj Xiaomi imzası taşımaz. Android geçici açılışta bile kullanıcı verisine yazabilir. Kurtarma yönteminiz yoksa salt okunur denetimler ve bilgisayar deneyleriyle sınırlı kalın.

<a id="userspace"></a>

## 7. Önce Debian, sonra masaüstü

Telefonda [Droidspaces 7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) ve [Droidspaces ARM64 kök dosya sistemini](https://github.com/Droidspaces/Droidspaces-rootfs-builder) kullandık. Magisk’i koruyarak [resmî kurulum adımlarıyla](https://www.droidspaces.org/docs/installation-android.html) arka planı çalıştırıp tek Debian içe aktardık. Diğer masaüstü istemcileri ikinci bir sistem oluşturmadı.

NAT ve 8 GiB seyrek ext4 imajıyla başladık. Otomatik başlatma, Android depolama paylaşımı ve donanım erişimleri kapalıydı. Kapsayıcıda systemd’nin PID 1 olduğunu doğrulayıp paket depoları, Java ve Docker’ı denedik. Masaüstü kararlı hâle gelince SSH yönlendirmesini, yalnız GPU erişimini ve otomatik başlatmayı açtık. Seyrek imaj yazıldıkça büyür. Docker imajları arttığında hem Android hem kapsayıcıda boş alanı izleyin.

### Eski çekirdek ve yeni kullanıcı alanı

Bu MIUI sürümünde çeşitli cgroup v1 denetleyicileri ve `/dev/cg2_bpf` adında bir v2 bağlaması vardı. İkincisi eksiksiz bir denetleyici kümesi sunmuyordu. Android eski cpuset dosya adlarını istiyordu. Çekirdekte öneksiz dosyaları koruyup diğer yazılımlara önekli takma adlar ekledik. Kapsayıcıda `force_cgroupv1=1` ile Droidspaces, systemd başlamadan önce `SYSTEMD_CGROUP_ENABLE_LEGACY_FORCE=1` değişkenini geçirdi.

[systemd 258 ile cgroup v1 desteği kaldırıldı](https://github.com/systemd/systemd/releases/tag/v258). İmaj değiştirmeden önce systemd sürümünü ve ana sistemin sunduğu hiyerarşiyi kontrol edin. Sonradan kabukta `export` çalıştırmak mevcut PID 1’i değiştirmez.

### Servis sınamaları

- **Java** — Yalnız geri döngü adresinde dinleyen Java 21 servisi üç doğru yanıt verdi. Sayaç 1’den 3’e çıktı. Test sonrası durduruldu.
- **Docker** — ARM64 görevleri `overlay2` ve `cgroupfs` v1 kullandı. İki görev aynı birime yazıp okudu. Köprü üzerinden yalnız geri döngüde yayımlanan porta HTTP isteği gönderdik. Temizlikten sonra geçici görev, imaj ve birim sayıları sıfırdı. Karmaşık düzenlemeler ve başka ağ kipleri ayrıca sınanmalı.
- **Otomatik başlatma** — Normal yeniden başlatma sonrası Droidspaces 1 başarılı kapsayıcı ve 0 hata kaydetti. SSH, Docker ve masaüstü başladı. Başarısız systemd birimi 0’dı. Bir keresinde ilk SSH bağlantısı zaman aşımına uğradı ve birkaç saniye sonra başarılı oldu. Masaüstü servisi `network-online.target` yanında adresi ve varsayılan rotayı da bekler.

## 8. Masaüstünde üç ayrı sorun

### İçerik okunuyor ama başlık kare görünüyor

`fonts-wqy-microhei` kurulunca içerik düzeldi, ancak başlıkta onaltılık sayılar içeren kareler kaldı. Başlığı çizen `xfwm4` daha önce başlamıştı. Panel ve simgeleri yenilemek bu süreci değiştirmedi. Arayüz ile başlığı WenQuanYi Micro Hei yapıp işi kaydettik ve XFCE oturumunu tamamen yeniden açtık. Başlığında ve içeriğinde `传感器查看器` (Sensör Görüntüleyici) yazan pencereyle Çince gösterimi doğruladık. Çince giriş yöntemi ayrıca sınanmadı.

### Aynı masaüstüne telefondan ve bilgisayardan bağlanma

İlk telefonda AVNC, Debian’ın kapsayıcı içi adresinde `5901` portuna bağlandı. Bilgisayara yalnız telefonun yerel ağ SSH portu gerekiyordu. `2222 → 22` yönlendirmesi, normal kullanıcı için ayrı açık anahtar ve kaynak kısıtlaması kullandık. Parolayla SSH ve uzaktan root girişi kapalıydı. Bilgisayardaki VNC istemcisi yalnız `127.0.0.1` üzerinde dinleyen SSH tünelinden geçti. `5901` ev ağına açılmadı. [RC1 şablonunda](DEPLOY.md) dinleme yalnız geri döngü adresindedir.

`ssh mi9` içindeki `mi9`, bilgisayarın OpenSSH ayarlarında adres, port, kullanıcı ve anahtar yolunu saklayan takma addır. FinalShell’de ayrıca aynı adlı oturum açılabilir. Günlük Wi-Fi bağlantısı USB veya kablosuz ADB gerektirmez. IP değişirse adresi güncelleyin. İlk bağlantıda ve parmak izi değiştiğinde telefondan bağımsız olarak doğrulayın.

### GPU gerçekten çiziyor mu?

İlk erişim izninden sonra Xtigervnc otomatik render düğümü seçiyor ve port uzun süre dinlemeye başlamıyordu. Sanal ekranı uygulama çiziminden ayırdık.

| Aşama | Yöntem | Kanıt |
| --- | --- | --- |
| Sanal ekran | Xtigervnc için `-rendernode ""` ve yazılım tabanlı gösterim | `5901` dinlemede, AVNC ve bilgisayarda masaüstü görünüyor |
| Uygulama | KGSL destekli Mesa, OpenGL’i Zink ile Vulkan’a çeviriyor, Turnip ile Adreno 640’a erişiyor | `Accelerated: yes`, `Turnip Adreno (TM) 640` ve sürecin açık `/dev/kgsl-3d0` tanıtıcısı |
| Piksel kontrolü | Aynı masaüstünde farklı renklerle iki kare üçgen çizimi | `glReadPixels` ve X11 `XGetImage` ile aynı noktadan okunan renkler iki karede de eşleşti |

Düğümün bulunması uygulamanın onu kullandığını kanıtlamaz. Üçgen yazılımla da çizilmiş olabilir. Bu yüzden hem işleyiciye hem pencere çıktısına baktık. Yeniden başlatma sonrasında gerçek XFCE ortamında iki kare yine geçti. **Doğrulama OpenGL uygulama çizimiyle sınırlıdır.** VNC donanım kodlaması, tarayıcı video çözme ve tüm uygulamaların uyumu henüz sınanmadı.

## 9. Günlük kullanımda karşılaşılanlar

`hardinfo` ve `fastfetch` için toplam 27,5 MB dakikalarca indirilemeyince aynı ARM64 paketi ve aynı telefonla aynaları karşılaştırdık. Tsinghua ve Alibaba doğru dosyayı verdi. O sırada Tsinghua’nın normal güncelleme dizini resmî kaynağa daha yakındı. Ana paketler ve normal güncellemeler için Tsinghua HTTPS, güvenlik için resmî Debian HTTPS seçildi. Güvenlik dizini yaklaşık dört saat gerideydi. [Tsinghua’nın eşitleme uyarısını (Çince)](https://mirrors.tuna.tsinghua.edu.cn/help/debian/) da dikkate aldık.

Bu rootfs kurulumdan sonra paket önbelleğini temizliyordu. İndirme aşamasında olduğumuzu doğruladık, aktarım kesilip kilit kalkınca yalnız yarım kalan dosyayı temizledik. Dizin yenilemesinde hazır paketleri silecek işlem geçici olarak atlandı. 20 tam paketin değişmediğini doğrulayıp kalan 20,7 MB’ı aldık. APT bu aktarımı yaklaşık iki saniye olarak kaydetti. Açma ve yapılandırma birkaç on saniye daha sürdü. Hız o andaki ağa özgüdür.

Debian 13’te `hardinfo` geçiş paketidir. Çalıştırılabilir dosya `hardinfo2`, Çince menüdeki karşılığı `硬件信息` (Donanım Bilgisi) olur. `fastfetch` sekiz çekirdekli SM8150’yi ve özel çekirdeği gösterdi. Araçların görebildikleri ortak çekirdek ve kapsayıcı izinlerine bağlıdır.

<a id="verification"></a>

## 10. Deneyde doğrulananlar

| Kontrol | Durum | Kapsam |
| --- | --- | --- |
| Birlikte çalışma | Denendi | MIUI ana ekranı ve kilit açma, Magisk ve SELinux Enforcing |
| Modüller | Denendi | 34 modül ve 4 dizin doğrulandı, telefonda 29 etkin modül vardı. Ses kartı ve servisi mevcut, tüm yollar denenmedi. |
| Erişim | Denendi | AVNC, bilgisayar VNC tüneli, Wi-Fi SSH, yedek USB SSH ve Wi-Fi SFTP |
| Masaüstü ve GPU | Denendi | Çince başlık, 1280 × 720 masaüstü, OpenGL ve iki kare piksel okuma |
| Servis ve yeniden başlatma | Denendi | Java, Docker görevleri ve köprü, bir normal cihaz açılışından sonra otomatik kapsayıcı ve servisler |
| Hücresel bağlantı | Sonraki kullanıcı bildirimi | İlk denemede SIM yoktu. Sonra SIM, arama ve mobil verinin çalıştığı bildirildi. Ayrı ölçüm yok. |
| Uzun kullanım | Kullanıcı bildirimi | Isı, güç ve günlük kararlılık normal bildirildi. Ölçüm eğrileri, standart süre veya OTA kurtarma denemesi yok. |
| Eşdeğer koruma ve kurtarma | Kanıtlanmadı | Üretici imzası, RTIC ölçümleri, tam CTS/VTS ve fiziksel geri yükleme yok. |

Droidspaces 7.6.0 açılırken Android arka plan süreç sınırını değiştirebilir, derin ve hafif boşta kalma kiplerini etkileyebilir. Testten sonra önceki ayarlar geri getirildi. Bir sonraki açılışta tekrar değişebilir. Android ile varsayılan ayrıcalıklı kapsayıcı aynı çekirdeği kullanır. SELinux Enforcing olsa da güvenilmeyen işleri yalıtmak için bu düzene güvenmeyin.

**Yeni bir uyarlama için** stok sistemin neleri eksik bıraktığını, Android’in hangi sürücüyü ne zaman istediğini ve gerçek iş yükünün başarı ölçütünü kaydedin. Bu üç bilgi çekirdeği mi, kullanıcı alanını mı değiştirmeniz gerektiğini veya durabileceğinizi gösterir.

## İlgili belgeler

| Amaç | Kılavuz |
| --- | --- |
| Çekirdek seçeneklerini ve sürücü birimini karşılaştırma | [Çekirdek ve derleme notları](KERNEL.md) |
| Debian, masaüstü, SSH, VNC ve GPU | [Debian kullanım notları](DEBIAN.md) |
| Başka telefona uyarlama veya karşılaştırılabilir rapor | [Aşamalı denetim ve sorun giderme](CHECKLIST.md) |

Başarılı ve başarısız sonuçlar değerlidir. Kod adı, yazılım sürümü, çekirdek dalı, Droidspaces ve systemd sürümleriyle son başarılı denetimi belirtin. Tam açılış imajları, kalibrasyon dosyaları, hesaplar, anahtarlar, ağ adresleri veya ham günlükleri paylaşmayın.

---

Sonraki · [Çekirdek yapılandırması ve derleme notları](KERNEL.md)

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
