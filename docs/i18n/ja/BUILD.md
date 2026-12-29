# ソースからビルドする

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)

Ubuntu 22.04 x86_64 の Linux ファイルシステムを推奨します。WSL 2 では大文字小文字、シンボリックリンク、権限の違いを避けるため Linux 側のホームに置きます。ビルドに約 12 GiB、パッチを再適用して検証するならさらに約 2 GiB 必要です。仮想ディスクを置く Windows 側の空き容量も確認してください。

## 環境

検証に使った主なバージョンは `configs/ubuntu-packages.txt` に記録されています。依存パッケージは管理者があらかじめ導入します。ビルド自体はオフラインで行えます。

```bash
sudo apt update
sudo apt install build-essential bc bison flex libssl-dev libelf-dev libncurses-dev python3 python-is-python3 gcc-aarch64-linux-gnu gcc-arm-linux-gnueabi clang-14 lld-14 clang lld llvm make device-tree-compiler libfdt-dev lz4 file patch cpio xz-utils unzip zip zlib1g-dev kmod e2fsprogs git openssl
clang --version
ld.lld --version
```

パッケージのルートで一般ユーザーとして実行します。出力先は新規の非公開ディレクトリです。名前には ASCII 英数字と `_-.` のみを使い、階層はスラッシュで区切ります。

```bash
export OUT="$HOME/cepheus-out"
export JOBS=6
bash scripts/build.sh all
```

分割する場合は未作成のパスで `bash scripts/build.sh kernel` を実行し、同じ `OUT` で `bash scripts/build.sh finish` を実行します。異なるビルドの中間ファイルは混ぜず、信頼できる保存先だけを使ってください。

1. ソースをコピーして仮入力を生成し、`olddefconfig` を実行して設定をバイト単位で照合します。初回はカーネル、DTBO、モジュール、`Module.symvers` を生成します。モジュールボリュームはまだありません。
2. 初回のシンボル表を使い、独立した WLAN をビルドします。カーネル内にも同名のドライバーがありますが、ボリュームで使うのは `wlan/` 版です。ファイル名は `qca_cld3_wlan.ko`、内部名は `wlan` です。
3. `configs/modules.json` に従ってデバッグセクションを除き、内部名、vermagic、依存関係、インポートシンボルの CRC を検査します。34 個のドライバーと 4 個の索引を 32 MiB の ext4 に書き、ファイルと SELinux ラベルを読み戻して dm-verity ツリーと圧縮データを作ります。
4. 再リンクし、ボリューム内と今回のモジュールを照合します。設定と 4 個の DTB のプラットフォーム ID、vendor のマウント引数、追加ノードを確認します。初期状態が disabled のノードを検査後に初期ドライバーが処理します。対象端末のマウントパスとデバイスマッピングに依存し、他のファームウェアにはそのまま流用できません。
5. `$OUT/dist/build.json` と `$OUT/dist/Image-dtb` を確認します。後者は Xiaomi のカーネル部分で、Android 起動ヘッダーと ramdisk を含みません。`obj/` 内の中間ファイルを端末に書き込まないでください。

ext4 の UUID と時刻は毎回変わるため、ハッシュツリーと圧縮データも変わります。検証するのはソースとインターフェースの一致です。他のビルドの圧縮ボリュームや生成ヘッダーを流用しないでください。

## オプションのオフライン再検証

直接のビルドには以下の 4 アーカイブは不要です。パッチを監査する場合だけ `configs/upstream.sha256` の名前と SHA-256 に一致する原本を準備します。カーネルと WLAN は最上位ディレクトリ付き、AOSP の 2 つのサブツリーはファイルから始まります。再パックでハッシュが変わることがあります。照合を省略せず、[再構築時の確認方法](RECONSTRUCT.md)を参照してください。

```bash
bash scripts/replay.sh "$HOME/cepheus-archives" "$HOME/cepheus-replayed"
```

スクリプトはアーカイブを検査し、`patches/series` 順にパッチを当て、パス集合、内容、実行ビット、シンボリックリンクを比較します。`01`～`06` には依存関係があります。適用済みのツリーに再適用しないでください。ファイルの欠落時は、まず Windows での展開やコピー、Git の除外設定を調べます。

---

次へ · [ソースの出典、変更点、配布範囲](SOURCES.md)

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)
