# nvi

National Vision analytics and tag-management work: stories, event dictionaries, live-site audits and implementation specs.

## Layout

```
standards/                  National Vision standards that apply to every brand (see standards/README.md)
<brand>/<feature>/
  README.md                 index of the feature folder
  story.md                  user story and acceptance criteria
  <event dictionary>.xlsx   event dictionary and tracking plan
  live-audit-report.md      what fires on the live site vs. the ACs and best practice
  datalayer-spec.md         developer data layer contract and QA cases
```

Brands: `egw` (Eyeglass World), `ab` (America's Best), `vista` (Vista Optical), `dc` (Discount Contacts).

## Standards

| Standard | File |
|---|---|
| Data Layer Implementation Standard | [standards/data-layer-implementation-standard.pdf](./standards/data-layer-implementation-standard.pdf) |

Check new work against the [review checklist](./standards/README.md#review-checklist-from-the-data-layer-implementation-standard).

## Features

| Brand | Feature | Folder |
|---|---|---|
| Eyeglass World | Header and navigation analytics | [egw/header-navigation-analytics](./egw/header-navigation-analytics) |
| Eyeglass World | GTM container review (GTM-MXQ3M2) | [egw/gtm-container-review](./egw/gtm-container-review) |
| America's Best | Consent first-page hold analysis | [ab/consent-first-page-hold](./ab/consent-first-page-hold) |
| America's Best | CJ Affiliate tracking integration review | [ab/cj-tracking](./ab/cj-tracking) |
