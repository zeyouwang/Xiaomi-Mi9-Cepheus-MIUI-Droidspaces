#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 zeyouwang
"""Reconstruct the RC1 source tree from four local archives. No network or device I/O."""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "4cb962237bd1d007e48d789d3ac09a6effb8a0830d8051532f70330e2190151a"
INPUTS = {
    "kernel-073dc077f092daafa947b85fd87b0a5516339098.tar.gz": "da643530f665bf68d1ae700de8d4b48ed7b1763cd64ecb2965c09f66c051975f",
    "dtc-b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz": "ad86024c173f9e88dd1d6c405f4a7b047639779abea999c24dba26f44f716067",
    "libufdt-f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz": "7db691c26e5bb4b4eb7e3071cc48f44541d665a474d8f69eec48aaf22b1e0990",
    "wlan-31ccc834535a82eaa9ef7134a8ee1d9eeafe8129.tar.gz": "1fc841747618c26e964bdab394eb97cbf8f0528ffae893bd635d0731d0e2cc49",
}


# Gitiles regenerates per-entry mtimes on each download. Verify all entries
# including directory names, file modes, lengths and content before writing any.
AOSP = {
    "dtc-b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz":
        (280, "0c90cff570ad99b5a282590f936dcb343142146ef667c0049a9024a4537021ac"),
    "libufdt-f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz":
        (106, "0c62149fec8fb0fa6588a07b3586ddaa357df0f17d31968026acf4f3951456e0"),
}
BUILD = "2f6fa5d8369222d39f14af139985d7d8f9390ea409fa891c4f1b64894ee51b50"


