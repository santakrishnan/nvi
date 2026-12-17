[[_TOC_]]

| | |
|---|---|
| Site audited | https://www.americasbest.com (production) |
| Audit date | 2026-12-15 |
| Method | Claude's built-in browser on a US desktop profile with all OneTrust groups granted (`1:1,2:1,3:1,4:1,SSPD_BG:1`), so consent did not block anything |
| Tag managers checked | GTM `GTM-58BB9B` live **v842**; Adobe Launch library `launch-3ebf5bd3c5e3` (and its 2 rule files) |
| Also checked | EGW `GTM-MXQ3M2` v385, Discount Contacts `GTM-WVS9RP` v400, nationalvision.com `GTM-PLG6L8` v55, and www.discountcontacts.com landing |
| Inputs reviewed | [Story and Acceptance Criteria](./Story-and-Acceptance-Criteria.md) (spike 115366 + story 111880), the CJ email thread (24 Nov to 1 Dec 2026), CJ Universal Tag Integration PDFs for AB and DCL (v4.3, 24 Nov 2026), [NV Data Layer Implementation Standard](https://dev.azure.com/NVIDevOps/Unified%20Commerce/_wiki/wikis/Unified-Commerce.wiki/3182/Data-Layer-Implementation-Standard) |
| CJ program | America's Best Eyecare + Eyewear, CID 7997549. Enterprise ID **1603199**, Action "Website Purchase" **524832**, Tag ID **1459550040418** |
| Design (supersedes section 5 where they differ) | [Implementation Design](./Implementation-Design.md) |
| Implementation guide | [GTM and Edge Implementation Guide](./GTM-and-Edge-Implementation-Guide.md) |

## 1. Summary

**There is no CJ integration live on americasbest.com today.** None of CJ's four parts is in place:

| CJ part | Live on AB? | What we found |
|---|---|---|
| 1. `cje` click-ID cookie | **No** | Landing on `/eyeglasses?cjevent=…` (EDS page) and `/checkout/cart/?cjevent=…` (Magento page) set no `cje` cookie and nothing in localStorage or sessionStorage. |
| 2a. Site page tag | **No** | No request to `mczbf.com`, `emjcd.com`, `sjwoe.com`, `cj.dotomi.com` or `*.cj.com`; `window.cj` is undefined; no `#cjapitag` script. |
| 2b. Conversion tag | **No** | GTM v842 and the Adobe Launch library contain no CJ tag, no CJ IDs (1603199, 524832, 1459550040418), no `cjevent`/`cje` variable. |
| 3. Concurrent (server-side) tracking | Not observable from the browser | Nothing in the front end refers to it; needs a backend check (Atit/Kamalesh). What it is, how to build and test it: [Concurrent Tracking and Testing](./Concurrent-Tracking-and-Testing.md). |
| 4. Product feed, cancellations, restatements | Not observable | Out of scope for 111880 per the story. |

The same scan of the EGW, DCL and nationalvision.com GTM containers found **no CJ code either**, and www.discountcontacts.com with `?cjevent=` set no cookie and loaded no CJ script. So the "older AB setup" mentioned on the CJ call is not live in any published container. It may still exist as **paused tags or unpublished workspace items**, which never appear in the published `gtm.js`; Mrinmay should check the GTM UI (Tags filtered by "cj" / "commission", including paused) before we treat this as a clean build. CJ's own advice is not to reuse old tags anyway, because the IDs above are new.

What helps: AB already has a purchase data layer on the Magento order-success page that GTM uses for GA4, Google Ads, Floodlight, Bing, TikTok and Snap, so the CJ conversion tag can reuse it. What blocks: **AB's landing pages are Edge Delivery Services pages served from the CDN, so there is no application server to set CJ's required server-side cookie.** The cookie has to be set at the CDN edge (section 5.1).

## 2. What we tested

| # | Test | Result |
|---|---|---|
| T1 | Load home page; list every script and network host (50 hosts) | No CJ host. GTM-58BB9B is the only GTM container. Adobe Launch also loads. |
| T2 | Fetch the published `gtm.js?id=GTM-58BB9B` (v842, 702 KB) and search for CJ hosts, IDs, `cjevent`, `cje`, `cjdata`, `cj.order`, `cj.sitePage`, "commission", "junction" | 0 matches (the only "affiliate" match is GA4's built-in `affiliateDomains` link setting). |
| T3 | Same search in the 3 Adobe Launch files | 0 matches. |
| T4 | Land on `https://www.americasbest.com/eyeglasses?cjevent=<test>&cjdata=TESTCJDATA&utm_source=cj` | Page loads (no redirect, params kept). No `cje` cookie, no storage key, no CJ request. `cjevent` and `cjdata` reach GA4 inside `page_location` on `page_view`. |
| T5 | Land on `https://www.americasbest.com/checkout/cart/?cjevent=<test>` (Magento page) | No `cje` cookie. The test `cjevent` value is passed on in page URLs to Google Ads remarketing, Floodlight `8419184`, Zeta (`zmpID=national-vision`) and rfihub. |
| T6 | Find the order-confirmation page | `/checkout/onepage/success/` is a **Magento (Luma) page**. Without a fresh order it redirects to `/checkout/cart/`, so a reload cannot show the page twice (helps AC5). GTM's page-path lookup table also maps it. |
| T7 | Find which pages are EDS and which are Magento | Home, category (`/eyeglasses`) and content pages: EDS (`scripts/aem.js`). `/checkout/cart/` and `/checkout/onepage/success/`: Magento Luma with RequireJS. Both are served through **Cloudflare** on `www.americasbest.com`. |
| T8 | Content Security Policy | No CSP header or meta tag on EDS or Magento pages, so CJ's domains don't need allow-listing today. |
| T9 | Purchase data layer available in GTM | GTM reads a **legacy Universal Analytics** structure: `ecommerce.purchase.actionField.{id, revenue, productsTotal, discount, coupon, tax, shipping, currencyCode, insurance_status, insurance_lookup_attempted}` and `ecommerce.purchase.products`, plus a `LastOrderId` variable. Event name `purchase`. |
| T10 | Other brands | EGW GTM-MXQ3M2 v385, DCL GTM-WVS9RP v400, NVI GTM-PLG6L8 v55: 0 CJ matches. discountcontacts.com landing with `cjevent`: no cookie, no CJ script. |

What we could not test: a real order (so the actual purchase push values, item SKUs and discount fields are unverified), and server-side (httpOnly) cookies. An httpOnly `cje` would not show in `document.cookie`, but CJ requires the cookie to be readable by JavaScript, so an httpOnly one would fail CJ's requirement anyway.

## 3. Capability checklist (AB)

| Capability | CJ requirement | AB today | Gap | Owner (from story) |
|---|---|---|---|---|
| Accept `cjevent` on landing URLs | All landing pages | Accepted, kept in URL | none | |
| Accept `cjdata` on landing URLs | All landing pages | Accepted | none | |
| `cje` cookie | Server-set, name `cje`, 13 months, `Domain=.americasbest.com`, `Secure`, **not** `HttpOnly`, overwrite on every new `cjevent` | Missing | **Build at Cloudflare edge** (5.1) | Mrinmay + Backend/infra |
| Site page tag | All pages except confirmation; `enterpriseId`, `pageType`, `referringChannel` (CCJ) | Missing | Build in GTM; needs `page_type` in GTM data layer | Mrinmay |
| Conversion tag | Confirmation page only, once; `enterpriseId`, `actionTrackerId`, `orderId`, `currency`, `amount`, `discount`, `cjeventOrder`, `items[]` | Missing | Build in GTM on Magento success page | Mrinmay |
| Order data | Order id, currency, pre-tax/shipping subtotal after discounts, coupon, item SKU/price/qty/discount | Partly in legacy push | Confirm fields on staging; pick one discount level | Kamalesh |
| CSP | Allow CJ domains | No CSP | none today | |
| Concurrent tracking | API, S2S postback or SFTP order file | Missing | Out of scope for 111880; needs `cje` stored on the order | Atit |
| Corrections | Cancellations / restatements | Missing | Out of scope | Rhaissa |
| Product feed | Feedonomics | Unknown | Out of scope | Rhaissa |

## 4. Review of the story and the CJ documents

The story is well structured and matches CJ's model. Points to tighten before 111880 is sized:

| # | Item | Why it matters | Suggested change |
|---|---|---|---|
| R1 | **AC1 cookie lifetime** says "at least as long as the referral period" | CJ's AB guide fixes it: **13 months** (`86400*395`), name `cje`, not httpOnly, `Domain=.americasbest.com`, `Secure`. The referral period is enforced by CJ, not the cookie. | Put CJ's exact attributes in AC1. |
| R2 | **Who sets the cookie on AB** is an open action | AB landing pages are EDS on the CDN (no PHP/app server); Magento only serves `/checkout/*`, `/customer/*` and similar. A Magento-only cookie would miss every affiliate landing on an EDS page, which is nearly all of them. | Decide: **Cloudflare Worker (or Snippet) on `www.americasbest.com/*`** owns the cookie. |
| R3 | AC2 "page type and referring channel are included where available" | `pageType` is mandatory in CJ's site tag, and `referringChannel` is required for Cross Channel Journey. GTM's data layer has no `page_type` on AB (it only exists in `adobeDataLayer.pageContext.pageType`; same as EGW). | Make `pageType` required, with a mapping table (implementation guide, section 3). Decide if CCJ is wanted (see 5.5); if yes, the site tag must fire for **all** visitors, not only CJ ones. |
| R4 | AC3 lists "order subtotal" | CJ's `amount` must exclude tax and shipping, after discounts. GTM's current `Order Total` style variables use `revenue`; `productsTotal` may be the right base. | Kamalesh to confirm which field equals CJ `amount` and that the item sum reconciles with it. |
| R5 | AC4 discount rule | CJ: item `discount` reduces that item; order `discount` reduces the order. Sending the same discount at both levels double-counts. | Rule: if Magento applies the discount per item, send item `discount` only and order `discount: 0`; send order-level only for cart-wide discounts that Magento does not split. |
| R6 | Insurance-paid orders | AB's purchase push carries `insurance_status`. If vision insurance pays part of an order, is commission on the gross order or the patient-paid amount? This changes `amount`. | **Business decision** (Susie / program terms owner), before build. |
| R7 | Eye exams | CJ was set up with one action, "Website Purchase". Exam bookings on the AB scheduler are AB's main conversion but would not be commissioned. | Confirm this is intended. A lead action would need a new `actionTrackerId` from CJ. |
| R8 | PII and health data | CJ's tag offers `emailHash` and `userId`. AB holds prescription and insurance data. | Send **no** `emailHash`, `userId`, insurance or exam fields to CJ at launch. Revisit only with Legal/Privacy sign-off. |
| R9 | Consent | Story is silent. CJ is an advertising/affiliate vendor; under AB's OneTrust setup that is group 4 (targeting) and, in California, the sale/share group `SSPD_BG`. | Legal decision: gate both CJ tags on group 4 and `SSPD_BG` (recommended), and decide whether the edge cookie honours an existing opt-out (section 5.1). Alternative: CJ's Consent Signal (`window.cj.advertiserConsentStatus`, enabled by CJ), which lets the tag load but limits what it stores. |
| R10 | DCL CID typo in the email | The 24 Nov email shows "799755" in one heading; the subject and PDFs say **7997551**. | Use 7997551 (DCL Enterprise 1603200, Action 524833, Tag 1459572858803). |
| R11 | `cjdata` handling | CJ needs `cjdata` accepted on landing pages for its consent logic; AB already keeps it. | No change; add to the test plan. |
| R12 | Standard alignment | The NV standard expects a GA4-shaped `purchase` push from Commerce observers (`transaction_id`, `value`, `currency`, `coupon`, `items[item_id, price, quantity]`, plus `brand`, `page_type`). AB still pushes the UA `ecommerce.purchase.actionField` shape. | Build CJ on GTM variables that point at today's push, so that when Commerce moves to the standard push only the variables change. Log the UA-shape push as a standard gap. |

## 5. Recommended approach for AB

**GTM Universal Tag (as agreed with CJ) plus an edge-set `cje` cookie.** Everything client-side goes through GTM-58BB9B; nothing is hard-coded in EDS blocks or Magento templates.

```
Affiliate click ──► www.americasbest.com/<any page>?cjevent=XYZ&cjdata=...
                          │
               Cloudflare Worker (all paths)
                 sets  cje=XYZ; Domain=.americasbest.com; Max-Age=34128000; Secure; SameSite=Lax; Path=/
                          │
     EDS pages / Magento pages ──► GTM-58BB9B
          ├─ CJ - Site Page Tag      (all pages except /checkout/onepage/success)
          │     cj.sitePage = {enterpriseId:1603199, pageType, referringChannel}
          └─ CJ - Conversion Tag     (event "purchase" on /checkout/onepage/success only, once per order)
                cj.order = {enterpriseId, actionTrackerId:524832, orderId, currency:'USD',
                            amount, discount, coupon, cjeventOrder:{{cookie cje}}, items[]}
                          │
              mczbf.com/tags/1459550040418/tag.js ──► CJ

Phase 2 (separate stories): Magento copies cje onto the order ──► S2S/API concurrent tracking,
cancellations/restatements, and the NV data centralizer.
```

### Sequence (as built)

::: mermaid
sequenceDiagram
    autonumber
    actor C as Customer
    participant P as Affiliate publisher
    participant CJ as CJ (click + tracking)
    participant CF as Cloudflare edge (Worker)
    participant EDS as AEM EDS pages
    participant M as Magento (cart, checkout, success)
    participant GTM as GTM-58BB9B
    participant Q as Magento queue (phase 2)

    C->>P: Clicks affiliate link
    P->>CJ: Click recorded
    CJ-->>C: Redirect to americasbest.com/?cjevent=XYZ&cjdata=...
    C->>CF: GET landing page with cjevent
    CF->>EDS: Pass request through (cache key ignores cjevent)
    EDS-->>CF: Cached HTML
    CF-->>C: HTML + Set-Cookie cje=XYZ (13 months, .americasbest.com, Secure)

    Note over C,GTM: Every page except order success
    C->>GTM: Page loads GTM
    GTM->>CJ: Site Page Tag (enterpriseId 1603199, pageType, referringChannel)

    C->>M: Cart and checkout (cje cookie sent with each request)
    M->>M: Place order 100045
    M->>M: Phase 2: save cj_event=XYZ on the order
    M-->>C: /checkout/onepage/success + purchase dataLayer push

    Note over C,GTM: Order success page only, once per order
    C->>GTM: purchase event
    GTM->>CJ: Conversion Tag (action 524832, orderId, amount, items, cjeventOrder=XYZ)

    opt Phase 2: concurrent tracking
        M->>Q: Queue job for order 100045
        Q->>CJ: New Orders API / S2S (same orderId, cjEvent=XYZ)
        CJ-->>Q: submissionId (stored on order)
    end

    CJ->>CJ: De-duplicate on orderId + action + enterprise, attribute to publisher
    Note over CJ: One commission for order 100045
:::

### 5.1 The `cje` cookie: set it at the Cloudflare edge

Why the edge:
- One rule covers EDS **and** Magento pages, because both are served by Cloudflare on `www.americasbest.com`.
- It is a real HTTP `Set-Cookie`, which is what CJ asks for (Safari ITP caps JavaScript-set cookies at 7 days, or 24 hours with some link decoration).
- It runs after the cache, so cached EDS pages stay cacheable.

Build notes (code in the implementation guide):
- Read `cjevent` case-insensitively (CJ's PHP lower-cases the keys). Accept only `[A-Za-z0-9_-]{1,64}` to avoid header injection.
- Always overwrite with the newest value (last click wins).
- Optional, if Legal wants it: skip setting the cookie when the request's `OptanonConsent` cookie shows `4:0` or `SSPD_BG:0`, or when the `Sec-GPC: 1` header is present.
- **Cache key:** remove `cjevent` and `cjdata` from the Cloudflare cache key (both EDS and Magento). Each click has a unique `cjevent`, so today every affiliate landing is a cache miss to origin (T4 showed `MISS`).

Options compared (asked 2026-12-15: can the AEM header code set it?):

| Option | Where the code runs | Real HTTP cookie? | Covers EDS landings? | Verdict |
|---|---|---|---|---|
| A. Cloudflare Worker / Snippet | CDN edge, before EDS and Magento | Yes | Yes | **Recommended**. EDS behind a customer CDN normally already runs through a Cloudflare Worker, so this is a few lines in an existing script. |
| B. EDS header JS calls a Magento endpoint (for example `GET /cj/track?cjevent=…`) that answers with `Set-Cookie` | Browser triggers, Magento server sets the cookie | Yes (same host and IP as the page) | Yes, one extra request on landing | **Good alternative** if edge changes are hard. Needs a small Magento controller and must bypass the CDN cache. |
| C. EDS header JS writes `document.cookie` | Browser only | No | Yes | Not compliant. Safari caps JavaScript cookies at 7 days (24 hours when ITP flags the click-through domain), so later conversions lose attribution. Same as doing it in GTM. |
| D. Magento only | Magento pages | Yes | **No**: affiliates land on EDS pages | Not enough alone. |

If the infra team cannot run a Worker, the fallback is a Magento plugin/observer for `/checkout/*` **plus** a GTM Custom HTML tag that writes `cje` with JavaScript on EDS landing pages. That fallback does not meet CJ's server-side requirement and will lose Safari attributions beyond 7 days; record it as a known limitation if chosen.

### 5.2 Site page tag

- GTM tag "CJ - Site Page Tag" (Custom HTML, CJ's code) on All Pages (EDS and Magento), **except** the order-success page.
- `pageType` from a lookup on `adobeDataLayer.pageContext.pageType` with path rules first (the home page reports `CMS`, like any content page, and the store locator has no page type; see evidence C10 and the mapping in the guide). Longer term, have the page push `page_type` to `dataLayer` per the NV standard.
- `referringChannel` only on the landing page of a session (from `cjevent`, `gclid`/`msclkid`, `utm_medium` and referrer). Only needed if CCJ is in scope.
- Do not send `userId` or `emailHash` (R8).

### 5.3 Conversion tag

- GTM tag "CJ - Conversion Tag" on the existing `purchase` custom event, restricted to Page Path contains `/checkout/onepage/success`.
- Variables map to the current push: `orderId` = `ecommerce.purchase.actionField.id`; `amount` = the confirmed pre-tax/shipping subtotal after discounts (R4); `items[]` built from `ecommerce.purchase.products` (`itemId` = SKU with only letters, digits, `-`, `_`; `unitPrice` with no `$` or commas; `quantity` integer).
- `cjeventOrder` = 1st-party cookie variable `cje`. Fire for **all** orders, with or without `cje`; CJ decides attribution (AC6). An empty `cjeventOrder` is fine.
- Fire once: GTM "Once per page" plus a `sessionStorage` guard keyed on order id; Magento's success page already redirects on reload (T6), and CJ de-duplicates on `orderId`.
- Make sure the site page tag does **not** fire on the success page, because both tags load the same `tag.js`.

### 5.5 Cross Channel Journey (CCJ): what it is and whether AB should turn it on

Sources: CJ's AB integration PDF (page 5, "Cross Channel Journey"), CJ Docs [Universal Tag overview](https://docs.cj.com/docs/universal-tag) and [Universal Tag implementation](https://docs.cj.com/docs/universal-tag-implementation) (read 2026-12-15).

**In one line:** CCJ is CJ's report of **every marketing touchpoint a shopper had before buying** (Affiliate, Search, Social, Email, Display, Direct), for all shoppers, not only the ones who came from an affiliate. It also includes journeys that did not end in a purchase.

**Why it exists.** Normal affiliate tracking only sees the affiliate click and the order. It cannot say whether the affiliate *started* the journey, *helped* in the middle, or only *closed* it (for example, a coupon site clicked seconds before checkout by someone who was already buying). CCJ puts the affiliate touch next to the other channels so Marketing can judge how much the channel really adds.

**Example of what CCJ shows**

| Shopper | Visit 1 | Visit 2 | Visit 3 | Order | Who is paid commission | What CCJ adds |
|---|---|---|---|---|---|---|
| A | Affiliate (review blog) | Search (brand) | Direct | $180 | Review blog (if within the referral period) | Affiliate **introduced** the customer |
| B | Search | Email | Affiliate (coupon site) | $120 | Coupon site | Affiliate only **closed**; customer was already in checkout |
| C | Social | Direct | (none) | $95 | Nobody | Non-affiliate order still counted, so CJ can size the channel's share |

**Questions it answers for Marketing**
- Which publishers bring in **new** customers and which mostly appear at the last click?
- How often do coupon and loyalty sites take credit for orders other channels started? This feeds commission rules (for example a lower rate for coupon sites, or situational commissioning).
- What share of all AB orders had any affiliate touch (incrementality)?

**What it needs from the build**

| Requirement | Without CCJ | With CCJ | AB effort |
|---|---|---|---|
| Site page tag | Needed on all pages | Must fire for **all** visitors, every page | None extra (already planned for all pages) |
| `referringChannel` on the first page of each visit | Not needed | **Required**, exact values `Affiliate`, `Display`, `Social`, `Search`, `Email`, `Direct_Navigation` | One GTM variable (`CJ - Referring Channel` in the guide) |
| Conversion tag on **all** orders | CJ already requires it | Same | None extra |
| Accurate `pageType` | Recommended | Drives the funnel steps in CCJ | Mapping already in the guide |

CJ's docs say the conversion tag must fire for affiliate **and** non-affiliate orders; without that, CJ cannot offer cross-device attribution, CCJ or incrementality reporting. So this part is needed anyway.

**Things to decide before turning it on**
1. **Privacy (Legal).** With CCJ, CJ receives page visits and orders for *every* AB visitor, not only affiliate traffic. That is wider data sharing with a vendor and counts as "sharing" under CCPA. It should follow the CJ consent decision (R9). CJ offers a **Consent Signal** (`window.cj.advertiserConsentStatus` set from OneTrust before the tag loads) so the tag can respect each visitor's choice; it has to be switched on by CJ.
2. **Channel definitions.** The `referringChannel` rules should match how GA4 groups channels for AB (UTM `utm_medium`, click IDs, referrer), so CJ's report and GA4 don't disagree. GA4 and the NV data centralizer stay the source of truth for cross-channel reporting; CCJ is CJ's view of the affiliate channel.
3. **Who will use it.** CCJ is worth turning on only if Marketing (Susie) will use it to set or review commission terms. If not, launch without `referringChannel` and add it later; it is a GTM-only change.

**Recommendation:** build the `CJ - Referring Channel` variable in 111880 (small effort), but **only send it once Legal has cleared all-visitor sharing and Marketing confirms they want CCJ**. Until then, keep it off the site page tag.

**References (CJ)**

| Source | What it says about Cross Channel Journey |
|---|---|
| CJ AB integration PDF, page 5, "Cross Channel Journey" (in this folder) | Defines CCJ as the full picture of a shopper's journey, all touchpoints before a purchase, including shoppers who did not buy. Requirements: Universal Tag for CJ **and non-CJ** purchases, and the Referring Channel parameter on arrival. |
| CJ AB integration PDF, page 7, "Site Page Tag Parameters" | `referringChannel` only on the landing page; must be passed to use CCJ insights; values `Affiliate`, `Display`, `Social`, `Search`, `Email`, `Direct_Navigation`. |
| [CJ Docs: Universal Tag overview](https://docs.cj.com/docs/universal-tag) | Lists Cross-Channel Journey as a Universal Tag benefit: measures every touchpoint before a conversion (Affiliate, Search, Social, Email, Display, Direct) to show the affiliate channel's part in the marketing mix. |
| [CJ Docs: Universal Tag implementation](https://docs.cj.com/docs/universal-tag-implementation), "Site Page Tag Parameters" and "Conversion Page Tag" | `pageType` drives page segmentation and cross-channel journey tracking; `referringChannel` must use the exact values; the conversion tag must fire on **all** transactions, affiliate and non-affiliate, or CJ's cross-device attribution, cross-channel journey and incrementality reporting are forfeited. |
| [CJ Docs: Google Tag Manager implementation](https://docs.cj.com/docs/google-tag-manager-implementation), Tag #2 steps 8 and 9 | In CJ's GTM template, CCJ is switched on under Additional Tag Settings > **Cross Journey Tracking**, returning `referringChannel`; "Required for CJ Cross Channel Journey insights". The site page tag feeds CJ's Customer Journey Tool. |
| [CJ Docs: Consent Signal and Loyalty Exemption](https://docs.cj.com/docs/consent-signal-and-loyalty-exemption) | `window.cj.advertiserConsentStatus` and `cjApi.setAdvertiserConsentStatus()` pass the visitor's consent to the tag; enabled by CJ on request. |

**Talking points for the presentation**
- CCJ shows whether affiliates *find* customers or just *collect* credit at the end.
- It costs one GTM variable on our side; the larger question is sending all-visitor data to CJ, which is a Legal call.
- It helps set fair commission rules, especially for coupon sites.

### 5.4 Data hygiene changes found during the audit

1. `cjevent` and `cjdata` reach GA4 in `page_location` and the referrer/URL fields of Google Ads, Floodlight, Zeta and rfihub (T4, T5). They are click IDs, not PII, but they add high-cardinality noise to GA4 page reports. Add both to **GA4 data redaction (query parameters)** for G-T37KZ2G2LQ, or strip them in GTM's page-location variable.
2. Add CJ to the **tag inventory and the consent mapping** so OneTrust's cookie list and the privacy notice name CJ as an affiliate partner.

## 6. Tracking requirements matrix (AB)

| Tag / item | Trigger | Parameter | Source today | Status |
|---|---|---|---|---|
| Cookie `cje` | Any request with `cjevent` | value | URL `cjevent` | Build (edge) |
| Site page tag | All pages except success | `enterpriseId` | constant `1603199` | Ready |
| | | `pageType` | `adobeDataLayer.pageContext.pageType` + path | Needs mapping |
| | | `referringChannel` | URL params + referrer | Needs variable (if CCJ) |
| Conversion tag | `purchase` on `/checkout/onepage/success` | `enterpriseId` | constant `1603199` | Ready |
| | | `actionTrackerId` | constant `524832` | Ready |
| | | `pageType` | constant `conversionConfirmation` | Ready |
| | | `orderId` | `ecommerce.purchase.actionField.id` | Verify on staging |
| | | `currency` | `actionField.currencyCode` or `USD` | Ready |
| | | `amount` | `actionField.productsTotal` (TBC) | **Confirm** (R4, R6) |
| | | `discount` | `actionField.discount` | **Confirm level** (R5) |
| | | `coupon` | `actionField.coupon` | Verify |
| | | `cjeventOrder` | cookie `cje` | Blocked on cookie |
| | | `items[].itemId/unitPrice/quantity/discount` | `ecommerce.purchase.products[]` | Verify field names and SKU format |
| | | `customerStatus`, `campaignId`, `category` | not available | Optional, skip at launch |
| | | `userId`, `emailHash` | n/a | **Do not send** (R8) |

## 7. dataLayer gap list

| Need | Available now? | Gap |
|---|---|---|
| Page type in GTM `dataLayer` | No (only in `adobeDataLayer`) | Push `page_type` before GTM loads (NV standard), or map from `adobeDataLayer` |
| Purchase push in standard GA4 shape | No (UA `actionField` shape) | Commerce observer migration (standard gap, not a CJ blocker) |
| Pre-tax/shipping subtotal after discounts | Probably (`productsTotal`) | Confirm |
| Item-level discount | Unknown | Confirm whether `products[].discount` exists |
| SKU format CJ accepts | Unknown | Strip spaces and other characters in the GTM variable |
| `brand` on custom events | Not on purchase | Add `brand: "americas_best"` (standard), not needed by CJ |

## 8. Staging test plan (AC7)

1. Give Geoff the staging URL so he can create a CJ test link (CJ has no sandbox; results appear after about 15 to 20 minutes).
2. Click the test link. Confirm `cje` is set by a response header (DevTools > Network > Set-Cookie), with `Domain=.americasbest…`, `Secure`, 13-month expiry, readable in `document.cookie`.
3. Land on an EDS page and a Magento page; confirm the site page tag request to `mczbf.com` with the right `pageType`.
4. Click a second test link; confirm `cje` is overwritten.
5. Place orders: no discount; coupon; item discount; quantity 2; insurance order (if testable). Record order id, subtotal, discount and items for CJ.
6. Reload the success page and use Back: no second conversion request.
7. Place an order with no CJ click: conversion tag fires with empty `cjeventOrder`, no errors (AC6).
8. Opt out in OneTrust (group 4 off, and California `SSPD_BG` off): CJ tags don't fire (if R9 is accepted).
9. Regression: GA4 `purchase`, Google Ads, Floodlight, Bing, Meta, TikTok, Snap, Adobe still fire once on success (AC8). Use GTM Preview, GA4 DebugView and `window.dataLayer` (NV standard QA).
10. After production release: notify Adswerve and Infinite Roar (NV standard change management), and ask CJ to validate production before the program goes live.

## 9. Open questions and owners

| # | Question | Owner | Needed for |
|---|---|---|---|
| Q1 | Are there paused or unpublished CJ tags in GTM-58BB9B (the "older setup")? Remove them if so. | Mrinmay | Spike |
| Q2 | Can infra run a Cloudflare Worker on `www.americasbest.com` and change the cache key? Who owns the Cloudflare zone? | Atit | Sprint 7 build |
| Q3 | Which purchase field equals CJ `amount`; is discount item-level, order-level or both? | Kamalesh | AC3, AC4 |
| Q4 | Commission on insurance-covered orders: gross or patient-paid? | Susie / program-terms owner (Cynthia named on the call; confirm) | Before build |
| Q5 | Are exam bookings meant to be commissioned (lead action)? | Marketing | Scope |
| Q6 | Is Cross Channel Journey (`referringChannel`, tag on all traffic) wanted? See 5.5 | Marketing + Legal | AC2 |
| Q7 | Consent gating for CJ tags and the edge cookie | Legal / Privacy | Before release |
| Q8 | `pageType` for content pages and the scheduler. CJ Docs now say all page types are accepted in every vertical, so the guide uses `information`; confirm with Geoff | Ask Geoff (CJ) | AC2 |
| Q9 | Will utm parameters be appended to CJ links (`utm_source=cj`, `utm_medium=affiliate`, `utm_campaign=AID`, `utm_content=PID`)? | Marketing; reply to Geoff | GA4 attribution |
| Q10 | Referral period and program terms | Business | CJ activation |
| Q11 | GTM access for CJ's troubleshooting account: grant view-only, or none? (Edit access to an outside party is a risk.) | Joe (GTM owner) | Optional |
| Q12 | Staging URL for CJ test links | Koushik | AC7 |

## 10. Evidence

Raw results of each browser check are in [Live checks 2026-12-15](https://github.com/santakrishnan/nvi/blob/main/ab/cj-tracking/evidence/live-checks-2026-12-15.md).
