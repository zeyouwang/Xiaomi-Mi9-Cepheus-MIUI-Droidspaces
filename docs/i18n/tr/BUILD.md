# Kaynak koddan derleme

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

Ubuntu 22.04 x86_64 üzerinde yerel Linux dosya sistemi önerilir. WSL 2’de NTFS’in büyük-küçük harf, sembolik bağlantı ve izin farklılıklarından kaçınmak için Linux ev dizininde çalışın. Derleme için yaklaşık 12 GiB, isteğe bağlı yama tekrarı için ayrıca 2 GiB ayırın. Sanal diski taşıyan Windows bölümünün boş alanını da kontrol edin.

## Ortam

`configs/ubuntu-packages.txt` doğrulama ortamındaki temel sürümleri kaydeder. Bağımlılıkları yerel yönetici önceden kurmalıdır. Derleme çevrimdışı çalışır.

```bash
sudo apt update
sudo apt install build-essential bc bison flex libssl-dev libelf-dev libncurses-dev python3 python-is-python3 gcc-aarch64-linux-gnu gcc-arm-linux-gnueabi clang-14 lld-14 clang lld llvm make device-tree-compiler libfdt-dev lz4 file patch cpio xz-utils unzip zip zlib1g-dev kmod e2fsprogs git openssl
clang --version
ld.lld --version
```

Paket kökünde normal kullanıcıyla çalışın. Yeni, özel ve güvenilir bir çıktı yolu seçin. Dizin adlarında yalnızca ASCII harf ve rakamlarını ve `_-.` karakterlerini, ayraç olarak eğik çizgi kullanın.

```bash
export OUT="$HOME/cepheus-out"
export JOBS=6
bash scripts/build.sh all
```

Ayrı aşamalar için yeni yolda `bash scripts/build.sh kernel` çalıştırıp aynı `OUT` ile `bash scripts/build.sh finish` çalıştırın. Farklı derlemelerin ara çıktılarını karıştırmayın.

1. Kaynakları kopyalayın, geçici girdileri üretin, `olddefconfig` çalıştırıp yapılandırmayı bayt bayt karşılaştırın. İlk derlemede çekirdek, DTBO, modüller ve `Module.symvers` oluşur. Modül birimi henüz hazır değildir.
2. Ayrı WLAN sürücüsünü ilk sembol tablosuyla derleyin. Çekirdek ağacında başka bir kopya vardır. Birimde `wlan/` sürümü kullanılır. Dosya adı `qca_cld3_wlan.ko`, iç modül adı `wlan` olur.
3. `configs/modules.json` uyarınca hata ayıklama bölümlerini kaldırın, iç adları, vermagic değerlerini, bağımlılıkları ve içe aktarılan sembollerin CRC’lerini denetleyin. 34 sürücüyü ve 4 dizini 32 MiB ext4 imajına koyun. Dosyaları ve SELinux etiketlerini geri okuyup dm-verity ağacını ve sıkıştırılmış verileri oluşturun.
4. Yeniden bağlayın ve birimdeki modülleri bu derlemeyle karşılaştırın. Yapılandırmayı, 4 DTB’nin platform kimliklerini, vendor bağlama parametrelerini ve yeni düğümü kontrol edin. Başlangıçta devre dışı olan düğümü erken sürücü denetimlerden sonra işler. Bağlama yolları ve eşleme düzeni bu yazılıma özgüdür.
5. `$OUT/dist/build.json` ve `$OUT/dist/Image-dtb` dosyalarını inceleyin. İkincisi Android başlığı ve ramdisk içermeyen Xiaomi çekirdek yüküdür. `obj/` altındaki ara dosyaları telefona yazmayın.

ext4 UUID’si ve zaman damgaları her derlemede değişebilir. Bu da özet ağacını ve sıkıştırılmış verileri değiştirir. Burada kaynak ve arayüz uyumu denetlenir. İkili dosyanın birebir tekrarlanması ayrıca sınanmalıdır. Başka derlemenin sıkıştırılmış birimini veya üretilmiş başlığını kullanmayın.

## İsteğe bağlı çevrimdışı yama tekrarı

Doğrudan derleme için dört özgün arşiv gerekmez. Yamaların kaynağını incelemek için `configs/upstream.sha256` içindeki ad ve SHA-256 değerlerine uyan dört arşiv hazırlayın. Çekirdek ve WLAN arşivlerinin üst dizini vardır. AOSP alt ağaçları doğrudan proje kökünden başlar. Yeniden paketleme özeti değiştirebilir. Doğrulamayı atlamadan [yeniden oluşturma kılavuzuna](RECONSTRUCT.md) bakın.

```bash
bash scripts/replay.sh "$HOME/cepheus-archives" "$HOME/cepheus-replayed"
```

Betik önce arşivleri doğrular, `patches/series` sırasıyla yamaları uygular ve yolları, içeriği, çalıştırma bitlerini ve sembolik bağlantıları karşılaştırır. `01` ile `06` arasında bağımlılıklar vardır. Birleştirilmiş ağaca tekrar uygulamayın. Dosya eksikse önce Windows’ta açma veya kopyalama işlemlerini ve Git’in yok sayma kurallarını inceleyin.

---

Sonraki · [Kaynak projeler, değişiklikler ve dağıtım kapsamı](SOURCES.md)

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
