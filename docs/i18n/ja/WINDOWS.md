# Windows で自分の端末用の起動イメージを作る

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)

[ビルド済み ZIP](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) · [SHA-256 一覧](../../../releases/v1.0.0-rc1/SHA256SUMS) · [端末での導入](MAGISK.md)

この PC 用ツールはローカルファイルだけを処理します。自分の boot テンプレートを用意し、出力を自分で確認したい場合に使います。

## 準備

- ブートローダーのロックを解除した Xiaomi Mi 9 標準版、中国版 MIUI `V12.5.6.0.RFACNXM`、Android 11。
- この端末で、同じ純正カーネルに Magisk 31.1 を適用した起動イメージ。未加工の純正イメージと起動可能なバックアップを別々に保管します。指定形式だけを受け付けます。他人が加工したイメージは使わないでください。
- 64 ビット Windows と .NET Framework 4.x。デスクトップ版に管理者権限、WSL、Python は不要です。プログラムは未署名です。入手元が不明な場合やハッシュが合わない場合は中止してください。

## デスクトップ版

1. ダウンロードの SHA-256 を確認し、`dist`、`third_party` などを含めて全部展開します。
2. `Mi9Boot.exe` を開き、自分の Magisk 起動イメージと、パッケージの外にある非公開の出力場所を選びます。
3. 新しい `Mi9-Private-…` フォルダーに `trial.img` と `SHA256SUMS` が作られます。テンプレートを拒否されたら、ファームウェア、元のカーネルとイメージの出所を確認します。ハッシュを手で置き換えないでください。

パッケージのルートでツールと付属データだけを検証できます。

```powershell
.\Mi9Boot.exe --verify
```

## Python 版

Python 3.10 以上を使用し、完全に展開したパッケージのルートで実行します。例のパスを置き換えてください。出力先の親ディレクトリは既存、出力先そのものは未作成である必要があります。

```bash
python3 -I make-image.py /private/own-magisk.img /private/new-result
```

Windows では `py -3` も使用できます。`--with-footer` を追加すると `boot-unsigned.img` も生成し、付属の AOSP ツールで内部の検証情報を確認します。

| ファイル | 用途 |
| --- | --- |
| `dist/Image-dtb` | ビルド済みのカーネル部分。boot への直接書き込みは禁止です。 |
| `dist/build.json` | ビルド版、モジュール、デバイスツリー、ダイジェスト |
| `trial.img` | 個人用の一時起動イメージ。パーティション全体のバックアップには使えません。 |
| `boot-unsigned.img` | 任意で生成する 128 MiB のパーティション形式ファイル。メーカー署名なし。 |

出力には端末固有の情報が含まれる場合があります。生成フォルダー、個人イメージ、バックアップを公開しないでください。パッケージの検証に成功しても、端末が実際に起動するとは限りません。

## 再ビルドと照合

.NET Framework コンパイラーのある Windows で [C# ソース](../../../tools/windows/Mi9Boot.cs)と[ビルドスクリプト](../../../tools/windows/build-windows.cmd)を使います。別の作業コピーで `Mi9Boot.exe` を作り、テスト用パッケージのルートに置きます。同名ファイルは上書きされません。

[Python スクリプト](../../../tools/portable/make-image.py)には同じディレクトリの `dist/`、検証情報を追加する場合は `third_party/avb/` も必要です。どちらも RC1 のビルド済みファイルのハッシュを固定しています。独自に再ビルドしたカーネルには[ソース版の作成ツール](../../../source/deploy/prepare-boot.py)と[導入手順](DEPLOY.md)を使ってください。

---

次へ · [自分の端末に導入する準備](DEPLOY.md)

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)
