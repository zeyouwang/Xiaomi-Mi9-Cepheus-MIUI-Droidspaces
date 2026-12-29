# Çekirdek yapılandırması ve derleme notları

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

Bu notlar, `cepheus` üzerinde etkili olan farkları ve başka cihazlarda yapılabilecek karşılaştırmaları gösterir. Dört gerçek yapılandırmadan çıkarılan tabloları **doğrudan defconfig parçası olarak kullanmayın**. Bir seçenek diğer ayarları, yapıların bellek düzenini, modül sürümlerini ve Android uyumluluk denetimlerini etkileyebilir.

## Dört aşamada 59 seçenek

| Sütun | Kaynak |
| --- | --- |
| Stok | MIUI `V12.5.6.0.RFACNXM` içindeki `/proc/config.gz`. Aynı stok boot imajındaki gömülü yapılandırmayla eşleşti. |
| İlk derleme | `cepheus_defconfig` için Kconfig çözümlemesinden sonraki ilk gerçek ayar. Yalnız bilgisayarda derlendi. |
| Deneme 1 | İlk geçici telefon açılışındaki yapılandırma. İlk adayın `.config` dosyasıyla birebir aynı. |
| Deneme 2 | İkinci geçici açılış sonrası son derlemenin `.config` dosyasıyla birebir aynı. Kalıcı kurulumdan sonra da kimlik doğrulandı. |

`y` yerleşik, `m` modül, `n` açıkça devre dışı ve `—` metinde bulunmuyor anlamına gelir. Stok yapılandırmada `QCA_CLD_WLAN` yoktu fakat telefon `wlan` yükledi. Boşlukları destek eksikliği saymadan önce haricî derlemeleri inceleyin. `SYSVIPC_COMPAT` ile `SYSVIPC_SYSCTL` ikinci denemede bağımlılıkları kalkınca kayboldu.

### Ad alanları ve sistem çağrıları

| Seçenek (`CONFIG_` olmadan) | Stok | İlk derleme | Deneme 1 | Deneme 2 |
| --- | :---: | :---: | :---: | :---: |
| `NAMESPACES` | y | y | y | y |
| `PID_NS` | n | n | y | y |
| `IPC_NS` | — | — | y | y |
| `USER_NS` | n | n | y | y |
| `UTS_NS` | y | y | y | y |
| `NET_NS` | y | y | y | y |
| `POSIX_MQUEUE` | n | n | y | y |
| `SYSVIPC` | n | n | y | n |
| `SYSVIPC_COMPAT` | — | — | y | — |
| `SYSVIPC_SYSCTL` | — | — | y | — |
| `SECCOMP` | y | y | y | y |
| `SECCOMP_FILTER` | y | y | y | y |

### Denetim grupları ve kaynaklar

| Seçenek (`CONFIG_` olmadan) | Stok | İlk derleme | Deneme 1 | Deneme 2 |
| --- | :---: | :---: | :---: | :---: |
| `CGROUPS` | y | y | y | y |
| `CGROUP_PIDS` | n | n | y | y |
| `CGROUP_DEVICE` | n | n | y | y |
| `CGROUP_FREEZER` | y | y | y | y |
| `CGROUP_CPUACCT` | y | y | y | y |
| `CGROUP_NET_PRIO` | n | n | y | y |
| `CGROUP_BPF` | y | y | y | y |
| `CPUSETS` | y | y | y | y |
| `MEMCG` | y | y | y | y |
| `MEMCG_SWAP` | y | y | y | y |
| `CGROUP_SCHED` | y | y | y | y |
| `FAIR_GROUP_SCHED` | y | y | y | y |
| `CFS_BANDWIDTH` | — | — | — | — |
| `SCHED_WALT` | y | y | y | y |

### Depolama ve aygıtlar

| Seçenek (`CONFIG_` olmadan) | Stok | İlk derleme | Deneme 1 | Deneme 2 |
| --- | :---: | :---: | :---: | :---: |
| `BLK_DEV_LOOP` | y | y | y | y |
| `BLK_DEV_DM` | y | y | y | y |
| `DM_VERITY` | y | y | y | y |
| `EXT4_FS` | y | y | y | y |
| `OVERLAY_FS` | y | y | y | y |
| `TMPFS_XATTR` | y | y | y | y |
| `DEVTMPFS` | n | n | n | n |
| `EXFAT_FS` | — | — | m | m |
| `TRUSTY` | y | — | y | y |
| `SECURITY_SELINUX` | y | y | y | y |

### Ağ ve Docker

