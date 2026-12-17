# Review: "CJ Affiliate Tracking - Final Implementation Design" (Koushik, 17 Dec 2026) vs. our CJ analysis

Compared against `ab/cj-tracking/` on main of the nvi repo (the live audit report, since merged into design.md, implementation-guide.md, concurrent-tracking.md), the NV Data Layer Implementation Standard (`standards/`) and CJ Docs (read 15 Dec 2026).

## 1. Verdict

The two documents agree on the architecture: GTM with CJ's community template, a cookie set at the CDN edge, no CJ code in EDS or Magento templates, and a server-side copy of the order. They do different jobs:

- **Teammate's document = design decision record.** Short, decision-first, good for the build team and for sign-off.
- **Ours = audit and evidence.** Live-site proof, gaps, business and privacy questions, a build guide and a test guide.

Neither is complete alone. We recommend using the teammate's structure as the design document, merging our missing content into it, and keeping our report as the evidence appendix.

## 2. The section structure ("header classification")

Their pattern for each section is: **numbered decision area > Option / Evaluation / Recommendation table > one "Implementation:" paragraph**. It is a good structure to reuse because:
- each decision shows the alternatives that were rejected and why (useful when someone asks "why not Magento only?")
- it reads like an architecture decision record, which suits a sign-off meeting
- the "Implementation:" line hands a clear instruction to the developer

Gaps in the structure:
- It has no **current state** section. The reader can't see that nothing is live today.
- It has no **open decisions / owners** section. Business choices (insurance-paid orders, exam bookings, Cross Channel Journey, consent category) aren't listed, so they look settled when they aren't.
- Section 6 is titled "Consent, CSP and container ownership" but only covers consent in one line. It says nothing about CSP or container ownership.
- Section 7 lists pass conditions, but has no steps on how to run the tests (test links, endpoints, waiting times).

Suggested merged outline:
0. Summary and current state (from our report: nothing live, evidence)
1. Architecture decision (theirs)
2. Affiliate click and cookie (theirs + our options table, cache key, cookie attributes)
3. GTM tag configuration (theirs + our variable code)
4. Conversion payload (theirs, Magento mapper)
5. Conversion integrity and concurrent tracking (theirs + our method comparison)
6. Consent, privacy and CSP (ours, filled out)
7. Cross Channel Journey (our 5.5)
8. Acceptance checks and how to test (theirs + our step-by-step tests)
9. Open decisions and owners (ours)
10. References (combined)

## 3. What their document has that ours is missing (adopt)

| # | Item in their document | Why it is right | Where it goes in ours |
|---|---|---|---|
| T1 | **Dedicated CJ order mapper in a new Magento module**, publishing a CJ-ready event for GTM. It calculates the CJ amount and items from the finalized order | Better than our plan to rebuild values in GTM from the legacy `ecommerce.purchase` push. Their finding is that the push has **no distinct subtotal, item discount or row total**, and `revenue` is the grand total. Calculating it in Magento from the order record is more accurate, and the same mapper can feed the server-side send. | Replace `CJ - Order Amount`, `CJ - Order Discount` and `CJ - Items` logic in guide section 2 with data layer reads from the mapper's event. |
| T2 | **Frame and lens (parent/child) representation** must be agreed | AB orders combine frames, lenses and add-ons, often as configurable or bundled products. Sending both parent and child lines double-counts; sending only one loses SKUs. We did not cover this. | New row in report section 4 (R13) and Q list (Kamalesh). |
| T3 | **Virtual orders** (no shipping address) must not break the mapper | Contacts subscriptions, gift cards or exam deposits can be virtual. | Build note in concurrent-tracking.md B3. |
| T4 | **Conversion record keyed by website + increment ID** for idempotency, with delivery state | Clean way to guard refresh, route changes and S2S retries. We only had a sessionStorage guard plus CJ's own de-duplication. | concurrent-tracking.md B6 and guide section 4. |
| T5 | **Order Subtotal on the cart page** (`cartSubtotal`) in the Site Page Tag | It is a CJ field we left out. CJ: cart pages only, before tax, shipping and discounts. | Guide section 0/2 (new variable), requirements matrix. |
| T6 | **Unknown external referrer = blank**, not Direct and not Affiliate | Better than ours: our variable labels unknown referrers `Affiliate`, which would inflate affiliate journeys in CCJ. | Fix `CJ - Referring Channel` in the guide. |
| T7 | **"Do not load duplicate CJ tags from multiple containers on one page"** | Relevant to AB: the consent-dip work found that AEM's `loadGTM()` loads gtm.js twice. GTM normally ignores a second load of the same container, but this should be tested so CJ doesn't fire twice. | Test case in report section 8. |
| T8 | **Expected network requests** for validation: `tag.js`, `pageInfo`, `seteventid` (on affiliate clicks), `emjcd` | Concrete things a tester can filter for in DevTools. | Report section 8, test plan. |
| T9 | **Failed checkout / unsuccessful payment: conversion must not fire** | Scenario we didn't list. | Test plan. |
| T10 | **"Do not enable the S2S sender until the account endpoint and duplicate-handling contract are configured"** | Sensible release gate. | concurrent-tracking.md section 4. |
| T11 | **No customer email, phone, address, customerId or full purchase object to CJ** | Same principle as our R8; theirs is a useful explicit list. | Merge into R8 wording. |

## 4. What ours has that theirs is missing (keep / merge in)

