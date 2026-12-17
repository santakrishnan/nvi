#!/usr/bin/env python3
"""Publish wiki features from this folder to the Azure DevOps project wiki
through the REST API, without cloning the wiki.

Features, their pages, attachments and where they go under the Sophia page are
listed in wiki.json. A feature with "section": "EGW" goes to Sophia/EGW/<page>;
a feature with "section": null goes straight under Sophia.

Usage (from the repo root, after build_export.py):
    export AZDO_PAT='<personal access token with Wiki: Read & write>'
    python3 docs/azure-wiki/publish_to_azure_wiki.py --list
    python3 docs/azure-wiki/publish_to_azure_wiki.py cj --dry-run          # one feature (key or alias)
    python3 docs/azure-wiki/publish_to_azure_wiki.py cj                    # pages that changed only
    python3 docs/azure-wiki/publish_to_azure_wiki.py egw-header cj         # several features
    python3 docs/azure-wiki/publish_to_azure_wiki.py cj --pages Implementation-Design
    python3 docs/azure-wiki/publish_to_azure_wiki.py --all                 # every feature
    add --force to rewrite pages even when unchanged,
    and --update-attachments to replace changed attachments

Nothing is published without naming a feature or --all. Pages whose content
already matches the wiki are skipped, so a publish only touches what changed.

Only the Python standard library is used. The token is read from the
environment and never printed.
"""
import argparse
import base64
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ATTACH_DIR = os.path.join(HERE, ".attachments")
CFG = json.load(open(os.path.join(HERE, "wiki.json"), encoding="utf-8"))
AZ = CFG["azure"]
API = AZ["api_version"]


def base_url():
    return (f"https://dev.azure.com/{AZ['org']}/{urllib.parse.quote(AZ['project'])}"
            f"/_apis/wiki/wikis/{urllib.parse.quote(AZ['wiki'])}")


def request(method, url, token, body=None, content_type="application/json", headers=None):
    auth = base64.b64encode(f":{token}".encode()).decode()
    data = None
    if body is not None:
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Basic {auth}")
    if data is not None:
        req.add_header("Content-Type", content_type)
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req) as resp:
            text = resp.read().decode()
            return resp.status, (json.loads(text) if text else {}), resp.headers
    except urllib.error.HTTPError as err:
        return err.code, {"error": err.read().decode()[:500]}, err.headers


def page_title(file_stem):
    # Azure DevOps shows "-" in a page file name as a space.
    return file_stem.replace("-", " ")


def wiki_link(path):
    return urllib.parse.quote(path)


def page_url(path):
    return f"{base_url()}/pages?path={urllib.parse.quote(path)}&api-version={API}"


def ensure_folder_page(path, intro, token, dry_run):
    status, _, _ = request("GET", page_url(path), token)
    if status == 200:
        return
    if dry_run:
        print(f"[dry run] create folder page {path}")
        return
    status, resp, _ = request("PUT", page_url(path), token, {"content": f"{intro}\n\n[[_TOSP_]]\n"})
    if status not in (200, 201):
        sys.exit(f"Create of {path} failed (HTTP {status}): {resp}")
    print(f"Created folder page {path}")


def upload_attachments(names, token, args):
    paths = {}
    for name in names:
        target = f"/.attachments/{name}"
        if args.dry_run:
            print(f"[dry run] upload attachment {name}")
            paths[name] = target
            continue
        raw = base64.b64encode(open(os.path.join(ATTACH_DIR, name), "rb").read())
        upload_name = name
        url = f"{base_url()}/attachments?name={urllib.parse.quote(upload_name)}&api-version={API}"
        status, resp, _ = request("PUT", url, token, raw, "application/octet-stream")
        if status not in (200, 201) and "already exists" in str(resp):
            if not args.update_attachments:
                paths[name] = target
                print(f"{name} is already in the wiki, keeping it (use --update-attachments to upload a new copy)")
                continue
            # The wiki can't overwrite an attachment, so upload the new copy under a dated name.
            stem, ext = os.path.splitext(name)
            upload_name = f"{stem}-{time.strftime('%Y%m%d-%H%M%S')}{ext}"
            url = f"{base_url()}/attachments?name={urllib.parse.quote(upload_name)}&api-version={API}"
            status, resp, _ = request("PUT", url, token, raw, "application/octet-stream")
        if status in (200, 201):
            paths[name] = resp.get("path", f"/.attachments/{upload_name}")
            print(f"Uploaded {name} -> {paths[name]}")
        else:
            sys.exit(f"Attachment {name} failed (HTTP {status}): {resp}")
    return paths


