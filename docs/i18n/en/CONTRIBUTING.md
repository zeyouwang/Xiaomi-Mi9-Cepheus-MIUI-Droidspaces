# Contributing to the project

[English home](../README.en.md) · [Documentation](INDEX.md)

[English home](../README.en.md) · [Documentation](INDEX.md) · [License scope](LICENSE.md) · [Release review](REVIEW.md)

## Report an issue

Start with the [test record](STATUS.md) and [checklist](CHECKLIST.md). The same symptom can occur at different stages. Identify the last step that definitely worked. Never repeat a flash or recreate a failed write just to report a problem.

| Information | What to include |
| --- | --- |
| Versions | Device codename, MIUI region and full version, Android release and running kernel |
| Source | Commit or package name, release tag, installer revision and related tool versions |
| Stage | Check, build, backup, first confirmation, write readback, cold boot, container or desktop |
| Behavior | Minimal steps, expected and actual results, a few redacted error lines and last working state |
| Evidence | Computer, simulation, development phone or physical test of this exact release. Identify untested items. |

**Keep private** all boot images, ramdisks, partition dumps, raw logs, serial numbers, IMEI, MAC and network addresses, QR codes, passwords, keys and screenshots with personal paths. Summarize any file whose sensitivity is unclear. Avoid posting exploitable security details or real private data in public issues.

## Code and documentation

1. Explain the reason for a change and how you tested it. Cite the upstream project, exact commit, scope and applicable notices. Preserve attribution and licensing. Mark kernel changes and dates. Submit only what you have rights to contribute.
2. Review untracked files and staged changes. Keep build output, original archives and device files outside the repository. For device-write changes, document failures and recovery checks. Separate simulations from physical results.
3. Maintain the Simplified Chinese, English, Turkish, Japanese, Indonesian, Portuguese and French overviews and guides together. Preserve commands, models, checksums, warnings and scope. Check that links such as [installation and recovery](MAGISK.md) keep readers in their chosen language.
4. Run the offline check below in a complete checkout. It verifies project links and key values across languages. Check external availability separately.

```bash
python3 -I -B tools/check-docs.py
git diff --check
```

For unchanged RC1 sources, run `bash build.sh check` on Linux. For edits, use a fresh directory and `bash build.sh edited`, then examine the modifications separately. Preserve the original RC1 manifests and tags. Update source, patches, checksums and test boundaries together for a new release.

---

[English home](../README.en.md) · [Documentation](INDEX.md)