def read_gitiles(path):
    count, expected = AOSP[path.name]
    require(path.stat().st_size <= 2 * 1024**2, "oversized archive")
    with gzip.open(path, "rb") as stream:
        raw = stream.read(8 * 1024**2 + 1)
    require(len(raw) <= 8 * 1024**2, "oversized Gitiles tar")
    data = {}
    rows = []
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        for f in archive:
            rel = PurePosixPath(f.name)
            require(rel.parts and not rel.is_absolute() and ".." not in rel.parts
                    and rel.as_posix() == f.name and "\\" not in f.name and f.name not in data,
                    "unsafe or repeated path in Gitiles archive")
            require((f.isdir() or f.type in (tarfile.REGTYPE, tarfile.AREGTYPE))
                    and not f.linkname and not f.sparse and 0 <= f.size <= len(raw)
                    and len(rows) < count, "unexpected Gitiles entry")
            mode = f.mode & 0o7777
            require(mode in (0o644, 0o755), "unexpected Gitiles permissions")
            content = None if f.isdir() else archive.extractfile(f).read()
            kind = "dir" if f.isdir() else "file"
            checksum = "" if content is None else hashlib.sha256(content).hexdigest()
            rows.append((f.name, kind, mode, f.size, checksum))
            data[f.name] = mode, content
    h = hashlib.sha256()
    for row in sorted(rows):
        h.update((json.dumps(row, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii"))
    require(len(rows) == count and h.hexdigest() == expected, "Gitiles tree mismatch: " + path.name)
    return data


def write_gitiles(data, root):
    require(root.is_dir() and not root.is_symlink() and not any(root.iterdir()), "nonempty subtree")
    for name, (mode, content) in sorted(data.items()):
        dest = root / name
        if content is None:
            dest.mkdir(mode=mode)
        else:
            with dest.open("xb") as f:
                f.write(content)
            dest.chmod(mode)


def require(ok, reason):
    if not ok:
        raise SystemExit("STOP: " + reason)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest(path):
    entries = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  (.+)", line)
        require(match, "malformed manifest")
        h, name = match.groups()
        part = PurePosixPath(name)
        require(not part.is_absolute() and ".." not in part.parts and "\\" not in name
                and part.as_posix() == name and name not in entries, "unsafe or duplicate path")
        entries[name] = h
    require(entries, "empty manifest")
    return entries


def run(args, cwd, env):
    subprocess.run(args, cwd=cwd, env=env, check=True, stdin=subprocess.DEVNULL)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path, help="Local directory of verified input files")
    parser.add_argument("destination", type=Path, help="New directory outside this kit")
    a = parser.parse_args()
    require(sys.platform == "linux" and hasattr(os, "getuid") and os.getuid() != 0,
            "run as a regular Linux user")
    require(sys.version_info >= (3, 10), "Python 3.10+ required")
    out = a.destination.absolute()
    require(not os.path.lexists(out), "destination already exists")
    out = out.resolve()
    archives = a.archives.resolve(strict=True)
    require(out.parent.is_dir() and not out.is_relative_to(ROOT)
            and not out.is_relative_to(archives), "choose a separate output under an existing directory")
    require(re.fullmatch(r"/[A-Za-z0-9_./-]+", str(out))
            and not re.match(r"^/mnt/[A-Za-z](/|$)", str(out)), "use an ASCII path on a Linux filesystem")
    require(shutil.disk_usage(out.parent).free >= 2 * 1024**3, "allow 2 GiB for source reconstruction")
    env = dict(PATH="/usr/local/bin:/usr/bin:/bin", LC_ALL="C.UTF-8", HOME=str(out),
               GIT_CONFIG_SYSTEM="/dev/null", GIT_CONFIG_GLOBAL="/dev/null",
               GIT_CEILING_DIRECTORIES=str(out), GIT_TERMINAL_PROMPT="0")
    for cmd in ("git", "tar"):
        require(shutil.which(cmd, path=env["PATH"]), "missing " + cmd)
    meta = ROOT / "source"
    require(digest(ROOT / "build.sh") == BUILD, "unrecognized build entry")
    require(digest(meta / "MANIFEST.sha256") == MANIFEST, "unrecognized source manifest")
    expected = manifest(meta / "MANIFEST.sha256")
    small = {n: h for n, h in expected.items() if not n.startswith(("kernel/", "wlan/"))}
    for name, h in small.items():
        p = meta / name
        require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(meta)
                and digest(p) == h, "kit file mismatch: " + name)
    require(manifest(meta / "configs/upstream.sha256") == INPUTS, "wrong archive list")
    modes = json.loads((meta / "configs/tree.json").read_text(encoding="utf-8"))
    executable = set(modes["executable"])
    links = modes["symlinks"]
    trees = {}
    for name, h in INPUTS.items():
        p = archives / name
        require(p.is_file(), "missing upstream archive: " + name)
        if name in AOSP:
            trees[name] = read_gitiles(p)
        else:
            require(digest(p) == h, "changed upstream archive: " + name)
    print("Verified local inputs, two pinned archives and two complete AOSP trees.", flush=True)
    os.umask(0o022)
    out.mkdir(mode=0o700)
    src = out / "source"
    ledger = {"build.sh": BUILD, "source/MANIFEST.sha256": MANIFEST}
    ledger.update({"source/" + n: h for n, h in small.items()})
    for rel, h in ledger.items():
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        with (ROOT / rel).open("rb") as inp, dst.open("xb") as f:
            shutil.copyfileobj(inp, f)
        require(digest(dst) == h, "overlay changed: " + rel)
        dst.chmod(0o755 if rel == "build.sh" or rel.removeprefix("source/") in executable else 0o644)
    kernel = src / "kernel"
    wlan = src / "wlan"
    kernel.mkdir()
    wlan.mkdir()
    k, dtc, ufdt, wifi = (archives / n for n in INPUTS)

    def extract(arc, target, skip, *filters):
        require(target.is_dir() and target.resolve().is_relative_to(src), "invalid unpack path")
        run(["tar", "--no-same-owner", "--same-permissions", "-xzf", str(arc), "-C",
             str(target), "--strip-components=" + str(skip), *filters], out, env)

    extract(k, kernel, 1)
    write_gitiles(trees[dtc.name], kernel / "scripts/dtc-aosp/dtc")
    write_gitiles(trees[ufdt.name], kernel / "scripts/ufdt/libufdt")
    extract(wifi, wlan, 1, "--wildcards", "*/fw-api/*", "*/qca-wifi-host-cmn/*", "*/qcacld-3.0/*")
    for f in wlan.rglob("*"):
        if f.is_file() and not f.is_symlink():
            f.chmod(0o644)
    series = (src / "patches/series").read_text(encoding="utf-8").splitlines()
    require(len(series) == 6, "expected six patch groups")
    for index, name in enumerate(series, 1):
        require(re.fullmatch(f"{index:02d}-[a-z-]+[.]patch", name), "unexpected patch name")
        patch = src / "patches" / name
        require(digest(patch) == expected["patches/" + name], "changed patch " + name)
        print("Applying", name, flush=True)
        for check in (["--check"], []):
            run(["git", "-c", "core.hooksPath=/dev/null", "apply", "--whitespace=nowarn",
                 *check, str(patch)], kernel, env)
    current = {p.relative_to(src).as_posix() for p in src.rglob("*") if p.is_symlink() or not p.is_dir()}
    require(current == set(expected) | set(links) | {"MANIFEST.sha256"}, "file list mismatch")
    for name, h in expected.items():
        f = src / name
        st = f.lstat()
        require(stat.S_ISREG(st.st_mode) and f.resolve().is_relative_to(src)
                and bool(st.st_mode & 0o111) == (name in executable)
                and digest(f) == h, "content or mode mismatch: " + name)
    for name, target in links.items():
        f = src / name
        require(f.is_symlink() and os.readlink(f) == target and f.resolve().is_relative_to(src),
                "link mismatch: " + name)
    print(f"OK: {len(expected)} files, {len(links)} symlinks, {len(executable)} executables. Output: {out}")
    print("Next: read source/docs/BUILD.md in the output, then run bash build.sh check there.")


if __name__ == "__main__":
    main()
