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
I18N = ROOT / "docs/i18n"
LANGUAGES = {
    "zh": "简体中文", "en": "English", "tr": "Türkçe", "ja": "日本語",
    "id": "Bahasa Indonesia", "pt-BR": "Português", "fr": "Français",
}
TRANSLATED = tuple(code for code in LANGUAGES if code != "zh")
HOME = {lang: I18N / f"README.{lang}.md" for lang in TRANSLATED}
HOME["zh"] = ROOT / "README.md"
INDEX = {lang: I18N / lang / "INDEX.md" for lang in LANGUAGES}
PAGES = [HOME[lang] for lang in LANGUAGES]
LEGACY = ROOT / "docs/MAGISK.en.md"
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
TOPICS[LEGACY] = "MAGISK"
TOPICS[ROOT / "tools/magisk"] = "INSTALLER"
FOLDERS = {I18N / lang: lang for lang in TRANSLATED}
ORIGINAL_RELEASE = "https://github.com" + PROJECT + "releases/tag/" + TAG
# These are verbatim message prefixes from the RC1 installer, for comparison on the phone.
MESSAGES = (
    "预检通过", "尚未刷写。再次操作将直接修改 boot 分区", "boot 写入和读回一致，尚未重启。",
    "写入失败。已恢复原 boot 并读回确认。", "危险：恢复未验证。", "读回一致但关闭异常。",
)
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


def language_bar(page, doc, pages):
    """Only the explicit language selector may leave the current document set."""
    lookup = {target: LANGUAGES[lang] for lang, target in pages.items()}
    active = re.findall(r"<strong>([^<]+)</strong>", doc)
    check([label for label in active if label in LANGUAGES.values()] == [lookup[page]],
          page, "wrong active language")
    switches = re.findall(r'<a href="([^"\n]+)">([^<]+)</a>', doc)
    targets = []
    for target, label in switches:
        path = (page.parent / unquote(target)).resolve()
        check(lookup.get(path) == label, page, f"language and destination differ: {label}")
        targets.append(path)
    check(len(targets) == len(lookup) - 1 and set(targets) == set(lookup) - {page},
          page, "language switch must reach the other six pages")


def check_translation(page, text, topic):
    source = ROOT / SOURCES[topic]
    if not source.is_file():
        check(False, source, "missing original")
        return
    original = source.read_text(encoding="utf-8")
    before, after = code_samples(original), code_samples(text)
    if topic in ("FIELD", "CHECKLIST") and after:
        check_prose(page, after[0], FOLDERS[page.parent])
    if topic == "FIELD" and before and after:
        # Translate labels while keeping every Mermaid edge and node.
        before[0] = re.sub(r'"[^"\n]+"', '""', before[0])
        after[0] = re.sub(r'"[^"\n]+"', '""', after[0])
    if topic == "CHECKLIST":
        lines = r"^(?:### |- |\d+\. )"
        check(len(before) == len(after) == 1 and
              re.findall(lines, before[0], re.M) == re.findall(lines, after[0], re.M),
              page, "incomplete report template")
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
        rows = r"^\| \x60trixie.*$|^\| [^|\n]*(\| \(\d+, \d+, \d+\) \|.*)$"

        def examples(content):
            return [m[1] or m[0] for m in re.finditer(rows, content, re.M)]

        check(len(examples(original)) == 4 and examples(original) == examples(text),
              page, "APT sources or paired GPU readbacks differ")


def check_index(page, lang, targets):
    if lang == "zh":
        guides = {ROOT / src for src in SOURCES.values()}
    else:
        guides = {I18N / lang / (topic + ".md") for topic in SOURCES}
    check(len(targets) == len(guides) and set(targets) == guides, page,
          "index must link once to every guide in the selected language")


