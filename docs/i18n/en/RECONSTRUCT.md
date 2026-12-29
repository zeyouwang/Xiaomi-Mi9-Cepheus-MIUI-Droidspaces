# Reconstruct RC1 sources from upstream archives

[English home](../README.en.md) · [Documentation](INDEX.md)

[Six patch groups](../../../source/patches/series) · [Pinned revisions](SOURCES.md) · [Archive manifest](../../../source/configs/upstream.sha256) · [Reconstruction tool](../../../tools/reconstruct.py) · [Build dependencies](BUILD.md)

**Skip this if you already have the full Git tree.** Use this procedure to audit the port or rebuild the complete sources from a patch kit. The tool never downloads files, installs software or contacts a phone. Read the upstream licenses and obtain these four archives on your computer first.

## Official sources and exact filenames

Put all four files in the same directory using the names below. GitHub snapshots keep their top-level directories. AOSP snapshots start at the project root. Avoid moving branches, renamed substitutes or skipped checks.

| Component | Original archive | Verification |
| --- | --- | --- |
| SM8150 | [`kernel-073dc077f092daafa947b85fd87b0a5516339098.tar.gz`](https://codeload.github.com/kmou424/android_kernel_xiaomi_sm8150/tar.gz/073dc077f092daafa947b85fd87b0a5516339098) | Original SHA-256 |
| AOSP dtc | [`dtc-b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz`](https://android.googlesource.com/platform/external/dtc/+archive/b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz) | 280 entries |
| AOSP libufdt | [`libufdt-f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz`](https://android.googlesource.com/platform/system/libufdt/+archive/f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz) | 106 entries |
| MiCode WLAN | [`wlan-31ccc834535a82eaa9ef7134a8ee1d9eeafe8129.tar.gz`](https://codeload.github.com/MiCode/vendor_qcom_opensource_wlan/tar.gz/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) | Original SHA-256 |

For an optional manual download, run this Bash example in Linux or WSL 2. Start in a fresh directory and stop at the first failed download. Alternatively, use the browser to save each file with its listed name. Keep upstream downloads outside the repository you intend to commit.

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

## Reconstruct offline

Use an ordinary Linux account, Python 3.10+, GNU tar and Git. Allow at least 2 GiB for reconstruction and another 12 GiB for a full build. Run from the root containing `tools/reconstruct.py` and `source/`. Pick a new Linux path outside the package, repository and input directory. On WSL 2, avoid mounted Windows volumes.

```bash
python3 -I -B tools/reconstruct.py "$HOME/mi9-inputs" "$HOME/mi9-rc1-restored"
```

Wait for `OK: 73648 files, 45 symlinks, 404 executables` before preparing the [build dependencies](BUILD.md). The check below neither builds a kernel nor contacts a phone.

```bash
cd "$HOME/mi9-rc1-restored" && bash build.sh check
```

For a full build, stay in the reconstructed directory and choose a fresh output location. Adjust parallelism to available memory.

```bash
JOBS=6 OUT="$HOME/mi9-rc1-out" bash build.sh
```

If any step fails, abandon the partial result, check the inputs and try in a new destination. Local reconstruction does not grant rights to redistribute every upstream file. Never flash `dist/Image-dtb` directly.

## Why AOSP archive digests can change

On 2026-12-29, two downloads at the same Gitiles revision and the original archive differed in tar entry `mtime`. Names, types, modes, lengths and contents matched. The original RC1 `source/scripts/replay.sh` checks complete digests of all four archives and works with exact copies. This separate entry point leaves that script and its manifests unchanged.

- Kernel and WLAN archives must still match their pinned SHA-256 digests byte for byte.
- For the two small AOSP archives, only expected regular files and directories are accepted. Repeated paths, links and unexpected permissions are rejected. The script sorts and verifies the complete set of records in memory, then writes verified entries only. Timestamps are excluded from the content comparison.
- Each record is `[path, kind, mode, size, sha256]`. Directories use an empty final string. Mode uses the low 12 bits. Records are sorted by path and encoded as compact ASCII JSON, one per line with LF. SHA-256 covers the concatenation. Reference values come from the original pinned archives.
- The final tree must match RC1’s `MANIFEST.sha256` and `configs/tree.json` exactly. Extra paths, missing files, changed modes or different symlink targets fail. Binary reproducibility requires its own test.

| Archive | Entry list SHA-256 |
| --- | --- |
| dtc | `0c90cff570ad99b5a282590f936dcb343142146ef667c0049a9024a4537021ac` |
| libufdt | `0c62149fec8fb0fa6588a07b3586ddaa357df0f17d31968026acf4f3951456e0` |

---

Next · [Rebuild the Mi 9 RC1 Magisk installer](INSTALLER.md)

[English home](../README.en.md) · [Documentation](INDEX.md)
