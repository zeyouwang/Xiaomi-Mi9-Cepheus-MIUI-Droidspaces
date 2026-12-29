# 配布パッケージと対応するソース

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)

どの入口も同じ [RC1](RELEASE.md) に対応します。Git リポジトリには展開済みのソースがあり、ダウンロード版では実行に必要なディレクトリ構成が整っています。個人用の boot をリポジトリやコミット履歴に含めないでください。

## ダウンロードの確認

リポジトリのルートで、確認するファイルのパスを 1 つ以上指定します。元のファイル名を変更しないでください。Python 3.10 以上の標準ライブラリだけを使い、[リポジトリの一覧](../../../releases/v1.0.0-rc1/SHA256SUMS)に続いて各 ZIP 内のファイル一覧を照合します。読み取り専用です。

```bash
python3 -I tools/check-downloads.py "$HOME/Downloads/Mi9-Cepheus-RC1-Magisk.zip"
```

Windows では `py -3 -I tools\check-downloads.py` の後にパスを指定するか、`Get-FileHash` の結果を一覧と照合します。ハッシュで確認できるのは内容の一致です。配布元の確認と実機試験も必要です。

## 上流ソースとの照合

Git 版はそのままビルドできます。パッチを最初から適用して確かめる場合、特に AOSP の再取得でタイムスタンプだけが変わった場合は[上流アーカイブからの再構築](RECONSTRUCT.md)を参照してください。[再構築スクリプト](../../../tools/reconstruct.py)は上流の内容、ソース一覧、実行権限を検査します。新規の出力先が必要です。既存の `source/` は変更しません。

## 用途別の入口

| 用途 | ソース | 必要なもの |
| --- | --- | --- |
| Git からのビルド | [ルートのスクリプト](../../../build.sh)、[カーネルと WLAN のビルド](../../../source/scripts/build.sh) | リポジトリ一式、Linux のビルド環境 |
| オフライン開発版 ZIP | [開発版スクリプト](../../../tools/developer/build.sh) | 同じ場所に置いた付属の `cepheus-miui-droidspaces-src-rc1.tar.gz` |
| Windows でのイメージ作成 | [C# ソース](../../../tools/windows/Mi9Boot.cs)、[ビルドコマンド](../../../tools/windows/build-windows.cmd) | .NET Framework コンパイラー、Prebuilt 版の `dist`、自分のテンプレート |
| Python でのイメージ作成 | [Python スクリプト](../../../tools/portable/make-image.py) | Prebuilt 版の `dist`、必要に応じて `third_party/avb` |
| 端末用 ZIP の再作成 | [インストーラーのビルド方法](INSTALLER.md) | 検証済み Prebuilt ZIP、ARM64 クロスコンパイラー、付属の静的ライブラリ |
| 作成済みバックアップの書き出し | [Windows スクリプト（任意）](../../../tools/magisk/BackupOnly.ps1) | 事前確認済みの端末、USB ADB、非公開の保存先 |
| Debian サービスの導入 | [導入スクリプト](../../../source/deploy/) | Droidspaces で稼働中の ARM64 版 Debian |

### 開発版と Git 版の違い

ZIP 版では付属の `build.sh extract` が固定のアーカイブと一覧を確認して展開します。Git 版の [source](SOURCE.md) は展開済みなので `extract` は不要です。両方とも同じ `source/scripts/build.sh` と[起動イメージの作成テスト](../../../source/tests/boot.py)を使います。

開発版の外側の ZIP には PC 用ツールのソースが入っています。Magisk インストーラーのソースは別の ZIP です。インストーラーはビルド済みカーネルのハッシュを固定しています。再ビルドではモジュール用ボリュームのメタデータが変わるため、独自の成果物は[ソース版の導入ツール](DEPLOY.md)で処理し、ZIP 内のカーネルを直接差し替えないでください。

---

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)
