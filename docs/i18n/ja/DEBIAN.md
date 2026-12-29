# Debian の運用記録

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)

Android が安定して起動し、Droidspaces の必須項目の検査に合格していることを前提とします。各節は単独でも使えます。**コマンドを実行する場所を先に確認してください。** `mi9` は任意の例です。`PHONE_LAN_IP`、`DEBIAN_NAT_IP`、`LINUX_USER` などは実際の値に置き換えます。

## 1. 最小構成で初回起動する

**Android の Droidspaces アプリで作業します。** [公式のインストール手順](https://www.droidspaces.org/docs/installation-android.html)に従い、root の許可とバックエンドの状態を確認し、必要な再起動を済ませます。端末と同じアーキテクチャの rootfs を 1 つ作成しました。ここでは Debian 13 ARM64 のみを使用し、コンテナ内の XFCE と TigerVNC を端末の AVNC で開きました。

| 設定 | 試験時の値 | 理由 |
| --- | --- | --- |
| コンテナ名とホスト名 | 両方 `mi9` | サービスと接続先を識別しやすい |
| ネットワーク | NAT、後でアドレスを固定 | 先に DNS と外部接続を試し、その後で受信経路を追加 |
| ストレージ | 内部ストレージに 8 GiB の ext4 スパースイメージ | 上限と実使用量を区別。Docker の負荷を増やす場合は追加容量が必要 |
| 実行方式 | 既定の特権コンテナ、SELinux Enforcing | 信頼できるアプリのみ実行。非特権での全サービスは未検証 |
| Android ストレージと汎用ハードウェアアクセス | 両方無効 | グラフィックスの段階で GPU だけ許可 |
| リソース階層 | cgroup v1 | ホストと systemd の版で判断し、別環境にそのまま転用しない |
| 自動起動 | 安定するまで無効 | 起動、停止、再接続を先に確認 |

以下は **7.6.0 の設定の抜粋** です。`container.config` 全体を置換する用途には使えません。アプリまたは同版の CLI で設定し、自動生成されたパス、アドレスなどを保持します。rootfs によってプリインストール済みソフトも違います。

```ini
net_mode=nat
use_sparse_image=1
sparse_image_size_gb=8
force_cgroupv1=1
enable_android_storage=0
enable_hw_access=0
selinux_permissive=0
```

v1 の cpu、cpuset、memory、freezer などの利用を確認し、`env_file` でコンテナの環境ファイルを指定しました。`SYSTEMD_CGROUP_ENABLE_LEGACY_FORCE=1` を独立した 1 行として入れます。作業を保存し、設定保存後にコンテナを再起動します。ここでは systemd 257 を使いました。[systemd 258 のリリースノート](https://github.com/systemd/systemd/releases/tag/v258)で旧階層対応の削除が明記されています。

**Debian 端末で次を読み取ります。** Android シェルでは PID 1 は Android の init です。

```sh
cat /etc/os-release
dpkg --print-architecture
ps -p 1 -o comm=
systemd --version | head -n 1
systemctl is-system-running
systemctl --failed --no-pager
cat /proc/1/cgroup
findmnt -t cgroup,cgroup2
df -h /
ip -4 -br addr show dev eth0
ip -4 route show default
getent hosts deb.debian.org
```

ここでは `arm64`、`systemd`、`running`、失敗ユニット 0 を確認しました。`eth0` のアドレスと後で Docker が作る `docker0` は区別します。SSH や VNC に問題があれば、ここに戻ってアドレス取得を確認します。

## 2. 回線に合うパッケージ取得先を選ぶ

**Debian の root 端末で作業します。** `/etc/apt/sources.list` と `/etc/apt/sources.list.d/` の使用中のファイルを調べます。ここでは deb822 形式の `debian.sources` を使用しました。[Debian の sources.list マニュアル](https://manpages.debian.org/trixie/apt/sources.list.5.en.html)に各フィールドの説明があります。

1. リリース、アーキテクチャ、署名鍵ファイルを確認し、原本を設定ディレクトリの外にバックアップします。既存コンポーネント、`Signed-By`、セキュリティ更新を維持します。
2. **同じリリース、同じアーキテクチャ、同じファイル** で転送時間と `InRelease` の日付を比較し、APT で署名とパッケージのハッシュを検査します。ping だけで選びません。
3. 今回はメインと `trixie-updates` に[清華大学の Debian ミラー（中国語）](https://mirrors.tuna.tsinghua.edu.cn/help/debian/)、セキュリティ更新に Debian 公式を選びました。地域や回線ごとに実測してください。
4. 並行しているインストールの終了を待って索引を更新し、候補の出所を調べます。以下ではアップグレードを実行しません。

```sh
apt-get -o APT::Update::Error-Mode=any update
apt-cache policy hardinfo2 fastfetch
apt-get --simulate install hardinfo fastfetch
```

使用した URI は Debian 13 専用です。他のリリースに混在させないでください。

| Suites | URIs |
| --- | --- |
| `trixie trixie-updates` | `https://mirrors.tuna.tsinghua.edu.cn/debian` |
| `trixie-security` | `https://deb.debian.org/debian-security` |

変更時はまだ低速の転送中で、dpkg による展開前と確認して許可を得て中止しました。ロックの解放後、未完の 1 ファイルだけを削除し、完成済みの 20 個を保持しました。この環境では `docker-clean` が更新時にキャッシュを削除するため、今回は索引更新だけで一時的に除外し、インストール後は元の処理を維持しました。**APT のロックファイルを手動削除したり、dpkg の設定中に電源を切ったりしないでください。**

## 3. バックグラウンドサービスを先に検査する

**Debian 端末で作業します。** 手元にあるソフトと版を確認してから必要なものを選びます。特に独自グラフィックスドライバーの rootfs では既存 Mesa とデスクトップの依存、バージョンを調べます。

| 用途 | パッケージまたはコマンド | 最低限確認する動作 |
| --- | --- | --- |
| SSH | `openssh-server` | 一般ユーザーが自分の鍵で UTF-8 端末にログインできる |
| グラフィックス | `xfce4-session`、`tigervnc-standalone-server`、`fonts-wqy-microhei` | デスクトップが表示され、入力が反映され、タイトルの中国語が読める |
| Java | `openjdk-21-jre-headless` | 実際のアプリが複数回の要求に応答する |
| Docker | `docker.io` | ARM64 タスク、ボリュームの永続性、ループバックの転送ポート |
| システム情報 | `hardinfo`、`fastfetch` | メニューの `硬件信息`（ハードウェア情報）、端末のカーネルと CPU 表示 |

```sh
java -version
systemctl is-active ssh
systemctl is-active docker
systemctl --failed --no-pager
```

**Docker の管理権限がある Debian 端末で実行します。** 次のコマンドはデーモンに問い合わせるだけで、イメージを取得しません。一般ユーザーからソケットが使えないときは既存の管理者端末で確認し、試験目的でソケット全体の権限を緩めないでください。

```sh
docker version
docker info --format '{{.Architecture}} {{.Driver}} {{.CgroupDriver}} {{.CgroupVersion}}'
```

この端末では `aarch64 overlay2 cgroupfs 1` でした。レジストリへの接続と実行能力を分けるため、確認済みの静的 ARM64 BusyBox からローカルの一時イメージを作りました。最初のタスクで名前付きボリュームに目印を書き、次のタスクで読み、最後にブリッジ経由の一時 HTTP サービスを Debian のループバックにだけ転送しました。終了後は自分で作ったリソースだけを片付けました。[Docker の実行オプション](https://docs.docker.com/engine/containers/run/)も参照してください。

Java のテストもループバック限定です。クライアントでアーキテクチャ、Java メジャー版、要求番号を確認すれば、初回の後の障害や再起動も検出できます。

## 4. 3 種類のアドレスを区別して同じデスクトップに接続する

以下は開発機の構成です。配布テンプレートではループバック待ち受けと PC 側ポート `15901` を使うため、[RC1 の導入手順](DEPLOY.md)を参照してください。

| アドレス | 直接使える場所 | 試験時の用途 |
| --- | --- | --- |
| `PHONE_LAN_IP` | 端末に到達できる家庭内 LAN | PC からスマートフォンの SSH 転送ポートに接続 |
| `DEBIAN_NAT_IP` | Android および経路を持つコンテナ内プロセス | 端末の AVNC と SSH サーバーからの VNC 転送先 |
| `127.0.0.1` | 現在の端末またはネットワーク名前空間 | PC の VNC から同じ PC の SSH 転送入口へ接続 |

**Droidspaces と Debian 管理端末で作業します。** NAT アドレスを固定し `port_forwards=2222:22/tcp` を設定しました。信頼できる LAN と必要な端末内の経路に限定します。Debian の一般ユーザーの `authorized_keys` に本人の公開鍵を追加し、新しい接続を確認してから認証を制限します。端末上の管理画面を使える状態で残します。ここでは root のリモートログインを許可していません。

**PC で作業します。** [Windows OpenSSH の鍵管理](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_keymanagement)に従って専用鍵を作り、同名設定がないと確認してホームの `.ssh/config` に独立したホスト設定を追加します。`mi9_ed25519` は秘密鍵の名前の例です。秘密鍵をクライアントに保管し、サーバーには公開鍵だけを登録します。

```sshconfig
Host mi9
    HostName PHONE_LAN_IP
    Port 2222
    User LINUX_USER
    IdentityFile ~/.ssh/mi9_ed25519
    IdentitiesOnly yes
    ServerAliveInterval 30
```

初回は表示されたホスト鍵の指紋を、端末から独立して取得した同じアルゴリズムの指紋と照合します。Ed25519 の例は Debian 管理端末で `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` です。変更の警告があればアドレス、再インストール履歴、接続先の正当性を調べます。

```sh
ssh mi9
```

FinalShell では新しい SSH セッションに端末アドレス、転送ポート、Debian の一般ユーザーを設定します。公開鍵認証を選び、秘密鍵欄で自分のクライアント鍵を取り込みます。保存したセッション名と OpenSSH の別名は個別に管理します。[FinalShell の画面例（中国語）](https://docs.dmit.io/zh/guide/instance/connect/finalshell)

### VNC の待ち受けを確認する

**Debian 端末で確認します。** 一般ユーザーの XFCE と TigerVNC の表示番号 `:1`、ポート `5901` を使用しました。コンテナ内部アドレスだけにバインドし、端末側ゲートウェイとローカル経路に限定して VNC 専用認証を設定しました。ルーターでポートを公開しないでください。

```sh
ss -ltn | grep -E ':(22|5901)[[:space:]]'
pgrep -x Xtigervnc
pgrep -x xfce4-session
pgrep -x xfwm4
```

- **端末**　AVNC の接続先は `DEBIAN_NAT_IP` の `5901` です。デスクトップと Debian ユーザーのパスワードを分けます。
- **PC**　SSH サーバーでローカル転送と指定先の `5901` が許可されていることを確認します。`DEBIAN_NAT_IP` を置き換え、別の PC 端末で以下のトンネルを維持し、VNC から `127.0.0.1` の既定ポート 5900 に接続します。転送先に接続するのは SSH サーバーです。VNC が内部アドレスだけで待ち受けていれば、転送先にコンテナのループバックを指定してもつながりません。

```sh
ssh -N -T -o ExitOnForwardFailure=yes -L 127.0.0.1:5900:DEBIAN_NAT_IP:5901 mi9
```

ビューアーを閉じること、トンネルを停止すること、XFCE セッションを終了すること、Debian を停止することはそれぞれ違います。離席するだけならビューアーを切断します。セッションを終了すると内部のアプリは閉じますが、systemd が個別に管理するサービスは継続できます。

## 5. 中国語が四角で表示される場合

**XFCE の一般ユーザー端末で確認します。** locale とフォント選択を確認し、実際の描画プロセスを調べます。起動がフォント導入の前か後かでも挙動が異なります。

```sh
locale
fc-list :lang=zh family | head
fc-match 'sans-serif:lang=zh-cn'
fc-match 'monospace:lang=zh-cn'
xfconf-query -c xsettings -p /Gtk/FontName
xfconf-query -c xfwm4 -p /general/title_font
```

今回は `zh_CN.UTF-8`、WenQuanYi Micro Hei 10、等幅 Micro Hei 10、タイトルは Micro Hei 太字 9 です。フォントの一致を確認したらアプリ、該当するデスクトップ部品の順に再起動し、必要なら作業を保存して XFCE に再ログインします。同じ語をタイトル、本文、端末で比較します。中国語入力は別に設定します。

## 6. 仮想ディスプレイとアプリの高速化を分けて調べる

**Droidspaces の設定、Debian サービス、デスクトップ端末を使います。** `enable_gpu_mode=1` とし、`enable_hw_access=0` を維持しました。一般ユーザーが GPU ノードにアクセスできるグループに属するか確認し、変更後はログインし直します。全員への書き込み許可は避けます。[Droidspaces の表示と GPU の説明](https://www.droidspaces.org/docs/graphics-and-audio.html)を参照してください。

**最初に仮想画面を起動します。** Xtigervnc プロセスだけに `LIBGL_ALWAYS_SOFTWARE=1` と `GALLIUM_DRIVER=llvmpipe` を与え、`-rendernode ""` を使いました。[使用した TigerVNC](https://manpages.debian.org/trixie/tigervnc-standalone-server/Xtigervnc.1.en.html) では空のパスが DRI3 レンダーノードの自動選択を無効にします。他の認証、待ち受け、セッション引数は維持します。

**次にデスクトップの一般ユーザーで描画環境を確認します。** この rootfs の Mesa は KGSL に対応しています。Debian のパッケージ登録と実際のドライバーの版が異なることがあります。変更前に `apt-mark showhold`、ICD ファイル、デバイス権限、レンダラーを確認します。

```sh
id
ls -l /dev/kgsl-3d0
ls /usr/share/vulkan/icd.d/
apt-mark showhold
glxinfo -B
```

**3 番目は現在の端末の子プロセスに限って試します。** 以下はこの端末の Vulkan ICD ファイル名です。同名ファイルがなければビルドとインストール先を確認します。通常の Debian に環境変数を設定するだけでは KGSL の実装を追加できません。

```sh
(
    unset LIBGL_ALWAYS_SOFTWARE
    export MESA_LOADER_DRIVER_OVERRIDE=zink
    export GALLIUM_DRIVER=zink
    export LIBGL_KOPPER_DRI2=true
    export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/freedreno_icd.aarch64.json
    export MESA_VK_WSI_DEBUG=sw
    glxinfo -B
)
```

[Mesa Zink](https://docs.mesa3d.org/drivers/zink.html) が OpenGL を Vulkan に変換し、[Turnip](https://docs.mesa3d.org/drivers/freedreno.html) が Adreno で Vulkan を処理します。共有メモリーを使う表示と GPU 描画は両立します。ここで使った版は OpenGL 文字列で `Mesa 27.0.0-devel` でした。別の版で同じ引数が使える保証はありません。

**最後にソフトウェア描画と空白画面を除外します。** XFCE の前にタイムアウト付きでレンダラーを調べ、失敗時はソフトウェア描画を維持してログイン不能を避けます。成功した場合だけ XFCE と新しいアプリに変数を継承させました。以下は端末再起動後の一般ユーザー環境での RGB です。

| フレーム | OpenGL 読み戻し | X11 ウィンドウ | 背景 |
| --- | --- | --- | --- |
| 1 | (55, 209, 166) | (55, 209, 166) | (20, 37, 57) |
| 2 | (243, 157, 59) | (243, 157, 59) | (20, 37, 57) |

小さなウィンドウに色を替えて三角形を 2 回描画し、描画後に三角形の内部と背景を採取します。`glReadPixels` とウィンドウの読み出しを照合し、レンダラー、`Accelerated`、同じプロセスの KGSL ハンドルも記録します。Vulkan から直接問い合わせても Turnip Adreno 640 が認識されました。動画エンコード、ネットワーク越しの画質、VNC のフレームレートは別試験が必要です。

## 7. 自動起動は最後に有効にする

`run_at_boot=1` は端末からコンテナを起動する設定です。内部の SSH、Docker、デスクトップは別々に起動を設定します。デスクトップは一般ユーザーのサービスとして専用ランタイムディレクトリと X 認証ファイルを使いました。`eth0` に必要な IPv4 とデフォルトルートがそろうまで最大約 45 秒待ち、再試行回数を制限します。`mi9-desktop` はこの端末用のサービス名で、公式の新規環境には元からありません。

最後にコンテナを通常停止してからスマートフォンを通常再起動します。起動 ID が変わり、Droidspaces に自動起動が表示され、手動でコンテナに入らず PC から SSH で接続できることを確認し、サービス、VNC、GPU を調べます。今回の確認は最初のロック解除後までです。ロック解除前の無人運転は未検証です。

---

次へ · [段階別チェックリストとトラブルシューティング](CHECKLIST.md)

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)
