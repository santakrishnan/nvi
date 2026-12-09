# nvi

National Vision analytics and tag-management work: stories, event dictionaries, live-site audits and implementation specs.

## Layout

```
<brand>/<feature>/
  README.md                 index of the feature folder
  story.md                  user story and acceptance criteria
  <event dictionary>.xlsx   event dictionary and tracking plan
  live-audit-report.md      what fires on the live site vs. the ACs and best practice
  datalayer-spec.md         developer data layer contract and QA cases
```

Brands: `egw` (Eyeglass World), `ab` (America's Best), `vista` (Vista Optical), `dc` (Discount Contacts).

## Features

| Brand | Feature | Folder |
|---|---|---|
| Eyeglass World | Header and navigation analytics | [egw/header-navigation-analytics](./egw/header-navigation-analytics) |
