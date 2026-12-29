# 自分の端末に導入する準備

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)

起動ファイルの作成と Debian の設定は独立しています。Debian がすでに動いている場合は第 2 節から始めます。`LINUX_USER`、`PHONE_LAN_IP`、ローカルパスは自分の値に置き換えてください。ツールが端末に接続したり、パーティションの変更や root の許可を代行したりすることはありません。

## 1. Linux のビルド用 PC で起動ファイルを作る

Mi 9 `cepheus`、中国版 MIUI `V12.5.6.0.RFACNXM` であることを確認します。開発時の端末はブートローダーをロック解除し、Magisk 31.1 を使用していました。他の OS、ヘッダー形式、バージョン、変更済み ramdisk は個別に検証が必要です。個人データをバックアップし、同じバージョンの純正 boot、現在起動できる Magisk 適用済み boot、USB 復旧環境を確保します。バックアップをソースや公開添付ファイルに含めないでください。

[ソース版のビルド](SOURCE.md)を終えたら Linux 上で実行します。生成するのはローカルファイルだけです。最後の引数はパッケージ外の未作成の非公開ディレクトリです。

```bash
python3 -I tests/boot.py "$OUT/dist"
python3 -I deploy/prepare-boot.py "$OUT/dist" "$HOME/private/own-magisk.img" "$HOME/private/cepheus-trial"
```

スクリプトはカーネルのハッシュ、v1 ヘッダー、4096 バイトのページ、OS バージョン欄、起動引数の特徴、Magisk の initramfs 規約を検査します。テンプレートの ramdisk とコマンドラインを保持し、新しいカーネルで 1 か所だけの `skip_initramfs` を `want_initramfs` に変更してヘッダー ID を再計算し、`trial.img` を生成します。これだけで端末の同一性や ramdisk の出所は証明できません。入力を拒否されたらファームウェアとテンプレートを確認し直します。

パーティション形式の調査が必要な場合だけ、出力先を新しくして `--with-footer` を加えます。128 MiB の `boot-unsigned.img` が追加されます。このファームウェアのプロパティ順を保ち、同梱の AOSP ツールで SHA-256 フッターを作成して読み戻します。アルゴリズムは NONE でメーカー署名はありません。自己検査が示すのは内部の整合性です。どちらのイメージにも個人情報が含まれ得るため、ソースに同梱しないでください。

**中止すべき条件**　復旧方法が不明、機種やバージョンが違う、元のバックアップがない、動作中の版が未確認のいずれかならパーティション操作を続けません。ソース版には自動書き込み、vbmeta 変更、dtbo 書き込みのコマンドはありません。起動後は Android 端末で `uname -r` が `4.14.190-perf-mi9ds` であることを確かめ、`cat /proc/modules`、`cat /proc/mounts`、`getenforce`、起動時の警告とドライバーログを見ます。MIUI が表示されただけでは判定できません。指紋、輝度、通話、モバイルデータ、Wi-Fi、Bluetooth、録音と再生、充電、待機を個別に記録し、未検証の項目を推測で埋めないでください。

## 2. Droidspaces 内の Debian を設定する

Android の Droidspaces でバックエンドの権限設定と検査を済ませます。基準構成は 7.6.0、Debian 13 ARM64 を 1 つ、systemd、NAT、専用イメージです。端末とコンテナの起動、DNS、パッケージ取得を確認してから自動起動を有効にします。アプリで TCP 2222 をコンテナの 22 に転送し、信頼できる接続元に限定します。5901 は転送公開しません。GPU を使う場合は `enable_gpu_mode` を有効にし、汎用ハードウェアアクセスは無効のままにします。KGSL 対応の Mesa が必要で、標準パッケージで利用できるとは限りません。

Debian の管理端末で一般ユーザーと SSH サービスを確認します。既存の Mesa、保留パッケージ、変更予定を確認し、不足分だけを追加してください。新規環境の例です。

```bash
dpkg --print-architecture
systemctl is-system-running
apt-mark showhold
apt update
apt install openssh-server xfce4 dbus-x11 tigervnc-standalone-server tigervnc-tools xauth x11-utils x11-xserver-utils fonts-noto-cjk fontconfig mesa-utils python3 iproute2
fc-cache -f
```

Debian の一般ユーザーで専用の VNC パスワードを作ります。SSH やシステムのログインパスワードを使い回さないでください。

```bash
umask 077
mkdir -p "$HOME/.config/mi9-vnc"
tigervncpasswd "$HOME/.config/mi9-vnc/passwd"
```

`deploy/debian` をコンテナ内で管理者だけが管理する場所に置き、内容を確認してからコンテナの root で実行します。Droidspaces NAT、ARM64、systemd、一般ユーザーが必要です。同名ファイルがあると停止します。既存のデスクトップとは先に差分を確認し、動作中の構成に重ねてインストールしないでください。

```bash
cd deploy/debian
bash install.sh LINUX_USER
systemctl cat mi9-desktop.service
systemctl start mi9-desktop.service
sh check.sh
```

動作を確認したら、コンテナの管理者が `systemctl enable mi9-desktop.service` でデスクトップの自動起動を設定します。Android 起動後のコンテナ自動起動は Droidspaces 側の設定です。無効にするには `systemctl disable --now mi9-desktop.service`、調査には `journalctl -u mi9-desktop.service -b` を使います。フォントを替えても古いウィンドウのタイトルが四角のままなら、作業を保存して XFCE セッションを開き直してください。

## 3. PC から SSH で接続する

PC でこの端末専用の鍵を作成します。同じファイル名が未使用であることを確認してください。

```bash
ssh-keygen -t ed25519 -f ~/.ssh/mi9_lab_ed25519
```

コンテナの一般ユーザーの `~/.ssh/authorized_keys` に `.pub` の 1 行だけを追加します。ディレクトリとファイルの所有者をそのユーザーにし、権限をそれぞれ 700、600 にします。SSH 起動前に `sshd -t`、ホスト公開鍵の指紋、許可ユーザー、認証方式を確認し、接続時にも指紋を照合します。sshd が `127.0.0.1:5901` へのローカル転送を許可している必要があります。既存の SSH 認証設定は変更されません。

PC のホームに `deploy/ssh-config.example` をコピーし、ホストとユーザー名を置き換えて `~/.ssh/config` に統合します。`ssh mi9-lab` の接続を維持し、PC の VNC クライアントで `127.0.0.1` のポート `15901` に接続します。Xshell ではスマートフォンの LAN アドレス、ポート 2222、一般ユーザー、個人用秘密鍵を指定し、同じローカル転送を追加します。配布テンプレートはコンテナのループバックだけで待ち受けるため、端末上の AVNC にもトンネルが必要です。開発時のコンテナアドレスへの直接接続設定は含まれません。

一般ユーザーで `mi9-gpu` を実行してレンダラーを確認し、`mi9-gpu-check` で短いシェーダー試験とピクセル読み戻しを行います。KGSL へのアクセス、Mesa の対応、Adreno 640 の表示がそろって初めてハードウェア描画と判断します。ソフトウェア描画の比較には `mi9-software glxinfo -B` を使います。VNC サーバー側の描画は常にソフトウェアで、検出失敗時はアプリもソフトウェアに戻ります。GPU ノードを全員が書き込める状態にはしないでください。

---

次へ · [配布パッケージと対応するソース](TOOLS.md)

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)
