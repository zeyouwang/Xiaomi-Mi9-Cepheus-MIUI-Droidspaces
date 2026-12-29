# RC1 配布ファイルの選び方

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)

対象は Xiaomi Mi 9 標準版（`cepheus`）、中国版 MIUI `V12.5.6.0.RFACNXM`、Android 11 です。配布用カーネルは `4.14.190-perf-mi9ds` です。

メンテナーが配布版 RC1 カーネルを Mi 9 の実機でテストしました。MIUI は正常に起動し、指紋認証によるロック解除、携帯電話の電波受信、Wi-Fi 接続、通話はいずれも良好でした。日常使用でも問題は見つかりませんでした。

> [!WARNING]
> Magisk インストーラーは実験版です。書き込みと障害時のロールバックは模擬環境でのみ確認しており、外部バックアップからの復旧は実機では未検証です。機種、ファームウェア、端末外のバックアップを確認してください。すでにカスタムカーネルを使用している場合は直インストール用 ZIP を使わないでください。モジュールを削除しても元の `boot` には戻りません。

## ファイルの用途

| ダウンロード | 使う場面 |
| --- | --- |
| [Mi9-Cepheus-RC1-Magisk.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) | 端末でインストールする改訂版 2。純正カーネル `4.14.180-perf-gb24d113` と動作中の公式版 Magisk 31.1 が必要です。入力用の個人 boot をあらかじめ用意する必要はありません。 |
| [Mi9-Cepheus-RC1-Developer.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) | Linux または WSL 2 での開発用です。カーネルと独立した WLAN の全ソース、6 組のパッチ、導入ツール、Windows 版のソース、オフラインビルド用スクリプトを含みます。 |
| [Mi9-Cepheus-RC1-Prebuilt.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) | Windows 用バイナリと Python ツールを使い、自分の Magisk テンプレートから PC 上で個人用イメージを作ります。 |
| [Mi9-Cepheus-RC1-Installer-Source.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) | インストーラーのソースと静的リンク用の依存ファイルです。Prebuilt ZIP と併用して再ビルドします。端末への書き込みには使えません。 |
| [BackupOnly.ps1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/BackupOnly.ps1) | Windows 用の任意のバックアップ書き出しツールです。既存の ADB を USB 経由で使い、モジュールのバックアップを読み取ります。 |
| [SHA256SUMS](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/SHA256SUMS) | 上記 5 ファイルの SHA-256。一覧は[リポジトリ内](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/blob/v1.0.0-rc1/releases/v1.0.0-rc1/SHA256SUMS)にもあります。 |

## 使用前に

- **端末での導入**　[導入・バックアップ・復旧](MAGISK.md)を先に読んでください。Magisk のモジュール画面で選ぶのは Magisk ZIP だけです。事前確認とバックアップの後、外部コピーを検証し、再起動してモジュールを有効にします。最初の「操作」は警告を表示します。3～90 秒後にもう一度押してチェックが通ると boot に書き込みます。
- **開発**　外側の ZIP だけを展開し、内部のソースアーカイブを保持したまま `bash build.sh check` を実行します。GitHub が自動生成する Source code の ZIP とは構成が異なります。
- **Linux**　Droidspaces、Debian、デスクトップは別途導入します。[Debian の導入](DEPLOY.md)と[実機での開発記録](FIELD.md)を参照してください。

[検証結果](STATUS.md) · [ソースとパッチ](SOURCE.md) · [出典とライセンス](SOURCES.md) · [GitHub リリースの原文（中国語）](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/tag/v1.0.0-rc1)

---

次へ · [Xiaomi Mi 9 に Magisk から RC1 を導入する](MAGISK.md)

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)
