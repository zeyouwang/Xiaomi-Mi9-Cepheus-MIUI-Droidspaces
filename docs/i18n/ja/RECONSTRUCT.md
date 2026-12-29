# 上流のアーカイブから RC1 ソースを再構築する

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)

[6 組のパッチ](../../../source/patches/series) · [固定した版](SOURCES.md) · [アーカイブ一覧](../../../source/configs/upstream.sha256) · [再構築スクリプト](../../../tools/reconstruct.py) · [ビルドの依存パッケージ](BUILD.md)

**リポジトリ全体が手元にあればこの工程は不要です。** 移植元を調べる場合や、パッチとビルド資料だけから全ソースを復元する場合に使います。スクリプトはダウンロード、インストール、端末への接続をしません。各上流のライセンスを読み、下記 4 ファイルを自分の PC に取得します。

## ファイル名と入手先

同じディレクトリに表の名前で保存します。GitHub 側は最上位ディレクトリ付き、AOSP 側はプロジェクトのルートからのアーカイブです。移動するブランチの使用、別バージョンの名前変更、検査の省略は避けてください。

| 構成要素 | 元のアーカイブ | 照合対象 |
| --- | --- | --- |
| SM8150 | [`kernel-073dc077f092daafa947b85fd87b0a5516339098.tar.gz`](https://codeload.github.com/kmou424/android_kernel_xiaomi_sm8150/tar.gz/073dc077f092daafa947b85fd87b0a5516339098) | 元の SHA-256 |
| AOSP dtc | [`dtc-b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz`](https://android.googlesource.com/platform/external/dtc/+archive/b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz) | 280 項目 |
| AOSP libufdt | [`libufdt-f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz`](https://android.googlesource.com/platform/system/libufdt/+archive/f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz) | 106 項目 |
| MiCode WLAN | [`wlan-31ccc834535a82eaa9ef7134a8ee1d9eeafe8129.tar.gz`](https://codeload.github.com/MiCode/vendor_qcom_opensource_wlan/tar.gz/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) | 元の SHA-256 |

次の任意の例は Linux または WSL 2 の Bash で毎回新規ディレクトリを使い、1 件でも失敗したら中止します。ブラウザーで表の名前を指定して保存することもできます。上流アーカイブはコミットするリポジトリの外に置きます。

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

## オフラインで復元する

Linux の一般ユーザーで Python 3.10 以上、GNU tar、Git を使います。復元に最低 2 GiB、全体のビルドにはさらに 12 GiB を確保します。`tools/reconstruct.py` と `source/` があるルートで実行します。出力先はパッケージ、リポジトリ、入力先の外に新規作成します。WSL 2 でも Windows マウント領域を避け Linux ファイルシステムを使います。

```bash
python3 -I -B tools/reconstruct.py "$HOME/mi9-inputs" "$HOME/mi9-rc1-restored"
```

`OK: 73648 files, 45 symlinks, 404 executables` を確認したら[手順](BUILD.md)に沿って依存パッケージを用意します。基準環境は Ubuntu 22.04 x86_64、Clang と LLD 14 です。次の検査ではコンパイルも端末への接続も行いません。

```bash
cd "$HOME/mi9-rc1-restored" && bash build.sh check
```

全体をビルドする場合は復元したディレクトリで新規の出力先を使います。並列数はメモリーに合わせて調整できます。

```bash
JOBS=6 OUT="$HOME/mi9-rc1-out" bash build.sh
```

エラー時は途中の成果物を使わず、入力の入手元を確認して新しい場所でやり直します。手元に復元できても上流の内容すべてを再配布できるとは限りません。`dist/Image-dtb` を直接書き込まないでください。

## AOSP のアーカイブで SHA-256 が変わる理由

2026-12-29 の再確認では、同じコミットを Gitiles から 2 回取得した結果と原本で tar の `mtime` が異なりました。名前、種類、モード、長さ、内容は一致していました。RC1 の `source/scripts/replay.sh` は 4 アーカイブ全体のハッシュを固定しており、原本とバイト単位で一致する場合に使えます。元のスクリプトと一覧を変更せず別の再構築手順を用意しました。

- カーネルと WLAN は従来どおり SHA-256 の完全一致が必要です。
- 2 つの小さな AOSP アーカイブでは想定パスの通常ファイルとディレクトリだけを受け入れ、重複パス、リンク、異常な権限を拒否します。全項目をメモリー上で並べ替えてハッシュを検査し、合格したものだけを書き出します。タイムスタンプは比較対象から除きます。
- 各レコードは `[path, kind, mode, size, sha256]` です。ディレクトリの最終欄は空文字列、権限は下位 12 ビットです。パス順に並べ、余白なし ASCII JSON と LF で 1 行ずつ連結して SHA-256 を計算します。参照値は固定した原本から求めています。
- 最後に RC1 の元の `MANIFEST.sha256` と `configs/tree.json` に照らし、余分なパス、欠落、権限やリンク先の変化を拒否します。ソースの一致とバイナリの完全再現は別々に評価します。

| アーカイブ | 項目一覧の SHA-256 |
| --- | --- |
| dtc | `0c90cff570ad99b5a282590f936dcb343142146ef667c0049a9024a4537021ac` |
| libufdt | `0c62149fec8fb0fa6588a07b3586ddaa357df0f17d31968026acf4f3951456e0` |

---

次へ · [Mi 9 RC1 インストーラーのソース](INSTALLER.md)

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)
