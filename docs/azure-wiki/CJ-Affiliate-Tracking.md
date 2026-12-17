CJ Affiliate (Commission Junction) tracking for National Vision brands: how affiliate clicks are stored, how orders reach CJ through GTM, and the server-side backup. Written for America's Best (CID 7997549) and Discount Contacts (CID 7997551); the same pattern applies to other brands once they have a CJ account.

| Page | Who it's for | What it covers |
|---|---|---|
| [Implementation design](./CJ-Affiliate-Tracking/Implementation-Design.md) | Everyone; start here | Decisions with options, GTM tags, Magento CJ order mapper, concurrent tracking, consent, acceptance tests, open decisions and owners |
| [GTM and edge implementation guide](./CJ-Affiliate-Tracking/GTM-and-Edge-Implementation-Guide.md) | GTM team, infrastructure | Cloudflare Worker for the `cje` cookie, CJ template tags, variables, triggers, publishing checklist |
| [Concurrent tracking and testing](./CJ-Affiliate-Tracking/Concurrent-Tracking-and-Testing.md) | Backend, QA | Server-side send to CJ (S2S or API), what to build in Magento, step-by-step tests |
| [Live audit and evidence](./CJ-Affiliate-Tracking/Live-Audit-and-Evidence.md) | Analytics, architects | What the live sites do today, review of the story and CJ documents, Cross Channel Journey |
| [Story and acceptance criteria](./CJ-Affiliate-Tracking/Story-and-Acceptance-Criteria.md) | Product, QA | Spike 115366 and build story 111880 |
| [Design review notes](./CJ-Affiliate-Tracking/Design-Review-Notes.md) | Analytics, architects | How the two design drafts were compared and merged |

**Files**

- [CJ Affiliate Tracking - Final Implementation Design (17 Dec 2026)](/.attachments/CJ-Affiliate-Tracking-Final-Implementation-Design-2026-12-17.pdf)
- [NV Data Layer Implementation Standard](/.attachments/NV-Data-Layer-Implementation-Standard.pdf)
- CJ's integration PDFs for AB and DCL and the CJ email thread are kept in the repo (CJ marks its PDFs as not for redistribution): [ab/cj-tracking on GitHub](https://github.com/santakrishnan/nvi/tree/main/ab/cj-tracking)

**Status (2026-12-17):** design proposed, nothing CJ-related live on any NV site yet. Open decisions are listed in section 9 of the design.

Source and history: [santakrishnan/nvi on GitHub](https://github.com/santakrishnan/nvi/tree/main/ab/cj-tracking).
