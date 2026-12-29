#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 zeyouwang
"""Verify local navigation, translations and release examples in a full checkout."""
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
I18N = ROOT / "docs/i18n"
TRANSLATED = ("ja",)
SOURCES = {
    "RELEASE": "releases/v1.0.0-rc1/README.md",
    "MAGISK": "docs/MAGISK.md",
    "WINDOWS": "docs/WINDOWS.md",
    "TOOLS": "tools/README.md",
    "INSTALLER": "tools/magisk/README.md",
    "SOURCE": "source/README.md",
    "BUILD": "source/docs/BUILD.md",
    "DEPLOY": "source/docs/DEPLOY.md",
    "SOURCES": "source/docs/SOURCES.md",
    "VALIDATION": "source/docs/VALIDATION.md",
    "RECONSTRUCT": "docs/RECONSTRUCT.md",
    "STATUS": "docs/STATUS.md",
    "FIELD": "notes/README.md",
    "KERNEL": "notes/docs/kernel-notes.md",
    "DEBIAN": "notes/docs/debian-notes.md",
    "CHECKLIST": "notes/docs/validation.md",
    "REVIEW": "docs/RELEASE-REVIEW.md",
    "LICENSE": "LICENSE.md",
    "CONTRIBUTING": "CONTRIBUTING.md",
}
TOPICS = {ROOT / path: name for name, path in SOURCES.items()}
TOPICS[ROOT / "docs/MAGISK.en.md"] = "MAGISK"
TOPICS[ROOT / "tools/magisk"] = "INSTALLER"
HOME = {lang: I18N / f"README.{lang}.md" for lang in TRANSLATED}
FOLDERS = {I18N / lang: lang for lang in TRANSLATED}
ORIGINAL_RELEASE = "https://github.com" + PROJECT + "releases/tag/" + TAG
errors = []


def check(ok, page, message):
    if not ok:
        errors.append(f"{page.relative_to(ROOT)}: {message}")


