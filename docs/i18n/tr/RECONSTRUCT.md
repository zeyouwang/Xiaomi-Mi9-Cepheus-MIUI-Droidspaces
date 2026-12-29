# RC1 kaynaklarını özgün arşivlerden yeniden oluşturma

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)

[Altı yama grubu](../../../source/patches/series) · [Sabit sürümler](SOURCES.md) · [Arşiv listesi](../../../source/configs/upstream.sha256) · [Geri yükleme betiği](../../../tools/reconstruct.py) · [Derleme bağımlılıkları](BUILD.md)

**Git deposunun tam kopyası varsa bu aşamayı atlayın.** Amaç, uyarlamanın kaynağını denetlemek veya yalnız yamalar ve derleme malzemelerinden tam ağacı oluşturmaktır. Betik dosya indirmez, program kurmaz veya telefona bağlanmaz. Önce lisansları okuyup şu dört arşivi kendi bilgisayarınıza alın.

## Özgün adresler ve dosya adları

Dört dosyayı tabloda belirtilen adlarla tek dizine koyun. GitHub arşivlerinin üst dizini korunur. AOSP arşivleri proje kökünden başlar. Değişebilen dal adlarını kullanmayın, başka sürümlerin adını değiştirmeyin ve doğrulamayı atlamayın.

| Bileşen | Arşiv | Denetim |
| --- | --- | --- |
| SM8150 | [`kernel-073dc077f092daafa947b85fd87b0a5516339098.tar.gz`](https://codeload.github.com/kmou424/android_kernel_xiaomi_sm8150/tar.gz/073dc077f092daafa947b85fd87b0a5516339098) | Özgün SHA-256 |
| AOSP dtc | [`dtc-b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz`](https://android.googlesource.com/platform/external/dtc/+archive/b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz) | 280 öğe |
| AOSP libufdt | [`libufdt-f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz`](https://android.googlesource.com/platform/system/libufdt/+archive/f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz) | 106 öğe |
| MiCode WLAN | [`wlan-31ccc834535a82eaa9ef7134a8ee1d9eeafe8129.tar.gz`](https://codeload.github.com/MiCode/vendor_qcom_opensource_wlan/tar.gz/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) | Özgün SHA-256 |

İsteğe bağlı indirme örneğini Linux veya WSL 2 Bash içinde her seferinde yeni bir dizinde çalıştırın. İlk hatada durun. Tarayıcıyla tablodaki adları kullanarak da kaydedebilirsiniz. Arşivleri göndereceğiniz deponun dışında tutun.

```bash
(
  set -eu
  mkdir "$HOME/mi9-inputs"
  cd "$HOME/mi9-inputs"
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'kernel-073dc077f092daafa947b85fd87b0a5516339098.tar.gz' 'https://codeload.github.com/kmou424/android_kernel_xiaomi_sm8150/tar.gz/073dc077f092daafa947b85fd87b0a5516339098'
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'dtc-b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz' 'https://android.googlesource.com/platform/external/dtc/+archive/b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz'
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'libufdt-f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz' 'https://android.googlesource.com/platform/system/libufdt/+archive/f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz'
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'wlan-31ccc834535a82eaa9ef7134a8ee1d9eeafe8129.tar.gz' 'https://codeload.github.com/MiCode/vendor_qcom_opensource_wlan/tar.gz/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129'
)
```

## Çevrimdışı oluşturma

Normal Linux kullanıcısı, Python 3.10+, GNU tar ve Git gerekir. Geri yükleme için en az 2 GiB, tam derleme için ayrıca 12 GiB ayırın. `tools/reconstruct.py` ve `source/` içeren kök dizinde çalışın. Paket, depo ve girdilerin dışında henüz var olmayan bir Linux yolu seçin. WSL 2’de Windows bağlama noktalarını kullanmayın.

```bash
python3 -I -B tools/reconstruct.py "$HOME/mi9-inputs" "$HOME/mi9-rc1-restored"
```

`OK: 73648 files, 45 symlinks, 404 executables` gördükten sonra [derleme bağımlılıklarını](BUILD.md) hazırlayın. Şu denetim çekirdeği derlemez veya telefona bağlanmaz.

```bash
cd "$HOME/mi9-rc1-restored" && bash build.sh check
```

Tam derleme için geri yüklenen dizinde kalıp yeni bir çıktı yolu kullanın. Paralel iş sayısını belleğe göre ayarlayın.

```bash
JOBS=6 OUT="$HOME/mi9-rc1-out" bash build.sh
```

Bir adım başarısızsa kısmi sonuçları kullanmayın. Kaynakları denetleyip yeni dizinde tekrar deneyin. Dosyaları yerel olarak oluşturmak tümünü dağıtma hakkı vermez. `dist/Image-dtb` doğrudan yazılamaz.

## AOSP arşivlerindeki SHA-256 neden değişebilir?

2026-12-29 tarihinde aynı Gitiles kaydından iki kez alınan dosyalar ile ilk arşiv arasında tar `mtime` değerleri farklıydı. Adlar, türler, izinler, uzunluklar ve içerik aynıydı. RC1’in `source/scripts/replay.sh` betiği dört tam arşiv özetini sabitler ve ilk arşivlerin birebir kopyalarıyla çalışır. Bu ayrı yöntem ilk betiği ve listeleri korur.

- Çekirdek ve WLAN arşivlerinin sabit SHA-256 değerleri tam eşleşmelidir.
- İki küçük AOSP arşivinde yalnızca beklenen yollar, normal dosyalar ve dizinler kabul edilir. Yinelenen yollar, bağlantılar ve olağandışı izinler reddedilir. Tüm kayıtlar bellekte sıralanıp doğrulanır, sonra yalnız doğru dosya ve dizinler yazılır. Zaman damgaları içerik karşılaştırmasına katılmaz.
- Her kayıt `[path, kind, mode, size, sha256]` biçimindedir. Dizinlerde son alan boş dizgedir. İzinler için düşük 12 bit alınır. Yol sırasındaki her kayıt boşluksuz ASCII JSON ve LF olarak yazılır. Birleştirilmiş verinin SHA-256 değeri hesaplanır. Referanslar özgün arşivlerden gelir.
- Son ağaç RC1’in `MANIFEST.sha256` ve `configs/tree.json` dosyalarıyla karşılaştırılır. Fazla yol, eksik dosya, izin veya bağlantı hedefi değişikliği kabul edilmez. İkili dosyaların birebir tekrar üretilebilmesi ayrı bir sınamadır.

| Arşiv | Öğe listesi SHA-256 |
| --- | --- |
| dtc | `0c90cff570ad99b5a282590f936dcb343142146ef667c0049a9024a4537021ac` |
| libufdt | `0c62149fec8fb0fa6588a07b3586ddaa357df0f17d31968026acf4f3951456e0` |

---

Sonraki · [Mi 9 RC1 yükleyicisini kaynak koddan oluşturma](INSTALLER.md)

[Türkçe ana sayfa](../README.tr.md) · [Belge dizini](INDEX.md)
