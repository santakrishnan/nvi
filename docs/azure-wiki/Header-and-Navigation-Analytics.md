Analytics for the redesigned Eyeglass World header, mobile menu and site search (GTM `GTM-MXQ3M2`, GA4 `G-C2W8RN4B60`).

| Page | Who it's for | What it covers |
|---|---|---|
| [Live audit and gap report](./Header-and-Navigation-Analytics/Live-Audit-and-Gap-Report.md) | Analytics, product, agencies | What fires on www.eyeglassworld.com today, gaps against the ACs, and the GTM and code changes needed |
| [Story and acceptance criteria](./Header-and-Navigation-Analytics/Story-and-Acceptance-Criteria.md) | Product, QA | User story, AC1 to AC11 and open items |
| [Data layer contract](./Header-and-Navigation-Analytics/Data-Layer-Contract.md) | Developers | `pushNav()` helper, events and parameters, code hooks, QA test cases |
| [GTM implementation guide](./Header-and-Navigation-Analytics/GTM-Implementation-Guide.md) | GTM / analytics team | Step-by-step build of variables, triggers and GA4 tags, testing and publishing |

**Files**

- [Event dictionary](/.attachments/EGW-Redesign-Analytics-Implementation.xlsx)
- [GTM import file](/.attachments/egw-header-analytics-import.json): merge into a new workspace, never overwrite
- [NV Data Layer Implementation Standard](https://dev.azure.com/NVIDevOps/Unified%20Commerce/_wiki/wikis/Unified-Commerce.wiki/3182/Data-Layer-Implementation-Standard)

**Status (2026-12-15):** none of the story's events are live. The three older header tags in GTM-MXQ3M2 no longer fire on the new header.

Source and history: [santakrishnan/nvi on GitHub](https://github.com/santakrishnan/nvi/tree/main/egw/header-navigation-analytics).
