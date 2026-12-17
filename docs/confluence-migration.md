# Moving the analytics docs to Confluence

This is the plan for moving the nvi repo's reports and guides to the internal National Vision Confluence.

## What lives where

Keep one master copy of each document so the two places never drift apart.

| Content | Master copy | Why |
|---|---|---|
| Reports, stories, guides, standards (Markdown files) | **Confluence** | Readers are product, marketing, agencies and developers. They comment and search in Confluence. |
| GTM import file (`gtm/*.json`), scripts, test code | **GitHub (nvi repo)** | These are files you run or import. Version history and diffs matter. Link them from the Confluence page. |
| Event dictionary spreadsheet (`.xlsx`) | **Confluence attachment** (or SharePoint, if the team edits it there) | One editable file. Link it from the feature page. |
| Evidence screenshots | **GitHub** | Kept for audit, not for reading. |

After a page moves, replace the Markdown file's body with one line pointing to the Confluence page, so nobody edits an old copy.

## Page tree

```
Digital Analytics (space)
├── Standards
│   ├── Data Layer Implementation Standard          (attach the PDF, or rebuild it as a page)
│   └── Review checklist for new events and tags     (standards/README.md)
├── Eyeglass World
│   ├── Header and navigation analytics              (feature overview: status, owner, Jira link)
│   │   ├── Story and acceptance criteria            (story.md)
│   │   ├── Live audit and gap report                (live-audit-report.md)
│   │   ├── Data layer contract for developers       (datalayer-spec.md)
│   │   ├── GTM implementation guide                 (gtm-setup-guide.md, link to the import JSON)
│   │   └── Event dictionary                         (attach the .xlsx)
│   └── GTM container review (GTM-MXQ3M2)            (gtm-container-review/README.md)
│       └── Tag inventory                            (tag-inventory.md)
└── America's Best
    ├── CJ affiliate tracking                        (ab/cj-tracking)
    └── Consent: hold the first page view            (ab/consent-first-page-hold)
```

Each brand gets one parent page, and each feature gets an overview page whose children are the same document types every time: story, audit, developer contract, GTM guide and event dictionary. New work then has an obvious home.

## Page conventions

- **Page properties at the top of every feature page:** brand, status (draft, in review, approved, live), owner, Jira epic, GTM container, GA4 property, last verified date. Confluence's Page Properties Report on the brand page then lists every feature and its status.
- **Labels:** `analytics`, the brand (`egw`, `ab`), the type (`audit`, `spec`, `gtm-guide`, `standard`).
- **Titles:** include the brand, because Confluence search shows titles without the page tree. For example, "EGW header navigation: live audit".
- **Section numbers:** drop them in Confluence and use the page's table-of-contents macro. Keep the finding IDs (S1, G1, C1, J1, R1, P1), because other pages and Jira tickets refer to them.
- **Code blocks:** use the Code macro with the language set (`javascript`, `json`).
- **Long tables** (the AC scorecard, tag inventory): keep them as Confluence tables. Confluence can't sort or filter a native table without an add-on, so the tag inventory can also be attached as CSV.

## How to move the content

Confluence Cloud has no built-in Markdown file import. Three options, best first:

1. **Atlassian connector in Claude.** Connect the Atlassian connector, give the space key, and Claude creates the page tree and each page from the repo, with tables, code blocks and links converted. This is the fastest route and keeps formatting.
2. **A Markdown importer app** from the Atlassian Marketplace. These need a Confluence admin to install them, and some sync a Git folder to Confluence.
3. **Copy and paste.** Open each file on GitHub (the rendered view, not raw), select the content and paste it into a new Confluence page. Headings, tables, lists and links carry over. Then fix code blocks into the Code macro and re-link the pages to each other.

Whichever route you use, fix the internal links after moving: links such as `./datalayer-spec.md` and `#41-...` anchors need to point at the new Confluence pages.

## Order

1. Create the space (or parent page) and the page tree above, empty.
2. Move Standards first, because other pages link to it.
3. Move the EGW header feature pages, then the container review.
4. Fix cross-links, then add the redirect line to each Markdown file in the repo.
5. Run the `nv-report-plain-voice` skill on any page before it is shared with agencies.
