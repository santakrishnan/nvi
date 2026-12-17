#!/usr/bin/env python3
"""Rebuild docs/azure-wiki from the source pages in egw/header-navigation-analytics.

Run from the repo root after editing any source page:
    python3 docs/azure-wiki/build_export.py
Then run publish_to_azure_wiki.py to update the wiki.
"""
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "egw", "header-navigation-analytics")
OUT = os.path.join(ROOT, "docs", "azure-wiki")
P = "Header-and-Navigation-Analytics"
A = "/.attachments/"
GH = "https://github.com/santakrishnan/nvi/blob/main/egw/gtm-container-review/README.md"

PAGES = {
    "story.md": "Story-and-Acceptance-Criteria",
    "live-audit-report.md": "Live-Audit-and-Gap-Report",
    "datalayer-spec.md": "Data-Layer-Contract",
    "gtm-setup-guide.md": "GTM-Implementation-Guide",
}
ATTACH = {
    "EGW%20Redesign%20Analytics%20Implementation.xlsx": ("EGW Redesign Analytics Implementation.xlsx", "EGW-Redesign-Analytics-Implementation.xlsx"),
    "gtm/egw-header-analytics-import.json": ("gtm/egw-header-analytics-import.json", "egw-header-analytics-import.json"),
    "../../standards/data-layer-implementation-standard.pdf": ("../../standards/data-layer-implementation-standard.pdf", "NV-Data-Layer-Implementation-Standard.pdf"),
}


def fix(text):
    for src, dst in PAGES.items():
        text = text.replace(f"](./{src}", f"](./{dst}.md")
    for link, (_, dst) in ATTACH.items():
        text = text.replace(f"](./{link})", f"]({A}{dst})").replace(f"]({link})", f"]({A}{dst})")
    return text.replace("](../gtm-container-review/README.md)", f"]({GH})")


def main():
    os.makedirs(os.path.join(OUT, P), exist_ok=True)
    os.makedirs(os.path.join(OUT, ".attachments"), exist_ok=True)
    for _, (src, dst) in ATTACH.items():
        shutil.copy(os.path.join(SRC, src), os.path.join(OUT, ".attachments", dst))
    for src, dst in PAGES.items():
        text = fix(open(os.path.join(SRC, src), encoding="utf-8").read())
        text = re.sub(r"^# .*\n", "", text, count=1).lstrip("\n")  # the wiki uses the file name as the title
        if src != "story.md":
            text = "[[_TOC_]]\n\n" + text
        open(os.path.join(OUT, P, f"{dst}.md"), "w", encoding="utf-8").write(text)
    print("Rebuilt", OUT, "(the overview page and .order are edited by hand)")


if __name__ == "__main__":
    main()
