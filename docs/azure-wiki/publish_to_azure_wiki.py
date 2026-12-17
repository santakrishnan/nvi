#!/usr/bin/env python3
"""Publish the EGW header analytics pages to the Azure DevOps project wiki
through the REST API, without cloning the wiki.

Usage (from the docs/azure-wiki folder):
    export AZDO_PAT='<personal access token with Wiki: Read & write>'
    python3 publish_to_azure_wiki.py --dry-run   # show what would happen
    python3 publish_to_azure_wiki.py             # publish or update the pages
    python3 publish_to_azure_wiki.py --update-attachments   # also replace changed attachments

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

ORG = "NVIDevOps"
PROJECT = "Unified Commerce"
WIKI = "Unified-Commerce.wiki"
PARENT_PAGE_ID = 3086  # the "Sophia" page
API = "7.1"

HERE = os.path.dirname(os.path.abspath(__file__))
SECTION = "EGW"  # folder page under Sophia that holds the EGW pages
FEATURE = "Header-and-Navigation-Analytics"
ATTACH_DIR = os.path.join(HERE, ".attachments")


def base_url():
    return (f"https://dev.azure.com/{ORG}/{urllib.parse.quote(PROJECT)}"
            f"/_apis/wiki/wikis/{urllib.parse.quote(WIKI)}")


def request(method, url, token, body=None, content_type="application/json"):
    auth = base64.b64encode(f":{token}".encode()).decode()
    data = None
    if body is not None:
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Basic {auth}")
    if data is not None:
        req.add_header("Content-Type", content_type)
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--update-attachments", action="store_true",
                    help="upload changed attachments again under a dated name and relink the pages")
    args = ap.parse_args()

    token = os.environ.get("AZDO_PAT")
    if not token:
        sys.exit("Set AZDO_PAT to a personal access token with Wiki: Read & write.")

    # 1. Find where the Sophia page lives.
    status, page, _ = request("GET", f"{base_url()}/pages/{PARENT_PAGE_ID}?api-version={API}", token)
    if status != 200:
        sys.exit(f"Could not read page {PARENT_PAGE_ID} (HTTP {status}): {page}")
    parent_path = page["path"]
    section_path = f"{parent_path}/{SECTION}"
    feature_path = f"{section_path}/{page_title(FEATURE)}"
    print(f"Sophia page: {parent_path}")
    print(f"New pages go under: {feature_path}")

    # The EGW folder page must exist before pages can go under it.
    url = f"{base_url()}/pages?path={urllib.parse.quote(section_path)}&api-version={API}"
    status, _, _ = request("GET", url, token)
    if status != 200:
        if args.dry_run:
            print(f"[dry run] create folder page {section_path}")
        else:
            status, resp, _ = request("PUT", url, token, {"content": "Eyeglass World analytics pages.\n\n[[_TOSP_]]\n"})
            if status not in (200, 201):
                sys.exit(f"Create of {section_path} failed (HTTP {status}): {resp}")
            print(f"Created folder page {section_path}")

    # 2. Map file names to wiki paths.
    order = [l.strip() for l in open(os.path.join(HERE, FEATURE, ".order")) if l.strip()]
    children = {f"{stem}.md": f"{feature_path}/{page_title(stem)}" for stem in order}

    # 3. Upload attachments.
    attachment_paths = {}
    for name in sorted(os.listdir(ATTACH_DIR)):
        target = f"/.attachments/{name}"
        if args.dry_run:
            print(f"[dry run] upload attachment {name}")
            attachment_paths[name] = target
            continue
        raw = base64.b64encode(open(os.path.join(ATTACH_DIR, name), "rb").read())
        upload_name = name
        url = f"{base_url()}/attachments?name={urllib.parse.quote(upload_name)}&api-version={API}"
        status, resp, _ = request("PUT", url, token, raw, "application/octet-stream")
        if status not in (200, 201) and "already exists" in str(resp):
            if not args.update_attachments:
                attachment_paths[name] = target
                print(f"{name} is already in the wiki, keeping it (use --update-attachments to upload a new copy)")
                continue
            # The wiki can't overwrite an attachment, so upload the new copy under a dated name.
            stem, ext = os.path.splitext(name)
            upload_name = f"{stem}-{time.strftime('%Y%m%d-%H%M%S')}{ext}"
            url = f"{base_url()}/attachments?name={urllib.parse.quote(upload_name)}&api-version={API}"
            status, resp, _ = request("PUT", url, token, raw, "application/octet-stream")
        if status in (200, 201):
            attachment_paths[name] = resp.get("path", f"/.attachments/{upload_name}")
            print(f"Uploaded {name} -> {attachment_paths[name]}")
        else:
            sys.exit(f"Attachment {name} failed (HTTP {status}): {resp}")

    # 4. Rewrite links from file paths to wiki paths.
    def rewrite(text):
        for fname, wpath in children.items():
            text = re.sub(r"\]\(\./(?:" + re.escape(FEATURE) + r"/)?" + re.escape(fname),
                          "](" + wiki_link(wpath), text)
        for name, apath in attachment_paths.items():
            text = text.replace(f"](/.attachments/{name})", f"]({wiki_link(apath)})")
        return text

    pages = [(feature_path, os.path.join(HERE, f"{FEATURE}.md"))]
    pages += [(children[f"{stem}.md"], os.path.join(HERE, FEATURE, f"{stem}.md")) for stem in order]

    # 5. Create or update each page, parent first.
    for wpath, fpath in pages:
        content = rewrite(open(fpath, encoding="utf-8").read())
        url = f"{base_url()}/pages?path={urllib.parse.quote(wpath)}&api-version={API}"
        if args.dry_run:
            print(f"[dry run] create or update page {wpath} ({len(content)} characters)")
            continue
        status, existing, headers = request("GET", url, token)
        if status == 200:
            etag = headers.get("ETag")
            req = urllib.request.Request(url, data=json.dumps({"content": content}).encode(), method="PUT")
            auth = base64.b64encode(f":{token}".encode()).decode()
            req.add_header("Authorization", f"Basic {auth}")
            req.add_header("Content-Type", "application/json")
            req.add_header("If-Match", etag)
            try:
                urllib.request.urlopen(req)
                print(f"Updated {wpath}")
            except urllib.error.HTTPError as err:
                sys.exit(f"Update of {wpath} failed (HTTP {err.code}): {err.read().decode()[:500]}")
        else:
            status, resp, _ = request("PUT", url, token, {"content": content})
            if status not in (200, 201):
                sys.exit(f"Create of {wpath} failed (HTTP {status}): {resp}")
            print(f"Created {wpath}")

    # 6. Put the child pages in the order the .order file lists them.
    #    The wiki keeps pages in the order they were created, not alphabetically,
    #    so a page move to the same path with newOrder fixes the sequence.
    for position, stem in enumerate(order):
        wpath = children[f"{stem}.md"]
        if args.dry_run:
            print(f"[dry run] set {wpath} to position {position + 1}")
            continue
        url = f"{base_url()}/pagemoves?api-version={API}"
        status, resp, _ = request("POST", url, token,
                                  {"path": wpath, "newPath": wpath, "newOrder": position})
        if status in (200, 201):
            print(f"Position {position + 1}: {wpath}")
        else:
            print(f"Could not reorder {wpath} (HTTP {status}): {resp}. Drag it into place in the wiki instead.")

    print("Done. Open the Sophia page in the wiki to check the new pages.")


if __name__ == "__main__":
    main()
