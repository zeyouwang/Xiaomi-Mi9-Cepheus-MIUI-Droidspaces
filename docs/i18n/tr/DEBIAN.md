# Debian kullanım notları

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

Android’in kararlı açıldığı ve Droidspaces zorunlu denetimlerinin geçtiği varsayılıyor. Her bölümü ayrı kullanabilirsiniz. **Önce komutun nerede çalıştığını kontrol edin.** `mi9` örnek addır. `PHONE_LAN_IP`, `DEBIAN_NAT_IP`, `LINUX_USER` gibi alanları kendi değerlerinizle değiştirin.

## 1. İlk açılışı basit tutma

**Android’de Droidspaces uygulamasında** [resmî kurulum adımlarını](https://www.droidspaces.org/docs/installation-android.html) izleyin. Root iznini ve arka plan bileşenini kontrol edip istenen yeniden başlatmayı tamamlayın. Cihaz mimarisine uyan tek bir rootfs oluşturun. Burada tek Debian 13 ARM64 içinde XFCE ve TigerVNC, telefonda AVNC kullandık.

| Seçenek | Bu cihazda | Neden |
| --- | --- | --- |
| Kapsayıcı ve ana makine adı | İkisi de `mi9` | Servis ve bağlantıları kolay tanımak |
| Ağ | NAT, adres sonradan sabitlendi | Gelen bağlantılardan önce DNS ve dış erişimi sınamak |
| Depolama | Dâhilî alanda 8 GiB seyrek ext4 imajı | Sınırla gerçek kullanımı ayırıp Docker için yer bırakmak |
| Çalışma kipi | Varsayılan ayrıcalıklı kapsayıcı, SELinux Enforcing | Yalnız güvenilir programlar. Ayrıcalıksız tam kurulum sınanmadı. |
| Android depolama ve genel donanım | İkisi de kapalı | Grafik aşamasında yalnız GPU’ya izin verildi. |
| Kaynak hiyerarşisi | Burada cgroup v1 | Ana sistem ve systemd sürümüne göre karar verin. |
| Otomatik başlatma | Kararlı çalışana kadar kapalı | Önce tekrarlanabilir başlatmayı, durdurmayı ve yeniden girmeyi sınamak |

Aşağıdakiler **7.6.0 yapılandırmasından alıntıdır**. `container.config` dosyasının tamamını bununla değiştirmeyin. Uygulamayı veya aynı sürümün CLI aracını kullanın ve uygulamanın oluşturduğu yolları, adresleri, diğer alanları koruyun. Farklı rootfs imajlarında kurulu yazılımlar değişebilir.

```ini
net_mode=nat
use_sparse_image=1
sparse_image_size_gb=8
force_cgroupv1=1
enable_android_storage=0
enable_hw_access=0
selinux_permissive=0
```

v1 cpu, cpuset, memory ve freezer denetleyicilerinin kullanılabildiğini doğruladıktan sonra `env_file` alanını ortam dosyasına yönelttik. Bu dosyada ayrı satırda `SYSTEMD_CGROUP_ENABLE_LEGACY_FORCE=1` bulunur. Ayarları ve işinizi kaydedip kapsayıcıyı yeniden başlatın. Bu düzen systemd 257 ile çalıştı. [systemd 258 sürüm notlarında](https://github.com/systemd/systemd/releases/tag/v258) eski hiyerarşi desteğinin kaldırıldığı açıklanır.

**Debian terminalinde** şu salt okunur kontrolleri yapın. Android kabuğunda PID 1 Android init olacaktır.

```sh
cat /etc/os-release
dpkg --print-architecture
ps -p 1 -o comm=
systemd --version | head -n 1
systemctl is-system-running
systemctl --failed --no-pager
cat /proc/1/cgroup
findmnt -t cgroup,cgroup2
df -h /
ip -4 -br addr show dev eth0
ip -4 route show default
getent hosts deb.debian.org
```

Bizde `arm64`, `systemd`, `running` ve 0 başarısız birim görüldü. `eth0` üzerindeki kapsayıcı adresiyle Docker’ın sonradan oluşturacağı `docker0` adresini ayırın. SSH veya VNC sorunu olursa önce ağ adresinin alındığını denetleyin.

## 2. Ağa uygun paket depolarını seçme

**Debian root terminalinde** `/etc/apt/sources.list` ve `/etc/apt/sources.list.d/` altındaki etkin dosyaları inceleyin. Bu ortam deb822 biçiminde `debian.sources` kullanıyordu. Alanları [Debian sources.list kılavuzu](https://manpages.debian.org/trixie/apt/sources.list.5.en.html) açıklar.

1. Dağıtım sürümü, mimari ve imza anahtarı dosyasını doğrulayın. Orijinalleri depo yapılandırma dizininin dışında yedekleyin. Bileşenleri, `Signed-By` alanını ve güvenlik güncellemelerini koruyun.
2. **Aynı sürüm, mimari ve dosya** ile karşılaştırın. Aktarım süresine ve `InRelease` tarihine bakın. İmza ve özetleri APT doğrulasın. Yalnız ping sonucuna göre seçmeyin.
3. Bu ağda ana depo ve `trixie-updates` için [Tsinghua Debian aynası (Çince)](https://mirrors.tuna.tsinghua.edu.cn/help/debian/), güvenlik için resmî Debian seçildi. Bölge ve operatörünüze göre ölçüm yapın.
4. Diğer kurulumlar bittikten sonra dizinleri yenileyip aday sürümün kaynağını inceleyin. Bu örnek sürüm yükseltmez.

```sh
apt-get -o APT::Update::Error-Mode=any update
apt-cache policy hardinfo2 fastfetch
apt-get --simulate install hardinfo fastfetch
```

Bu adres çiftleri yalnız Debian 13 içindir. Dağıtım sürümlerini karıştırmayın.

| Suites | URIs |
| --- | --- |
| `trixie trixie-updates` | `https://mirrors.tuna.tsinghua.edu.cn/debian` |
| `trixie-security` | `https://deb.debian.org/debian-security` |

İlk indirmede dpkg’nin henüz açmaya başlamadığını kontrol ettik. Yetkiyle aktarımı durdurduk, kilidin kalkmasını bekledik ve yalnız yarım dosyayı temizledik. 20 tam paket korunmuştu. Bu rootfs’te `docker-clean` güncelleme sırasında önbelleği siliyordu. Yalnız o dizin yenilemesinde devre dışı bırakıldı. Sonrasında normal temizlik davranışı korundu. **APT kilitlerini elle silmeyin ve dpkg yapılandırması sırasında gücü kesmeyin.**

## 3. Önce arka plan servislerini sınama

**Debian terminalinde** mevcut komutları ve paket sürümlerini kontrol edin. Özellikle özel grafik sürücülü rootfs’lerde Mesa ve masaüstü bağımlılıklarını kurulumdan önce değerlendirin.

| Amaç | Paket veya komut | Asgari kontrol |
| --- | --- | --- |
| SSH | `openssh-server` | Normal kullanıcı kendi anahtarıyla UTF-8 terminaline girebiliyor. |
| Grafik | `xfce4-session`, `tigervnc-standalone-server`, `fonts-wqy-microhei` | Masaüstü ve Çince başlıklar görünüyor, giriş çalışıyor. |
| Java | `openjdk-21-jre-headless` | Gerçek uygulama birden fazla isteğe yanıt veriyor. |
| Docker | `docker.io` | ARM64 görevi, kalıcı birim ve geri döngüye açılan port çalışıyor. |
| Sistem bilgileri | `hardinfo`, `fastfetch` | Menüde `硬件信息` (Donanım Bilgisi), terminalde çekirdek ve CPU görülüyor. |

```sh
java -version
systemctl is-active ssh
systemctl is-active docker
systemctl --failed --no-pager
```

**Debian içinde Docker yönetim izni olan terminalde** şu sorguyu çalıştırın. İmaj indirilmez. Normal kullanıcının sokete erişimi yoksa mevcut yöneticiyle doğrulayın, soket izinlerini herkes için gevşetmeyin.

```sh
docker version
docker info --format '{{.Architecture}} {{.Driver}} {{.CgroupDriver}} {{.CgroupVersion}}'
```

Sonuç `aarch64 overlay2 cgroupfs 1` oldu. Kayıt deposuna erişim ile görev çalıştırmayı ayırmak için doğrulanmış statik ARM64 BusyBox ile yerel geçici imaj kurduk. İlk görev adlandırılmış birime işaret yazdı, ikincisi geri okudu. Ardından ağ köprüsünde geçici HTTP servisini yalnız Debian geri döngü portuna eşledik. Denemeden sonra sadece oluşturduğumuz kaynakları temizledik. [Docker çalıştırma seçeneklerine](https://docs.docker.com/engine/containers/run/) bakın.

Java servisi de yalnız geri döngü adresinde dinledi. İstemci mimariyi, Java ana sürümünü ve istek sırasını kontrol etti. Böylece ilk yanıttan sonra çökme veya yeniden başlama fark edilebildi.

## 4. Üç adresi ayırıp aynı masaüstüne erişme

Burada geliştirme cihazı anlatılıyor. Dağıtılan şablonun geri döngü dinleyicisi ile bilgisayardaki `15901` portu için [RC1 dağıtım kılavuzunu](DEPLOY.md) izleyin.

| Adres | Nereden erişilir? | Kullanım |
| --- | --- | --- |
| `PHONE_LAN_IP` | Telefona erişen ev ağı cihazları | Bilgisayardan telefonun yönlendirdiği SSH portuna erişim |
| `DEBIAN_NAT_IP` | Android ve kapsayıcı adresine rotası olan süreçler | AVNC hedefi ve SSH sunucusunun VNC yönlendirme hedefi |
| `127.0.0.1` | Geçerli aygıt veya ağ ad alanı | Bilgisayardaki VNC istemcisinden yerel SSH tüneline giriş |

**Droidspaces ve Debian yönetici terminalinde** kapsayıcının NAT adresini sabitleyip `port_forwards=2222:22/tcp` ayarladık. Yalnız güvenilir yerel ağa ve gerekli telefon bağlantılarına izin verin. Debian’da normal kullanıcı oluşturun ve açık anahtarınızı o kullanıcının `authorized_keys` dosyasına ekleyin. Kimlik doğrulamayı sınırlamadan önce yeni oturumu deneyin. Telefonda yönetim terminalini açık tutun. Bu örnekte uzaktan root girişi kapalıydı.

**Bilgisayarda** [Windows OpenSSH anahtar kılavuzuyla](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_keymanagement) ayrı anahtar üretin. Ev dizinindeki `.ssh/config` dosyasında ad çakışması olmadığını kontrol edip ayrı sunucu bölümü ekleyin. `mi9_ed25519` örnek özel anahtar adıdır. Özel anahtarı istemcide tutun ve sunucuya yalnız açık anahtarı kaydedin.

```sshconfig
Host mi9
    HostName PHONE_LAN_IP
    Port 2222
    User LINUX_USER
    IdentityFile ~/.ssh/mi9_ed25519
    IdentitiesOnly yes
    ServerAliveInterval 30
```

İlk bağlantıda gösterilen parmak izini telefonda aynı algoritmayla bağımsız okuduğunuz değerle karşılaştırın. Ed25519 için Debian yönetici terminalinde `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` kullanabilirsiniz. Parmak izi değişirse adresi, yeniden kurulum geçmişini ve sunucu kimliğini kontrol edin.

```sh
ssh mi9
```

FinalShell’de yeni SSH oturumuna telefonun adresini, yönlendirme portunu ve Debian normal kullanıcı adını girin. Açık anahtarla doğrulamayı seçip istemci anahtarınızı özel anahtar alanına alın. FinalShell oturum adları ve OpenSSH takma adları ayrıdır. [FinalShell ekran örneği (Çince)](https://docs.dmit.io/zh/guide/instance/connect/finalshell)

### Önce VNC dinleyicisini doğrulama

**Debian terminalinde** normal kullanıcıyla XFCE ve TigerVNC `:1` ekranı için açıkça `5901` portunu belirledik. Servis yalnız iç adreste dinler. Kaynaklar telefonun ağ geçidi ve yerel geri döngü yolu ile sınırlandırıldı. Ayrı VNC doğrulaması kullanıldı. Bu portu yönlendiricide açmayın.

```sh
ss -ltn | grep -E ':(22|5901)[[:space:]]'
pgrep -x Xtigervnc
pgrep -x xfce4-session
pgrep -x xfwm4
```

- **Telefonda** AVNC hedefi `DEBIAN_NAT_IP`, port `5901` olur. Masaüstü ile Debian kullanıcısının parolalarını ayrı tutun.
- **Bilgisayarda** SSH sunucusunun belirtilen kapsayıcı adresindeki `5901` hedefine yerel yönlendirmeye izin verdiğini kontrol edin. `DEBIAN_NAT_IP` değerini değiştirin, ayrı terminalde aşağıdaki tüneli açık tutun. VNC istemcisinden `127.0.0.1` üzerindeki varsayılan 5900 portuna bağlanın. Hedef bağlantıyı SSH sunucusu kurar. VNC yalnız iç adreste dinliyorsa hedef olarak kapsayıcının geri döngü adresini kullanamazsınız.

```sh
ssh -N -T -o ExitOnForwardFailure=yes -L 127.0.0.1:5900:DEBIAN_NAT_IP:5901 mi9
```

Görüntüleyiciyi kapatmak, SSH tünelini durdurmak, XFCE’den çıkmak ve Debian’ı durdurmak ayrı işlemlerdir. İşinizi açık bırakmak için yalnız görüntüleyiciyi ayırın. XFCE oturumunu bitirmek grafik uygulamalarını kapatır. Ayrı systemd servisleri çalışabilir.

## 5. Çince karakterler kare görünüyorsa

**XFCE içindeki normal kullanıcı terminalinde** yerel ayarı, yazı tipini ve hangi sürecin hangi metni çizdiğini kontrol edin. Süreçler yazı tipi kurulmadan önce veya sonra başlamış olabilir.

```sh
locale
fc-list :lang=zh family | head
fc-match 'sans-serif:lang=zh-cn'
fc-match 'monospace:lang=zh-cn'
xfconf-query -c xsettings -p /Gtk/FontName
xfconf-query -c xfwm4 -p /general/title_font
```

Bu cihazda `zh_CN.UTF-8`, WenQuanYi Micro Hei 10, tek aralıklı Micro Hei 10 ve kalın Micro Hei 9 başlık kullanıldı. Yazı tipi eşleşiyorsa önce uygulamayı, ardından ilgili masaüstü bileşenini yeniden açın. Gerekirse işi kaydedip XFCE’ye yeniden girin. Aynı sözcüğü başlık, içerik ve terminalde kontrol edin. Çince giriş yöntemi ayrıca ayarlanır.

## 6. Sanal ekran ile uygulama hızlandırmasını ayrı denetleme

**Droidspaces ayarlarında, Debian servislerinde ve masaüstü terminalinde** `enable_gpu_mode=1` kullanıp `enable_hw_access=0` bıraktık. Masaüstü kullanıcısının GPU düğümüne erişen grupta olduğunu doğrulayın. Grup değişikliğinden sonra tekrar oturum açın. Aygıtı herkese yazılabilir yapmayın. [Droidspaces ekran ve GPU kılavuzuna](https://www.droidspaces.org/docs/graphics-and-audio.html) bakın.

**Önce sanal ekranı çalıştırın.** Yalnız Xtigervnc için `LIBGL_ALWAYS_SOFTWARE=1` ve `GALLIUM_DRIVER=llvmpipe` ile `-rendernode ""` kullanıldı. [Bu TigerVNC sürümünde](https://manpages.debian.org/trixie/tigervnc-standalone-server/Xtigervnc.1.en.html) boş yol DRI3 düğümünün otomatik seçimini kapatır. Diğer kimlik doğrulama, dinleme ve oturum parametrelerini koruyun.

**İkinci aşamada normal kullanıcıyla grafik bileşenlerini inceleyin.** Bu rootfs KGSL destekli Mesa içeriyor. Paketlerde kayıtlı sürüm fiilen yüklenen sürücüden farklı olabilir. Mesa değişikliği öncesinde `apt-mark showhold`, ICD dosyaları, aygıt izinleri ve işleyiciyi kontrol edin.

```sh
id
ls -l /dev/kgsl-3d0
ls /usr/share/vulkan/icd.d/
apt-mark showhold
glxinfo -B
```

**Üçüncü aşamada yalnız geçerli terminalin alt süreçlerinde deneyin.** Örnekteki Vulkan ICD dosyası yoksa sürücünün derleme özellikleri ve kurulum yoluna bakın. Ortam değişkeni eksik KGSL desteğini kurmaz.

```sh
(
    unset LIBGL_ALWAYS_SOFTWARE
    export MESA_LOADER_DRIVER_OVERRIDE=zink
    export GALLIUM_DRIVER=zink
    export LIBGL_KOPPER_DRI2=true
    export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/freedreno_icd.aarch64.json
    export MESA_VK_WSI_DEBUG=sw
    glxinfo -B
)
```

[Mesa Zink](https://docs.mesa3d.org/drivers/zink.html) OpenGL’i Vulkan’a eşler. [Turnip](https://docs.mesa3d.org/drivers/freedreno.html) Adreno’da Vulkan çizimini yapar. Paylaşımlı bellekle sunum ve GPU çizimi birlikte çalışabilir. Bu ayarlar `Mesa 27.0.0-devel` bildiren sürücüde denendi. Diğer sürümlerde aynı parametreler çalışmayabilir.

**Son aşamada yazılımla çizimi ve boş görüntüyü dışlayın.** XFCE başlamadan zaman sınırlı işleyici denetimi yaptık. Başarısızsa masaüstünün açılabilmesi için yazılım çizimini koruduk. Yalnız başarı durumunda XFCE ve yeni uygulamalar değişkenleri devraldı. Telefon yeniden başladıktan sonra normal kullanıcı oturumunda şu RGB değerleri ölçüldü.

| Kare | OpenGL geri okuma | X11 pencere okuması | Arka plan |
| --- | --- | --- | --- |
| 1 | (55, 209, 166) | (55, 209, 166) | (20, 37, 57) |
| 2 | (243, 157, 59) | (243, 157, 59) | (20, 37, 57) |

Küçük pencerede farklı renklerle sırayla iki üçgen çizin. Her çizimden sonra üçgenin içini ve arka planı örnekleyin. `glReadPixels` ile pencere sisteminin değerlerini karşılaştırın. İşleyici, `Accelerated` durumu ve süreçteki KGSL tanıtıcısını kaydedin. Doğrudan Vulkan sorgusu da Turnip Adreno 640 gösterdi. Video kodlama, ağ üzerinden görüntü kalitesi ve VNC kare hızı ayrı değerlendirilmelidir.

## 7. Otomatik başlatmayı en son açma

`run_at_boot=1` telefon açıldığında kapsayıcıyı başlatır. İçeride SSH, Docker ve masaüstü ayrı ayarlanır. Masaüstü normal kullanıcıyla kendi çalışma dizini ve X yetki dosyasına sahip servis olarak çalıştı. `eth0` beklenen IPv4 adresi ve varsayılan rotayı alana kadar yaklaşık 45 saniye beklendi. Deneme sayısı sınırlıydı. `mi9-desktop` bizim servis adımızdır. Temiz resmî kurulumda kendiliğinden oluşmaz.

Son denetimde kapsayıcıyı normal durdurup telefonu normal yeniden başlattık. Açılış kimliğinin değiştiğini, Droidspaces’in otomatik başlatmayı bildirdiğini, kapsayıcıyı elle açmadan bilgisayardan SSH erişimini, servisleri, VNC ve GPU’yu kontrol ettik. İlk kilit açıldıktan sonraki kullanılabilirlik doğrulandı. Kilidi ilk kez açmadan gözetimsiz çalışma sınanmadı.

---

Sonraki · [Aşamalı kabul ve sorun giderme listesi](CHECKLIST.md)

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
