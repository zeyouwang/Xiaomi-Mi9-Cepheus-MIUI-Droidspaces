# Kendi cihazınız için dağıtım hazırlığı

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

Önyükleme dosyası hazırlama ile Debian yapılandırması bağımsızdır. Debian zaten çalışıyorsa 2. bölüme geçin. `LINUX_USER`, `PHONE_LAN_IP` ve örnek yolları kendi değerlerinizle değiştirin. Araçlar telefona bağlanmaz, bölüm değiştirmez ve sizin adınıza root izni vermez.

## 1. Linux derleme bilgisayarında önyükleme dosyalarını hazırlama

Telefonun Xiaomi Mi 9 `cepheus` ve Çin MIUI `V12.5.6.0.RFACNXM` olduğunu doğrulayın. Geliştirme cihazında önyükleyici kilidi açık ve Magisk 31.1 kuruluydu. Başka sistemleri, başlıkları, sürümleri ve değiştirilmiş ramdisk’leri ayrı sınayın. Verilerinizi yedekleyin. Aynı sürümün stok boot imajını ve şu anda açılan Magisk boot imajını koruyun. USB üzerinden çalışır bir kurtarma yolu hazırlayın. Yedekleri kaynak dizininin ve paylaşılan eklerin dışında tutun.

Önce [kaynak derlemesini](SOURCE.md) tamamlayın. Şu komutlar yalnızca yerel dosya üretir. Son parametre paket dışında henüz var olmayan özel bir dizin olmalıdır.

```bash
python3 -I tests/boot.py "$OUT/dist"
python3 -I deploy/prepare-boot.py "$OUT/dist" "$HOME/private/own-magisk.img" "$HOME/private/cepheus-trial"
```

Betik çekirdek özetini, v1 başlığını, 4096 baytlık sayfaları, sistem sürümü alanlarını, açılış parametrelerini ve Magisk initramfs düzenini denetler. Şablonun ramdisk ve komut satırını korur. Yeni çekirdekte bir kez geçen `skip_initramfs` adını `want_initramfs` yapar, başlık kimliğini yeniden hesaplayıp `trial.img` üretir. Şablon denetimi cihaz kimliğini veya ramdisk kaynağına güvenilebileceğini kanıtlamaz. Reddedilirse yazılımı ve şablonu yeniden inceleyin.

Yalnız bölüm biçimini araştırmak için yeni çıktı dizini ve `--with-footer` kullanın. Ek olarak 128 MiB `boot-unsigned.img` oluşur. Cihaz yazılımının özellik sırası korunur. Birlikte gelen AOSP aracı SHA-256 alt bilgisini yazıp geri okur. Algoritma NONE’dır, üretici imzası yoktur. Doğrulama yalnız iç tutarlılığı gösterir. Her iki dosya da kişisel bilgiler taşıyabilir. Kaynaklarla dağıtmayın.

**Durmanız gereken durumlar** — Kurtarma yolu net değilse, model ve sürüm uymuyorsa, ilk yedek yoksa veya çalışan sürüm doğrulanmadıysa bölüm işlemine geçmeyin. Pakette otomatik yazma, vbmeta değişikliği ya da dtbo yazma komutu yoktur. Açılıştan sonra Android terminalinde `uname -r` ile `4.14.190-perf-mi9ds` değerini doğrulayın. Ardından `cat /proc/modules`, `cat /proc/mounts`, `getenforce`, açılış uyarıları ve sürücü kayıtlarını inceleyin. MIUI ana ekranı çekirdeğin değiştiğini tek başına göstermez. Parmak izi, parlaklık, arama, mobil veri, Wi-Fi, Bluetooth, kayıt ve oynatma, şarj ve beklemeyi ayrı kaydedin. Denenmeyen maddeleri belirtin.

## 2. Droidspaces içinde Debian yapılandırması

Android’de Droidspaces’in arka plan bileşeni yetkilendirmesini ve kontrollerini tamamlayın. Örnek ortamda 7.6.0, tek Debian 13 ARM64, systemd, NAT ve ayrı imaj kullanıldı. Otomatik başlatmadan önce telefonun ve kapsayıcının açılışını, DNS’i ve paket depolarını kontrol edin. Uygulamada TCP 2222’yi kapsayıcının 22 numaralı portuna yönlendirin, yalnız güvenilir kaynaklara izin verin. 5901’i dışa açmayın. GPU için `enable_gpu_mode` etkin, genel donanım erişimi kapalı kalsın. Mesa’nın KGSL desteği gerekir. Standart dağıtım paketi bunu sağlamayabilir.

