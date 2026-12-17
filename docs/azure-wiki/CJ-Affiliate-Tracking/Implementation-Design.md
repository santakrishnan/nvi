[[_TOC_]]

| | |
|---|---|
| Scope | America's Best (AB, CID 7997549) and Discount Contacts (DCL, CID 7997551). EGW once it has a CID. |
| Stories | Spike 115366, build story 111880 ([Story and Acceptance Criteria](./Story-and-Acceptance-Criteria.md)) |
| Status | Proposed design, 2026-12-17. Merges Koushik Chandra Das's *Final Implementation Design* (17 Dec 2026), our live-site audit of 2026-12-15 (Appendix A) and our review of the story and CJ documents (Appendix B). |
| Build detail | [GTM and Edge Implementation Guide](./GTM-and-Edge-Implementation-Guide.md) (GTM, edge cookie), [Concurrent Tracking and Testing](./Concurrent-Tracking-and-Testing.md) (server-side send and testing) |
| Standard | [NV Data Layer Implementation Standard](https://dev.azure.com/NVIDevOps/Unified%20Commerce/_wiki/wikis/Unified-Commerce.wiki/3182/Data-Layer-Implementation-Standard) |

Each section gives the options, our evaluation and the recommendation, then what to implement.

## 0. Summary and current state

**Nothing CJ-related is live today** on americasbest.com, eyeglassworld.com, discountcontacts.com or nationalvision.com (checked 2026-12-15: no `cje` cookie, no CJ requests, no CJ code in GTM-58BB9B v842, GTM-MXQ3M2 v385, GTM-WVS9RP v400, GTM-PLG6L8 v55 or AB's Adobe Launch library). Paused or unpublished GTM items are not visible in the published container and still need a check in the GTM UI (Q1). Test results: Appendix A. Raw results: [Live checks 2026-12-15](https://github.com/santakrishnan/nvi/blob/main/ab/cj-tracking/evidence/live-checks-2026-12-15.md).

The design in one picture:

```
Affiliate click ─► site?cjevent=XYZ ─► CDN edge sets cookie cje=XYZ (HTTP Set-Cookie)
                                     │
             all pages ─► GTM ─► CJ Site Page Tag (template, Page Data)
                                     │
   order placed ─► Magento CJ order mapper ─► dataLayer cj_purchase_ready (values only, sends nothing)
                                     │
                     GTM ─► CJ Conversion Tag (template, Order Data) ─► CJ     ← the only browser sender
                                     │
   phase 2: Magento saves cje on the order ─► queue ─► CJ server-side send ─► CJ de-duplicates on order ID
```

**One sender per path.** GTM is the only thing in the browser that sends to CJ. Magento's role in the browser path is to calculate the order values and put them in the data layer; it does not load CJ scripts. The CJ *Magento plugin* (a second sender) is not used on either brand.

## 1. Architecture decision

AB spans Edge Delivery Services (EDS) and Magento; DCL is Magento. Centralized tag management avoids maintaining CJ browser scripts in two storefront stacks.

| Option | Evaluation | Recommendation |
|---|---|---|
| CJ scripts hard-coded in EDS and Magento | Every tag change needs separate EDS and Magento releases | Not recommended |
| CJ Magento plugin | Does not cover AB's EDS landing pages; fewer additional parameters (per CJ's email) | Not recommended (both brands) |
| **Google Tag Manager with CJ's community template** | One configuration pattern per brand, platform supplies the data, CJ can help troubleshoot | **Recommended** |

**Implementation:** deploy CJ's Universal Tag through each brand's active GTM container (AB GTM-58BB9B, DCL GTM-WVS9RP) using the **"CJ Affiliate - Universal Tag"** community template plus a brand-specific loader tag. Magento and EDS supply CJ data fields; the existing GA4 purchase push is left unchanged. Load CJ from one container only per page. Note for AB: AEM's `loadGTM()` loads `gtm.js` twice (found in the consent work); confirm in testing that CJ tags fire once.

### 1.1 End-to-end sequence (AB)

Order 100045 and `XYZ` are example values.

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
    M-->>C: /checkout/onepage/success + CJ order mapper pushes cj_purchase_ready (values only)

    Note over C,GTM: Order success page only, once per order
    C->>GTM: cj_purchase_ready event
    GTM->>CJ: Conversion Tag (action 524832, orderId, amount, items, cjeventOrder=XYZ)

    opt Phase 2: concurrent tracking
        M->>Q: Queue job for order 100045
        Q->>CJ: S2S postback or New Orders API (Q15) (same orderId, cjEvent=XYZ)
        CJ-->>Q: Response stored on the CJ conversion record
    end

    CJ->>CJ: De-duplicate on orderId + action + enterprise, attribute to publisher
    Note over CJ: One commission for order 100045
:::

## 2. Affiliate click and first-party cookie

CJ requires the click ID (`cjevent`) to be stored in a **server-set HTTP cookie** (CJ AB integration PDF p.4; [CJ Docs: HTTP cookie](https://docs.cj.com/docs/http-cookie)). Storage must start on the first landing response, and on AB most landings are EDS pages served from the CDN with no application server.

| Option | Where it runs | Real HTTP cookie | Covers EDS landings | Recommendation |
|---|---|---|---|---|
| **CDN edge (Cloudflare Worker / Snippet)** | Before EDS and Magento | Yes | Yes | **Recommended** |
| EDS header JS calls a Magento endpoint that replies with `Set-Cookie` | Browser triggers, Magento sets | Yes | Yes (extra request) | Alternative if edge changes are blocked |
| Application responses (EDS and Magento separately) | Two stacks | Partly (EDS has no server) | No | Not recommended |
| Client-side JavaScript or GTM | Browser | No (ITP caps at 7 days or 24 h) | Yes | Not recommended |
| Magento only | Magento pages | Yes | No | Not recommended |

**Implementation:** at the Cloudflare edge for `www.americasbest.com/*` (and the DCL host), read `cjevent` case-insensitively, accept only `[A-Za-z0-9_-]{1,64}`, and send:

`Set-Cookie: cje=<value>; Domain=.americasbest.com; Path=/; Max-Age=34128000; Secure; SameSite=Lax` (not HttpOnly, 13 months; DCL uses `.discountcontacts.com`)

- Replace the value on every new valid click; keep it when no `cjevent` is present.
- Skip setting it when the visitor has opted out, if Legal requires (section 6).
- Remove `cjevent` and `cjdata` from the Cloudflare cache key, or every affiliate click is an origin cache miss.
- Keep accepting `cjdata` on landing URLs (CJ's consent parameter).
- The cookie must reach Magento checkout (same host, so it does) and be saved on the order (section 5).

CDN check (2026-12-17, live): AB, DCL, EGW, Vista Optical and Military Optical all answer through Cloudflare (`server: cloudflare`, `cf-ray`) in front of Adobe's Fastly, on EDS and Magento paths alike. Zone ownership and Worker access are still open (Q2). Details: [CDN check](https://github.com/santakrishnan/nvi/blob/main/ab/cj-tracking/evidence/live-checks-2026-12-17-cdn.md).

Worker code: [GTM and Edge Implementation Guide](./GTM-and-Edge-Implementation-Guide.md) section 1.

## 3. CJ GTM tag configuration

### 3.1 Tag inventory

| Tag | GTM type | Purpose | Firing |
|---|---|---|---|
| CJ Universal Tag Container | Custom HTML (CJ-supplied loader for `tag.js`) | Load the brand's CJ `tag.js` | No trigger; runs through tag sequencing |
| CJ Site Page Tag | CJ Affiliate - Universal Tag / Page Data | Page journey tracking | Site pages, except order confirmation |
| CJ Conversion Tag | CJ Affiliate - Universal Tag / Order Data | Completed orders | `cj_purchase_ready` on order confirmation, once per order |

Both template tags: Advanced Settings > Tag Sequencing > "Fire a tag after this tag fires" = CJ Universal Tag Container. Consent settings: section 6.

### 3.2 CJ IDs

| Parameter | AB | DCL |
|---|---|---|
| Enterprise / Company ID | 1603199 | 1603200 |
| Tag ID | 1459550040418 | 1459572858803 |
| Action Tracker ID (Website Purchase) | 524832 | 524833 |

The 24 Nov CJ email shows DCL's CID once as "799755"; the correct CID is **7997551**.

### 3.3 Site Page Tag fields

| CJ field | GTM variable | Source | When |
|---|---|---|---|
| Company ID | `{{CJ Enterprise ID}}` | Constant per brand | Every page |
| Page Type | `{{CJ Page Type}}` | Mapping 3.4 | Every page |
| Order Subtotal (`cartSubtotal`) | `{{CJ Cart Subtotal}}` | Magento cart subtotal before discounts, tax and shipping | Cart page only |
| Referring Channel | `{{CJ Referring Channel}}` | Mapping 3.5 | First landing page only, and only if Cross Channel Journey is approved (section 7) |

No `userId` or `emailHash` (section 6).

### 3.4 Page type mapping

CJ Docs accept every page type in every vertical ([Universal Tag implementation](https://docs.cj.com/docs/universal-tag-implementation)). AB's `adobeDataLayer.pageContext.pageType` reports the home page as `CMS` (same as content pages), so path rules come first.

| NV page | CJ pageType | Site Page Tag fires |
|---|---|---|
| Home page | `homepage` | Yes |
| Product listing (all PLPs) | `category` | Yes |
| Product detail | `productDetail` | Yes |
| Search results | `searchResults` | Yes |
| Cart | `cart` | Yes (with `cartSubtotal`) |
| Store locator | `storeLocator` | Yes |
| Registration | `accountSignup` | Yes |
| Logged-in account | `accountCenter` | Yes |
| Content pages (eye exams, about, offers), exam scheduler | `information` | Yes (confirm with CJ, Q8) |
| Checkout steps | `cart` | Yes |
| Order confirmation | `conversionConfirmation` | **No** (Conversion Tag only) |

### 3.5 First-landing `referringChannel`

Exact CJ values are required.

| Source on the first page of a visit | CJ value |
|---|---|
| `cjevent` present, or `utm_medium=affiliate` / approved partner | `Affiliate` |
| `utm_medium` display, banner, cpm, programmatic | `Display` |
| Social `utm_medium`, social click IDs or social referrer | `Social` |
| Paid search click IDs or `utm_medium=cpc`, or a search-engine referrer | `Search` |
| `utm_medium=email` | `Email` |
| No campaign parameters and no external referrer | `Direct_Navigation` |
| Unknown external referrer | blank (not `Direct_Navigation`, not `Affiliate`) |
| Later pages in the visit | blank |

Align these rules with GA4's channel grouping for the brand, so CJ's journey report and GA4 agree. No NV-authored channel mapping exists in the Magento or EDS code today (Koushik's repository check).

### 3.6 Conversion Tag fields

| CJ parameter | GTM variable | Source |
|---|---|---|
| Company ID | `{{CJ Enterprise ID}}` | Constant per brand |
| Action Tracker ID | `{{CJ Action Tracker ID}}` | Constant per brand |
| Order ID | `{{CJ Order ID}}` | Mapper: Magento order increment ID |
| Order amount | `{{CJ Order Amount}}` | Mapper: merchandise after discounts, without tax and shipping. **Not** the existing `revenue` (grand total). |
| Currency | `{{CJ Currency}}` | Mapper: order currency |
| Coupon | `{{CJ Coupon}}` | Mapper: coupon code, empty string if none (CJ: do not omit) |
| Whole-order discount | `{{CJ Order Discount}}` | Mapper |
| CJ click ID (`cjeventOrder`) | `{{CJ Click ID}}` | 1st-party cookie `cje`; empty when absent |
| Product array | `{{CJ Product Array}}` | Mapper `items`, keys `sku`, `unit_price`, `quantity`, `discount` |

Trigger: custom event `cj_purchase_ready` on the order confirmation page; CJ's guide asks for the tag to fire promptly (DOM Ready) so a fast exit doesn't lose it.

### 3.7 Firing and exclusions

| Scenario | Site Page Tag | Conversion Tag |
|---|---|---|
| Home, PLP, PDP, content | Fire | Do not fire |
| Cart | Fire, with cart subtotal | Do not fire |
| Checkout in progress | Fire | Do not fire |
| Successful order confirmation | Do not fire | Fire once |
| Failed or declined payment | Fire (if a page) | Do not fire |
| Confirmation page refresh / back | Do not fire | Do not fire again (order record, section 5) |
| No `cje` cookie | Normal | Fire for the order without `cjeventOrder` (CJ requires all orders for cross-device attribution); subject to consent |
| Consent denied where required | Do not fire | Do not fire |

## 4. CJ conversion payload (Magento CJ order mapper)

The existing AB purchase push (legacy UA `ecommerce.purchase.actionField`) has order ID, USD currency, SKU and quantity, but **no distinct merchandise subtotal, item discount, row total or CJ click ID**, and its `revenue` is the Magento grand total. GTM-58BB9B also defines an `actionField.productsTotal` variable; if it is populated on staging it can be used as a cross-check, but it is not the source of truth.

| Option | Evaluation | Recommendation |
|---|---|---|
| GTM rebuilds CJ values from the existing purchase push (our original guide) | Guesses amount and discounts from fields that don't hold them | Not recommended |
| **Magento CJ order mapper** publishes CJ-ready values | Exact values from the finalized order; same mapper feeds the server-side send | **Recommended** |
| Change the existing purchase push | Risks GA4, Ads, Floodlight and other purchase tags | Not recommended |

**Implementation:** a new NV Magento module reads the finalized order and its visible items and pushes **values only** (it sends nothing to CJ):

```js
window.dataLayer.push({
  event: 'cj_purchase_ready',
  brand: 'americas_best',            // NV standard
  page_type: 'order_confirmation',   // NV standard
  cj: {
    order_id: '100045',
    currency: 'USD',
    amount: 149.98,                  // merchandise after discounts, no tax/shipping
    discount: 0.00,                  // whole-order discount only if not split into items
    coupon: '',
    items: [
      { sku: 'AB-FRAME-1234', unit_price: 79.99, quantity: 1, discount: 10.00 },
      { sku: 'AB-LENS-SV',    unit_price: 39.99, quantity: 2, discount: 0.00 }
    ]
  }
});
```

Mapper rules:
- **One item representation.** Agree how configurable/bundled products appear, especially **frame + lens** on eyeglasses: send either the parent line or the child lines, never both, and use the same choice in the browser and server payloads (Q13).
- **Discounts at one level per discount.** Item discounts on items; only cart-wide discounts that Magento doesn't split go in `discount`. `amount` must reconcile to the order's merchandise total after discounts.
- **SKU format.** Letters, digits, `-` and `_`, up to 100 characters; at most 100 items.
- **Virtual orders** (no shipping address) must not fail the mapper.
- **Insurance-paid orders:** `amount` depends on the commission decision (Q4).
- **No PII or health data:** no email, phone, address, customer ID, insurance status, exam data or the full purchase object.

Standard note: `cj_purchase_ready` is a vendor-named event, while the NV standard prefers business events with a common structure and GTM owning vendor routing. It is proposed as an **agreed exception** because the standard `purchase` event already drives GA4 and media tags and its shape is still legacy UA. Agree with Joe (Q14). It carries `brand` and `page_type` as the standard requires.

## 5. Conversion integrity and concurrent tracking

The current purchase observer has no CJ-specific order-ID guard. Refreshes, route variations and a future server-side send must not create duplicate commissions. CJ treats *order ID + action tracker ID + enterprise ID* as one order.

| Approach | Evaluation | Recommendation |
|---|---|---|
| Server-to-Server postback (`emjcd.com/u?…&METHOD=S2S`) | Real time, simple GET, no token | Recommended for launch if cancellations stay manual or bulk-file (Koushik's recommendation) |
| New Orders API (GraphQL) | Real time, token, returns `submissionId`, same API handles `cancelOrders` and restatements | Recommended if the returns/cancellations story follows soon |
| New Orders CSV file | Batch, delayed | Not recommended |

**Decision needed (Q15, Atit):** S2S or API. The Magento work is the same for both; only the final call differs.

**Implementation:**
- Create a Magento **CJ conversion record** keyed by website + order increment ID, holding the `cje` value captured at order placement, payload hash and delivery state.
- The browser Conversion Tag and the server send use the **same order ID**.
- Server send: enqueue on successful order, send through a backend client, record the response, retry with back-off, never resend an order marked delivered. Send only orders with a `cje` value.
- **Release gate:** don't enable the server sender until CJ has confirmed the endpoint and de-duplication for the account.
- Test endpoint caveat for the API: before go-live use the live endpoint (onboarding traffic isn't commissioned); after go-live use `/graphqltest`, or test orders become real commissions.

Details and tests: [Concurrent Tracking and Testing](./Concurrent-Tracking-and-Testing.md).

## 6. Consent, privacy and CSP

| Topic | Design |
|---|---|
| Consent category | CJ is an advertising/affiliate vendor: OneTrust **group 4 (targeting)** and, in California, **`SSPD_BG` (sale/share)**. Both CJ tags require them in GTM consent settings. Legal to confirm (Q7). |
| Edge cookie | Infrastructure, not application code. If Legal requires, skip `Set-Cookie` when `OptanonConsent` shows `4:0` or `SSPD_BG:0`, or `Sec-GPC: 1`. |
| Server-side send | Bypasses browser consent tools. Save the visitor's OneTrust state on the order at checkout and skip the send when opted out, if Legal requires. |
| CJ Consent Signal | Alternative to blocking the tag: `window.cj.advertiserConsentStatus` set from OneTrust before the tag loads, enabled by CJ on request ([CJ Docs](https://docs.cj.com/docs/consent-signal-and-loyalty-exemption)). |
| PII | No `userId`, `emailHash`, email, phone, address, customer ID, insurance or exam data to CJ in tags or server payloads. |
| URL hygiene | `cjevent` and `cjdata` currently reach GA4 `page_location` and ad pixels; add both to GA4 data redaction (G-T37KZ2G2LQ). |
| CSP | AB has no Content-Security-Policy today. If one is added, allow `mczbf.com`, `sjwoe.com`, `cj.dotomi.com`, `emjcd.com`, `idsync.rlcdn.com`, `*.cj.com`. |
| Container ownership | Joe owns the GTM containers; build in a dedicated 111880 workspace and coordinate with other planned GTM changes. CJ asked for GTM access for `cjaffcie@gmail.com`; grant view-only, if any (Q11). |

## 7. Cross Channel Journey (optional)

Cross Channel Journey (CCJ) is CJ's report of every touchpoint (Affiliate, Search, Social, Email, Display, Direct) before a purchase, for **all** visitors, including journeys that did not end in a purchase. It shows whether affiliates introduce customers or only close sales. It needs `referringChannel` (3.5) on the first page of each visit and the Site Page Tag firing for every visitor. It widens data sharing with CJ to all visitors.

**Recommendation:** build the variable in 111880, and switch it on only after Legal approves all-visitor sharing and Marketing confirms they'll use the report (Q6). Until then, keep `referringChannel` off the Site Page Tag.

Sources: CJ's AB integration PDF (page 5, "Cross Channel Journey"), CJ Docs [Universal Tag overview](https://docs.cj.com/docs/universal-tag) and [Universal Tag implementation](https://docs.cj.com/docs/universal-tag-implementation) (read 2026-12-15).

**Why it exists.** Normal affiliate tracking only sees the affiliate click and the order. It cannot say whether the affiliate *started* the journey, *helped* in the middle, or only *closed* it (for example, a coupon site clicked seconds before checkout by someone who was already buying). CCJ puts the affiliate touch next to the other channels so Marketing can judge how much the channel really adds.

**Example of what CCJ shows**

| Shopper | Visit 1 | Visit 2 | Visit 3 | Order | Who is paid commission | What CCJ adds |
|---|---|---|---|---|---|---|
| A | Affiliate (review blog) | Search (brand) | Direct | $180 | Review blog (if within the referral period) | Affiliate **introduced** the customer |
| B | Search | Email | Affiliate (coupon site) | $120 | Coupon site | Affiliate only **closed**; customer was already in checkout |
| C | Social | Direct | (none) | $95 | Nobody | Non-affiliate order still counted, so CJ can size the channel's share |

**What it tells Marketing**
- Which publishers bring in new customers, and which mostly appear at the last click.
- How often coupon and loyalty sites take credit for orders that other channels started. This feeds commission rules (for example a lower rate for coupon sites, or situational commissioning).
- What share of all AB orders had any affiliate touch (incrementality).

**What it needs from the build**

| Requirement | Without CCJ | With CCJ | AB effort |
|---|---|---|---|
| Site page tag | Needed on all pages | Must fire for **all** visitors, every page | None extra (already planned for all pages) |
| `referringChannel` on the first page of each visit | Not needed | **Required**, exact values `Affiliate`, `Display`, `Social`, `Search`, `Email`, `Direct_Navigation` | One GTM variable (`CJ Referring Channel` in the implementation guide) |
| Conversion tag on **all** orders | CJ already requires it | Same | None extra |
| Accurate `pageType` | Recommended | Drives the funnel steps in CCJ | Mapping already in the guide |

CJ's docs say the conversion tag must fire for affiliate **and** non-affiliate orders; without that, CJ cannot offer cross-device attribution, CCJ or incrementality reporting. So this part is needed anyway.

**Things to decide before turning it on**
1. **Privacy (Legal).** With CCJ, CJ receives page visits and orders for *every* AB visitor, not only affiliate traffic. That is wider data sharing with a vendor and counts as "sharing" under CCPA. It should follow the CJ consent decision (Q7, R9). CJ offers a **Consent Signal** (`window.cj.advertiserConsentStatus` set from OneTrust before the tag loads) so the tag can respect each visitor's choice; it has to be switched on by CJ.
2. **Channel definitions.** The `referringChannel` rules should match how GA4 groups channels for AB (UTM `utm_medium`, click IDs, referrer), so CJ's report and GA4 don't disagree. GA4 and the NV data centralizer stay the source of truth for cross-channel reporting; CCJ is CJ's view of the affiliate channel.
3. **Who will use it.** CCJ is worth turning on only if Marketing (Susie) will use it to set or review commission terms. If not, launch without `referringChannel` and add it later; it is a GTM-only change.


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

## 8. Acceptance checks and how to test

### 8.1 Pass conditions

| Test | Pass condition |
|---|---|
| Affiliate landing | Valid `cjevent` stored via HTTP `Set-Cookie` with the right name, domain, 13-month expiry, `Secure`, not HttpOnly, respecting consent |
| EDS to Magento journey | Click ID survives the full journey and is saved on the order |
| Page tracking | Correct `pageType` and first-landing channel; no Site Page Tag on confirmation |
| Order tracking | One conversion per order; amount reconciles to Magento; SKUs and discounts match the agreed item representation |
| Network | Expected requests: `tag.js`, `pageInfo`, `seteventid` (affiliate clicks) and `emjcd` |
| Single load | CJ fires once even though AB loads `gtm.js` twice |
| Privacy and consent | No customer PII sent to CJ; denied consent stops disallowed firing |
| Concurrency | Browser and server sends share the order ID and de-duplicate in CJ |
| Regression | GA4 purchase and other existing analytics unchanged |

### 8.2 How to run the tests

1. **Test link:** CJ Account Manager > Account > Tag Testing > Create Test Link > staging https URL > Save > **Place Test Order**. Each click opens the site with a new `cjevent`. Or ask Geoff to create it.
2. **CJ's four retail scenarios**, each with **at least 2 products, one with quantity 2**: no discount; whole-order discount; item discount; both. Screenshot the confirmation (order ID, prices, discounts, tax) and log order ID, amount, discount and items for CJ.
3. **DevTools checks:** Application > Cookies for `cje`; Network for the `Set-Cookie` header and the requests in 8.1; GTM Preview for tag order and once-only firing.
4. **Edge cases:** second test link overwrites `cje`; no-link order (no attribution, no errors); failed payment (no conversion); confirmation refresh and Back (no second conversion); opt-out (no CJ tags).
5. **Backup proof (phase 2):** block `mczbf.com` in DevTools and place an order; the server send alone records it. Then turn the sender off; the tag alone records it, and re-enabling doesn't duplicate.
6. **Timing:** tag results in CJ after 15 to 20 minutes; API orders can take up to an hour. Check CJ's Commission Detail report.
7. **Sign-off:** Geoff validates staging; CJ tests production before the program goes live. After release notify Adswerve and Infinite Roar (NV standard) and update the tag inventory and OneTrust cookie list.

Full test matrix: [Concurrent Tracking and Testing](./Concurrent-Tracking-and-Testing.md) section 4.

## 9. Open decisions and owners

| # | Decision or question | Owner | Needed for |
|---|---|---|---|
| Q1 | Paused or unpublished CJ tags in GTM-58BB9B / GTM-WVS9RP ("older AB setup")? Remove if found | Mrinmay | Build start |
| Q2 | Cloudflare Worker and cache-key change on AB and DCL hosts (both confirmed behind Cloudflare on 2026-12-17); zone owner, plan and Worker access | Atit | Sprint 7 |
| Q3 | Which Magento order totals give merchandise after discounts (and whether `productsTotal` is populated today) | Kamalesh | Mapper `amount` |
| Q4 | Commission on insurance-paid orders: gross or patient-paid amount | Susie / program-terms owner | Mapper `amount` |
| Q5 | Should exam bookings be commissioned (needs a lead action from CJ)? | Marketing | Scope |
| Q6 | Cross Channel Journey on or off | Marketing + Legal | Section 7 |
| Q7 | Consent category, edge-cookie and server-send opt-out handling, or CJ Consent Signal | Legal / Privacy | Before release |
| Q8 | `information` for content and scheduler pages | Geoff (CJ) | 3.4 |
| Q9 | UTM parameters appended to CJ links (`utm_source=cj`, `utm_medium=affiliate`, …) | Marketing; reply to Geoff | GA4 and 3.5 |
| Q10 | Referral period and program terms | Business | CJ activation |
| Q11 | GTM access for CJ's troubleshooting account | Joe | Optional |
| Q12 | Staging URLs for CJ test links | Koushik | Testing |
| Q13 | Item representation for frame + lens and other configurable/bundled products | Kamalesh | Mapper |
| Q14 | `cj_purchase_ready` as an agreed exception to the standard's event naming | Joe | Mapper |
| Q15 | Server-side method: S2S postback or New Orders API | Atit | Phase 2 |

## 10. References

- CJ AB and DCL integration PDFs (v4.3, 24 Nov 2026) and the CJ email thread, in this folder
- Koushik Chandra Das, *CJ Affiliate Tracking - Final Implementation Design*, 17 Dec 2026 (merged into this document)
- CJ Docs: [Google Tag Manager implementation](https://docs.cj.com/docs/google-tag-manager-implementation), [HTTP cookie](https://docs.cj.com/docs/http-cookie), [Click events](https://docs.cj.com/docs/click-events), [Universal Tag](https://docs.cj.com/docs/universal-tag), [Universal Tag implementation](https://docs.cj.com/docs/universal-tag-implementation), [Universal Tag validation](https://docs.cj.com/docs/universal-tag-validation), [Concurrent tracking](https://docs.cj.com/docs/concurrent-tracking-overview), [S2S implementation](https://docs.cj.com/docs/s2s-implementation), [New Orders API implementation](https://docs.cj.com/docs/neworders-api-implementation), [Consent Signal](https://docs.cj.com/docs/consent-signal-and-loyalty-exemption)
- NV Data Layer Implementation Standard, [Data Layer Implementation Standard](https://dev.azure.com/NVIDevOps/Unified%20Commerce/_wiki/wikis/Unified-Commerce.wiki/3182/Data-Layer-Implementation-Standard)
- Raw live-check results: [Live checks 2026-12-15](https://github.com/santakrishnan/nvi/blob/main/ab/cj-tracking/evidence/live-checks-2026-12-15.md)

## Appendix A. Live site checks (2026-12-15)

Method: desktop browser on a US profile with all OneTrust groups granted (`1:1,2:1,3:1,4:1,SSPD_BG:1`), so consent did not block anything. Tag managers checked: GTM-58BB9B v842 and Adobe Launch library `launch-3ebf5bd3c5e3` (with its 2 rule files). Also checked: EGW GTM-MXQ3M2 v385, DCL GTM-WVS9RP v400, nationalvision.com GTM-PLG6L8 v55 and a www.discountcontacts.com landing.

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

## Appendix B. Review of the story and CJ documents (R1 to R12)

These points were raised against story 111880 and CJ's documents before the design was written. The design above already applies the changes; the IDs are kept because other documents refer to them.

The story is well structured and matches CJ's model. Points to tighten before 111880 is sized:

| # | Item | Why it matters | Suggested change |
|---|---|---|---|
| R1 | **AC1 cookie lifetime** says "at least as long as the referral period" | CJ's AB guide fixes it: **13 months** (`86400*395`), name `cje`, not httpOnly, `Domain=.americasbest.com`, `Secure`. The referral period is enforced by CJ, not the cookie. | Put CJ's exact attributes in AC1. |
| R2 | **Who sets the cookie on AB** is an open action | AB landing pages are EDS on the CDN (no PHP/app server); Magento only serves `/checkout/*`, `/customer/*` and similar. A Magento-only cookie would miss every affiliate landing on an EDS page, which is nearly all of them. | Decide: **Cloudflare Worker (or Snippet) on `www.americasbest.com/*`** owns the cookie. |
| R3 | AC2 "page type and referring channel are included where available" | `pageType` is mandatory in CJ's site tag, and `referringChannel` is required for Cross Channel Journey. GTM's data layer has no `page_type` on AB (it only exists in `adobeDataLayer.pageContext.pageType`; same as EGW). | Make `pageType` required, with a mapping table (implementation guide, section 2). Decide if CCJ is wanted (section 7); if yes, the site tag must fire for **all** visitors, not only CJ ones. |
| R4 | AC3 lists "order subtotal" | CJ's `amount` must exclude tax and shipping, after discounts. GTM's current `Order Total` style variables use `revenue`; `productsTotal` may be the right base. | Kamalesh to confirm which field equals CJ `amount` and that the item sum reconciles with it. |
| R5 | AC4 discount rule | CJ: item `discount` reduces that item; order `discount` reduces the order. Sending the same discount at both levels double-counts. | Rule: if Magento applies the discount per item, send item `discount` only and order `discount: 0`; send order-level only for cart-wide discounts that Magento does not split. |
| R6 | Insurance-paid orders | AB's purchase push carries `insurance_status`. If vision insurance pays part of an order, is commission on the gross order or the patient-paid amount? This changes `amount`. | **Business decision** (Susie / program terms owner), before build. |
| R7 | Eye exams | CJ was set up with one action, "Website Purchase". Exam bookings on the AB scheduler are AB's main conversion but would not be commissioned. | Confirm this is intended. A lead action would need a new `actionTrackerId` from CJ. |
| R8 | PII and health data | CJ's tag offers `emailHash` and `userId`. AB holds prescription and insurance data. | Send **no** `emailHash`, `userId`, insurance or exam fields to CJ at launch. Revisit only with Legal/Privacy sign-off. |
| R9 | Consent | Story is silent. CJ is an advertising/affiliate vendor; under AB's OneTrust setup that is group 4 (targeting) and, in California, the sale/share group `SSPD_BG`. | Legal decision: gate both CJ tags on group 4 and `SSPD_BG` (recommended), and decide whether the edge cookie honours an existing opt-out (section 2). Alternative: CJ's Consent Signal (`window.cj.advertiserConsentStatus`, enabled by CJ), which lets the tag load but limits what it stores. |
| R10 | DCL CID typo in the email | The 24 Nov email shows "799755" in one heading; the subject and PDFs say **7997551**. | Use 7997551 (DCL Enterprise 1603200, Action 524833, Tag 1459572858803). |
| R11 | `cjdata` handling | CJ needs `cjdata` accepted on landing pages for its consent logic; AB already keeps it. | No change; add to the test plan. |
| R12 | Standard alignment | The NV standard expects a GA4-shaped `purchase` push from Commerce observers (`transaction_id`, `value`, `currency`, `coupon`, `items[item_id, price, quantity]`, plus `brand`, `page_type`). AB still pushes the UA `ecommerce.purchase.actionField` shape. | Build CJ on GTM variables that point at today's push, so that when Commerce moves to the standard push only the variables change. Log the UA-shape push as a standard gap. |
