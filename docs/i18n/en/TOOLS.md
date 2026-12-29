# Release packages and their source files

[English home](../README.en.md) · [Documentation](INDEX.md)

All entry points target [RC1](RELEASE.md). The Git repository contains the expanded sources. Each download has the layout its tools need. Keep personal boot images out of the repository and its history.

## Verify downloads

From the root of the repository, supply one or more file paths. Keep the original filenames. The read-only tool uses the Python 3.10+ standard library to check the [repository checksums](../../../releases/v1.0.0-rc1/SHA256SUMS), then the manifest inside each ZIP.

```bash
python3 -I tools/check-downloads.py "$HOME/Downloads/Mi9-Cepheus-RC1-Magisk.zip"
```

On Windows, run `py -3 -I tools\check-downloads.py` followed by the paths, or compare `Get-FileHash` with the list. Also verify the source of the files and test on the target device. A matching hash alone cannot establish either.

## Check against upstream

Build directly from a complete checkout. To replay the patches, especially when AOSP has regenerated an archive with different timestamps, see [offline reconstruction](RECONSTRUCT.md). The [reconstruction tool](../../../tools/reconstruct.py) checks upstream contents, the source manifest and executable bits. It requires a fresh destination and leaves the checked-out `source/` untouched.

## Pick an entry point

| Goal | Source | Inputs |
| --- | --- | --- |
| Build a Git checkout | [Root script](../../../build.sh), [kernel and WLAN build](../../../source/scripts/build.sh) | Full repository, Linux build environment |
| Use the offline Developer ZIP | [Developer wrapper](../../../tools/developer/build.sh) | Keep `cepheus-miui-droidspaces-src-rc1.tar.gz` beside the included script |
| Package on Windows | [C# code](../../../tools/windows/Mi9Boot.cs), [build command](../../../tools/windows/build-windows.cmd) | .NET Framework compiler, Prebuilt `dist` and your template |
| Package with Python | [Python script](../../../tools/portable/make-image.py) | Prebuilt `dist` and optionally `third_party/avb` |
| Rebuild the on-device ZIP | [Installer source guide](INSTALLER.md) | Verified Prebuilt ZIP, ARM64 cross-compiler, supplied static libraries |
| Export an existing backup | [Optional Windows script](../../../tools/magisk/BackupOnly.ps1) | Phone that passed preflight, USB ADB and a private backup directory |
| Deploy Debian services | [Deployment scripts](../../../source/deploy/) | Debian ARM64 already running in Droidspaces |

### Developer ZIP and Git checkout

In the ZIP, run the included `build.sh extract` to verify and unpack the pinned source archive and its manifest. In Git, [source](SOURCE.md) is already expanded. Skip `extract`. Both use `source/scripts/build.sh` and the same [boot packaging self-test](../../../source/tests/boot.py).

Desktop tool sources are in the outer Developer ZIP. The Magisk installer source has its own ZIP. The installer pins a specific prebuilt kernel digest. Module volume metadata can change on a rebuild. Use the [deployment tools](DEPLOY.md) for your own build and leave the kernel in the installer ZIP intact.

---

[English home](../README.en.md) · [Documentation](INDEX.md)
