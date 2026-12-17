#!/usr/bin/env python3
"""Build Azure DevOps wiki pages from the source Markdown in this repo.

Every feature that goes to the wiki is listed in wiki.json (next to this file).
For each feature the script:
  - copies each source page to docs/azure-wiki/<page>/<wiki name>.md, dropping the
    first "# " title (the wiki uses the file name as the title) and adding a
    table of contents unless the page is listed in "no_toc";
  - rewrites links: repo paths listed in "link_map" (for example the NV standard)
    to their wiki page, links to other pages of the feature, to attachments, and
    anything else in the repo to its GitHub URL, so no link points at a file the
    wiki lacks;
  - shows readable names instead of file names: link text such as "design.md" becomes
    the page title ("Implementation Design"), attachment and GitHub links lose their
    extension, and bare mentions of the feature's own files become page titles;
  - converts ```mermaid blocks to the wiki's ::: mermaid syntax;
  - copies attachments to docs/azure-wiki/.attachments/;
  - writes the .order file from the order in wiki.json.
The overview page docs/azure-wiki/<page>.md is written by hand and is not touched.

Usage, from the repo root:
    python3 docs/azure-wiki/build_export.py                 # all features
    python3 docs/azure-wiki/build_export.py cj                     # one feature (key or alias)
Then run publish_to_azure_wiki.py for the same feature.
"""
import json
import os
import posixpath
import re
import shutil
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ATTACH_OUT = os.path.join(HERE, ".attachments")
LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")
FILEISH = re.compile(r"^`?[\w .,()%/-]*(\.(md|xlsx|xls|pdf|json|eml|csv|txt)|/)`?$", re.I)


def human(name):
    """Readable name from a file name, page name or URL segment: 'live-checks-2026-12-15.md' -> 'Live checks 2026-12-15'."""
    name = urllib.parse.unquote(name.rstrip("/").split("/")[-1])
    name = re.sub(r"\.(md|xlsx|xls|pdf|json|eml|csv|txt)$", "", name, flags=re.I)
    words = re.sub(r"[-_](?!\d)|(?<!\d)[-_]", " ", name).strip()  # keep dashes inside dates
    return words[:1].upper() + words[1:]


def load_config():
    with open(os.path.join(HERE, "wiki.json"), encoding="utf-8") as f:
        return json.load(f)


def repo_path(source, target):
    """Resolve a link target written in a file under `source` to a repo-relative path."""
    return posixpath.normpath(posixpath.join(source, urllib.parse.unquote(target)))


def make_fixer(cfg, feat, is_overview):
    source = feat["source"]
    pages = {repo_path(source, src): dst for src, dst in feat["pages"]}
    attach = {repo_path(source, src): name for src, name in feat.get("attachments", {}).items()}
    prefix = f"./{feat['page']}/" if is_overview else "./"
    link_map = {k: v for k, v in cfg.get("link_map", {}).items() if not k.startswith("_")}

    def fix_link(m):
        text, target = m.group(1), m.group(2)
        if re.match(r"^(https?:|mailto:|#|/)", target):
            return m.group(0)
        path, _, anchor = target.partition("#")
        anchor = f"#{anchor}" if anchor else ""
        full = repo_path(source, path)
        if full in link_map:
            url, name = link_map[full], human(link_map[full])
        elif full in pages:
            url, name = f"{prefix}{pages[full]}.md{anchor}", human(pages[full])
        elif full in attach:
            url, name = f"/.attachments/{attach[full]}", human(attach[full])
        else:
            kind = "tree" if path.endswith("/") else "blob"
            url = f"{cfg['github']}/{kind}/{cfg['branch']}/{urllib.parse.quote(full)}{anchor}"
            name = human(full) if not path.endswith("/") else f"{human(full)} folder"
        # File names as link text read badly in the wiki: show a readable name instead.
        if FILEISH.match(text.strip()):
            text = name
        return f"[{text}]({url})"

    page_names = {posixpath.basename(src): human(dst) for src, dst in feat["pages"]}

    def plain_names(text):
        # Bare mentions of this feature's source files ("see design.md section 5") -> page names.
        for fname, title in page_names.items():
            text = re.sub(r"(?<![\w/.\[-])(?<!\]\()`?" + re.escape(fname) + r"`?(?![\w-])", title, text)
        return text

    def fix(text):
        # Rewrite links outside fenced code blocks only (code can contain "](" too).
        parts = re.split(r"(```.*?```)", text, flags=re.S)
        for i in range(0, len(parts), 2):
            parts[i] = plain_names(LINK.sub(fix_link, parts[i]))
        text = "".join(parts)
        return re.sub(r"```mermaid\n(.*?)```", lambda m: f"::: mermaid\n{m.group(1)}:::", text, flags=re.S)

    return fix


def build(cfg, key):
    feat = cfg["features"][key]
    src_dir = os.path.join(ROOT, feat["source"])
    out_dir = os.path.join(HERE, feat["page"])
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(ATTACH_OUT, exist_ok=True)

    for src, name in feat.get("attachments", {}).items():
        shutil.copy(os.path.join(src_dir, src), os.path.join(ATTACH_OUT, name))

    fix = make_fixer(cfg, feat, is_overview=False)
    no_toc = set(feat.get("no_toc", []))
    for src, dst in feat["pages"]:
        text = open(os.path.join(src_dir, src), encoding="utf-8").read()
        text = re.sub(r"^# .*\n", "", fix(text), count=1).lstrip("\n")
        if src not in no_toc:
            text = "[[_TOC_]]\n\n" + text
        with open(os.path.join(out_dir, f"{dst}.md"), "w", encoding="utf-8") as f:
            f.write(text)

    with open(os.path.join(out_dir, ".order"), "w", encoding="utf-8") as f:
        f.write("\n".join(dst for _, dst in feat["pages"]) + "\n")

    overview = os.path.join(HERE, f"{feat['page']}.md")
    if not os.path.exists(overview):
        print(f"  note: write the overview page by hand: {os.path.relpath(overview, ROOT)}")
    print(f"Built {key}: {len(feat['pages'])} pages in {os.path.relpath(out_dir, ROOT)}")


def main():
    cfg = load_config()
    names = sys.argv[1:] or list(cfg["features"])
    for name in names:
        key = next((k for k, f in cfg["features"].items() if name == k or name in f.get("aliases", [])), None)
        if key is None:
            sys.exit(f"Unknown feature '{name}'. Known: {', '.join(cfg['features'])}")
        build(cfg, key)


if __name__ == "__main__":
    main()
