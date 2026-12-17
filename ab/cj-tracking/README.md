# America's Best: CJ Affiliate (Commission Junction) tracking

| File | What it is |
|---|---|
| [design.md](./design.md) | **Start here.** Implementation design for AB and DCL: decisions with options, GTM tags, Magento CJ order mapper, concurrent tracking, consent, acceptance tests, open decisions. Merges Koushik's design (17 Dec) with our audit. |
| [story.md](./story.md) | CJ spike 115366 and implementation story 111880 with acceptance criteria |
| [live-audit-report.md](./live-audit-report.md) | Evidence behind the design: live check of www.americasbest.com, capability checklist, review of the story and CJ documents, recommended approach, requirements matrix, data layer gaps, staging test plan, open questions |
| [implementation-guide.md](./implementation-guide.md) | Build guide: Cloudflare Worker for the `cje` cookie, CJ community-template tags in GTM, variables reading the Magento `cj_purchase_ready` push, triggers, Custom HTML fallback, publishing checklist |
| [concurrent-tracking.md](./concurrent-tracking.md) | What concurrent (server-side) tracking is, CJ's three methods, what to build in Magento, and a step-by-step test guide |
| [team-design-review.md](./team-design-review.md) | Side-by-side review of Koushik's design against our analysis (17 Dec), which drove design.md |
| [evidence/live-checks-2026-12-15.md](./evidence/live-checks-2026-12-15.md) | Raw results of each browser check |
| CJ Affiliate Tracking - Final Implementation Design (Koushik, 2026-12-17).pdf | Koushik's design, merged into design.md |
| CJ Universal Tag Integration for America's Best Eyecare 11-24-2026.pdf | CJ's AB guide (Enterprise 1603199, Action 524832, Tag 1459550040418) |
| CJ Universal Tag Integration for Discount Contacts 11-24-2026.pdf | CJ's DCL guide (Enterprise 1603200, Action 524833, Tag 1459572858803) |
| RE_ Setup and Integration ... .eml | Email thread with CJ, 20 Nov to 1 Dec 2026 |

Status (2026-12-15): **no CJ tracking is live on americasbest.com.** No `cje` cookie, no CJ tag, and no CJ code in GTM-58BB9B v842 or Adobe Launch. The EGW, DCL and NVI containers have none either. Paused or unpublished GTM items still need checking in the GTM UI.
