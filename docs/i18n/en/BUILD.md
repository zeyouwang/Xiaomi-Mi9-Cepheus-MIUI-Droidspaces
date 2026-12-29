# Build from the supplied sources

[English home](../README.en.md) · [Documentation](INDEX.md)

Use a native Linux filesystem, preferably Ubuntu 22.04 x86_64. On WSL 2, work in your Linux home directory to preserve case, symlinks and modes. Allow about 12 GiB for the build plus 2 GiB for an optional replay. Check free space on the Windows volume hosting the virtual disk, too.

## Environment

`configs/ubuntu-packages.txt` records key versions from the test environment. Have a local administrator install these dependencies first. The build itself works offline.

```bash
sudo apt update
sudo apt install build-essential bc bison flex libssl-dev libelf-dev libncurses-dev python3 python-is-python3 gcc-aarch64-linux-gnu gcc-arm-linux-gnueabi clang-14 lld-14 clang lld llvm make device-tree-compiler libfdt-dev lz4 file patch cpio xz-utils unzip zip zlib1g-dev kmod e2fsprogs git openssl
clang --version
ld.lld --version
```

Run as an ordinary user from the source kit root. Pick a private, trusted, unused output path. Use only ASCII letters, numbers and `_-.` in its components, with slashes separating directories.

```bash
export OUT="$HOME/cepheus-out"
export JOBS=6
bash scripts/build.sh all
```

For separate stages, run `bash scripts/build.sh kernel` with a fresh destination and then `bash scripts/build.sh finish` with the same `OUT`. Never mix intermediates from different builds.

1. Copy the sources, generate placeholder inputs, run `olddefconfig` and compare configuration bytes. The first build produces the kernel, DTBO, modules and `Module.symvers`. There is no module volume yet.
2. Build the separate WLAN driver against that symbol table. The kernel tree contains another copy, but the volume uses the version in `wlan/`. The output filename is `qca_cld3_wlan.ko` and its internal module name is `wlan`.
3. Following `configs/modules.json`, strip module debug sections and check internal names, vermagic, dependencies and CRCs of imported symbols. Pack 34 drivers and 4 indexes into a 32 MiB ext4 filesystem. Read back the files and SELinux labels, then generate the dm-verity tree and compressed data.
4. Relink and compare the included and freshly built modules. Verify the configuration, platform IDs, vendor mount parameters and new node in all 4 DTBs. The node starts disabled and the early driver handles it after successful checks. Mount paths and mapping layout are specific to this firmware.
5. Inspect `$OUT/dist/build.json` and `$OUT/dist/Image-dtb`. The latter is a Xiaomi kernel payload without the Android boot header or ramdisk. Never flash intermediates from `obj/`.

The ext4 UUID and timestamps vary with each build, changing the hash tree and compressed bytes. These checks establish source and interface consistency. They do not establish binary reproducibility. Never reuse a compressed volume or generated header from another build.

## Optional offline replay

The normal build requires none of the four upstream archives. To audit the patches, obtain originals whose names and SHA-256 match `configs/upstream.sha256`. The kernel and WLAN archives have top-level directories. Both AOSP subtree archives start at the project root. Repacking can change the digest. Keep verification enabled and see [how to handle regenerated archives](RECONSTRUCT.md).

```bash
bash scripts/replay.sh "$HOME/cepheus-archives" "$HOME/cepheus-replayed"
```

The replay script verifies the inputs, applies `patches/series` in order and compares paths, contents, executable bits and symlinks. Groups `01` through `06` depend on each other. Never reapply them to an integrated tree. For missing files, first check Windows extraction, copying and Git ignore rules.

---

Next · [Upstream sources, patches and distribution scope](SOURCES.md)

[English home](../README.en.md) · [Documentation](INDEX.md)