def anchors(text):
    found = set(re.findall(r'<a (?:id|name)="([^"]+)"', text))
    for title in re.findall(r"^#{1,6} (.*)$", text, re.M):
        found.add(re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-"))
    return found


def code_samples(text):
    # The package-directory comment is translated in the prose.
    return [re.sub(r"^# 在存放发布归档的目录中\n", "", block) for block in FENCE.findall(text)]


def check_translation(page, text, topic):
    source = ROOT / SOURCES[topic]
    if not source.is_file():
        check(False, source, "missing original")
        return
    original = source.read_text(encoding="utf-8")
    before, after = code_samples(original), code_samples(text)
    if topic == "FIELD" and after:
        # Translate labels while keeping every Mermaid edge and node.
        before[0] = re.sub(r'"[^"\n]+"', '""', before[0])
        after[0] = re.sub(r'"[^"\n]+"', '""', after[0])
    if topic == "CHECKLIST":
        check(len(after) == 1 and after[0].count("### ") == 3, page, "missing report template")
        check(text.count("- [ ] ") == original.count("- [ ] "), page, "checklist incomplete")
    else:
        check(after == before, page, "different command blocks, test output or graph topology")
    for digest in set(re.findall(r"\b[a-f0-9]{40,64}\b", original)):
        check(digest in text, page, f"missing reference {digest}")
    if topic == "KERNEL":
        rows = r"^\| [\x60][A-Z_0-9]+[\x60] \| [ymn—] \|.*$|^\| SM8150P? v[12] \|.*$"
        check(re.findall(rows, original, re.M) == re.findall(rows, text, re.M),
              page, "kernel configuration or timing rows differ")
    if topic in ("MAGISK", "RELEASE"):
        check("> [!WARNING]" in text, page, "missing experimental release warning")
        for val in ("4.14.180-perf-gb24d113", "4.14.190-perf-mi9ds", "V12.5.6.0.RFACNXM",
                    "Magisk 31.1", "cepheus"):
            check(val in text, page, f"missing version {val}")
        check(re.search(r"(?<!\d)3(?!\d)[^\n]{0,18}(?<!\d)90(?!\d)", text), page, "check action timing")
    if topic == "MAGISK":
        for val in ("versionCode=2", "boot-before.img", "134217728", "128 MiB", "ready.sha256",
                    "candidate.img", "UNVERIFIED.part", "USB", "Fastboot"):
            check(val in text, page, f"missing recovery detail {val}")
    if topic in ("LICENSE", "REVIEW"):
        check("MIT" in text and "CC BY 4.0" in text,
              page, "missing license scope")
    if topic == "DEBIAN":
        for val in ("55, 209, 166", "243, 157, 59", "20, 37, 57", "trixie-security"):
            check(val in text, page, f"missing deployment example {val}")


def scan(page, ledger):
    text = page.read_text(encoding="utf-8")
    check(text.count("\x60" * 3) % 2 == 0, page, "unclosed code block")
    doc = FENCE.sub("", text)
    links = set()
    languages = []
    count = 0
    lang = FOLDERS.get(page.parent) or next((l for l, path in HOME.items() if path == page), None)
    directory = I18N / lang if lang else None
    within = set()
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
                if lang and rel.startswith(("blob/", "tree/")):
                    path = ROOT / unquote(rel.split("/", 2)[-1])
                    check(path.suffix.lower() != ".md" and path not in TOPICS and
                          not (path / "README.md").exists(), page, "use a local translated guide")
                if lang and rel.startswith("releases/tag/"):
                    check(page == directory / "RELEASE.md" and target == ORIGINAL_RELEASE,
                          page, "route releases through the translated file list")
                if lang:
                    check(rel != "", page, "link to the selected home page")
            links.add("RELEASE" if target == ORIGINAL_RELEASE else target)
            continue
        if not u.path:
            check(unquote(u.fragment) in anchors(doc), page, f"unmatched heading {target}")
            continue
        p = (page.parent / unquote(u.path)).resolve()
        check(p.is_relative_to(ROOT) and p.exists(), page, f"missing or external path {target}")
        if not p.is_relative_to(ROOT) or not p.exists():
            continue
        if u.fragment and p.is_file() and p.suffix == ".md":
            check(unquote(u.fragment) in anchors(p.read_text(encoding="utf-8")),
                  page, f"unmatched destination heading {target}")
        if html and page in PAGES and p in PAGES:
            languages.append(p)
            continue
        topic = TOPICS.get(p)
        if lang:
            if p.parent == directory and p.suffix == ".md":
                check(p.stem in SOURCES or p.stem == "INDEX", page, f"unknown guide {target}")
                topic = p.stem
                within.add(topic)
            elif p == HOME[lang]:
                within.add("HOME")
            elif p.suffix.lower() == ".md" or (p / "README.md").exists() or p in TOPICS:
                check(False, page, f"link leaves {lang} documentation: {target}")
        if topic != "INDEX":
            links.add(topic or str(p))
    if lang:
        if page == HOME[lang]:
            check("INDEX" in within, page, "missing local index")
        else:
            check("HOME" in within, page, "missing local home link")
            if page.stem == "INDEX":
                check(within == set(SOURCES) | {"HOME"}, page, "incomplete local guide index")
            else:
                check("INDEX" in within, page, "missing return to index")
                if page.stem in SOURCES:
                    check_translation(page, text, page.stem)
                else:
                    check(False, page, "unmapped translated document")
            columns = None
            for line in doc.splitlines():
                if line.startswith("|"):
                    columns = columns or line.count("|")
                    check(line.endswith("|") and line.count("|") == columns, page, "broken table row")
                else:
                    columns = None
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
    docs.update(TOPICS.keys() - {ROOT / "tools/magisk"})
    for folder in FOLDERS:
        docs.update(folder / (topic + ".md") for topic in (*SOURCES, "INDEX"))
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
                check((links, blocks) == reference, page, "overview topics, downloads or code blocks differ")
        if page.name in ("MAGISK.md", "MAGISK.en.md"):
            check(entries["Mi9-Cepheus-RC1-Magisk.zip"] in page.read_text(encoding="utf-8"),
                  page, "stale installer checksum")
    if errors:
        sys.exit("\n".join(errors))
    print(f"OK: {len(docs)} documents, {total} link occurrences, 7 overviews, 42 language switches, "
          f"{len(TRANSLATED)} translated sets of {len(SOURCES)} guides plus indexes.")
    print("Offline only. Review translations, external destinations and real hardware separately.")


if __name__ == "__main__":
    main()
