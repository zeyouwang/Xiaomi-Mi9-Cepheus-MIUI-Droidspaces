<h1 align="center">Xiaomi Mi 9 で MIUI を残したまま Debian を使う</h1>

<p align="center"><strong>Xiaomi Mi 9 (cepheus) · MIUI 12.5 · Droidspaces · Debian ARM64</strong></p>

<p align="center">
  <a href="README.en.md">English</a> ·
  <a href="../../README.md">简体中文</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <strong>日本語</strong> ·
  <a href="README.id.md">Bahasa Indonesia</a> ·
  <a href="README.pt-BR.md">Português</a> ·
  <a href="README.fr.md">Français</a>
</p>

端末はこれまでどおり MIUI で起動し、Droidspaces 上の Debian がバックグラウンドで動きます。PC から SSH でサービスを管理したり、VNC で中国語表示の XFCE デスクトップを開いたりできます。カーネルの移植、起動初期のドライバー読み込み、ビルドと導入に必要なソースと記録をまとめました。実機での記録には、Docker の動作と Adreno 640 による OpenGL ハードウェアアクセラレーションの検証結果も掲載しています。

**[日本語の全ガイド](ja/INDEX.md)** · [RC1 の配布ページ](ja/RELEASE.md) · [導入と復旧](ja/MAGISK.md) · [関連ソフトの入手先](#関連ソフトの入手先) · [ビルド手順](ja/BUILD.md) · [実機での記録](ja/FIELD.md) · [検証結果](ja/STATUS.md) · [公開前の確認事項](ja/REVIEW.md)

**Xiaomi Mi 9 の実機で RC1 カーネルの動作を確認しました。** メンテナーが中国向け Mi 9（`cepheus`、MIUI `V12.5.6.0.RFACNXM`）で配布版 `4.14.190-perf-mi9ds` をテストしました。MIUI は正常に起動し、指紋認証によるロック解除、携帯電話の電波受信、Wi-Fi 接続、通話はいずれも良好でした。日常使用でも問題は見つかりませんでした。

> [!WARNING]
> **`boot` を書き換えると起動できなくなるおそれがあります。** Magisk インストーラーの書き込みと障害時のロールバックは模擬環境でのみ確認しています。すでにカスタムカーネルを使っている場合、検証済みのバックアップが端末外にない場合、USB Fastboot で復旧できない場合は書き込まないでください。

## 目的別の手順

**Debian だけを使いたい場合**は、先に Droidspaces でカーネルの対応状況を確認してください。root 権限と対応カーネルがあれば、[関連ソフトの入手先](#関連ソフトの入手先)に進めます。

| 目的 | 入手先 | 最初にすること |
| --- | --- | --- |
| 端末でカーネルを導入 | [Magisk 用 ZIP · 20.70 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) | [対象機種と復旧手段を確認](ja/MAGISK.md)し、ZIP を展開せず選択します。端末自身の boot を読み取ります。 |
| オフラインでビルド・改変 | [開発者用 ZIP · 212.45 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) | 外側の ZIP だけを展開し、中のソースアーカイブはそのままにして `bash build.sh check` を実行します。 |
| Droidspaces がすでに動く | [Debian の設定](ja/DEPLOY.md) · [デスクトップと GPU](ja/DEBIAN.md) | コンテナとサービスを確認します。 |
| PC で自分用のイメージを作成 | [Windows 用ビルド済みキット · 20.71 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) | [自分の端末の Magisk テンプレートを使います](ja/WINDOWS.md)。このキットは PC 用です。 |

[SHA-256 一覧](../../releases/v1.0.0-rc1/SHA256SUMS) · [インストーラーのソース ZIP](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) · [Windows 用バックアップ書き出しツール（任意）](../../tools/magisk/BackupOnly.ps1) · [ファイル検証とツール一覧](ja/TOOLS.md)

## Magisk で導入できる条件

| 項目 | 要件または結果 |
| --- | --- |
| 端末 | Xiaomi Mi 9 標準版 `cepheus`、Snapdragon 855。9 SE と 9 Pro 5G は対象外です。 |
| ファームウェア | 中国版 MIUI `V12.5.6.0.RFACNXM`、Android 11、ARM64、ブートローダーのロック解除済み |
| 導入前 | 純正カーネル `4.14.180-perf-gb24d113` と、動作中の公式版 Magisk 31.1 |
| 構成 | 非 A/B 方式、`boot` は 128 MiB。PC で USB Fastboot 接続を確認してください。 |
| 導入後 | カーネルは `4.14.190-perf-mi9ds`。MIUI と端末固有の Magisk ramdisk を維持します。 |
| 同梱しないもの | MIUI、本機の boot イメージ、Magisk、Droidspaces、Debian rootfs、他社製 APK |

Magisk のモジュール画面で ZIP を選択すると、事前確認とバックアップを行います。**`boot-before.img` を PC にコピーし、サイズ（134217728 バイト）と SHA-256 を確認してから再起動し、モジュールを有効にしてください。** 最初に「操作」（Action）を押すと警告が表示されます。3～90 秒後にもう一度押し、チェックに合格すると `boot` に書き込みます。**モジュールを削除しても元のカーネルには戻りません。** 先に[導入と復旧の手順](ja/MAGISK.md)を最後まで確認してください。

## 関連ソフトの入手先

root 権限と対応カーネルがあれば、Droidspaces と Debian イメージ 1 つを用意します。端末で XFCE を使う場合は AVNC を追加します。表の APK や OS イメージは RC1 に含まれません。プロジェクト名からソースへ、バージョン番号から配布ページへ移動できます。**Assets** で該当ファイルを選択してください。異なる版は個別に検証が必要です。

| 配布元 | 使用記録のある版とファイル | 用途 |
| --- | --- | --- |
| [Droidspaces](https://github.com/ravindu644/Droidspaces-OSS) | [7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) · `Droidspaces-universal-v7.6.0.apk` | Android 上でコンテナを管理します。[公式ガイド](https://www.droidspaces.org/docs/installation-android.html)に従い権限を付与し、バックエンドを導入します。 |
| [Droidspaces rootfs](https://github.com/Droidspaces/Droidspaces-rootfs-builder) | [20261227-045649](https://github.com/Droidspaces/Droidspaces-rootfs-builder/releases/tag/v20261227-045649) · Debian 13 XFCE ARM64 | 1 回だけインポートします。既存の Debian コンテナがあれば不要です。 |
| [AVNC](https://github.com/gujjwal00/avnc) | [3.3.1](https://github.com/gujjwal00/avnc/releases/tag/v3.3.1) · `AVNC-3.3.1.apk` | Debian 内の TigerVNC に接続します。SSH だけなら不要です。 |
| [Magisk](https://github.com/topjohnwu/Magisk) | [31.1](https://github.com/topjohnwu/Magisk/releases/tag/v31.1) · `Magisk-v31.1.apk` | root 権限が有効な状態が必要です。APK の導入だけでは足りません。[導入条件](ja/MAGISK.md)を確認してください。 |
| [Anland](https://github.com/SuperTurtleDev/anland) | [5.24](https://github.com/SuperTurtleDev/anland/releases/tag/5.24) · `Anland-v5.24.apk` | 任意の [Wayland 環境](https://www.droidspaces.org/docs/anland.html)です。XFCE と VNC の組み合わせでは使いません。 |
| [Tessera Linux](https://github.com/daryan044/tessera-linux) | [0.10.0](https://github.com/daryan044/tessera-linux/releases/tag/v0.10.0) · `tessera-v0.10.0.apk` | 独立した Linux 環境です。Droidspaces の Debian だけを使う場合は不要です。 |

「Repository」で Debian 13 XFCE（`aarch64`）を選ぶか、下記のファイルを手動でインポートします。どちらか一方を選んでください。アプリ内の一覧は更新されるため、同じ環境を再現するには次のファイルを使います。

```text
Debian-13-XFCE-Droidspaces-rootfs-aarch64-20261227-v20261227-045649.tar.xz
SHA-256  2166d5e4d64c6693c369c1e7b3b93b5271a3078af09d1721b6ca5da011c9c978
```

起動後に [Debian の設定手順](ja/DEPLOY.md)で SSH とデスクトップを構成します。PC 側では [OpenSSH](https://www.openssh.com/) と [TigerVNC Viewer](https://github.com/TigerVNC/tigervnc/releases) が使えます。[接続メモ](ja/DEBIAN.md)も参照してください。

## Git からビルドする

Ubuntu 22.04 x86_64 または WSL 2、Clang / LLD 14、Python 3.10 以上を想定しています。[必要なパッケージ](ja/BUILD.md)を導入し、12 GiB 以上の空き容量を確保してください。シンボリックリンクや Windows の予約名（`aux.c` など）があるため、Linux のファイルシステム上で一般ユーザーとして作業します。WSL では Linux 側のホームを使います。

```bash
cd "$HOME"
git clone --branch v1.0.0-rc1 --depth 1 https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces.git mi9-rc1
cd mi9-rc1
bash build.sh check
JOBS=6 OUT="$HOME/mi9-rc1-out" bash build.sh
```

`check` はマニフェスト、リンク、実行権限と依存関係を確認します。通常のビルドではカーネルと独立した WLAN ドライバーをコンパイルし、ドライバー用ボリュームを作って再リンクし、模擬 ramdisk でパッケージ化をテストします。端末には接続しません。出力先は未作成のディレクトリを指定します。変更後は新しい `OUT` で `bash build.sh edited` を使います。

**`dist/Image-dtb` を直接書き込まないでください。** Android の起動ヘッダーと本機の ramdisk が含まれません。`dist/build.json` と `dist/SHA256SUMS` を確認できます。開発者用 ZIP は `check`、`extract`、`edited` と通常ビルドに対応します。GitHub 自動生成の Source code ZIP とは構成が異なります。

## リポジトリの構成

| 場所 | 内容 |
| --- | --- |
| [カーネル](../../source/kernel/) · [WLAN](../../source/wlan/) | 移植済みカーネルと別途ビルドする Wi-Fi ドライバー |
| [設定](../../source/configs/cepheus.config) · [6 組のパッチ](../../source/patches/series) · [上流からの再構築](ja/RECONSTRUCT.md) | コンテナ、音声、画面、モジュール用ボリューム、機種固有の変更。適用済みです。 |
| [ビルド](../../source/scripts/build.sh) · [ボリューム生成](../../source/scripts/volume.py) | コンパイル、シンボル、初期ドライバー、デバイスツリーの検査 |
| [導入ツール](../../source/deploy/) · [SSH 設定例](../../source/deploy/ssh-config.example) | デスクトップサービス、VNC、SSH 転送、GPU 検査 |
| [Magisk 用インストーラー](ja/INSTALLER.md) · [Windows](../../tools/windows/) · [Python](../../tools/portable/) | 各パッケージのソースと再構築手順 |
| [開発記録](ja/FIELD.md) · [検証項目](ja/CHECKLIST.md) | 起動時の互換性から MIUI、Debian、デスクトップの動作確認まで |

MIUI と Debian はカーネルを共有します。ドライバーの読み込み順を保つため、同一ビルドの 34 個のモジュールと 4 個の索引を読み取り専用ボリュームに格納します。WLAN はモジュールのままです。IPC 名前空間と POSIX メッセージキューを有効にし、Android との互換性のため System V IPC は無効にしています。依存するアプリは個別に確認してください。

## ライセンスとフィードバック

[許諾範囲](ja/LICENSE.md) · [上流とパッチの出典](ja/SOURCES.md) · [カーネルの COPYING](../../source/kernel/COPYING) · [インストーラーの依存関係](../../tools/magisk/licenses/)

`zeyouwang` が独自に作成した独立ツールは [MIT](../../LICENSES/MIT.txt)、オリジナルの文書と翻訳は [CC BY 4.0](../../LICENSES/CC-BY-4.0.txt) です。カーネル、派生パッチ、第三者の成果物にはそれぞれの条件が適用されます。ハードウェア用ファームウェアと一部のヘッダーの再配布条件は[確認中](ja/REVIEW.md)です。

[報告・修正の手引き](ja/CONTRIBUTING.md)に従い、機種コード、ファームウェア、カーネル、ソフトウェアの版、発生段階、個人情報を除いたエラー概要を記載してください。boot イメージ、生ログ、パスワード、秘密鍵、端末識別子は公開しないでください。
