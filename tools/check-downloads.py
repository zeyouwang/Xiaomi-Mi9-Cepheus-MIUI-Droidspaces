#!/usr/bin/env python3
"""Check one or more RC1 downloads. Never install, execute or extract their contents."""
import argparse
import hashlib
from pathlib import Path, PurePosixPath
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "releases/v1.0.0-rc1/SHA256SUMS"
LEDGER_HASH = "c5cfcaa49abb3a4825f00c2c3a2fdd73ce1feb8dd980f6eae46e354bdcb31174"


def require(test, reason):
    if not test:
        raise ValueError(reason)


def manifest(raw):
    table = {}
    for line in raw.decode("utf-8").splitlines():
        fields = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        require(fields, "unrecognized checksum record")
        digest, name = fields.groups()
        item = PurePosixPath(name)
        require(item.as_posix() == name and not item.is_absolute()
                and ".." not in item.parts and "\\" not in name
                and name not in table, "unsafe or duplicate manifest entry")
        table[name] = digest
    require(table, "empty manifest")
    return table


def read_hash(f):
    h = hashlib.sha256()
    for buf in iter(lambda: f.read(1024 * 1024), b""):
        h.update(buf)
    return h.hexdigest()


def verify(item, sums):
    require(item.name in sums, "use the original release filename")
    require(item.is_file() and not item.is_symlink(), "expected a regular file")
    with item.open("rb") as f:
        require(read_hash(f) == sums[item.name], "file SHA-256 does not match")
        if item.suffix != ".zip":
            return 0
        f.seek(0)
        with zipfile.ZipFile(f) as z:
            prefix = "" if item.name.endswith("-Magisk.zip") else item.stem + "/"
            inner = manifest(z.read(prefix + "SHA256SUMS"))
            expected = {prefix + key for key in inner} | {prefix + "SHA256SUMS"}
            require(len(z.namelist()) == len(expected) and set(z.namelist()) == expected,
                    "archive entry set does not match the inner manifest")
            for key, digest in inner.items():
                with z.open(prefix + key) as stream:
                    require(read_hash(stream) == digest, "inner SHA-256 mismatch: " + key)
            return len(inner)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("files", type=Path, nargs="+", help="RC1 files with their original names")
    files = args.parse_args().files
    raw = LEDGER.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == LEDGER_HASH, "repository checksum list changed")
    sums = manifest(raw)
    for item in files:
        try:
            count = verify(item, sums)
        except (OSError, ValueError, KeyError, zipfile.BadZipFile) as err:
            sys.exit(f"FAILED {item.name}: {err}")
        print(f"OK {item.name} (SHA-256" + (f", {count} inner files" if count else "") + ")")


if __name__ == "__main__":
    main()
