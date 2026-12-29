# ソースの出典、変更点、配布範囲

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)

`kernel/` は移植済みの 4.14.190 ソースで、ビルド用の 2 つのサブディレクトリも収録済みです。`wlan/` は個別にビルドする WLAN のソースです。すでに統合したツリーにパッチを再適用しないでください。元の著者名、著作権、メールアドレス、ライセンス表示を保持しています。

| 構成要素 | 固定した版 | 使用箇所 |
| --- | --- | --- |
| [kmou424 SM8150](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) | `073dc077f092daafa947b85fd87b0a5516339098` | カーネルの基準と cepheus 対応 |
| [AOSP dtc](https://android.googlesource.com/platform/external/dtc/+/b9548b70742ac3557a5dd3f71a18da5650c5dbed/) | `b9548b70742ac3557a5dd3f71a18da5650c5dbed` | `scripts/dtc-aosp/dtc` |
| [AOSP libufdt](https://android.googlesource.com/platform/system/libufdt/+/f8f692c41cf84097412c22ea4820b3a11f81facc/) | `f8f692c41cf84097412c22ea4820b3a11f81facc` | `scripts/ufdt/libufdt` |
| [MiCode WLAN](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) | `31ccc834535a82eaa9ef7134a8ee1d9eeafe8129` | fw-api、qca-wifi-host-cmn、qcacld-3.0 を採用。独立した utils は含めない |
| [MiCode Android R](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/0c9888aa2373958ae38787ed84b803701f73f0a1) | `0c9888aa2373958ae38787ed84b803701f73f0a1` | Trusty、プラットフォーム API、IIO、表示などから必要な部分を採用 |
| [MiCode audio-kernel](https://github.com/MiCode/vendor_qcom_opensource_audio-kernel/tree/157b7d8774cd439ec1f45d02dd9c889e3c330d40) | `157b7d8774cd439ec1f45d02dd9c889e3c330d40` | 同一プラットフォームの音声ソースの一部 |
| [linux-exfat-oot](https://github.com/namjaejeon/linux-exfat-oot/tree/68072a2dc3bf9d73e8bda9b82fa3f93a7e9ff0a5) | `68072a2dc3bf9d73e8bda9b82fa3f93a7e9ff0a5` | exFAT 互換ブランチ |
| [AOSP AVB](https://android.googlesource.com/platform/external/avb/) | avbtool 1.2.0 · SHA-256 `1f1fddd2764eba76dc659415406062251edcf2eb6b4e83b0f01d0224cd631281` | 任意のローカルイメージ作成とテスト専用。元のファイルと許諾条件を保持 |

## パッチの構成

クリーンなベースと最終ソースの差分をディレクトリごとに分類しています。元の開発コミットや著者を推定で補っていません。1 組に複数の変更が含まれ、単独ビルドは保証しません。

| 順序 | 項目数 | 主な内容 |
| --- | ---: | --- |
| 01 | 7 | コンパイルツール、リンク処理、ビルドルール |
| 02 | 23 | cpuset 接頭辞の互換性、カーネル API、exFAT |
| 03 | 49 | 音声ドライバーと関連 Kbuild |
| 04 | 5 | DSI パネル、指紋認証用の高輝度制御、表示経路 |
| 05 | 9 | 読み取り専用のドライバーボリューム、デバイスマッピング、初期ロードの観察 |
| 06 | 54 | ボード DTS、Trusty、センサー、プラットフォームなど |

`configs/cepheus.config` は別ファイルです。ドライバー名、依存関係、別名は構造化した一覧に保存しています。モジュール、圧縮ボリューム、C ヘッダー、アセンブリデータはスクリプトがビルド先に生成し、2 回目のリンクに使用します。

## ライセンスと配布前の確認

[カーネルの COPYING](../../../source/kernel/COPYING)、各ファイルの SPDX、例外、著作者、第三者の許諾条件、[AVB ライセンス](../../../source/third_party/avb/LICENSE)を保持します。パッチ内の既存コードにも元の条件が適用されます。アーカイブ作成時に未確定だった独自部分は[現在の利用条件](LICENSE.md)を参照してください。

移植ファイルと追加コードの許諾条件、上流の著作者表示、第三者との境界を再確認します。ビルド済みファイルを配布する場合は対応する版の全ソース、設定、生成ツールを特定できるようにします。個人用テンプレート、ファームウェア、較正データ、MIUI、Magisk、rootfs、APK、ログ、認証情報を同梱しないでください。上流のコードに含まれるデータについては[公開前の確認事項](REVIEW.md)を参照してください。

ソース内には上流の `.gitignore` と `.gitattributes` があります。取り込み時に既定の除外規則だけに頼らず、Linux の新規ディレクトリですべての通常ファイルとシンボリックリンクを照合し、新規チェックアウト先で `scripts/verify.py` を実行して再コンパイルします。ビルド作業用ディレクトリをそのまま配布しないでください。

---

次へ · [上流のアーカイブから RC1 ソースを再構築する](RECONSTRUCT.md)

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)
