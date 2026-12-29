# カーネル設定とビルドの記録

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)

この `cepheus` に影響した違いを記録し、移植先で比較試験を設計できるようにしました。表は実際の設定 4 つから抽出しています。**defconfig の断片としてそのまま適用しないでください。** 1 つの変更でも他の設定、構造体のレイアウト、モジュールのバージョン、Android の互換性検査に影響します。

## 4 段階で 59 項目を比較

| 列 | 値の出所 |
| --- | --- |
| 純正 | MIUI `V12.5.6.0.RFACNXM` の `/proc/config.gz`。同版の純正 boot の組み込み設定と一致 |
| 初回ビルド | `cepheus_defconfig` を Kconfig で解決した最初の設定。PC でのビルドのみ |
| 起動 1 | 実機の最初の一時起動後。最初の候補の `.config` とバイト単位で一致 |
| 起動 2 | 実機の 2 回目の一時起動後。最終ビルドの `.config` とバイト単位で一致。正式導入後にもカーネルを再確認 |

`y` は組み込み、`m` はモジュール、`n` は明示的な無効、`—` は項目の記載がないことを示します。純正設定に `QCA_CLD_WLAN` はありませんが、端末では `wlan` がロードされています。外部ビルドは別に調べ、空欄を一律に非対応と判断しないでください。`SYSVIPC_COMPAT` と `SYSVIPC_SYSCTL` は 2 回目に依存関係の変化で消えました。

### 名前空間とシステムコール

| 項目（`CONFIG_` を省略） | 純正 | 初回ビルド | 起動 1 | 起動 2 |
| --- | :---: | :---: | :---: | :---: |
| `NAMESPACES` | y | y | y | y |
| `PID_NS` | n | n | y | y |
| `IPC_NS` | — | — | y | y |
| `USER_NS` | n | n | y | y |
| `UTS_NS` | y | y | y | y |
| `NET_NS` | y | y | y | y |
| `POSIX_MQUEUE` | n | n | y | y |
| `SYSVIPC` | n | n | y | n |
| `SYSVIPC_COMPAT` | — | — | y | — |
| `SYSVIPC_SYSCTL` | — | — | y | — |
| `SECCOMP` | y | y | y | y |
| `SECCOMP_FILTER` | y | y | y | y |

### 制御グループとリソース

| 項目（`CONFIG_` を省略） | 純正 | 初回ビルド | 起動 1 | 起動 2 |
| --- | :---: | :---: | :---: | :---: |
| `CGROUPS` | y | y | y | y |
| `CGROUP_PIDS` | n | n | y | y |
| `CGROUP_DEVICE` | n | n | y | y |
| `CGROUP_FREEZER` | y | y | y | y |
| `CGROUP_CPUACCT` | y | y | y | y |
| `CGROUP_NET_PRIO` | n | n | y | y |
| `CGROUP_BPF` | y | y | y | y |
| `CPUSETS` | y | y | y | y |
| `MEMCG` | y | y | y | y |
| `MEMCG_SWAP` | y | y | y | y |
| `CGROUP_SCHED` | y | y | y | y |
| `FAIR_GROUP_SCHED` | y | y | y | y |
| `CFS_BANDWIDTH` | — | — | — | — |
| `SCHED_WALT` | y | y | y | y |

### ストレージとデバイス

| 項目（`CONFIG_` を省略） | 純正 | 初回ビルド | 起動 1 | 起動 2 |
| --- | :---: | :---: | :---: | :---: |
| `BLK_DEV_LOOP` | y | y | y | y |
| `BLK_DEV_DM` | y | y | y | y |
| `DM_VERITY` | y | y | y | y |
| `EXT4_FS` | y | y | y | y |
| `OVERLAY_FS` | y | y | y | y |
| `TMPFS_XATTR` | y | y | y | y |
| `DEVTMPFS` | n | n | n | n |
| `EXFAT_FS` | — | — | m | m |
| `TRUSTY` | y | — | y | y |
| `SECURITY_SELINUX` | y | y | y | y |

