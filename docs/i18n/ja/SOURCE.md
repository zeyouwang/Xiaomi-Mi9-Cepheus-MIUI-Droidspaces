# MIUI を残して Mi 9 で Droidspaces と Debian を動かす

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)

この RC1 には Mi 9 `cepheus` のカーネル全体、独立した WLAN のソース、パッチ、オフラインビルド用ツール、導入例が含まれます。対象は中国版 MIUI `V12.5.6.0.RFACNXM`、Android 11、Magisk 31.1、Droidspaces 7.6.0 です。書き込み可能なイメージは同梱していません。

**進捗**　配布版 `4.14.190-perf-mi9ds` は PC でのコンパイル、モジュールの整合性検査、デバイスツリー検査、模擬起動イメージ作成まで完了しました。開発時の構成では 1 台で MIUI、Debian、デスクトップを動かしています。RC1 の実機テストは未実施で、別の端末、同一 SoC の機種、別ファームウェアでの起動は確認していません。

## 作業を始める

Linux または WSL 2 の Linux ファイルシステムで展開します。Windows 上の `kit` だけが見えている場合は閲覧用コピーです。同じ階層の `.tar.gz` に全ソース、ファイル一覧、権限情報が入っています。配布アーカイブを置いたディレクトリで次を実行します。

```bash
sha256sum -c SHA256SUMS
tar -xzf cepheus-miui-droidspaces-src-rc1.tar.gz -C "$HOME"
cd "$HOME/cepheus-miui-droidspaces-rc1"
python3 -I scripts/verify.py
```

[ビルド手順](BUILD.md)に沿って依存パッケージを用意し、一般ユーザーで実行します。出力先は未作成のディレクトリを指定します。

```bash
export OUT="$HOME/cepheus-out"
export JOBS=6
bash scripts/build.sh all
python3 -I tests/boot.py "$OUT/dist"
```

ビルドには同梱のソースだけを使います。テストは模擬 ramdisk を使い、端末には接続しません。生成される `Image-dtb` は起動イメージのカーネル部分です。どのパーティションにも直接書き込まないでください。

## 目的別の資料

| 目的 | 参照先 |
| --- | --- |
| コードを読む | [kernel/](../../../source/kernel/)、[wlan/](../../../source/wlan/) |
| 移植内容を調べる | [入手元と変更点](SOURCES.md)、[パッチ順序](../../../source/patches/series)、[カーネル設定](../../../source/configs/cepheus.config) |
| 再コンパイルとパッチの再適用 | [ビルド手順](BUILD.md)、[ビルドスクリプト](../../../source/scripts/build.sh)、[モジュールボリュームの生成](../../../source/scripts/volume.py) |
| 個人用テンプレート、SSH、中国語デスクトップ、GPU | [導入手順](DEPLOY.md)、[ローカル作成ツール](../../../source/deploy/prepare-boot.py) |
| 確認済みの範囲を知る | [検証記録](VALIDATION.md) |

## 2 回ビルドする理由

MIUI では Android の起動直後に音声などのドライバーを要求します。設定変更後も純正モジュールが動くとは限りません。そこで最初にカーネルとモジュールをビルドし、実際のシンボル表に合わせて選定した WLAN を別途ビルドします。MIUI のファイル名と依存関係に合わせて読み取り専用ボリュームを組み立て、検証情報を作成してカーネルを再リンクします。デバイスツリーとカーネルは同じボリュームのハッシュを共有します。典型的な不整合は PC で見つけられますが、初期化のタイミングとハードウェアの挙動は実機での確認が必要です。

上流のライセンスと著作者表示は維持しています。[出典と配布範囲](SOURCES.md)、アーカイブ作成後に確定した[独自ツールと文書の利用条件](LICENSE.md)も確認してください。

---

次へ · [ソースからビルドする](BUILD.md)

[日本語トップ](../README.ja.md) · [ドキュメント一覧](INDEX.md)
