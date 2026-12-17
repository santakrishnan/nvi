(Updated after call with the partner — consolidated Nov 24 spike notes with build story, deduped, Dec 15)

# CJ Documentation (reference links)

General
- Finding your path (main hub): https://docs.cj.com/docs/finding-your-path
- New advertiser onboarding guide: https://docs.cj.com/docs/new-advertiser-onboarding-guide

Cookie / CJEVENT
- What is cjevent?: https://docs.cj.com/docs/click-events
- Server-Side Implementation: https://docs.cj.com/docs/http-cookie

Universal Tag (client-side tracking)
- Overview: https://docs.cj.com/docs/universal-tag

Concurrent Tracking (backup server-side tracking)
- Overview: https://docs.cj.com/docs/concurrent-tracking-overview

Product Feed
- Overview: https://docs.cj.com/docs/product-feed

Returns and Cancellations
- Restatements: https://docs.cj.com/docs/restatements
- Cancellations: https://docs.cj.com/docs/cancellations

---

# Background

CJ Affiliate (Commission Junction) is an affiliate marketing platform that lets National Vision partner with third-party publishers who refer customers to its websites. CJ tracking identifies when a customer arrives through an affiliate referral and whether that customer completes a qualifying action, supporting attribution of traffic and conversions, measurement of affiliate performance, and accurate commission reporting.

CJ's standard integration has four parts:
1. **Cookie** - a server-side HTTP cookie that captures the CJEVENT value from the landing URL and keeps it through to the confirmation page, for at least the program's referral period.
2. **Universal tag** - a site page tag on site pages, and a conversion tag on the order confirmation page only.
3. **Concurrent tracking** - a server-side backup conversion.
4. **Product feed and corrections** - cancellations and restatements.

Tracking changes are managed through Google Tag Manager (GTM). Additional GTM changes are planned, so coordination with Joe (GTM owner) is needed to avoid conflicting or duplicate tracking.

## Current State
- CJ accounts for America's Best (CID 7997549) and DiscountContacts.com/DCL (CID 7997551) are new; EGW has no CID yet. CJ's onboarding contact noted that any existing AB tags may belong to an older setup and should not be assumed reusable.
- CJ tracking is reported to exist to some extent on AB. Its status, and whether it can be reused, is being confirmed in the CJ spike (115366).
- AB uses a hybrid stack (AEM EDS + Magento). DCL is Magento only. EGW's stack/scope is pending a CID.

---

# Part 1 — CJ Spike (115366)

## Objective
Investigate the existing CJ tracking across America's Best (AB), Eyeglass World (EGW) and Discount Contacts (DCL) to identify what exists and the gaps, confirm business and technical requirements and owners, and recommend the implementation approach so User Story 111880 can be built in Sprint 7. Run as a knowledge transfer so the pod learns how CJ works today and who owns what.

## Timing and Plan
No production release is committed before January because of the year-end freeze.
- Part 1 closes in Sprint 6 or early Sprint 7.
- Implementation and staging verification in Sprint 7 (111880).
- CJ validation on staging in Sprint 8 (testing ticket).
- Follow-up testing in Sprint 9 (CJ | Test and Validate Commission Junction Tracking).
- Production release after the freeze (date TBD).

