#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 zeyouwang
"""Check project Markdown and all seven overview pages in a full checkout, offline."""
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
TAG = "v1.0.0-rc1"
LEDGER = ROOT / "releases" / TAG / "SHA256SUMS"
PAGES = [ROOT / "README.md"] + [
    ROOT / "docs/i18n" / ("README." + code + ".md")
    for code in ("en", "tr", "ja", "id", "pt-BR", "fr")
]
LABELS = ("简体中文", "English", "Türkçe", "日本語", "Bahasa Indonesia", "Português", "Français")
PROJECT = "/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/"
RC1 = (
    "cepheus", "V12.5.6.0.RFACNXM", "4.14.180-perf-gb24d113", "4.14.190-perf-mi9ds",
    "Magisk 31.1", "128 MiB", "134217728", "boot-before.img", "USB", "Fastboot",
    "Adreno 640", "Snapdragon 855", "Android 11", "System V IPC",
    "Droidspaces-universal-v7.6.0.apk", "Magisk-v31.1.apk", "AVNC-3.3.1.apk",
    "Anland-v5.24.apk", "tessera-v0.10.0.apk", "aarch64", "12 GiB",
    "dist/Image-dtb", "dist/build.json", "dist/SHA256SUMS", "CC BY 4.0", "MIT",
)
LINK = re.compile(r'\]\(([^)\n]+)\)|\bhref="([^"\n]+)"')
FENCE = re.compile(r"^\x60\x60\x60[^\n]*\n(.*?)^\x60\x60\x60\s*$", re.M | re.S)
errors = []


def check(ok, page, message):
    if not ok:
        errors.append(f"{page.relative_to(ROOT)}: {message}")


def scan(page, ledger):
    text = page.read_text(encoding="utf-8")
    check(text.count("\x60" * 3) % 2 == 0, page, "unclosed code block")
    doc = FENCE.sub("", text)
    links = set()
    languages = []
    count = 0
    for md, html in LINK.findall(doc):
        target = md or html
        u = urlsplit(target)
        count += 1
        if u.scheme or u.netloc:
            check(u.scheme in ("https", "http") and bool(u.netloc) and not u.username,
                  page, f"unexpected URL {target}")
            if u.netloc == "github.com" and u.path.startswith(PROJECT):
                rel = u.path[len(PROJECT):]
                if rel.startswith("releases/download/"):
                    check(rel.startswith(f"releases/download/{TAG}/")
                          and rel.rsplit("/", 1)[-1] in ledger | {"SHA256SUMS"},
                          page, f"unknown asset {rel}")
                if rel.startswith(("blob/", "tree/")):
                    bits = rel.split("/", 2)
                    check(len(bits) == 3 and bits[1] in (TAG, "main")
                          and (ROOT / unquote(bits[-1])).exists(), page, f"missing project path {rel}")
            links.add(target)
            continue
        if not u.path:
            if page in PAGES:
                anchors = {h.lower().replace(" ", "-") for h in re.findall(r"^## (.*)$", doc, re.M)}
                check(unquote(u.fragment) in anchors, page, f"unmatched heading {target}")
            continue
        p = (page.parent / unquote(u.path)).resolve()
        check(p.is_relative_to(ROOT) and p.exists(), page, f"missing or external path {target}")
        if html and p in PAGES:
            languages.append(p)
        else:
            links.add(str(p))
    if page in PAGES:
        check(len(languages) == 6 and set(languages) == set(PAGES) - {page},
              page, "language switch must reach the six other pages")
        check(f"<strong>{LABELS[PAGES.index(page)]}</strong>" in text, page, "wrong active language")
        check("> [!WARNING]" in doc and doc.find("> [!WARNING]") < doc.find("## "),
              page, "keep the warning before package choices")
        normalized = text.replace("骁龙 855", "Snapdragon 855")
        for token in RC1:
            check(token in normalized, page, f"missing RC1 value {token}")
        check(re.search(r"(?<![0-9])3(?![0-9])[^\n]{0,18}(?<![0-9])90(?![0-9])", doc),
              page, "check confirmation window")
        check(len(re.findall(r"^## ", doc, re.M)) == 6, page, "check section coverage")
        for row in (l for l in doc.splitlines() if l.startswith("|")):
            check(row.endswith("|") and row.count("|") in (3, 4), page, "broken table row")
    return links, FENCE.findall(text), count


def main():
    if not (ROOT / "source/kernel/COPYING").exists() or not LEDGER.exists():
        sys.exit("Run in a full Linux or WSL checkout, with the original source tree.")
    entries = {line.split("  ", 1)[1]: line[:64] for line in LEDGER.read_text().splitlines()}
    check(len(entries) == 5 and all(re.fullmatch(r"[a-f0-9]{64}", v) for v in entries.values()),
          LEDGER, "expected five RC1 digests")
    docs = {ROOT / p for p in ("README.md", "LICENSE.md", "CONTRIBUTING.md", "source/README.md")}
    for folder in ("docs", "tools", "notes", "releases", "source/docs"):
        docs.update((ROOT / folder).rglob("*.md"))
    docs.update(PAGES)
    total = 0
    reference = None
    for page in [*PAGES, *sorted(docs - set(PAGES))]:
        if not page.is_file():
            check(False, page, "missing document")
            continue
        links, blocks, n = scan(page, set(entries))
        total += n
        if page in PAGES:
            if page == PAGES[0]:
                reference = links, blocks
                check(len(blocks) == 2, page, "expected rootfs and build examples")
            else:
                check((links, blocks) == reference, page, "links or code blocks differ from Chinese")
        if page.name in ("MAGISK.md", "MAGISK.en.md"):
            check(entries["Mi9-Cepheus-RC1-Magisk.zip"] in page.read_text(encoding="utf-8"),
                  page, "stale installer checksum")
    if errors:
        sys.exit("\n".join(errors))
    print(f"OK: {len(docs)} documents, {total} link occurrences, 7 overviews, 42 language switches.")
    print("Offline only. Review translations, external destinations and real hardware separately.")


if __name__ == "__main__":
    main()
