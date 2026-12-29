# Rebuild the Mi 9 RC1 Magisk installer

[English home](../README.en.md) · [Documentation](INDEX.md)

These sources produce the on-device ZIP. **Never install this source archive in Magisk.** The build and audit run on a computer. The on-device test of the RC1 kernel did not validate the installer’s write and recovery paths.

## Build from the RC1 packages

Work as an ordinary user in Linux or WSL 2. The reference setup used Ubuntu 22.04, Python 3.10.12, zlib 1.2.11, AArch64 GCC 11.4.0 and binutils 2.38. You need Bash, Python 3.10+, coreutils, dpkg, gcc-aarch64-linux-gnu, binutils-aarch64-linux-gnu and linux-libc-dev-arm64-cross. Extract the installer sources on a Linux filesystem preserving LF line endings. Put the intact `Mi9-Cepheus-RC1-Prebuilt.zip` one directory above this one.

```bash
sha256sum -c SHA256SUMS
python3 -I -B pack.py ../Mi9-Cepheus-RC1-Prebuilt.zip ../rebuilt.zip
sha256sum ../rebuilt.zip
```

The script only accepts a new output path. Use an ASCII path without spaces for the toolchain’s temporary directory. The supplied static libraries are checked by digest and unpacked in temporary storage. No network or ARM64 package installation is needed. The table shows the reference digests. Different toolchain or compression library versions may change the bytes of the ZIP.

| File | SHA-256 |
| --- | --- |
| Mi9-Cepheus-RC1-Prebuilt.zip | `0c829093a3c0ee82c0933a3f0c955365ae03a207468286870384481da3c79545` |
| dist/Image-dtb | `ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8` |
| Mi9-Cepheus-RC1-Magisk.zip | `751cabb0969f8e219a7b84a434587acb0679d1b57f5449a1e4dc438dbd65bf99` |
| Mi9-Cepheus-RC1-Developer.zip | `500355c4a8d188b1393f4543279306ce792219d938df6ebe870c14c4e1cee576` |

The matching `Mi9-Cepheus-RC1-Developer.zip` contains the full kernel and driver build instructions and `cepheus-miui-droidspaces-src-rc1.tar.gz`. Toolchain and filesystem metadata can affect a full kernel rebuild. The installer uses the verified prebuilt payload only. Other kernels are outside this release’s scope.

## Audit offline

`boot.c` processes Android v1 images in memory. The Linux audit executable uses OpenSSL development headers and `libcrypto`, reads two local regular files and omits the device I/O code. Supply your own complete 128 MiB pre-installation image first, then `dist/Image-dtb` extracted from the Prebuilt ZIP. Work in a private local directory. Compare the predicted SHA-256 of the entire output partition with line two of `ready.sha256` on the phone. The audit does not create a personal image.

```bash
cc -DHOST_AUDIT -O2 -Wall -Wextra -Wno-deprecated-declarations boot.c audit.c -lcrypto -o ../mi9-audit
../mi9-audit /private/boot-before.img /private/dist/Image-dtb
```

## How the installer works

- `module/customize.sh` inspects the environment and calls `runner prepare` without opening a partition for writing. `guard.sh` restricts the target and checks the program digest. Only a deliberate user action invokes `module/action.sh`. There is no startup script.
- `boot.c` checks the stock kernel, MIUI parameters, Magisk 31.1 init and CPIO layout, then preserves the ramdisk. It accepts only the specified unsigned internal metadata. It updates the Android v1 header, kernel, lengths and digests. It creates no Xiaomi signature and leaves external vbmeta unchanged.
- `device.c` fixes the partition identity, size and path. It creates the backup once. Each operation rechecks the current partition, private backup and target digests. Two explicit confirmations within the same boot session record the start of the transaction. Changed blocks are written first and the header page last. The installer syncs and rereads the entire partition. If an error occurs, it attempts restoration. If that fails it retains state and stops. Power failure can interrupt a write.
- The optional Windows helper `BackupOnly.ps1` uses a specified trusted USB ADB client to read the existing backup and verification record. It is distributed separately from the Magisk ZIP. Keep exports and logs private.
- `deps` contains Debian ARM64 build dependencies `libmd-dev 1.1.0-2+b1` and `musl-dev 1.2.5-3.1~deb13u1`. Their hashes are pinned in `compile.sh`. See `licenses` for third-party and kernel terms and [the current license scope](LICENSE.md) for the original contributions marked pending in older snapshots.
- See [compatibility, installation and recovery](MAGISK.md), the [Magisk module developer guide](https://topjohnwu.github.io/Magisk/guides.html) and the [v31.1 installation script](https://github.com/topjohnwu/Magisk/blob/v31.1/scripts/util_functions.sh).

---

[English home](../README.en.md) · [Documentation](INDEX.md)