def resolve(name):
    """Feature key from a key or alias in wiki.json."""
    for key, feat in CFG["features"].items():
        if name == key or name in feat.get("aliases", []):
            return key
    return None


def publish(key, parent_path, token, args):
    feat = CFG["features"][key]
    page = feat["page"]
    section = feat.get("section")
    base = f"{parent_path}/{section}" if section else parent_path
    feature_path = f"{base}/{page_title(page)}"
    print(f"\n== {key}: {feature_path}")

    if section:
        ensure_folder_page(base, feat.get("section_intro", f"{section} pages."), token, args.dry_run)

    order = [dst for _, dst in feat["pages"]]
    children = {f"{stem}.md": f"{feature_path}/{page_title(stem)}" for stem in order}
    attachment_paths = upload_attachments(sorted(set(feat.get("attachments", {}).values())), token, args)

    def rewrite(text):
        for fname, wpath in children.items():
            text = re.sub(r"\]\(\./(?:" + re.escape(page) + r"/)?" + re.escape(fname),
                          "](" + wiki_link(wpath), text)
        for name, apath in attachment_paths.items():
            text = text.replace(f"](/.attachments/{name})", f"]({wiki_link(apath)})")
        return text

    overview = os.path.join(HERE, f"{page}.md")
    if not os.path.exists(overview):
        sys.exit(f"Missing overview page {overview}. Write it by hand, then publish again.")
    pages = [(feature_path, overview, page)]
    pages += [(children[f"{stem}.md"], os.path.join(HERE, page, f"{stem}.md"), stem) for stem in order]
    if args.pages:
        wanted = {p.replace(" ", "-").lower() for p in args.pages}
        pages = [p for p in pages if p[2].lower() in wanted]
        if not pages:
            print(f"None of {args.pages} is a page of {key}. Pages: {page} (overview), {', '.join(order)}")
            return
    changed = []
    if args.prune and not args.pages:
        changed += prune(feature_path, set(children.values()), token, args)

    # Create or update each page, parent first.
    for wpath, fpath, _stem in pages:
        content = rewrite(open(fpath, encoding="utf-8").read())
        status, existing, headers = request("GET", page_url(wpath) + "&includeContent=true", token)
        if status == 200 and not args.force and existing.get("content", "").strip() == content.strip():
            print(f"Unchanged, skipped {wpath}")
            continue
        if args.dry_run:
            print(f"[dry run] {'update' if status == 200 else 'create'} page {wpath} ({len(content)} characters)")
            continue
        changed.append(wpath)
        if status == 200:
            status, resp, _ = request("PUT", page_url(wpath), token, {"content": content},
                                      headers={"If-Match": headers.get("ETag")})
            if status not in (200, 201):
                sys.exit(f"Update of {wpath} failed (HTTP {status}): {resp}")
            print(f"Updated {wpath}")
        else:
            status, resp, _ = request("PUT", page_url(wpath), token, {"content": content})
            if status not in (200, 201):
                sys.exit(f"Create of {wpath} failed (HTTP {status}): {resp}")
            print(f"Created {wpath}")

    # The wiki keeps pages in creation order, so a move to the same path with newOrder sets the sequence.
    # Only needed when pages were written; skipped pages keep their place.
    if not changed and not args.dry_run:
        print("No page changed; order left as it is.")
        return
    for position, stem in enumerate(order):
        wpath = children[f"{stem}.md"]
        if args.dry_run:
            print(f"[dry run] set {wpath} to position {position + 1}")
            continue
        status, resp, _ = request("POST", f"{base_url()}/pagemoves?api-version={API}", token,
                                  {"path": wpath, "newPath": wpath, "newOrder": position})
        if status in (200, 201):
            print(f"Position {position + 1}: {wpath}")
        else:
            print(f"Could not reorder {wpath} (HTTP {status}): {resp}. Drag it into place in the wiki instead.")


