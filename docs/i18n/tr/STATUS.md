# RC1 test sonuçları

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

[Sürüm dosyaları](RELEASE.md) · [Sağlama toplamları](../../../releases/v1.0.0-rc1/SHA256SUMS) · [Geliştirme cihazı notları](FIELD.md)

**RC1 çekirdeği Xiaomi Mi 9 üzerinde denendi.** Projeyi sürdüren geliştirici, yayımlanan `4.14.190-perf-mi9ds` çekirdeğini Çin sürümü Mi 9’da (`cepheus`, MIUI `V12.5.6.0.RFACNXM`) test etti. MIUI normal açıldı. Parmak iziyle kilit açma, hücresel sinyal alımı, Wi-Fi bağlantısı ve sesli aramalar sorunsuz çalıştı. Günlük kullanımda sorun görülmedi.

Temiz bir Git kopyasından derleme başarılı oldu. Açılış imajı bilgisayarda paketlendi ve denetlendi. Magisk yükleyicisi deneyseldir. Yazma ve hatadan sonra geri alma işlemleri yalnızca benzetimde sınandı. Harici yedekten kurtarma telefonda denenmedi.

## Derleme sonuçları

| Öğe | Sonuç |
| --- | --- |
| Başlangıç | [İlk kaynak kaydının](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/commit/63005fd8082f09fea0e7b992f17022c29094ad52) `source` ağacı `04c7e8939c4ad2249dda894231aad4817ce750f9` |
| Dosyalar | 73.648 normal dosya, 45 sembolik bağlantı ve 404 çalıştırma izni doğrulandı. Listenin kendisi ayrıca sayılır. |
| Ortam | Ubuntu 22.04 x86_64, WSL 2, Clang 14.0.0, LLD 14, normal kullanıcı. Temiz kopyanın kökündeki `build.sh` ile `JOBS=9` |
| Çekirdek ve sürücüler | `4.14.190-perf-mi9ds`, 34 seçili modül, 12.744 dışa aktarım ve 3.243 sürümlü içe aktarım doğrulandı. |
| Karşılaştırma | Yeniden derlenen 34 modülün ve 4 dizinin SHA-256 değerleri Prebuilt `dist/build.json` ile eşleşti. 4 DTB, gömülü birim ve yapılandırma denetimleri geçti. |
| İmaj | İkinci bağlama ve yapay imaj paketleme testi geçti. `Image-dtb` genel özeti hazır sürümden farklıydı. Bayt düzeyinde tekrarlanabilirlik kanıtlanmadı. |
| Windows | Paketteki `Mi9Boot.exe` ile C# kaynağından üretilen sürüm `--verify` denetimini geçti. İsteğe bağlı USB betiği 9 çevrimdışı aktarma testiyle sınandı. |
| Yükleyici | Installer-Source ile sabit Prebuilt ZIP’inden çevrimdışı üretilen Magisk ZIP ekiyle bayt bayt aynıydı. |

Derleyici uyarıları vardır. ext4 UUID’si ve zamanları birim, doğrulama ağacı ve son imaj özetlerini etkileyebilir. Modül, dizin, yapılandırma ve aygıt ağaçları karşılaştırıldı. İki çekirdek arasındaki her farkın nedeni ayrı saptanmadı. Sabit özetli yükleyicinin çekirdeğini kendi derlemenizle değiştirmeyin. [İlk doğrulama kaydı](VALIDATION.md) ile [derleme kılavuzuna](BUILD.md) bakın.

## Magisk yükleyicisi revizyon 2

İlk revizyon stok sürümü yanlışlıkla `4.14.190-perf` kabul ediyor ve gerçek telefonu reddediyordu. İkinci revizyonda stok imaj, aynı sürümün Magisk yedeği ve cihazdan alınan bilgiler doğrultusunda `4.14.180-perf-gb24d113` kullanıldı. Benzetim girdisi doğrulanmış stok çekirdekten bağımsız olarak okundu. Yanlış sürüm ve değiştirilmiş çekirdek de sınandı. Yalnız `versionCode=2` dağıtılıyor.

ARM64 QEMU, ağ veya fiziksel aygıt aktarımı olmadan sanal GPT, taklit Android özellikleri, yapay ramdisk ve ayrı sanal veri diski kullandı. Magisk arayüzü ve bazı sistem çağrısı girişleri taklit edildi. Kişisel tam açılış imajı sanal disk olarak kullanılmadı.

| Senaryo | Gözlem |
| --- | --- |
| Normal işlem | Ön denetim yedek aldı. İlk dokunuş boot bölümüne yazmadı. İkinci onaydan sonra yazıldı ve 128 MiB bölümün tamamı geri okundu. |
| Bağımsız kontrol | AOSP araçları imzasız iç tanımlayıcıyı ve özeti kontrol etti. Çıkarılan çekirdek ve ramdisk doğrulandı. Bölümün öncesi ve sonrası değişmedi. |
| Geçersiz girdi | Normal akıştaki 16 ret testi geçti. Salt okunur araç yanlış başlık, özet, yük ve kesik dosya dâhil 12 bozuk girdi türünü de reddetti. |
| Yanlışlıkla dokunma | Başka açılışın işareti kullanılamadı. 90 saniye sonrasında yalnız yeni uyarı gösterildi. Değiştirilmiş işlem kaydı reddedildi. |
| Tek yazma hatası | Kurtarma ve geri okuma sonrasında 128 MiB özgün veri çevrimdışı birebir karşılaştırıldı. Tekrar yazma engellendi. |
| Sürekli hata | Kurtarmanın doğrulanmadığı bildirildi, durum saklandı ve yeni deneme reddedildi. Güç kesilmesi, süreç sonlanması veya donanım arızasından kurtulma garanti edilemez. |

Cihaz testi normal açılışı ve günlük kullanımı kapsıyor. Magisk arayüzü ve izinleri, UFS yazımı, donanım regresyonları ve harici yedekten kurtarma ayrıca sınanmalı. Uyumlu Qualcomm RTIC ölçümleri üretilmedi. İç doğrulama üretici imzası sağlamaz. Modülü kaldırmak yazmayı geri almaz. [Yedekleme ve kurtarma kılavuzunu](MAGISK.md) okuyun.

## Geliştirme cihazı

İlk projede tek Mi 9 üzerinde MIUI korunarak Droidspaces içinde Debian, Docker ve Çince XFCE çalıştırıldı. Wi-Fi, SSH, VNC, otomatik servis başlatma ve GPU piksel geri okuması doğrulandı. Cihaz sahibi sonradan Bluetooth, parmak izi, kamera, ses, SIM araması, mobil veri ve günlük kullanımın normal olduğunu bildirdi. Aynı yük, süre ve ortamda ölçülmüş güç, sıcaklık veya uzun süreli kararlılık verisi yoktur.

RC1’de çekirdek son eki, paketleme ve bazı varsayılanlar değişti. İlk telefonun sonuçları başka bir telefonda bu paketin açılacağını garanti etmez. Her cihaz veya sürüm için [aşamalı kontrol listesini](CHECKLIST.md) ayrı doldurun.

---

Sonraki · [RC1 kaynak paketi doğrulama kaydı](VALIDATION.md)

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
