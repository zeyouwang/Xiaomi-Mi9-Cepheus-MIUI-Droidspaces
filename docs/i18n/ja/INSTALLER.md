# Mi 9 RC1 インストーラーのソース

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)

Magisk 直インストール用 ZIP を作成するための資料です。**ソースの ZIP を Magisk でインストールしないでください。** ビルドと検査は PC で行えます。RC1 カーネルは実機で確認済みです。インストーラーの書き込みと復旧は模擬試験のみです。

## RC1 からの再ビルド

Linux または WSL 2 の一般ユーザーで作業します。基準環境は Ubuntu 22.04、Python 3.10.12、zlib 1.2.11、AArch64 GCC 11.4.0、binutils 2.38 です。Bash、Python 3.10 以上、coreutils、dpkg、gcc-aarch64-linux-gnu、binutils-aarch64-linux-gnu、linux-libc-dev-arm64-cross を用意します。Linux のファイルシステムに LF のまま展開し、元の `Mi9-Cepheus-RC1-Prebuilt.zip` は展開せず 1 階層上に置きます。

```bash
sha256sum -c SHA256SUMS
python3 -I -B pack.py ../Mi9-Cepheus-RC1-Prebuilt.zip ../rebuilt.zip
sha256sum ../rebuilt.zip
```

既存の出力先は指定できません。ツールチェーンの一時ディレクトリには空白を含まない英数字のパスを使います。同梱の静的ライブラリはハッシュを検査して一時ディレクトリに展開します。通信も ARM64 用パッケージのインストールも不要です。基準環境での値を次に示します。ツールチェーンや圧縮ライブラリが違うと ZIP のバイト列は変わる場合があります。

| ファイル | SHA-256 |
| --- | --- |
| Mi9-Cepheus-RC1-Prebuilt.zip | `0c829093a3c0ee82c0933a3f0c955365ae03a207468286870384481da3c79545` |
| dist/Image-dtb | `ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8` |
| Mi9-Cepheus-RC1-Magisk.zip | `751cabb0969f8e219a7b84a434587acb0679d1b57f5449a1e4dc438dbd65bf99` |
| Mi9-Cepheus-RC1-Developer.zip | `500355c4a8d188b1393f4543279306ce792219d938df6ebe870c14c4e1cee576` |

カーネルの全ソースとドライバーのビルド手順は同版の `Mi9-Cepheus-RC1-Developer.zip` にあります。内部アーカイブは `cepheus-miui-droidspaces-src-rc1.tar.gz` です。再コンパイルはツールチェーンやファイルシステムのメタデータに左右されます。インストーラーが扱うのは検証済みの配布用カーネルだけです。

## オフライン検査

`boot.c` はメモリー内で Android v1 形式だけを処理します。Linux 用の検査版には OpenSSL 開発用ヘッダーと `libcrypto` が必要です。端末への読み書き用コードをリンクせず、ローカルの通常ファイル 2 つだけを読みます。引数は自分の導入前の 128 MiB 全体のイメージ、Prebuilt 版から取り出した `dist/Image-dtb` の順です。非公開のローカルディレクトリで使ってください。予想されるパーティション全体の SHA-256 を出力するので、端末の `ready.sha256` の 2 行目と比較します。個人用の候補イメージは生成しません。

```bash
cc -DHOST_AUDIT -O2 -Wall -Wextra -Wno-deprecated-declarations boot.c audit.c -lcrypto -o ../mi9-audit
../mi9-audit /private/boot-before.img /private/dist/Image-dtb
```

## 実装上の制約

- `module/customize.sh` は環境を調べて `runner prepare` を呼び、パーティションを書き込み用に開きません。`guard.sh` は対象を限定し、プログラムのハッシュを確認します。`module/action.sh` は手動でのみ実行され、起動時のスクリプトはありません。
- `boot.c` は純正カーネル、MIUI パラメーター、Magisk 31.1 の init、CPIO 構造を検査し、ramdisk を保持します。規定の署名なし内部メタデータに限り、Android v1 ヘッダー、カーネル、長さ、ハッシュを更新します。Xiaomi の署名は生成せず、外部 vbmeta は変更しません。
- `device.c` はパーティションの識別情報、サイズ、パスを固定し、バックアップを 1 回だけ作成します。毎回、現状とバックアップと対象のハッシュを照合します。同じ起動セッションで明示的に 2 回確認すると、処理開始を記録し、差分をブロックごとに更新して最後にヘッダーページを書きます。同期後に全体を読み戻し、エラー時は復旧を試みます。失敗時は状態を保持して停止します。電源断に対する原子性は保証できません。
- 別配布の `BackupOnly.ps1` は指定した信頼できる USB ADB クライアントで端末の既存バックアップと検査記録だけを読む Windows 用の補助ツールです。Magisk ZIP には含まれません。書き出したデータやログは公開しないでください。
- `deps` には Debian ARM64 の `libmd-dev 1.1.0-2+b1` と `musl-dev 1.2.5-3.1~deb13u1` が入り、ハッシュは `compile.sh` に固定されています。第三者とカーネルの許諾条件は `licenses` を参照してください。アーカイブ作成時に未決定だった独自部分の現行条件は[ライセンス](LICENSE.md)で確認できます。
- [対応条件、操作と復旧](MAGISK.md)、[Magisk モジュール開発ガイド](https://topjohnwu.github.io/Magisk/guides.html)、[v31.1 インストールスクリプト](https://github.com/topjohnwu/Magisk/blob/v31.1/scripts/util_functions.sh)も参照してください。

---

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)