| # | Item | Why it matters |
|---|---|---|
| O1 | **Current state with evidence**: nothing CJ-related live on AB, EGW, DCL or NVI (GTM versions, Launch, landing tests) | The design reads as if it starts from zero, but says nothing about the "older AB setup" raised on the CJ call. The paused/unpublished GTM check is still open. |
| O2 | **Why the edge**: EDS pages are served from the CDN with no app server; Cloudflare fronts both EDS and Magento; options table (Worker, header + Magento endpoint, JS-only, Magento-only) | They recommend the edge but don't say which edge (Cloudflare) or how. |
| O3 | **Cache key**: ignore `cjevent`/`cjdata` in the Cloudflare cache key | Every affiliate click is otherwise an origin cache miss. Not in theirs. |
| O4 | **Cookie domain**: CJ requires `.americasbest.com` (top-level). Theirs says "scoped only to the relevant property's verified shared hostnames" | Vaguer than CJ's requirement; state the exact domain to avoid a host-only cookie. |
| O5 | **Business decisions**: commission on insurance-paid orders (R6), exam bookings as a lead action (R7), program terms owner, referral period | Directly change the CJ `amount` and scope. Not mentioned in theirs. |
| O6 | **Consent detail**: OneTrust group 4 and California `SSPD_BG`, GPC, whether the edge cookie respects opt-out, CJ Consent Signal (`window.cj.advertiserConsentStatus`) | Theirs says "approved CJ OneTrust category" without naming it. Also, server-side sends bypass browser consent; theirs doesn't address that. |
| O7 | **Cross Channel Journey** explanation, privacy impact (all-visitor sharing) and recommendation to build but switch on only after Legal and Marketing agree | Theirs mentions "only if approved" but doesn't explain it. |
| O8 | **Page types for content and scheduler pages** (`information`) and the fact that AB's home page reports `CMS` | Their mapping has no row for content pages (eye exams, scheduler, about), so "eligible site pages" is undefined for a large part of AB. |
| O9 | **Data hygiene**: `cjevent`/`cjdata` reach GA4 `page_location` and ad pixels; add to GA4 redaction | Not in theirs. |
| O10 | **Testing how-to**: CJ test link steps (Account Manager > Tag Testing), CJ's 4 retail discount scenarios (2 products, one qty 2), 15-20 min / 1 hour delays, onboarding vs `/graphqltest` endpoint, blocking `mczbf.com` to prove the backup | Their section 7 lists pass conditions only. |
| O11 | **Open questions with owners** (Q1-Q12), DCL CID typo, GTM access for CJ's account, notify Adswerve and Infinite Roar after release | Not in theirs. |
| O12 | **Data Layer Standard alignment** | See section 6. |

## 5. Points to resolve between the two documents

| # | Topic | Theirs | Ours | Suggested resolution |
|---|---|---|---|---|
| C1 | Server-side method | **S2S POST recommended**; GraphQL API "not recommended" | GraphQL API recommended (also does cancellations/restatements) | Either works; CJ supports both. S2S is quicker to build and needs no token. The API also handles cancellations and gives a `submissionId`. Pick S2S for launch **if** corrections will be done manually or by bulk file; pick the API if the returns/cancellations story is planned soon. Ask Atit. Theirs gives no reason for rejecting the API. |
| C2 | `referringChannel` value | "Direct Navigation" (with a space) | `Direct_Navigation` | CJ requires the exact value **`Direct_Navigation`**. Fix theirs. |
| C3 | Subtotal in the current push | "Does not contain a distinct subtotal" | GTM-58BB9B reads `ecommerce.purchase.actionField.productsTotal` | GTM has a variable for it, but the variable may be empty or mean something else. Their repository check carries more weight; confirm on a staging order. Either way, T1 (Magento mapper) settles it. |
| C4 | Unknown referrer | Blank | Affiliate | Use theirs (T6). |
| C5 | Event name `cj_purchase_ready` | Vendor-specific event | n/a | The NV standard expects business events (`purchase`) with `brand` and `page_type`, the same structure across brands, and GTM owning vendor routing. A vendor-named event is a deviation. Options: (a) keep it but add `brand` and `page_type` and record it as an agreed exception; or (b) add the CJ-ready fields to the standard `purchase` push (for example a `cj` object or `affiliate_items`). Agree with Joe. |
| C6 | Cookie consent | "When consent policy permits" | Legal decision; Worker can read `OptanonConsent`/GPC | Aligned; theirs needs the category named (O6). |
| C7 | Site page tag trigger | "Eligible site pages" | All pages except order success | Define "eligible" explicitly (content and scheduler pages included or not, O8). |

## 6. Alignment with the NV Data Layer Implementation Standard

| Standard rule | Theirs | Ours |
|---|---|---|
| Every custom event has `event`, `brand`, `page_type` | `cj_purchase_ready` fields not specified | Notes `page_type` missing in GTM dataLayer |
| GTM triggers reference dataLayer events | Yes (CJ event) | Uses legacy `purchase` event |
| Same business process, same event structure across brands | AB and DCL both covered, good | AB only in detail |
| No consent checks in application code | Consent in GTM, good; edge cookie consent check is infrastructure, acceptable | Same |
| Commerce events from Magento observers | Yes (mapper module), good | Read legacy push in GTM |
| Notify Adswerve and Infinite Roar after release | Missing | Included |

## 7. Recommended merge

Into our docs (low risk, all improvements): T1-T11, C2 (note), C4, and their option tables for sections 1, 2 and 5.

Back to the teammate (fill gaps in theirs): O1-O11, C2 fix, C5 standard decision, C7 definition, named consent category.

Decisions to take with the team: C1 (S2S vs API), C5 (event name), R6/R7 business questions.