| Seçenek (`CONFIG_` olmadan) | Stok | İlk derleme | Deneme 1 | Deneme 2 |
| --- | :---: | :---: | :---: | :---: |
| `VETH` | y | y | y | y |
| `BRIDGE` | y | y | y | y |
| `BRIDGE_NETFILTER` | m | y | y | y |
| `NETFILTER_XT_MATCH_ADDRTYPE` | n | n | y | y |
| `NETFILTER_XT_MATCH_CONNTRACK` | y | y | y | y |
| `IP_NF_NAT` | y | y | y | y |
| `IP_NF_TARGET_MASQUERADE` | y | y | y | y |
| `NF_TABLES` | n | n | y | y |
| `IP6_NF_NAT` | n | n | y | y |
| `MACVLAN` | n | n | y | y |
| `VXLAN` | n | n | y | y |
| `TUN` | y | y | y | y |

### Modüller, ekran ve telefondan geri okuma

| Seçenek (`CONFIG_` olmadan) | Stok | İlk derleme | Deneme 1 | Deneme 2 |
| --- | :---: | :---: | :---: | :---: |
| `MODULES` | y | n | y | y |
| `MODVERSIONS` | y | — | y | y |
| `MODULE_UNLOAD` | y | — | y | y |
| `MODULE_FORCE_LOAD` | n | — | n | n |
| `MODULE_FORCE_UNLOAD` | n | — | n | n |
| `MODULE_SIG` | n | — | n | n |
| `QCA_CLD_WLAN` | — | y | m | m |
| `QCOM_KGSL` | y | y | y | y |
| `DRM_MSM` | y | y | y | y |
| `IKCONFIG` | y | y | y | y |
| `IKCONFIG_PROC` | y | y | y | y |

## Birlikte sabit tutulacak girdiler

| Girdi | Bu çalışmadaki seçim | Başka telefonda kontrol |
| --- | --- | --- |
| Çekirdek | [kmou424, miui-r-base](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) `073dc077f092` | Model defconfig’i, panel, kart arayüzleri, DTB/DTBO birleşimleri ve açılış parametreleri |
| Kablosuz | [MiCode WLAN, vayu-r-oss](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) `31ccc834535a` | Platform koşulları, sürüm, aygıt yazılımı istekleri, ayarlar ve telefonun kalibrasyonu |
| Kapsayıcı | [Droidspaces v7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) `863eed3ccdef` | Aynı sürümün CLI aracıyla zorunlu ve isteğe bağlı özellikleri kaydetme |
| Araç zinciri | Ubuntu 22.04, Clang/LLD 14, GNU AArch64 ve ARM çapraz araçları, DTC, libufdt, kmod, e2fsprogs | Bilgisayar bağımlılıkları, derleme kimliği, birleştirme betikleri, yama sırası ve bağımsız derleme |
| Android denetimi | Aynı MIUI paketi ve telefon bildirimleri, Android 11 `android-11.0.0_r48` libvintf | İlk API seviyesi, hedef FCM ile sistem ve vendor/ODM dosyalarının eksiksiz olması |

### Gerçek yapılandırmayı üretme

Bu **yapılandırma çözümleme örneği** hazır Linux derleme ortamı gerektirir. Eski nesneleri karıştırmamak için çekirdek kaynak kökünde yeni çıktı dizini kullanın. Örnek yalnız temel yapılandırmayı üretir. Tam çekirdek için projenin diğer bölümleri de gerekir.

```bash
set -eu
out=$(mktemp -d)
export ARCH=arm64 SUBARCH=arm64
export CROSS_COMPILE=aarch64-linux-gnu-
export CROSS_COMPILE_ARM32=arm-linux-gnueabi-
export CROSS_COMPILE_COMPAT=arm-linux-gnueabi-
export CLANG_TRIPLE=aarch64-linux-gnu-
make O="$out" CC=clang LD=ld.lld HOSTCC=gcc HOSTCXX=g++ PYTHON=python3 cepheus_defconfig
make O="$out" CC=clang LD=ld.lld HOSTCC=gcc HOSTCXX=g++ PYTHON=python3 olddefconfig
printf 'Resolved configuration at %s/.config\n' "$out"
```

Her değişiklik grubundan sonra `olddefconfig` çalıştırıp çıktıyı karşılaştırın. Kaybolan seçenekler için `depends on` ve `select` satırlarını, ardından özelliğin ağaçta gerçekten uygulanmış olup olmadığını inceleyin. İlk sürümde eski DTC, paketleme betikleri ve gömülü yapılandırmanın model seçimi de düzeltildi. İlk ağacı ve aşama farklarını ayrı saklamak her değişikliğin etkisini izlemeyi kolaylaştırır.