## Needed Before Starting
- CJ platform access, including CJ Account Manager (check the email thread).
- GTM access (view/edit; CJ's contact also asked for it to help troubleshoot).
- A conversation with Marketing (Susie) and the business owner, including who owns program terms (Cynthia was named on the CJ call; confirm her role).

## Actions - Suggestions
1. **[Frontend, Mrinmay]** Review the existing CJ tags, triggers and variables in GTM on AB, EGW and DCL: what exists, the gaps, which CJ account each tag belongs to, whether the site page tag fires on the confirmation page (it should not), and whether the AB setup can be reused.
2. **[Frontend, Mrinmay, with Backend]** Check how the CJ referral/click identifier (CJEVENT) is captured on landing and persisted through to checkout (cookie or storage). CJ requires a server-side HTTP cookie, not a client-side JavaScript cookie. Note who would set it on AB (hybrid AEM EDS + Magento) versus DCL (Magento).
3. **[Backend, Kamalesh]** Confirm the conversion data available at order confirmation: order id, currency, subtotal after discounts, coupon, and item-level SKU, price and quantity. Confirm whether discounts exist at cart level, item level or both (CJ double-counts if both are sent), and the brand-specific values (CJ enterprise and action tracker IDs) per site.
4. **[Architect, Atit]** Confirm how CL promo orders reach CJ and how duplicates are prevented (unique order id). Check whether a server-side order feed or API could support concurrent tracking. Review the planned GTM changes with Joe for overlaps and ownership, and align with the KT | GTM spike.
5. **[PM, Rhaissa]** Identify owners for the product feed (Feedonomics) and for returns and cancellations handling.
6. **[Tech Lead, Koushik]** Consolidate the findings into a requirements matrix. Recommend the implementation approach per site (GTM universal tag or CJ plugin for DCL), the cookie owner, and the staging test plan. List the open questions.

## Expected Deliverables
- Current-state assessment of CJ tracking across AB, EGW and DCL.
- Capability checklist per site: cookie, site page tag, conversion tag, concurrent tracking, product feed, corrections.
- Tracking requirements matrix (events, triggers, parameters, brand-specific values).
- dataLayer gap list: CJ parameters we can populate today versus those we cannot.
- Recommended implementation approach per site and cookie owner.
- GTM dependencies and owners.
- Access gap list and open questions.

## Acceptance Criteria (spike is done when)
- Current state is documented for all three sites.
- Business decisions are recorded or have an owner and date: referral period, program terms owner, EGW scope, concurrent tracking at launch.
- The implementation approach is recommended per site, and 111880 can be sized for Sprint 7.

## Out of Scope
- Implementing CJ tracking changes.
- Setting the referral period or program terms (business decision).

---

# Part 2 — Implementation Story (111880)

## User Story
As a digital marketing and analytics stakeholder,
I want Commission Junction tracking implemented consistently across National Vision websites,
So that we can accurately attribute affiliate-driven traffic and conversions, measure marketing performance, and support affiliate commission reporting.

## Dependency
Part 1 of the CJ spike (115366) must close before Sprint 7 build starts, with: current state, available order data, brand-specific IDs, the referral period, the cookie owner, plugin versus GTM universal tag for DCL, and EGW scope confirmed. This story is not ready for Sprint 7 until those are confirmed.

> Call-out: Schedule a new meeting upfront for stakeholder alignment.

## Scope
**In scope:** DCL and AB. EGW is added once a CID and scope are confirmed.

**Out of scope (separate stories):**
- Concurrent (server-side backup) tracking.
- Returns/cancellations/restatements.
- Product feed (Feedonomics).
- EGW, until CID and scope are confirmed.
- Production release.

## Timing
- Build and staging verification: Sprint 7 (this story).
- CJ validation, defect fixes and go/no-go: Sprint 8 (CJ | Test and Validate Commission Junction Tracking ticket).
- Production release: after the January code freeze (date TBD); a short production check follows after release.
- Validation stakeholder: Geoffrey.

## Expected Behavior
CJ tracking is implemented on in-scope sites according to CJ's tracking standards and the requirements confirmed in the spike. It reuses existing functionality where appropriate and aligns with planned GTM changes.

## Acceptance Criteria

**AC1: CJ referral capture and persistence**
Given a customer lands on the site through a CJ link containing a CJEVENT value in the URL
When the customer browses and proceeds to complete an order
Then the CJEVENT value is stored in a server-side HTTP cookie that lasts at least as long as the program's referral period
And the value is available on the order confirmation page.

**AC2: Site page tag**
Given a customer views any site page other than the order confirmation page
When the page loads
Then the CJ site page tag fires with the brand's enterprise ID
And page type and referring channel are included where available
And the tag does not fire on the order confirmation page.

**AC3: Conversion tag**
Given a customer completes a qualifying order
When the order confirmation page loads
Then the CJ conversion tag fires once, through GTM or the approved method, on the confirmation page only
And it includes the brand's tag ID and action tracker ID, order ID, currency, order subtotal and the CJEVENT value
And it includes item-level SKU, price and quantity for each item.

**AC4: Discount and subtotal accuracy**
Given an order includes a cart-level or item-level discount
When the conversion tag fires
Then the discount is sent in only one of the order-level or item-level parameters, unless both discount types apply
And the order subtotal received by CJ matches the amount shown on the order confirmation page.

**AC5: Duplicate prevention**
Given a customer refreshes or revisits the order confirmation page
When the page loads again
Then no additional conversion is recorded for the same order ID.

**AC6: Non-affiliate traffic**
Given a customer arrives without a CJ link
When the customer completes an order
Then no affiliate attribution is created
And no tag errors occur.

**AC7: Staging verification**
Given CJ tracking is configured on staging
When test orders are placed using CJ test links on staging
Then the site page tag, conversion tag and CJEVENT cookie behave as in AC1 to AC6
And the test order IDs and amounts are recorded and ready to send to CJ for validation in the testing ticket.

**AC8: No regression and GTM coordination**
Given the CJ changes are built and ready for release
When regression checks are executed
Then existing analytics and tracking tags (including GA4 and Adobe) continue to work with no new errors
And the changes are coordinated with the GTM owner (Joe) and planned GTM changes.

## Definition of Done
- Built and verified on staging, with evidence attached.
- Ready for production release after the code freeze (release date to be set).
- Release notes list the CJ tags and any dataLayer changes.

## Notes
- Referral period and program terms are business decisions; terms must be set before CJ account activation, and later changes must be resubmitted to publishers.
- CJ has no sandbox. Testing uses CJ test links, which can be created for dev or staging URLs. CJ validates results with a delay of about 15-20 minutes.
- Proposed child stories: concurrent tracking, returns and cancellations, product feed.
