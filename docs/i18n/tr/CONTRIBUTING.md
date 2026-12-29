# Projeye katkıda bulunma

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md) · [Lisans kapsamı](LICENSE.md) · [Yayın öncesi inceleme](REVIEW.md)

## Sorun bildirme

Önce [test kaydını](STATUS.md) ve [kontrol listesini](CHECKLIST.md) inceleyin. Aynı belirti farklı aşamalarda ortaya çıkabilir. Son doğrulanmış adımı belirtin. Bildirim için tekrar yazma yapmayın veya başarısız yazmayı yeniden oluşturmaya çalışmayın.

| Bilgi | Eklenecekler |
| --- | --- |
| Sürümler | Kod adı, MIUI bölgesi ve tam sürümü, Android ve çalışan çekirdek |
| Kaynak | Git kaydı veya paket adı, etiket, yükleyici revizyonu ve ilgili araçlar |
| Aşama | Kontrol, derleme, yedekleme, ilk onay, geri okuma, soğuk açılış, kapsayıcı veya masaüstü |
| Belirti | En kısa tekrar adımları, beklenen ve gerçek sonuç, kişisel verileri çıkarılmış birkaç hata satırı ve son çalışan durum |
| Kapsam | Bilgisayar, benzetim, ilk telefon veya bu sürümle fiziksel test. Denenmeyenleri belirtin. |

**Paylaşmayın** — boot, ramdisk, bölüm dökümleri, ham günlükler, seri numaraları, IMEI, MAC, ağ adresi, QR kod, parola, anahtar veya kişisel yol içeren ekran görüntüleri. Emin değilseniz yalnız metinle özetleyin. Güvenlik sorunları için açık kayıtlara kötüye kullanılabilecek ayrıntılar ve gerçek veriler koymayın.

## Kod ve belgeler

1. Değişiklik nedenini ve test yöntemini yazın. Özgün proje, tam kayıt, değişiklik kapsamı ve bildirimleri belirtin. Atıf ve lisansları koruyun. Çekirdek değişikliklerini tarihle işaretleyin. Yalnız sağlama hakkınız olan içerikleri ekleyin.
2. İzlenmeyen dosyaları ve gönderim için hazırlanan farkları inceleyin. Derleme çıktıları, kaynak arşivleri ve cihaz dosyaları depo dışında kalmalı. Cihaza yazmayı etkileyen değişikliklerde hata ve kurtarma kayıtlarını ekleyin. Bilgisayar benzetimini gerçek testten ayırın.
3. Basitleştirilmiş Çince, İngilizce, Türkçe, Japonca, Endonezce, Portekizce ve Fransızca ana sayfa ve kılavuzları birlikte güncelleyin. Komutları, modelleri, sağlama değerlerini, uyarıları ve kapsamı koruyun. [Kurulum ve kurtarma](MAGISK.md) gibi bağlantıların aynı dilde kaldığını denetleyin.
4. Tam depo kopyasında aşağıdaki çevrimdışı testi çalıştırın. Depo bağlantıları ve dillerdeki temel değerler denetlenir. Haricî sitelerin erişimini ayrıca kontrol edin.

```bash
python3 -I -B tools/check-docs.py
git diff --check
```

Değiştirilmemiş RC1 için Linux’ta `bash build.sh check` kullanın. Kaynaklarda değişiklik yaptıysanız yeni dizinle `bash build.sh edited` çalıştırın ve değişikliklerinizi ayrıca doğrulayın. Eski testi geçirmek için RC1 listelerinin veya etiketinin üzerine yazmayın. Yeni sürümde kaynak, yama, doğrulama kaydı ve test sınırlarını birlikte güncelleyin.

---

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
