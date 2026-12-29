# Xiaomi Mi 9 に Magisk から RC1 を導入する

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)

**[端末で選択する ZIP](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip)** · [チェックサム](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/SHA256SUMS) · [インストーラーのソース](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) · [カーネルの全ソース](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) · [公開前の確認事項](REVIEW.md)

> [!WARNING]
> **Mi 9 の実機で RC1 カーネルによる MIUI の起動と日常使用を確認しました。** Magisk インストーラーは実験版です。書き込みとロールバックは模擬試験のみです。USB Fastboot で復旧できる方だけが対象です。すでにカスタムカーネルを使っている場合はここで止めてください。Linux を使いたいだけなら、まず今のカーネルが Droidspaces に対応しているか確かめてください。

端末の現在の boot を読み取り、Magisk の ramdisk を保持してカーネルを `4.14.190-perf-mi9ds` に差し替え、ヘッダーと検証情報を更新します。boot の手動抽出、パッチ処理、アップロードは不要です。Droidspaces、Debian、デスクトップは[別の手順](DEPLOY.md)で導入します。

## 対象条件

| 項目 | 必須条件 |
| --- | --- |
| 機種 | Xiaomi Mi 9 標準版 `cepheus`。9 Pro 5G と 9 SE を含む他機種は対象外です。 |
| システム | 中国版 MIUI `V12.5.6.0.RFACNXM`、Android 11、ARM64、ブートローダーのロック解除済み |
| 使用中の環境 | 純正カーネル `4.14.180-perf-gb24d113` に公式版 Magisk 31.1 のパッチを適用し、root 権限が有効 |
| パーティション | 非 A/B 方式、boot は 128 MiB。パーティション名、デバイスパス、イメージの構造がすべて一致 |
| 準備 | バッテリー残量 50% 超、データ領域に 1 GiB 以上の空きを推奨。個人データのバックアップ済みで、PC が USB Fastboot でこの端末を認識できること |