### ネットワークと Docker

| 項目（`CONFIG_` を省略） | 純正 | 初回ビルド | 起動 1 | 起動 2 |
| --- | :---: | :---: | :---: | :---: |
| `VETH` | y | y | y | y |
| `BRIDGE` | y | y | y | y |
| `BRIDGE_NETFILTER` | m | y | y | y |
| `NETFILTER_XT_MATCH_ADDRTYPE` | n | n | y | y |
| `NETFILTER_XT_MATCH_CONNTRACK` | y | y | y | y |
| `IP_NF_NAT` | y | y | y | y |
| `IP_NF_TARGET_MASQUERADE` | y | y | y | y |
| `NF_TABLES` | n | n | y | y |
| `IP6_NF_NAT` | n | n | y | y |
| `MACVLAN` | n | n | y | y |
| `VXLAN` | n | n | y | y |
| `TUN` | y | y | y | y |

### モジュール、表示、実機での読み戻し

| 項目（`CONFIG_` を省略） | 純正 | 初回ビルド | 起動 1 | 起動 2 |
| --- | :---: | :---: | :---: | :---: |
| `MODULES` | y | n | y | y |
| `MODVERSIONS` | y | — | y | y |
| `MODULE_UNLOAD` | y | — | y | y |
| `MODULE_FORCE_LOAD` | n | — | n | n |
| `MODULE_FORCE_UNLOAD` | n | — | n | n |
| `MODULE_SIG` | n | — | n | n |
| `QCA_CLD_WLAN` | — | y | m | m |
| `QCOM_KGSL` | y | y | y | y |
| `DRM_MSM` | y | y | y | y |
| `IKCONFIG` | y | y | y | y |
| `IKCONFIG_PROC` | y | y | y | y |

## 一緒に固定しておく入力

| 入力 | この構成 | 移植先での確認 |
| --- | --- | --- |
| カーネル | [kmou424、miui-r-base](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) `073dc077f092` | 機種の defconfig、パネル、ボード API、DTB/DTBO の組合せ、起動引数 |
| 無線 | [MiCode WLAN、vayu-r-oss](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) `31ccc834535a` | ビルド条件、版、要求されるファームウェア、設定、端末固有の較正データ |
| コンテナの比較対象 | [Droidspaces v7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) `863eed3ccdef` | 同版の CLI で機能を検査し、必須項目と任意項目を記録 |
| ツールチェーン | Ubuntu 22.04、Clang/LLD 14、GNU AArch64 と ARM クロスツール、DTC、libufdt、kmod、e2fsprogs | ホスト依存、ビルド ID、合成スクリプト、パッチ順、独立した再ビルド結果 |
| Android の検査 | 同版の MIUI 一式と端末のマニフェスト、Android 11 `android-11.0.0_r48` の libvintf | 初期 API レベル、対象 FCM、システムと vendor/ODM マニフェストの完全性 |

### ソースから有効な設定を取得する

次は Linux のビルド環境がすでにある場合の**設定解決例**です。対象カーネルのソースルートで新しい出力先を使い、古いオブジェクトの影響を避けます。基準設定を得る例だけで、本プロジェクトのカーネル全体は生成できません。

```bash
set -eu
out=$(mktemp -d)
export ARCH=arm64 SUBARCH=arm64
export CROSS_COMPILE=aarch64-linux-gnu-
export CROSS_COMPILE_ARM32=arm-linux-gnueabi-
export CROSS_COMPILE_COMPAT=arm-linux-gnueabi-
export CLANG_TRIPLE=aarch64-linux-gnu-
make O="$out" CC=clang LD=ld.lld HOSTCC=gcc HOSTCXX=g++ PYTHON=python3 cepheus_defconfig
make O="$out" CC=clang LD=ld.lld HOSTCC=gcc HOSTCXX=g++ PYTHON=python3 olddefconfig
printf 'Resolved configuration at %s/.config\n' "$out"
```

