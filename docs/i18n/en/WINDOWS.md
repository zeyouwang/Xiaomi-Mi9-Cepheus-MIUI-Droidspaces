# Create a personal boot image on Windows

[English home](../README.en.md) · [Documentation](INDEX.md)

[Prebuilt ZIP](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) · [SHA-256 list](../../../releases/v1.0.0-rc1/SHA256SUMS) · [On-device installer](MAGISK.md)

If you already run Magisk 31.1 on the stock kernel, check the on-device option first. The desktop application works on local files for users who have their own boot template and want to inspect the result.

## What you need

- A standard Xiaomi Mi 9 with an unlocked bootloader, mainland China MIUI `V12.5.6.0.RFACNXM` and Android 11.
- Your own boot image from this stock version, patched with Magisk 31.1. Keep the unmodified factory image and a bootable backup separately. Only the specified format is accepted. Never use someone else’s patched image.
- 64-bit Windows and .NET Framework 4.x. The desktop application needs no administrator access, WSL or Python. The executable is unsigned. Stop if the source is uncertain or a checksum fails.

## Desktop application

1. Verify the download’s SHA-256. Extract everything, keeping `dist` and `third_party` in place.
2. Open `Mi9Boot.exe`. Select your own Magisk boot image and a private output location outside the package.
3. Look for `trial.img` and `SHA256SUMS` in a new `Mi9-Private-…` folder. If the tool rejects the template, check the firmware, original kernel and image source. Never edit expected digests to force acceptance.

Run this at the root of the Prebuilt package to verify the application and payload alone.

```powershell
.\Mi9Boot.exe --verify
```

## Python command line

Use Python 3.10 or later in the fully extracted package directory. Replace the example paths. The parent directory must exist and the output subdirectory must be new.

```bash
python3 -I make-image.py /private/own-magisk.img /private/new-result
```

You can also use `py -3` on Windows. The optional `--with-footer` produces `boot-unsigned.img` as well and checks internal boot metadata using the bundled AOSP tool.

| File | Meaning |
| --- | --- |
| `dist/Image-dtb` | Prebuilt kernel payload. Never write this file directly to boot. |
| `dist/build.json` | Build identifier, modules, device trees and digests. |
| `trial.img` | Personal temporary boot image. It cannot serve as a full partition backup. |
| `boot-unsigned.img` | Optional 128 MiB partition-format image without a manufacturer signature. |

These files can contain or depend on personal boot data. Keep the output directory, personal images and backups out of Git. Passing verification establishes file consistency. The phone still needs a separate boot test.

## Rebuild and compare

Use the [C# source](../../../tools/windows/Mi9Boot.cs) and [build script](../../../tools/windows/build-windows.cmd) on a Windows computer with the .NET Framework compiler. Build `Mi9Boot.exe` in a separate working copy and place it at the root of a test copy of the Prebuilt package. The script refuses to overwrite an existing file.

The [Python script](../../../tools/portable/make-image.py) needs `dist/` alongside it and `third_party/avb/` when adding verification metadata. Both tools pin the RC1 Prebuilt digests. For a kernel you rebuilt yourself, use the [source kit tool](../../../source/deploy/prepare-boot.py) and [its guide](DEPLOY.md).

---

Next · [Prepare your own deployment](DEPLOY.md)

[English home](../README.en.md) · [Documentation](INDEX.md)