Magisk アプリだけを入れても条件は満たせません。未導入なら[公式の手順](https://topjohnwu.github.io/Magisk/install.html)を確認してください。同じ機種でも、別の端末で加工した boot は使わないでください。端末属性やチェックサムの書き換え、状態ファイルの削除、セキュリティ設定の緩和によって検査を通そうとしないでください。

## 1. ZIP を選択してバックアップを作る

インストーラーは改訂版 2（`versionCode=2`）を使用します。旧版 1 は純正カーネルの判定が誤っていました。

1. 信頼できる配布元から ZIP を取得し、展開や再圧縮はしません。Windows では `Get-FileHash .\Mi9-Cepheus-RC1-Magisk.zip -Algorithm SHA256` の結果を下の値と照合します。
2. **Magisk → モジュール → ストレージからインストール** で `Mi9-Cepheus-RC1-Magisk.zip` を選びます。MIUI システム更新、リカバリー、Magisk ホームのファイルにパッチを当てる機能は使いません。
3. `预检通过`（事前確認に合格）が表示されたら、以下の方法で元の boot を PC に保存します。この段階ではモジュールとバックアップが作られただけで、**boot への書き込みはまだ行われていません。** エラーがあれば止めます。

```text
751cabb0969f8e219a7b84a434587acb0679d1b57f5449a1e4dc438dbd65bf99  Mi9-Cepheus-RC1-Magisk.zip
```

## 2. 最初の再起動より前に PC で照合する

モジュールの短い説明には再起動後の書き出しにも触れていますが、事前確認時の案内に従い、**最初の再起動より前にコピーと照合を終えてください。**

保存場所はモジュール本体とは別の `/data/adb/mi9-cepheus-rc1/` です。ここにあるのは **この端末で導入直前まで使っていた Magisk 適用済み boot** です。未加工の純正イメージも別に保管してください。

- **手動**　信頼できる root 対応のファイルマネージャーで `boot-before.img` と `ready.sha256` を PC にコピーします。イメージは `134217728` バイトで、SHA-256 が `ready.sha256` の `boot-before.img` 行と一致する必要があります。`candidate.img` は書き込み予定の内容のハッシュを示す項目です。同名のファイルはありません。
- **Windows 用スクリプト（任意）**　[Android 公式 Platform-Tools](https://developer.android.com/tools/releases/platform-tools) と [BackupOnly.ps1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/BackupOnly.ps1) を使用します。実行前にスクリプトの SHA-256 を [RC1 の照合表](../../../releases/v1.0.0-rc1/SHA256SUMS)と照らし合わせてください。対象の 1 台だけを USB で接続し、信頼する PC に限り USB デバッグとシェルの root 要求を許可します。PowerShell でスクリプトのあるフォルダーに移動し、次の 2 つのパスを実在するものに置き換えます。同期されない非公開のローカルフォルダーに 1.5 GiB 以上の空きを確保してください。署名のないスクリプトの実行が制限されている場合は手動でコピーします。

```powershell
.\BackupOnly.ps1 -AdbPath 'C:\platform-tools\adb.exe' -Directory 'D:\PrivateBackups'
```

スクリプトは機種とファームウェアを確認し、上記 2 ファイルを読み取ります。boot パーティションには直接アクセスしません。成功すると `mi9-private-…` に `boot-before.img` と、そのファイルだけの `SHA256SUMS` が作られます。`UNVERIFIED.part` は使えません。**バックアップを検証できなければ書き込まないでください。**

照合できたら通常の再起動を 1 回行い、モジュールを有効にします。この時点では元のカーネルが使われます。起動に異常があれば先へ進みません。

## 3. 「操作」ボタンの意味

1. 起動完了後に Magisk のモジュール画面で `小米 9 RC1 内核`（Mi 9 RC1 カーネル）を探します。最初の「操作」（Action）は確認処理を行い、警告を表示して今回の起動セッションに確認状態を記録します。`尚未刷写。再次操作将直接修改 boot 分区` は未書き込みで、次の操作で boot が変更されるという警告です。
2. PC 上に検証済みのバックアップがあり、自力で復旧でき、書き込む意思がある場合だけ、警告が出てから **3～90 秒以内** にもう一度押します。再確認に合格すると直ちに boot に書き込みます。電源を維持し、終了や再起動をしないでください。取り消す場合は操作せず 90 秒を超えるまで待ちます。次回は再び警告が表示されます。連打しないでください。
3. `boot 写入和读回一致，尚未重启。`（書き込みと読み戻しが一致、再起動は未実行）とモジュールの正常終了を両方確認したときだけ、手動で再起動します。MIUI で `uname -r` が `4.14.190-perf-mi9ds` であることを確認し、Magisk、Wi-Fi、カメラ、モバイルデータ、コンテナを点検します。ホーム画面が開いただけでは切り替わったと判断できません。

## 失敗時の復旧

| 状態または実際の表示 | 対処 |
| --- | --- |
| 事前確認失敗、または最初の操作で中止 | それ以上押さず、書き込みに入っていないことを確認した場合だけモジュールを外せます。バックアップは残します。 |
| `写入失败。已恢复原 boot 并读回确认。` | 書き込み失敗後の復元と読み戻し確認が完了しています。再試行を止め、表示内容を保存し、復旧条件を再確認します。 |
| `危险：恢复未验证。`、`读回一致但关闭异常。`、異常終了、結果不明 | 復旧未確認または終了処理の異常です。**通常の再起動も再試行もしないでください。** 電源を維持し、外部バックアップを保全して USB Fastboot での復旧に備えます。 |
| 起動できない、または元のカーネルに戻したい | ブートローダーの Fastboot に入り、PC で製品名が `cepheus` と一致することを確認します。この端末自身の `boot-before.img` の SHA-256 を再照合し、その完全なバックアップだけを同じ端末の `boot` に戻します。機種、バックアップ、端末の状態に疑問があれば中止します。 |

**モジュールを削除しても元のカーネルには戻りません。** 書き込み後は重複実行が禁止されます。処理記録の削除、ZIP や `Image-dtb` の直接書き込み、データ消去、他のパーティションへの書き込み、ブートローダーの再ロックは行わないでください。

## 検証できた範囲

- [Windows 版](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip)と同じカーネルを使います。MIUI イメージ、個人の boot、Magisk 本体は含みません。自動再起動や起動時の書き込みタスクはありません。確認には [Magisk のモジュール操作機能](https://topjohnwu.github.io/Magisk/guides.html)を使います。
- ARM64 QEMU、模擬プロパティ、仮想 GPT、合成 ramdisk で試験しました。全領域を読み戻し、AOSP ツールで署名のない内部記述子、ダイジェスト、カーネル、ramdisk を確認しました。仮想パーティションの前後は不変です。メーカー署名はありません。
- 一度だけ書き込み障害を起こした試験では元の 128 MiB と完全一致するまで復元できました。障害が続くと復旧未確認となり、再実行が止まります。停電、プロセス終了、ハードウェア障害で起動できなくなる可能性は残ります。Windows での書き出しはオフラインの模擬転送で検査しました。
- 実機上の Magisk 画面、実際の権限、UFS への書き込み、RC1 のコールドブート、外部バックアップからの復旧は未確認です。[検証結果](STATUS.md)を確認し、安定版として扱わないでください。

---

次へ · [Windows で自分の端末用の起動イメージを作る](WINDOWS.md)

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)
