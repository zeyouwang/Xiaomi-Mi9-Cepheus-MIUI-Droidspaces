# Run Droidspaces and Debian on the Mi 9 while keeping MIUI

[English home](../README.en.md) · [Documentation](INDEX.md)

The source kit contains the full `cepheus` kernel, separate WLAN sources, porting patches, offline build tools and deployment examples. It targets mainland China MIUI `V12.5.6.0.RFACNXM`, Android 11, Magisk 31.1 and Droidspaces 7.6.0. The kit contains no flashable image.

**Status** — The release kernel `4.14.190-perf-mi9ds` passed host compilation, module matching, device tree checks and synthetic boot packaging. One development phone ran MIUI, Debian and a desktop with an earlier build. This exact release has yet to boot on hardware. Compatibility with other phones, devices using the same SoC and other firmware is unknown.

## Quick start

Unpack on a Linux filesystem in Linux or WSL 2. A Windows `kit` directory by itself is a reading copy. The adjacent `.tar.gz` archive contains the complete sources, inventory and modes. From the directory containing the distribution archive, run the following.

```bash
sha256sum -c SHA256SUMS
tar -xzf cepheus-miui-droidspaces-src-rc1.tar.gz -C "$HOME"
cd "$HOME/cepheus-miui-droidspaces-rc1"
python3 -I scripts/verify.py
```

Prepare dependencies using the [build guide](BUILD.md). As an ordinary user, select an output directory that does not yet exist.

```bash
export OUT="$HOME/cepheus-out"
export JOBS=6
bash scripts/build.sh all
python3 -I tests/boot.py "$OUT/dist"
```

The build uses the kit’s own sources. Tests use a synthetic ramdisk without connecting to a phone. The resulting `Image-dtb` is the kernel portion of a boot image. Never write it directly to any partition.

## Where to look

| Goal | Start here |
| --- | --- |
| Read the code | [kernel/](../../../source/kernel/), [wlan/](../../../source/wlan/) |
| Understand the port | [Origins and changes](SOURCES.md), [patch order](../../../source/patches/series), [kernel configuration](../../../source/configs/cepheus.config) |
| Rebuild and replay | [Build guide](BUILD.md), [build script](../../../source/scripts/build.sh), [module volume generator](../../../source/scripts/volume.py) |
| Prepare your template, SSH, Chinese desktop and GPU | [Deployment](DEPLOY.md), [local packaging tool](../../../source/deploy/prepare-boot.py) |
| Check the limits of testing | [Source kit validation](VALIDATION.md) |

## Why the kernel is linked twice

MIUI requests drivers such as audio early in Android startup. Stock modules may be incompatible after kernel configuration changes. The first build produces the kernel, modules and real symbol table. We build the chosen WLAN driver separately against this table. The scripts assemble a read-only volume with MIUI filenames and dependencies, generate verification data and link the kernel again. The device tree and kernel use the same volume digest. Host checks can catch common inconsistencies. Actual startup timing and hardware behavior still need a phone.

Upstream licenses and credits are preserved. Review [source and distribution details](SOURCES.md) and the [current terms for original contributions](LICENSE.md), settled after the original RC1 archive was made.

---

Next · [Build from the supplied sources](BUILD.md)

[English home](../README.en.md) · [Documentation](INDEX.md)
