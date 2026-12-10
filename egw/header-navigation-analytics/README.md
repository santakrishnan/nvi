# EGW: header and navigation analytics

| File | What it is |
|---|---|
| [story.md](./story.md) | The user story and acceptance criteria (AC1 to AC11), plus open items found during the audit |
| [EGW Redesign Analytics Implementation.xlsx](./EGW%20Redesign%20Analytics%20Implementation.xlsx) | Event dictionary (header, mobile nav, footer) with current naming, live status, GTM and code actions; Live Audit and Action Plan sheets |
| [live-audit-report.md](./live-audit-report.md) | What fires on www.eyeglassworld.com today, what is missing against the ACs and best practice, and what to change in GTM and in code |
| [evidence/](./evidence/README.md) | Validation screenshots of every tested step with the data layer and GA4 hits logged on the page |
| [gtm-setup-guide.md](./gtm-setup-guide.md) | Step-by-step GTM build (variables, triggers, GA4 tags, link_click replica, testing, publishing) and an importable file in gtm/ |
| [datalayer-spec.md](./datalayer-spec.md) | Developer contract: `pushNav()` helper, event and parameter list, code hooks and QA test cases |

Status (2026-12-09): none of the story's events are live; the three legacy header tags in GTM-MXQ3M2 v382 no longer fire on the EDS header.