変更を 1 組ずつ適用して `olddefconfig` を実行し直し、出力を比較します。項目が消えた場合は `depends on`、`select` と実装の有無を調べます。初版では旧 DTC、イメージ作成スクリプト、組み込み設定の機種判定も修正しました。元のツリーと段階別の差分を別々に保存すれば、同じツリーを繰り返し変更した後でも効果を追いやすくなります。

### 非 GKI 向けの 2 つのパッチ

[Droidspaces の設定ガイド](https://www.droidspaces.org/docs/kernel-configuration.html)を出発点に 7.6.0 の 2 件を確認しました。

- `xt_qtaguid` 用の `net/netfilter/xt_qtaguid.c` がこのツリーには存在しません。適用対象外と記録し、パッチのために実装を足すことはしませんでした。
- 従来の Android cpuset は `noprefix` です。元のクライアントは `cpus`、他のソフトは `cpuset.cpus` を探します。従来階層の元ファイルを維持し、コントローラーごとに接頭辞付きの別名を提供して、作成失敗時と削除時の後処理も行います。マウント、値の読み取り、アンマウント、再作成を試験しました。名前の互換性を補うだけで、足りないコントローラーは追加されません。

実際には `DEVTMPFS=n` を維持しました。この版とデバイスノードの準備方法では PC 試験で必須項目を満たしました。任意の devtmpfs、新しいマウント API、ID マップ付きバインド、CPU 上限などはありません。他のカーネルにこの設定を勧めるものではなく、すべてのリソース上限を試験したわけでもありません。

## ドライバーボリュームに 2 回のリンクが必要な理由

初回に作ったモジュールをカーネルに戻すと再リンクが起きます。最終カーネル、対応モジュール、検査用シンボル表が一致し続けるかを次の順で確認しました。

1. **対象ファームウェアの一覧。** ディスク上の名前、内部名、要求名、契機を分けます。`qca_cld3_wlan.ko` はロード後 `wlan` です。純正スクリプトと索引から未ロードの任意モジュールを含め依存を展開します。
2. **完全ビルド後にシンボルを確認。** 実際の設定でカーネルとモジュールのエクスポートを生成し、全インポートの名前、提供元、バージョンを照合します。両ラウンドに 12,744 シンボルずつあり、8,656 件のバージョン検査値が変わりました。名前、件数、バージョン文字列だけでは見落とします。`modules_prepare` だけでは MODVERSIONS に必要な完全な表を生成できません。[Kbuild のモジュール説明](https://docs.kernel.org/kbuild/modules.html)を参照してください。
3. **ファイルシステムを作成。** 音声 26 個と他の 8 個を読み取り専用ボリュームに入れ、`modules.dep`、`modules.alias`、`modules.softdep`、`modules.load`、モード、所有者、SELinux ラベルを照合します。ディレクトリやラベルの誤りはシンボル検査前に問題になります。
4. **組み込みと再リンク。** 圧縮ボリュームを入れて再リンク後、エクスポート表とモジュールファイルを比較します。インターフェースや内容が変わればビルド工程に戻ってそろえます。最後に独立したビルドでもう一度検査しました。
5. **完成品から取り出して検査。** 起動イメージからカーネル、4 個の DTB、ramdisk を取り出し、カーネルからボリュームを抽出してデータ 8,192 ブロック、検証ツリー 65 ブロック、38 ファイル、インポート 3,243 件を確認します。これは自作ボリュームの整合性確認であり、メーカー署名ではありません。

Linux ホストで自分の `.ko` を用意したら、`KO` を調べるモジュール、`OUT` を対応するカーネル出力先として、読み取り専用の検査を行えます。

```bash
modinfo -F name "$KO"
modinfo -F vermagic "$KO"
modinfo -F depends "$KO"
modprobe --dump-modversions "$KO" | grep -w module_layout
awk '$2 == "module_layout" {print $1, $2, $3}' "$OUT/Module.symvers"
```

最後の 2 行は簡易検査です。空の結果なら `CONFIG_MODVERSIONS`、ツールの版、ファイルの出所を確認します。1 件の一致だけで済ませず、すべてのインポートとモジュール間の依存を調べます。[Debian kmod の modprobe マニュアル](https://manpages.debian.org/trixie/kmod/modprobe.8.en.html)にこの読み取り専用モードがあります。

## 最初の要求に間に合わせる初期マウント

4 個のベースツリーそれぞれに、初期状態が無効の `/firmware/android/fstab/cepheusmods` ノードを加えました。既存ノードとプロパティは変更していません。自作 DTBO は 1 項目、純正は 20 項目あり、互換性がないため純正 DTBO を残します。

- 最初にプラットフォームとボリュームのメタデータを照合します。読み取り専用ブロックデバイスは内容を提供し、自分ではモジュールをロードしません。
- 独立した読み取り専用 dm-verity マッピングを確立し、既存のマッピングと衝突しない場合に限り新しいマウント項目を公開します。番号はこの端末固有です。
- Android の初期処理が `ro,nosuid,nodev,noexec` で `/vendor/lib/modules` にマウントします。[Android 11 の fstab 処理](https://android.googlesource.com/platform/system/core/+/refs/heads/android11-release/fs_mgr/fs_mgr_fstab.cpp)と [Magisk の起動段階](https://topjohnwu.github.io/Magisk/guides.html)が時期の判断に役立ちます。
- 記録するのはモジュールの実行状態への出入りです。記録処理がロードを引き起こすことはありません。想定した読み取り専用マッピングがなければ新規項目は公開しません。比較試験ではこの状態で旧モジュールが衝突したため、復旧経路を別途用意します。

最終ボリュームは圧縮時約 5.17 MiB、展開時 32.25 MiB で、カーネルとマッピングにも容量が要ります。起動ヘッダーを調べる際にはストレージ、ARM64 カーネルが指定するロードメモリー、実行時の使用量を区別します。`boot.img` のサイズだけでは後の 2 つを評価できません。

## 4 組のシミュレーション記録

最終成果物を展開し直して同版の純正オーバーレイを使い、厳しい条件で再試験しました。時刻は QEMU シリアル出力の値で、同じ試行内の順序比較に限ります。

| ベースツリー | マウント完了 | 純正音声スクリプト開始 | 時間差 | 音声のみ / exFAT 追加後 |
| --- | ---: | ---: | ---: | ---: |
| SM8150P v1 | 14.04 s | 29.64 s | 15.60 s | 26 / 27 |
| SM8150 v1 | 14.65 s | 29.94 s | 15.29 s | 26 / 27 |
| SM8150P v2 | 14.21 s | 29.50 s | 15.29 s | 26 / 27 |
| SM8150 v2 | 14.49 s | 30.41 s | 15.92 s | 26 / 27 |

専用ローダーによる別試験ではボードごとに 67 回要求し、最終的に異なる 34 モジュールが動作しました。MIUI 全体の起動条件を経由していません。実機で採取した稼働数は 29 です。3 つはそれぞれ数え方が異なります。

初期に「初回読み取り」のログが重複し、厳格な検査で失敗とした回があります。記録を保存し、同じ条件で 4 組を再試験しました。このようなときはマウント数、各モジュールの登録イベント、プロセスの終了状態を合わせて確認します。ログ行の回数だけで二重ロードと断定できません。

## 独立して再ビルドするために必要なもの

この記録だけでは、審査済みパッチ、固定したツールチェーン、ボード移植コード、ボリュームの生成と検査、交換可能なファームウェア入力、起動イメージ作成規則、独立ビルドの説明が不足していました。上流のクローンと表の設定変更だけではこの初期マウントは実現できません。現在の配布内容は[RC1 ソース](SOURCE.md)と[ビルド手順](BUILD.md)を確認してください。

残る課題はコンパイル警告、一部の MIUI 独自スケジューラー API の差、アンプと表示の長期回帰、RTIC データの欠如、未実施の実機復旧試験です。

---

次へ · [Debian の運用記録](DEBIAN.md)

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)