def prune(feature_path, keep, token, args):
    """Delete wiki pages under the feature that wiki.json no longer lists (their subpages go with them)."""
    status, resp, _ = request("GET", page_url(feature_path) + "&recursionLevel=oneLevel", token)
    if status != 200:
        print(f"Could not list pages under {feature_path} (HTTP {status}); nothing pruned.")
        return []
    removed = []
    for sub in resp.get("subPages", []):
        path = sub.get("path")
        if not path or path in keep:
            continue
        if args.dry_run:
            print(f"[dry run] delete page {path} (no longer in wiki.json)")
            continue
        status, err, _ = request("DELETE", page_url(path), token)
        if status in (200, 204):
            print(f"Deleted {path} (no longer in wiki.json)")
            removed.append(path)
        else:
            print(f"Could not delete {path} (HTTP {status}): {err}. Delete it in the wiki instead.")
    return removed


def main():
    ap = argparse.ArgumentParser(description="Publish features listed in wiki.json to the Azure DevOps wiki.")
    ap.add_argument("features", nargs="*", help="feature keys or aliases from wiki.json (see --list)")
    ap.add_argument("--pages", nargs="+", metavar="PAGE",
                    help="only these pages of the named feature(s), by wiki file name, e.g. Implementation-Design")
    ap.add_argument("--force", action="store_true", help="rewrite pages even when the wiki already has the same content")
    ap.add_argument("--all", action="store_true", help="publish every feature in wiki.json")
    ap.add_argument("--list", action="store_true", help="list the features and where they go")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--prune", action="store_true",
                    help="delete wiki pages under the feature that wiki.json no longer lists (try with --dry-run first)")
    ap.add_argument("--update-attachments", action="store_true",
                    help="upload changed attachments again under a dated name and relink the pages")
    args = ap.parse_args()

    if args.list:
        for key, feat in CFG["features"].items():
            where = "/".join(x for x in [AZ["parent_name"], feat.get("section"), page_title(feat["page"])] if x)
            aliases = ", ".join(feat.get("aliases", []))
            print(f"{key:24} {('(' + aliases + ')') if aliases else '':14} -> {where}")
            print(f"{'':39} pages: {', '.join(dst for _, dst in feat['pages'])}")
        return

    if args.all and args.features:
        sys.exit("Use either feature names or --all, not both.")
    names = list(CFG["features"]) if args.all else args.features
    if not names:
        sys.exit("Name the feature(s) to publish (see --list), or use --all.")
    keys = [resolve(n) for n in names]
    unknown = [n for n, k in zip(names, keys) if k is None]
    if unknown:
        sys.exit(f"Unknown feature(s): {', '.join(unknown)}. See --list.")

    token = os.environ.get("AZDO_PAT")
    if not token:
        sys.exit("Set AZDO_PAT to a personal access token with Wiki: Read & write.")

    status, page, _ = request("GET", f"{base_url()}/pages/{AZ['parent_page_id']}?api-version={API}", token)
    if status != 200:
        sys.exit(f"Could not read page {AZ['parent_page_id']} (HTTP {status}): {page}")
    parent_path = page["path"]
    print(f"{AZ['parent_name']} page: {parent_path}")

    for key in keys:
        publish(key, parent_path, token, args)
    print(f"\nDone. Open the {AZ['parent_name']} page in the wiki to check the pages.")


if __name__ == "__main__":
    main()
