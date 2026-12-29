# 从上游归档重建 RC1 源码 · Reconstruct RC1 from upstream

[六组补丁](../source/patches/series) · [固定版本](../source/docs/SOURCES.md) · [基线归档清单](../source/configs/upstream.sha256) · [还原脚本](../tools/reconstruct.py) · [编译依赖](../source/docs/BUILD.md)

**已经拥有完整 Git 源码时无需此步骤。** 这里用于核查移植来源，或在只拿到补丁和构建材料时恢复完整源码。脚本不会下载、安装软件或连接设备。先在自己的电脑上取得下列四份上游源码。使用前请阅读各上游许可。

## 文件名与官方下载入口

把四个文件放入同一目录，文件名须与下表一致。GitHub 快照保留顶层目录，AOSP 使用项目根目录归档。不要使用移动分支、重命名其他版本或跳过校验。

| 组件 | 原始归档 | 验证依据 |
| --- | --- | --- |
| SM8150 | [`kernel-073dc077f092daafa947b85fd87b0a5516339098.tar.gz`](https://codeload.github.com/kmou424/android_kernel_xiaomi_sm8150/tar.gz/073dc077f092daafa947b85fd87b0a5516339098) | 原归档 SHA-256 |
| AOSP dtc | [`dtc-b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz`](https://android.googlesource.com/platform/external/dtc/+archive/b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz) | 280 个条目 |
| AOSP libufdt | [`libufdt-f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz`](https://android.googlesource.com/platform/system/libufdt/+archive/f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz) | 106 个条目 |
| MiCode WLAN | [`wlan-31ccc834535a82eaa9ef7134a8ee1d9eeafe8129.tar.gz`](https://codeload.github.com/MiCode/vendor_qcom_opensource_wlan/tar.gz/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) | 原归档 SHA-256 |

可选的手动下载示例在 Linux 或 WSL 2 的 Bash 中运行。每次使用全新目录，任一下载失败就停止。也可以通过浏览器另存为上表文件名。请勿把下载的上游归档放入要提交的仓库。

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

## 离线还原

使用 Linux 普通用户，Python 3.10 以上、GNU tar 和 Git。源码还原预留至少 2 GiB，完整编译另留 12 GiB。命令在带有 `tools/reconstruct.py` 和 `source/` 的根目录运行。目标路径必须尚不存在，放在包、仓库和输入目录之外，使用 Linux 文件系统。WSL 2 用户不要把目标放在 Windows 挂载盘。

```bash
python3 -I -B tools/reconstruct.py "$HOME/mi9-inputs" "$HOME/mi9-rc1-restored"
```

看到 `OK: 73648 files, 45 symlinks, 404 executables` 后，再按[构建说明](../source/docs/BUILD.md)准备依赖。以下检查不会编译内核或连接手机。

```bash
cd "$HOME/mi9-rc1-restored" && bash build.sh check
```

完整编译时，留在刚才的还原目录，使用全新的输出目录。可根据内存调整并行数。

```bash
JOBS=6 OUT="$HOME/mi9-rc1-out" bash build.sh
```

还原过程中若有错误，不要使用部分结果。核对输入来源，换一个新的目标目录重试。还原到本地不意味着可以再分发上游全部内容。生成的 `dist/Image-dtb` 不能直接刷写。

## 为什么 AOSP 归档的 SHA-256 会变

2026-12-29 复查时，同一提交的两次 Gitiles 下载与原始归档在 tar 条目的 `mtime` 上存在差异。文件名、类型、模式、长度和内容一致。RC1 原始的 `source/scripts/replay.sh` 固定核对四个归档的完整摘要，适用于原来的精确字节副本。这里提供独立的重建入口，原始脚本和清单都保持原样。

- 内核和 WLAN 归档仍须逐字节匹配固定 SHA-256。
- 对两个小型 AOSP 归档，脚本只接受预期路径的普通文件和目录，拒绝重复路径、链接和异常权限。在内存中对完整条目集合排序并验证摘要后，只写出已验证的文件和目录。时间戳不参与内容判断。
- 每个条目的记录为 `[path, kind, mode, size, sha256]`，目录的最后一项为空字符串。权限按低 12 位取值。按路径排序，每行使用无空格 ASCII JSON 和 LF，拼接后计算 SHA-256。参考值来自原始固定归档。
- 最终按 RC1 的原始 `MANIFEST.sha256`、`configs/tree.json` 逐项核对，不接受多余路径、缺少文件、权限或链接目标变化。源码一致性与完整内核二进制逐字节可复现是两项不同的验证。

| 归档 | 条目清单 SHA-256 |
| --- | --- |
| dtc | `0c90cff570ad99b5a282590f936dcb343142146ef667c0049a9024a4537021ac` |
| libufdt | `0c62149fec8fb0fa6588a07b3586ddaa357df0f17d31968026acf4f3951456e0` |

## English instructions

Skip reconstruction if you have the full repository. To audit the patch series or start from a patch kit, obtain the four upstream snapshots in the table above. Read their licenses first. Save each with the exact linked filename, or run the optional download block once in a fresh directory.

Use a regular Linux account with Python 3.10+, GNU tar and Git. Run the reconstruction command from the directory containing `tools/reconstruct.py`. Use a new Linux destination outside the package, repository and inputs. Allow 2 GiB for reconstruction and another 12 GiB for compilation. Run `bash build.sh check` in the restored directory only after all 73,648 files, 45 symlinks and 404 executable modes pass verification. Never use a partially restored tree or flash `Image-dtb` directly.

The kernel and WLAN archives must match their original SHA-256 digests. AOSP Gitiles may regenerate tar modification times. The tool checks the complete file and directory records of both AOSP snapshots, then verifies the reconstructed tree against the original RC1 manifest. It does not access the network or the phone. The reference build uses Ubuntu 22.04 x86_64, Clang and LLD 14. See the [dependency list](../source/docs/BUILD.md).
