# Azure DevOps wiki publishing

Publishes analytics work from this repo to the Unified Commerce project wiki under the **Sophia** page. The repo stays the master copy; the wiki is rebuilt from it.

| File | What it is |
|---|---|
| `wiki.json` | List of wiki features: where each goes under Sophia, its source folder, pages (in wiki order) and attachments |
| `build_export.py` | Builds the wiki pages from the source Markdown for one or all features |
| `publish_to_azure_wiki.py` | Pushes one or all features to the wiki through the REST API (no clone) |
| `<Page>.md` | Overview page for a feature, written by hand |
| `<Page>/` | Generated child pages and `.order` (don't edit; edit the source and rebuild) |
| `.attachments/` | Files attached to wiki pages (generated copies) |

Current features (`python3 docs/azure-wiki/publish_to_azure_wiki.py --list`):

| Key | Wiki location | Source |
|---|---|---|
| `egw-header-navigation` | Sophia / EGW / Header and Navigation Analytics | `egw/header-navigation-analytics` |
| `cj-affiliate-tracking` | Sophia / CJ Affiliate Tracking (all brands) | `ab/cj-tracking` |

## Publish

You choose what goes out; nothing is published unless you name it.

```bash
python3 docs/azure-wiki/build_export.py cj                     # rebuild one feature (or no argument for all)
export AZDO_PAT='<personal access token with Wiki: Read & write>'
python3 docs/azure-wiki/publish_to_azure_wiki.py --list        # features, aliases, pages
python3 docs/azure-wiki/publish_to_azure_wiki.py cj --dry-run  # what would change
python3 docs/azure-wiki/publish_to_azure_wiki.py cj            # CJ only
python3 docs/azure-wiki/publish_to_azure_wiki.py egw-header    # EGW header only
python3 docs/azure-wiki/publish_to_azure_wiki.py egw-header cj # both
python3 docs/azure-wiki/publish_to_azure_wiki.py cj --pages Implementation-Design   # one page
python3 docs/azure-wiki/publish_to_azure_wiki.py --all         # every feature
python3 docs/azure-wiki/publish_to_azure_wiki.py cj --prune --dry-run   # list wiki pages no longer in wiki.json
```

- Pages whose content already matches the wiki are skipped ("Unchanged, skipped"), so even a full feature publish only rewrites what changed. `--force` rewrites them anyway.
- Page order is only reset when at least one page was written.
- `--prune` deletes wiki pages under the feature that `wiki.json` no longer lists. Run it with `--dry-run` first; wiki page history keeps the deleted content.
- Attachments already in the wiki are kept; `--update-attachments` uploads changed copies under a dated name.
- Aliases are set per feature in `wiki.json` (`"aliases": ["cj"]`).

Commit the rebuilt pages so the repo and the wiki match.

## Add a new feature

1. Add an entry to `wiki.json`:

   ```json
   "my-feature": {
     "section": "AB",                       // folder under Sophia; null = directly under Sophia (cross-brand work)
     "section_intro": "America's Best analytics pages.",   // text for the folder page if it has to be created
     "aliases": ["my-short-name"],          // optional short names for the command line
     "page": "My-Feature-Title",            // wiki page name; "-" shows as a space
     "source": "ab/my-feature",             // repo folder with the Markdown
     "pages": [["live-audit-report.md", "Live-Audit"], ["story.md", "Story"]],   // order = wiki order
     "no_toc": ["story.md"],                // pages that get no table of contents
     "attachments": {"Event dictionary.xlsx": "My-Feature-Event-Dictionary.xlsx"}
   }
   ```

   (JSON has no comments; leave them out in the real file.)
2. Write the overview page `docs/azure-wiki/My-Feature-Title.md` by hand: a short intro, a table of the child pages (`./My-Feature-Title/<Page>.md`), attachments as `/.attachments/<name>`, status and a link to the GitHub folder.
3. Run `build_export.py my-feature`, check the output, then publish with `--dry-run` first.

What the build does to each source page:
- removes the first `# ` title (the wiki shows the file name as the title) and adds `[[_TOC_]]` unless listed in `no_toc`;
- rewrites links to other pages of the feature and to attachments; any other repo link becomes a GitHub link, so nothing points at a file the wiki doesn't have (code blocks are left alone);
- uses readable names instead of file names: link text such as `design.md` becomes the page title ("Implementation Design"), attachment and GitHub links drop the extension ("Live checks 2026-12-15"), and bare mentions of the feature's own files become page titles. Write overview pages the same way;
- converts ` ```mermaid ` blocks to the wiki's `::: mermaid` syntax.

Links to repo files that already have a wiki page (for example the NV Data Layer Implementation Standard, wiki page 3182) go in `link_map` in `wiki.json`; the build points them at the wiki page for every feature, so the file isn't uploaded again.

Attachment names must be unique across the whole wiki. An attachment already in the wiki is kept unless `--update-attachments` is used.