def check_prose(page, doc, lang):
    # UI strings, log excerpts and the language selector are intentionally verbatim.
    prose = re.sub(r'<p align="center">.*?</p>|\x60[^\x60\n]*\x60', "", doc, flags=re.S)
    if lang == "ja":
        check(re.search(r"[\u3041-\u3096\u30a1-\u30fa]", prose), page, "expected Japanese prose")
        for line in prose.splitlines():
            if re.search(r"[\u4e00-\u9fff]{8,}", line) and not re.search(r"[\u3041-\u30fa]", line):
                check(False, page, "check untranslated Japanese text")
    else:
        check(not re.search(r"[\u4e00-\u9fff]", prose), page, "check untranslated Chinese text")


def scan(page, ledger):
    text = page.read_text(encoding="utf-8")
    check(text.count("\x60" * 3) % 2 == 0, page, "unclosed code block")
    doc = FENCE.sub("", text)
    links = set()
    count = 0
    language = FOLDERS.get(page.parent) or next((l for l, path in HOME.items() if path == page), None)
    if page == LEGACY:
        language = "en"
    elif page == INDEX["zh"]:
        language = "zh"
    lang = language if language in TRANSLATED else None
    directory = I18N / lang if lang else None
    overview = page in PAGES
    index = page in INDEX.values()
    if overview or index:
        language_bar(page, doc, HOME if overview else INDEX)
    if lang:
        check_prose(page, doc, lang)
        if not overview:
            check(doc.startswith("# "), page, "missing guide title")
    within = set()
    guides = []
    for md, html in LINK.findall(doc):
        target = md or html
        u = urlsplit(target)
        count += 1
        if u.scheme or u.netloc:
            check(u.scheme in ("https", "http") and bool(u.netloc) and not u.username,
                  page, f"unexpected URL {target}")
            github_path = unquote(u.path)
            if lang and u.hostname == "github.com":
                check(github_path.rstrip("/") != PROJECT.rstrip("/"), page, "link to the selected home page")
            if u.hostname == "github.com" and github_path.startswith(PROJECT):
                rel = github_path[len(PROJECT):]
                if rel.startswith("releases/download/"):
                    check(rel.startswith(f"releases/download/{TAG}/")
                          and rel.rsplit("/", 1)[-1] in ledger | {"SHA256SUMS"},
                          page, f"unknown asset {rel}")
                if rel.startswith(("blob/", "tree/")):
                    bits = rel.split("/", 2)
                    check(len(bits) == 3 and bits[1] in (TAG, "main")
                          and (ROOT / bits[-1]).exists(), page, f"missing project path {rel}")
                if lang and rel.startswith(("blob/", "tree/")):
                    path = ROOT / rel.split("/", 2)[-1]
                    check(path.suffix.lower() != ".md" and path not in TOPICS and
                          not (path / "README.md").exists(), page, "use a local translated guide")
                if lang and rel.startswith("releases/tag/"):
                    check(page == directory / "RELEASE.md" and target == ORIGINAL_RELEASE,
                          page, "route releases through the translated file list")
            links.add("RELEASE" if target == ORIGINAL_RELEASE else target)
            continue
        if not u.path:
            check(unquote(u.fragment) in anchors(doc), page, f"unmatched heading {target}")
            if not overview:
                links.add(target)
            continue
        p = (page.parent / unquote(u.path)).resolve()
        check(p.is_relative_to(ROOT) and p.exists(), page, f"missing or external path {target}")
        if not p.is_relative_to(ROOT) or not p.exists():
            continue
        if u.fragment and p.is_file() and p.suffix == ".md":
            check(unquote(u.fragment) in anchors(p.read_text(encoding="utf-8")),
                  page, f"unmatched destination heading {target}")
        if html and ((overview and p in PAGES) or (index and p in INDEX.values())):
            continue
        if index and p != HOME[language]:
            guides.append(p)
        if language and p == INDEX[language]:
            within.add("INDEX")
            continue
        if language and p == HOME[language]:
            within.add("HOME")
            continue
        topic = TOPICS.get(p)
        if lang:
            if p.parent == directory and p.suffix == ".md":
                check(p.stem in SOURCES or p.stem == "INDEX", page, f"unknown guide {target}")
                topic = p.stem
                within.add(topic)
            elif p.suffix.lower() == ".md" or (p / "README.md").exists() or p in TOPICS:
                check(False, page, f"link leaves {lang} documentation: {target}")
        if topic != "INDEX":
            links.add(topic or str(p))
    if index:
        check_index(page, language, guides)
        check("HOME" in within, page, "missing local home link")
    elif lang and not overview:
        check({"INDEX", "HOME"} <= within, page, "missing return to index or home")
        topic = "MAGISK" if page == LEGACY else page.stem
        if topic in SOURCES:
            check_translation(page, text, topic)
        else:
            check(False, page, "unmapped translated document")
        columns = None
        for line in doc.splitlines():
            if line.startswith("|"):
                columns = columns or line.count("|")
                check(line.endswith("|") and line.count("|") == columns, page, "broken table row")
            else:
                columns = None
    if overview:
        check("INDEX" in within, page, "missing local index")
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
    entries = {}
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        digest, sep, name = line.partition("  ")
        check(sep and name and name not in entries, LEDGER, "bad or duplicate entry")
        entries[name] = digest
    for name, messages in (("module/customize.sh", MESSAGES[:1]), ("device.c", MESSAGES[1:])):
        source = ROOT / "tools/magisk" / name
        output = source.read_text(encoding="utf-8") if source.is_file() else ""
        for msg in messages:
            check(msg in output, source, "update documented installer messages")
    check(len(entries) == 5 and all(re.fullmatch(r"[a-f0-9]{64}", v) for v in entries.values()),
          LEDGER, "expected five RC1 digests")
    docs = {ROOT / p for p in ("README.md", "LICENSE.md", "CONTRIBUTING.md", "source/README.md")}
    for folder in ("docs", "tools", "notes", "releases", "source/docs"):
        docs.update((ROOT / folder).rglob("*.md"))
    docs.update(PAGES)
    docs.update(INDEX.values())
    docs.update(TOPICS.keys() - {ROOT / "tools/magisk"})
    for folder in FOLDERS:
        docs.update(folder / (topic + ".md") for topic in (*SOURCES, "INDEX"))
    total = 0
    reference = None
    destinations = {}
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
        if page.parent in FOLDERS and page.stem in SOURCES:
            expected = destinations.setdefault(page.stem, links)
            check(links == expected, page, "guide destinations differ between translations")
        if page.name in ("MAGISK.md", "MAGISK.en.md"):
            guide = page.read_text(encoding="utf-8")
            for msg in MESSAGES:
                check(msg in guide, page, f"missing installer message {msg}")
            expected = entries.get("Mi9-Cepheus-RC1-Magisk.zip")
            check(expected and expected in guide,
                  page, "stale installer checksum")
    if LEGACY.exists() and (I18N / "en/MAGISK.md").exists():
        current = (I18N / "en/MAGISK.md").read_text(encoding="utf-8")
        current = current.replace("(../README.en.md)", "(i18n/README.en.md)").replace("(../../../", "(../")
        current = re.sub(r"\]\(([A-Z]+\.md)\)", r"](i18n/en/\1)", current)
        legacy = LEGACY.read_text(encoding="utf-8")
        redirect = "[Current English installer guide](i18n/en/MAGISK.md)\n\n"
        check(redirect in legacy and legacy.replace(redirect, "") == current,
              LEGACY, "keep the legacy English entry point in sync")
    if errors:
        sys.exit("\n".join(errors))
    switches = 2 * len(PAGES) * (len(PAGES) - 1)
    print(f"OK: {len(docs)} documents, {total} link occurrences, {len(PAGES)} overviews, "
          f"{len(INDEX)} indexes, {switches} language switches, "
          f"{len(TRANSLATED)} translated sets of {len(SOURCES)} guides.")
    print("Offline only. Review translations, external destinations and real hardware separately.")


if __name__ == "__main__":
    main()