### GKI olmayan çekirdekler için iki yama

[Droidspaces yapılandırma kılavuzu](https://www.droidspaces.org/docs/kernel-configuration.html) genel başlangıç noktasıdır. 7.6.0 için iki yamayı inceledik.

- `xt_qtaguid` düzeltmesinin hedefi `net/netfilter/xt_qtaguid.c` seçilen kaynakta yoktu. Uygulanamaz olarak kaydettik. Yama için eksik uygulamayı eklemedik.
- Geleneksel Android cpuset yapısı `noprefix` kullanır. Bir istemci `cpus`, diğeri `cpuset.cpus` arar. İlk dosyaları koruyup her denetleyicide önekli takma adlar sağladık. Oluşturma hatası veya kaldırma sonrası temizliği ekledik. Bağlama, okuma, ayırma ve yeniden oluşturmayı denedik. Bu değişiklik adları eşleştirir, eksik denetleyiciler eklemez.

Son çekirdekte `DEVTMPFS=n` kaldı. Bu sürüm ve aygıt düğümü hazırlama yöntemiyle bilgisayar deneyinde zorunlu denetimler geçti. devtmpfs, yeni bağlama API’leri, kimlik eşlemeli bağlamalar ve CPU kotaları gibi isteğe bağlı özellikler eksikti. Bu seçimi diğer çekirdeklere doğrudan taşımayın. Bütün kaynak sınırlarını denemedik.

## Sürücü birimi neden iki kez bağlama gerektiriyor?

İlk derlemeden sonra modüllerin çekirdeğe gömülmesi yeni bağlama gerektirir. Son çekirdek, modüller ve karşılaştırma için kullanılan sembol tablosu uyumlu kalmalıdır.

1. **Hedef aygıt yazılımını listeleyin.** Dosya adı, iç ad, istek adı ve tetikleyiciyi ayrı tutun. `qca_cld3_wlan.ko` yüklendiğinde `wlan` adını alır. Etkin olmayan isteğe bağlı modülleri de kapsayacak şekilde stok betik ve dizinlerden bağımlılıkları açın.
2. **Tam derleyip sembolleri denetleyin.** Çekirdek ve modül dışa aktarımlarını gerçek ayarlardan üretip her içe aktarımın adını, sağlayıcısını ve sürümünü karşılaştırın. İki turda 12.744’er sembol vardı ama 8.656 sürüm sağlama değeri değişmişti. Yalnız ad, sayı veya çekirdek sürümü bunu göstermez. `modules_prepare` tek başına MODVERSIONS için tam tablo üretmez. [Kbuild modül kılavuzuna](https://docs.kernel.org/kbuild/modules.html) bakın.
3. **Dosya sistemini kurun.** 26 ses modülüyle diğer 8 modülü salt okunur birime koyun. `modules.dep`, `modules.alias`, `modules.softdep`, `modules.load`, dosya izinleri, sahipler ve SELinux etiketlerini doğrulayın. Dizin ve etiket hataları sembol denetiminden önce sorun çıkarabilir.
4. **Gömüp yeniden bağlayın.** Sıkıştırılmış birimi ekledikten sonra dışa aktarımları ve modül dosyalarını karşılaştırın. Arayüz veya içerik farklıysa uyumlu bileşenleri yeniden üretin. Son olarak bağımsız derlemeyle tekrarladık.
5. **Son üründen geriye doğru kontrol edin.** Paketlenmiş imajdan çekirdeği, dört DTB’yi ve ramdisk’i, ardından çekirdekten birimi çıkarın. 8.192 veri bloğu, 65 özet ağacı bloğu, 38 dosya ve 3.243 içe aktarımı doğrulayın. Bu denetim birimin iç tutarlılığını gösterir. Üretici imzası sağlamaz.

Linux’ta kendi `.ko` dosyanız hazırsa `KO` ile modülü, `OUT` ile ilgili çıktı dizinini belirtin. Aşağıdaki işlemler salt okunurdur.

```bash
modinfo -F name "$KO"
modinfo -F vermagic "$KO"
modinfo -F depends "$KO"
modprobe --dump-modversions "$KO" | grep -w module_layout
awk '$2 == "module_layout" {print $1, $2, $3}' "$OUT/Module.symvers"
```

Son iki satır hızlı tarama içindir. Sonuç boşsa `CONFIG_MODVERSIONS` ayarını, araç sürümünü ve dosya kaynağını inceleyin. Tek sembol eşleşse de diğer içe aktarımlar ve modüller arası bağımlılıklar kontrol edilmelidir. [Debian kmod modprobe kılavuzu](https://manpages.debian.org/trixie/kmod/modprobe.8.en.html) bu kipi açıklar.

## İlk isteğe yetişen erken bağlama

Dört temel ağacın her birine başlangıçta kapalı `/firmware/android/fstab/cepheusmods` düğümü eklendi. Önceki özellik ve düğümler korunur. Kendi DTBO’muz bir, stok DTBO ise 20 öğe içerdiği için stok dosyayı koruduk. Birbirinin yerine kullanılamazlar.

- Açılışta platform ve birim üst verileri karşılaştırılır. Salt okunur blok aygıtı veriyi sağlar, modül yüklemez.
- Ayrı salt okunur dm-verity eşlemesi oluşturulur, çakışma yoksa yeni bağlama kaydı sunulur. Eşleme numarası cihaza özgüdür.
- Android erken bağlama kodu `ro,nosuid,nodev,noexec` ile `/vendor/lib/modules` dizinine bağlar. Sıra için [Android 11 fstab koduna](https://android.googlesource.com/platform/system/core/+/refs/heads/android11-release/fs_mgr/fs_mgr_fstab.cpp) ve [Magisk açılış aşamalarına](https://topjohnwu.github.io/Magisk/guides.html) bakın.
- Kayıt mekanizması modülün etkin duruma giriş ve çıkışını izler, yükleme başlatmaz. Beklenen eşleme yoksa yeni kayıt sunulmaz. Deneyde eski modüller bu durumda çakıştı. Ayrı kurtarma yolu hazırlayın.

Son birim sıkıştırılmış olarak yaklaşık 5,17 MiB, açık olarak 32,25 MiB idi. Çekirdek ve eşlemelerin ek maliyeti de vardır. Depolama boyutunu, ARM64 çekirdeğinin bildirdiği yükleme belleğini ve açılış sonrası gerçek belleği ayrı değerlendirin. `boot.img` boyutu yalnız ilkini gösterir.

## Dört benzetim kaydını yorumlama

Son sürümü yeniden açarak aynı stok kaplamayla sıkı kontrolleri tekrarladık. QEMU seri bağlantı zamanları yalnız aynı çalıştırmanın kendi içindeki sıralamayı gösterir.

| Temel ağaç | Bağlama hazır | Stok ses betiği | Zaman farkı | Ses / exFAT dâhil |
| --- | ---: | ---: | ---: | ---: |
| SM8150P v1 | 14.04 s | 29.64 s | 15.60 s | 26 / 27 |
| SM8150 v1 | 14.65 s | 29.94 s | 15.29 s | 26 / 27 |
| SM8150P v2 | 14.21 s | 29.50 s | 15.29 s | 26 / 27 |
| SM8150 v2 | 14.49 s | 30.41 s | 15.92 s | 26 / 27 |

Ayrı bir yükleyici her kart için 67 istekte bulundu ve sonunda 34 ayrı modül etkin oldu. Bu deneme MIUI’nin bütün tetikleyicilerini kullanmadı. Telefonda 29 etkin modül görüldü. Üç sayının ölçtüğü şey farklıdır.

İlk denemelerden birinde ilk okuma kaydı iki kez görüldü. Sıkı denetim başarısız saydı. Kaydı koruyup aynı koşullarda dört grubu yeniden çalıştırdık. İki yükleme sonucuna varmadan önce bağlama sayısını, modül kayıt olaylarını ve süreç çıkış durumlarını birlikte kontrol edin.

## Bağımsız derleme için gerekenler

İlk notlarda incelenmiş yama sırası, sabit araç zinciri, kart uyarlamaları, birim üretme ve denetleme araçları, değiştirilebilir yazılım girdileri, imaj paketleme kuralları ve bağımsız derleme açıklaması yoktu. Yalnız kaynak projeyi indirip tabloya uymak erken bağlama uygulamasını üretmez. Bugünkü malzemeler için [RC1 kaynağına](SOURCE.md) ve [derleme kılavuzuna](BUILD.md) bakın.

Derleyici uyarıları, MIUI’ye özgü bazı zamanlayıcı arayüzleri, ses yükselteci ve ekranın uzun vadeli testleri, eksik RTIC verisi ve gerçek kurtarma denemesi hâlâ takip edilmelidir.

---

Sonraki · [Debian kullanım notları](DEBIAN.md)

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
