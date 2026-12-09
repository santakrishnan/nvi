# Standards

National Vision standards that apply to every brand and feature. Check new specs, GTM changes and audits against these before review.

| Standard | File | Owner / last updated | Covers |
|---|---|---|---|
| Data Layer Implementation Standard | [data-layer-implementation-standard.pdf](./data-layer-implementation-standard.pdf) | Joe McComb, 17 Nov 2026 | Event naming, data layer format, platform responsibilities (Adobe Commerce, EDS, scheduler, Eyeglass Wizard), required fields, brand values, consent, GTM triggers, QA, change management |

## Review checklist (from the Data Layer Implementation Standard)

Use this when reviewing a new event spec or GTM change.

- [ ] Event names are lowercase snake_case.
- [ ] Parameters are flat at the top level of the push.
- [ ] Every custom event has `event`, `brand` and `page_type`.
- [ ] `brand` uses a standard value: `discount_contacts`, `americas_best`, `eyeglass_world`, `military_optical`, `my_vision_exams`, `national_vision`, `safety_glasses_network`, `vista_optical`.
- [ ] Interactions reach GTM through `dataLayer` pushes. CSS selectors, HTML scraping, URL patterns or page text are used only as temporary legacy accommodations, and are labelled as such.
- [ ] Every GTM trigger references a `dataLayer` event.
- [ ] Application code pushes events regardless of consent; it never checks OneTrust before pushing.
- [ ] The same business process uses the same event structure on every brand.
- [ ] QA covers: fires once, values populated, no JavaScript errors, naming; GTM Preview, GA4 DebugView and `window.dataLayer`.
- [ ] Rollout follows the change-management steps, including notifying Adswerve and Infinite Roar after deployment.

Proposed additions not yet in the standard (from the [EGW header audit, section 9.4](../egw/header-navigation-analytics/live-audit-report.md#94-suggested-additions-to-the-standard)):

- [ ] No PII, search terms, precise location or health identifiers in pushes or in URLs that tags receive.
- [ ] Each push resets the keys of the previous event of the same family.
- [ ] Page context (`brand`, `page_type`, `auth_state`, `store_id`) is pushed before GTM loads.
- [ ] GA4 recommended event names are used where they fit, within GA4's limits.

## Adding a standard

Put the file here with a lowercase, hyphenated name and add a row to the table above.