Debian yönetici terminalinde normal bir kullanıcı ve SSH servisi bulunduğunu doğrulayın. Mevcut Mesa paketlerine ve sürümü sabitlenmiş paketlere bakın. Kurulum planını gözden geçirip yalnız eksik olanları kurun. Aşağıdakiler temiz ortam örneğidir.

```bash
dpkg --print-architecture
systemctl is-system-running
apt-mark showhold
apt update
apt install openssh-server xfce4 dbus-x11 tigervnc-standalone-server tigervnc-tools xauth x11-utils x11-xserver-utils fonts-noto-cjk fontconfig mesa-utils python3 iproute2
fc-cache -f
```

Debian’da normal kullanıcıyla ayrı bir VNC parolası oluşturun. SSH veya sistem parolasını tekrar kullanmayın.

```bash
umask 077
mkdir -p "$HOME/.config/mi9-vnc"
tigervncpasswd "$HOME/.config/mi9-vnc/passwd"
```

`deploy/debian` dizinini kapsayıcıda yöneticinin kontrolündeki bir yere koyun. İçeriği inceledikten sonra kapsayıcının root kullanıcısıyla çalıştırın. Yükleyici Droidspaces NAT, ARM64, systemd ve normal kullanıcı bekler. Aynı adlı dosya varsa çıkar. Mevcut masaüstüyle farkları karşılaştırın ve çalışan kurulumu tekrar kurmayın.

```bash
cd deploy/debian
bash install.sh LINUX_USER
systemctl cat mi9-desktop.service
systemctl start mi9-desktop.service
sh check.sh
```

Masaüstü çalışınca kapsayıcı yöneticisi `systemctl enable mi9-desktop.service` ile etkinleştirebilir. Android açıldığında kapsayıcıyı başlatma görevini Droidspaces yönetir. Devre dışı bırakmak için `systemctl disable --now mi9-desktop.service`, sorun incelemek için `journalctl -u mi9-desktop.service -b` kullanın. Yazı tipi değişiminden sonra başlıklar kare görünüyorsa işinizi kaydedip XFCE oturumunu yeniden açın.

## 3. Bilgisayardan SSH bağlantısı

Bilgisayarda kullanılmamış bir ad seçip bu cihaza özel anahtar üretin.

```bash
ssh-keygen -t ed25519 -f ~/.ssh/mi9_lab_ed25519
```

Yalnızca `.pub` dosyasındaki tek satırı kapsayıcıdaki normal kullanıcının `~/.ssh/authorized_keys` dosyasına ekleyin. Dizin ve dosyanın sahibi bu kullanıcı, izinler sırasıyla 700 ve 600 olmalıdır. SSH’yi başlatmadan önce `sshd -t`, sunucu anahtarı parmak izi, izin verilen kullanıcılar ve doğrulama yöntemlerini kontrol edin. Bağlantıda parmak izini karşılaştırın. sshd, `127.0.0.1:5901` hedefine yerel yönlendirmeye izin vermelidir. Paket mevcut kimlik doğrulama ilkenizi değiştirmez.

`deploy/ssh-config.example` dosyasını bilgisayardaki ev dizinine kopyalayın. Sunucu ve kullanıcı alanlarını değiştirip `~/.ssh/config` ile birleştirin. `ssh mi9-lab` bağlantısını açık tutun. Bilgisayardaki VNC istemcisinde `127.0.0.1` ve `15901` kullanın. Xshell için telefonun yerel adresini, 2222 portunu, normal kullanıcıyı ve özel anahtarınızı girip aynı yerel yönlendirmeyi ekleyin. Dağıtılan şablon yalnız kapsayıcının geri döngü adresinde dinler. Telefondaki AVNC için de yerel tünel gerekir. İlk projedeki doğrudan kapsayıcı adresi bağlantısı bu pakete eklenmedi.

Normal kullanıcı olarak `mi9-gpu` ile işleyiciyi, `mi9-gpu-check` ile kısa gölgelendirici ve piksel geri okuma testini çalıştırın. Donanım hızlandırmasını doğrulamak için KGSL erişimi, ilgili Mesa desteği ve Adreno 640 işleyicisi birlikte görülmelidir. Yazılım karşılaştırması için `mi9-software glxinfo -B` kullanın. VNC sunucusu her zaman yazılımla görüntü verir. Algılama başarısız olursa uygulamalar yazılıma döner. GPU düğümünü herkese yazılabilir yapmayın.

---

Sonraki · [Sürüm paketleri ve karşılık gelen kaynaklar](TOOLS.md)

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
