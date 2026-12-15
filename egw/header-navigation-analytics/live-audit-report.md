# EGW header and navigation analytics: live audit and gap report

| | |
|---|---|
| Site audited | https://www.eyeglassworld.com (production) |
| Audit date | 2026-12-09 |
| Viewports | Desktop (1024 px) and mobile (375 x 812, touch UA) |
| Tag manager | GTM `GTM-MXQ3M2`, live container version **382** |
| Analytics | GA4 `G-C2W8RN4B60` (sent direct to analytics.google.com, no server-side GTM seen) |
| Other collectors seen | Adobe Commerce storefront events (`adobeDataLayer` to commerce.adobedc.net), Bing UET, Meta, Pinterest, TikTok, Clarity, Floodlight `DC-9119832`, Optimizely, OneTrust |
| Front end | Adobe Edge Delivery Services (EDS) blocks (`/blocks/header`, `/blocks/navigation`, `/blocks/header-search`, ...) on Adobe Commerce (Magento) with Commerce drop-ins |
| Story | [story.md](./story.md) |
| Developer contract | [datalayer-spec.md](./datalayer-spec.md) |

## 1. Summary

**None of the 16 header and navigation events in the story fire on the live site today.** Every header interaction we exercised (15 on desktop, 5 on mobile) produced only GTM's generic `gtm.click` or `gtm.linkClick` in the data layer, and no GA4 hit went out apart from the normal `page_view` and `user_engagement`.

The container has three older header tags, and none of them works on the current EDS header:

| Existing GTM tag | Why it no longer fires |
|---|---|
| `main_nav_click` (GA4) + Bing "Main Nav" | Trigger CSS selector `li.yCmsComponent.nav__link--secondary a` matches **0 elements** on the live page (it comes from the old SAP Hybris markup). |
| `find_a_store_click`, `find_a_store` (GA4) + Bing "Find a Store" | Trigger waits for links to `/store-locations`; the live header links to `/location/search/`. **0 matching links.** |
| `site_search` (GA4) | Fires only when a `/catalogsearch/result/` page loads. On that page the search term reaches GA4 in `page_location` and in `page_view`'s `query_parameters` (verified: `q=tortoise`), which conflicts with AC9. The tag is also configured with `search_query = {{Page Query}}`, but no `search_query` value was seen in the live hit. Terms matched in `searchpages.json` (for example "aviator") redirect straight to a category page, so no search event fires at all. |

The only header interaction that reaches GA4 today is the Find a Store dropdown's search button, because `header.js` already pushes `storeLocatorSubmit`. GTM maps it to `find_a_store_submit`, `find_a_store` and a Bing event.

Because the EDS header has no stable IDs, classes or data attributes (links have empty `class`, the hamburger is a `<p>`, and menu triggers are `<div>`s), any GTM-only DOM scraping would break as easily as the three tags above. **The recommended approach is for the header code to push named events to `dataLayer`, and for GTM to own the routing to GA4, the data centralizer and media.**

## 2. Header interactions tested on the live site and what fired

Desktop: we opened menus with real clicks, then ran each header element's own click handler with navigation suppressed, so GTM's listeners received the event without leaving the page. Mobile: real taps in the 375 px drawer. GA4 network hits were captured by `analytics.google.com/g/collect` request inspection.

| # | Interaction (live element) | Data layer events seen | GA4 hit | Story event expected |
|---|---|---|---|---|
| D1 | Open "Glasses" mega-menu (DIV trigger) | `gtm.click` | none | `nav_menu_open` |
| D2 | "Cat Eye" under Shape | `gtm.click`, `gtm.linkClick` | none | `nav_menu_link_click` |
| D3 | "Shop all Glasses" button | `gtm.click`, `gtm.linkClick` | none | `nav_menu_cta_click` |
| D4 | Promo tile "Shop Eyeglasses" | `gtm.click`, `gtm.linkClick` | none | `nav_promo_click` |
| D5 | Open "Brands" mega-menu | `gtm.click` | none | `nav_menu_open` |
| D6 | "Nike" in Brands list | `gtm.click`, `gtm.linkClick` | none | `nav_brand_click` (source `list`) |
| D7 | "Shop All Brands" button | `gtm.click`, `gtm.linkClick` | none | `nav_menu_cta_click` |
| D8 | "Book Exam" top button (`/location/search/`) | `gtm.click`, `gtm.linkClick` | none | `nav_primary_click` |
| D9 | "Find a Store" utility (DIV) | `gtm.click` | none | `nav_utility_click` (icon `store_locator`) |
| D10 | "Find A Store" CTA in Eye Exams menu | `gtm.click`, `gtm.linkClick` | none | `nav_menu_cta_click` |
| D11 | Search icon (SPAN) | `gtm.click` | none | `nav_search_open` |
| D12 | Search "aviator" + Enter | `gtm.click` | `user_engagement` on unload only, then redirect to `/eyeglasses?frame_shape=6475` | `nav_search_submit` (term_length 7) |
| D13 | Favorites icon | `gtm.click`, `gtm.linkClick` | none | `nav_utility_click` (icon `favorites`) |
| D14 | Cart icon (SPAN) | `gtm.click` | none | `nav_utility_click` (icon `cart`) |
| D15 | Account icon | `gtm.click`, then JS navigation to `/customer/account/entry/` | none | `nav_utility_click` (icon `account`, auth_state) |
| D16 | Promo bar link "Free Shipping for All Online Orders" | `gtm.click`, `gtm.linkClick` | none | not in spec (recommend `nav_promo_bar_click`) |
| M1 | Hamburger open (`<p class="nav-hamburger">`) | `gtm.click` | none | `nav_mobile_menu_toggle` state `open` |
| M2 | Tap "Glasses" (level 1 to level 2) | `gtm.click` | none | `nav_mobile_level_open` |
| M3 | Expand "Shape" accordion in level 2 | `gtm.click` | none | not in spec (recommend `nav_mobile_group_toggle`) |
| M4 | Back chevron | `gtm.click` | none | `nav_mobile_back` |
| M5 | Close (X) | `gtm.click` | none | `nav_mobile_menu_toggle` state `close` |
| M6 | Nearest-store card | element not present | none | `nav_nearest_store_view` / `_click` |

Page load (home and category page): `page_view` fires from GTM with `path`, `clean_page_path`, `query_parameters`; **`store_number` is empty**, and the GTM `dataLayer` has **no `pageType`** (the page type exists only in `adobeDataLayer.pageContext.pageType = "CMS"`).

## 3. Acceptance criteria scorecard

| AC | Event(s) | Live today | Blocker | Fix at GTM | Fix in code (EDS header / Commerce) |
|---|---|---|---|---|---|
| AC1 | `nav_menu_open` | Missing | No hook on menu open | Generic nav tag (section 5) | Push on open in `navigation.js`, once per open, with `trigger` = click / keyboard |
| AC2 | `nav_menu_link_click` | Missing (old `main_nav_click` dead) | Dead selector | Retire `main_nav_click` and Bing Main Nav; generic nav tag | Push on link click with menu, group, label, destination |
| AC3 | `nav_menu_cta_click` | Missing | none | Generic nav tag | Push from the "Shop all ..." buttons |
| AC4 | `nav_brand_click` | Missing | Logos not built yet | Generic nav tag | Push with `source = logo` or `list`; brand as a slug |
| AC5 | `nav_primary_click` | Missing | none | Generic nav tag; no menu_open on these | Push from direct links (Book Exam, and Eye Exams if it navigates) |
| AC6 | `nav_mobile_menu_toggle` | Missing | Name differs from sheet | Generic nav tag | Push in hamburger and close handlers; make hamburger a `<button>` |
| AC7 | `nav_mobile_level_open`, `nav_mobile_back` | Missing | none | Generic nav tag | Push in drill-down and back handlers |
| AC8 | `nav_utility_click` | Missing (old Find a Store tags dead) | `auth_state` not in GTM data layer | Retire dead Find a Store click tags | Push with icon and `auth_state` from the Commerce session |
| AC9 | `nav_search_open`, `nav_search_submit` | Missing; the term leaks via `page_location` / `query_parameters` on the results page | Redirect path skips results page | Remove `search_query` and redact `q` from `page_location` / `query_parameters` | Push on open and on submit (before redirect) with `term_length` and `result_type` |
| AC10 | `nav_nearest_store_view`, `_click` | Not testable | Card not built | Generic nav tag | Build card; push view once per menu open; push click with `store_id` |
| AC11 | `nav_location_permission` | Missing | none | Generic nav tag | Push in geolocation success and error callbacks (see spec for "dismissed") |

## 4. Best-practice review of the proposed schema

The event schema in the spreadsheet is a good base. It uses one `nav_` prefix for all header events, lowercase snake_case names, a few events with parameters (rather than a separate event for every link) and a rule to keep the search term out of analytics. This section suggests how to make it more reliable to report on: changes to the spreadsheet's events (4.1), extra events worth adding (4.2) and implementation rules (4.3).

### 4.1 Changes we recommend to the spreadsheet's events

The spreadsheet's events would work as written. These ten changes avoid problems in reporting later. For each one, the table says what to change, why, and what it costs to leave the spreadsheet as it is.

| # | Change | Why we recommend it | If kept as is |
|---|---|---|---|
| S1 | Use **`nav_mobile_menu_toggle`** everywhere (sheet says `nav_mobile_menu_click`) | The story (AC6) and the sheet disagree, and developers and GTM must use exactly one name; a mismatch means the event fires but no tag listens. "Toggle" also describes the action better: one event with `state = open / close`, not a "click". | Pick either name, but change the story or the sheet so both say the same thing before build. |
| S2 | Rename parameter **`device` to `nav_layout`** (`desktop` / `mobile`) | **1. It clashes with GA4's built-in device fields.** GA4 fills in Device category itself from the user agent. A custom `device` sits next to it in reports and in the BigQuery export, analysts mix the two up, and the two can disagree. **2. The value describes the layout, not the device.** The header picks its desktop or mobile menu by screen width: a narrow desktop window gets the mobile menu and a tablet in landscape gets the desktop menu. So "mobile" really means "the mobile menu was used", and `nav_layout` says exactly that. The `nav_` prefix also groups it with the other navigation parameters. | Acceptable if the spec defines `device` as "header layout rendered (breakpoint), not device type" and the GA4 custom dimension is named to match, for example "Nav layout". Use the same name on AB so the brands stay comparable. |
| S3 | Send **stable snake_case keys** for `label`, `menu`, `group`, `brand` (for example `cat_eye`, `schedule_exam`); optional `link_text` for the visible text | Visible text changes with copy edits, A/B tests and translation. The story already shows this: AC5 says "Schedule Exam" but the live button says "Book Exam". With text as the key, every copy change splits one row in reports into two and breaks saved filters, audiences and the centralizer's mappings. Keys from `data-nav-*` attributes stay the same when the words change. | Reports will need manual regrouping after every copy change, and AC5's expected value (`schedule_exam`) will not match what the page sends. |
| S4 | Add **`nav_search_suggestion_click`** | The live search box shows suggestions and a "View All Results" link (Adobe Live Search). Clicks there bypass the submit, so `nav_search_open` would be followed by nothing and search would look abandoned when it actually worked. | Search success is undercounted, and the redesign's search cannot be compared fairly with the baseline. |
| S5 | Add **`result_type`** to `nav_search_submit` | Keyword matches in `searchpages.json` (for example "aviator") redirect straight to a category page and never load the results page. Without `result_type` you cannot tell redirect searches from results-page searches. | Search-to-results reporting mixes two different journeys. |
| S6 | Add **`nav_mobile_group_toggle`** | The mobile level 2 screens (Shape, Type, Top Brands) are accordions. Knowing which groups people open is the main signal for how the mobile menu is used, and it sits between `nav_mobile_level_open` and a link click. | You see that people opened Glasses and then clicked a link, but not which groups they browsed or ignored. |
| S7 | Add **`nav_promo_bar_click`** | The top carousel ("Free Shipping ...", "30 Day Return Policy") is part of the header and links to pages, but the sheet doesn't cover it. Every header link needs an event so the baseline is complete. | Promo bar traffic shows up only as unexplained page views. |
| S8 | Rename the existing **`storeLocatorSubmit`** push to **`nav_store_search_submit`** | It already fires today, but under a name outside the `nav_` schema, so the single `^nav_` trigger in G2 would not pick it up. Keep the old push during the switch-over so current reports don't break. | It needs its own GTM trigger and stays outside the schema. |
| S9 | Add standard parameters **`nav_area`, `page_type`, `auth_state`** to every nav event | Lets every event be filtered by where it happened (header, mega-menu, mobile drawer), on which page type and by signed-in state without joins, which is how baselines are usually cut. | Possible, but each analysis needs extra joins with page_view data. |
| S10 | Use **`link_url`** (path plus query) instead of `destination` | Matches the name GA4 enhanced measurement already uses for link clicks, so one custom dimension covers both. Dropping the domain and tracking parameters keeps values short and avoids leaking IDs. | Works, but adds a second dimension that means the same thing. |

### 4.2 Other tags to add, compared with industry practice

These go beyond the spreadsheet. They're based on GA4's recommended events, which feed GA4's built-in reports, and on what retail sites usually measure in a header. They're listed by value; S11 and S12 are the ones we'd add to this story.

| # | Add | Why | Where |
|---|---|---|---|
| S11 | **`view_promotion` and `select_promotion`** for the mega-menu promo tiles and the top promo bar, with `promotion_id`, `promotion_name`, `creative_name`, `creative_slot` (for example `mega_menu_glasses`, `promo_bar_2`) | These are GA4's recommended ecommerce events, so promotion clicks, impressions and click-through rate appear in GA4's built-in promotion reports and flow to Google Ads. `nav_promo_click` alone has no impressions, so you can't compute click-through rate. Send `select_promotion` alongside `nav_promo_click` / `nav_promo_bar_click`, or instead of them. | Code (impression once per menu open / slide shown) + GTM (GA4 ecommerce tag) |
| S12 | **`view_cart`** when the cart icon opens the mini-cart drawer, with `items` and `value` | Recommended GA4 event; the cart icon is the main commerce entry in the header and today only a generic click is seen. | Code (`commerce-mini-cart` block) |
| S13 | **`login` and `sign_up`** (recommended events, with `method`) on success | Completes the AC8 funnel: account icon, then a successful sign-in. The current container only has form-submit and URL-based tags (`sign_in_attempt`, `create_account`). | Code or Commerce confirmation push |
| S14 | **Decision on GA4 site search** (`view_search_results` with `search_term`) | GA4's site-search reports need `search_term`. AC9 keeps the term out of nav events, which is right, but it means EGW has no search-term reporting at all. If Legal allows, send the term only on `view_search_results`, with a redaction step for emails and long numbers; otherwise accept that gap. | Decision first, then GTM |
| S15 | **User properties** `auth_state` and `preferred_store` | User-scoped values let every report be split by signed-in customers and home store without adding parameters to each event. | GTM (Google tag config settings) from the C2 page-context push |

### 4.3 Implementation rules

These rules apply to every header event, whichever schema changes are accepted.

| # | Rule | Why | Reference |
|---|---|---|---|
| R1 | **Keep the search term out of GA4 completely.** Beyond leaving it out of `nav_search_submit` (AC9), remove `q` from `page_location` and `query_parameters` on the results page. | Search boxes collect emails, phone numbers and names, and Google's terms don't allow personal data in GA4. Today the term still reaches GA4 through the results page URL (we saw `q=tortoise`). | [Google: avoid sending PII](https://support.google.com/analytics/answer/6366371), [GA4 data redaction](https://support.google.com/analytics/answer/13544947); action G6 |
| R2 | **Count "once" in the code.** AC1 (menu open) and AC10 (nearest store shown) say "once"; the component should remember it has already sent the event for that open. | GTM can't tell a real second open from a re-render, so a GTM-side rule would over- or under-count. | Story AC1, AC10 |
| R3 | **Reset parameters on every push.** Each push sets every nav parameter it doesn't use to `undefined`. | GTM merges pushes into one data model, so a `menu` from one click would otherwise appear on the next event. | [GTM data layer guide](https://developers.google.com/tag-platform/tag-manager/datalayer); `pushNav()` in the spec |
| R4 | **Register only the parameters you report on.** The header adds about 15 event-scoped parameters. | A standard GA4 property allows 50 event-scoped custom dimensions, shared with every other feature (scheduler, checkout), and an event can carry at most 25 parameters. | [GA4 custom dimension limits](https://support.google.com/analytics/answer/12229528), [event collection limits](https://support.google.com/analytics/answer/9267744) |
| R5 | **Let GTM handle consent.** The code always pushes the events; GTM sends them to GA4 only when OneTrust's analytics group is granted. Check whether any media goal still uses the Bing "Main Nav" event before retiring it. | One consent rule in one place, as the NV Data Layer Implementation Standard requires. | [Google consent mode](https://developers.google.com/tag-platform/security/concepts/consent-mode); NV standard, "Consent Mode Requirements" |

### 4.4 How far the proposal is from the original sheet

This report covers the spreadsheet's 16 header and mobile-navigation events. The spreadsheet's footer events are out of scope. All 16 names are kept except one rename, nothing is removed, and 4 events are added. The full list is on the **Deviation from Sheet** tab of the spreadsheet.

| Change | Count | Events |
|---|---|---|
| Unchanged apart from the common parameters | 6 | `nav_menu_open`, `nav_mobile_level_open`, `nav_mobile_back`, `nav_search_open`, `nav_nearest_store_click`, `nav_location_permission` |
| Event-specific parameters changed | 9 | `nav_logo_click`, `nav_primary_click`, `nav_menu_cta_click`, `nav_promo_click` (+ `link_url`); `nav_menu_link_click` (`destination` becomes `link_url`); `nav_brand_click` (`brand` becomes `product_brand`); `nav_utility_click` (adds `favorites`); `nav_search_submit` (+ `result_type`); `nav_nearest_store_view` (+ `store_id`) |
| Renamed | 1 | `nav_mobile_menu_click` becomes `nav_mobile_menu_toggle`, the name in story AC6 |
| Added | 4 | `nav_mobile_group_toggle`, `nav_search_suggestion_click`, `nav_store_search_submit`, `nav_promo_bar_click` |
| Removed | 0 | |

**Common parameters on every event:**
- `device` is replaced by `nav_layout`.
- `brand` and `page_type` are added, as the NV standard requires.
- `nav_area` and `auth_state` are added.

**Proposed but not yet in the spec:** S11 to S15 (section 4.2) would add `view_promotion`, `select_promotion`, `view_cart`, `login`, `sign_up` and user properties, once they are approved.

## 5. What needs to be done in Tag Management (GTM-MXQ3M2)

A review of the whole container (privacy, broken and duplicate tags) is in [../gtm-container-review](../gtm-container-review/README.md).

| # | Action | Detail |
|---|---|---|
| G1 | **Data layer variables** | DLV v2 for `menu`, `group`, `label`, `link_text`, `link_url`, `trigger`, `product_brand`, `source`, `state`, `from_label`, `icon`, `auth_state`, `term_length`, `result_type`, `store_id`, `result`, `nav_layout`, `nav_area`, `page_type`. |
| G2 | **One trigger** | Custom Event, regex `^nav_`, "use regex matching". |
| G3 | **One GA4 event tag** | Event name `{{Event}}`, parameters from G1, through a shared GA4 Event Settings variable. The container already uses this pattern for `insurance_` events (tag with event name `{{Event}}`), so this is consistent. |
| G4 | **GA4 admin** | Register the event-scoped custom dimensions from G1 (only the ones reported on), and mark none of the nav events as key events. |
| G5 | **Retire dead tags** | Pause, then delete after one release: `main_nav_click` + Bing Main Nav (dead selector); `find_a_store_click`, the `/store-locations` branch of `find_a_store`, + Bing Find a Store click (dead URL). Keep `find_a_store_submit` until `nav_store_search_submit` is live, then point it at the new event. |
| G6 | **Search privacy** | Remove the `search_query = {{Page Query}}` setting from `site_search`; redact `q` from `page_location` (GA4 config `page_location` override) and from `query_parameters` on `page_view`, or replace `query_parameters` with an allowlist (utm_*, gclid, msclkid). |
| G7 | **Fix page context** | `page_view.store_number` and every trigger on `{{DL - pageType}}` (`campaign_click`, `prodstory_click`, `plp_click`, part of `pdp_click`) read keys the EDS site no longer pushes. Either read them from the code push in C2, or add a variable that reads `adobeDataLayer` page context. |
| G8 | **Clean up listeners** | Version 382 installs 14 link-click and about 40 click listeners on every page, mostly tied to old markup. Remove the ones whose tags are retired. |
| G9 | **Data centralizer** | Add the centralizer tag (or sGTM client) to the same `^nav_` trigger so the backend gets identical events, as in the tag strategy plan. |
| G10 | **QA** | GTM Preview + GA4 DebugView using the test cases in [datalayer-spec.md](./datalayer-spec.md); publish only after every AC passes on desktop and mobile. |
| G11 | **Baseline now (optional quick win, temporary under the NV standard; see 9.1)** | Add AB's generic `link_click` (`click_text`, `click_url`) plus a `link_area` variable to EGW so a pre-redesign baseline starts collecting before the code work ships (see section 7). Build steps: [gtm-setup-guide.md](./gtm-setup-guide.md), Part B. |

## 6. What needs to be done in code (EDS header blocks on Adobe Commerce)

The header is rendered by EDS blocks in the storefront repository (`blocks/header/header.js`, `blocks/navigation/navigation.js`, `blocks/header-search/header-search.js`, `blocks/header-myaccount`, `blocks/header-favorite-icon`, `blocks/commerce-mini-cart`), not by Magento PHP templates. That is where the pushes go. The Magento back end only needs to supply the signed-in state and store data that the front end already reads.

| # | Action | Detail |
|---|---|---|
| C1 | **Shared helper** | Add `scripts/analytics.js` with `pushNav(event, params)`, which adds `brand` and `page_type` (required by the NV Data Layer Implementation Standard), `nav_layout`, `nav_area` and `auth_state`, and resets the previous nav keys. Code in the spec. |
| C2 | **Page context before GTM** | In `scripts.js`, push `brand`, `page_type`, `auth_state` and `store_id` before the GTM snippet runs, so `page_view` and G7 get values. |
| C3 | **Desktop menu** (`navigation.js`) | `nav_menu_open` on open (once per open, with trigger); `nav_menu_link_click` for column links; `nav_menu_cta_click` for "Shop all ..."; `nav_promo_click` for the promo tile; `nav_brand_click` for brand items. Add `data-nav-menu`, `data-nav-group`, `data-nav-label` attributes from the authored content so keys are stable. |
| C4 | **Primary links** (`header.js`) | `nav_primary_click` for Book Exam and any top-level item that navigates without a menu. |
| C5 | **Mobile drawer** (`header.js` / `navigation.js`) | `nav_mobile_menu_toggle` open/close, `nav_mobile_level_open`, `nav_mobile_back`, `nav_mobile_group_toggle`. Change the hamburger from `<p>` to `<button aria-expanded aria-controls aria-label="Menu">` (also an accessibility fix). |
| C6 | **Utility icons** | `nav_utility_click` from Find a Store, Favorites, Account (`header-myaccount`) and Cart (`commerce-mini-cart`) with `icon` and `auth_state`. |
| C7 | **Search** (`header-search.js`) | `nav_search_open` on open; `nav_search_submit` with `term_length` and `result_type` **before** `searchRedirect()` navigates; `nav_search_suggestion_click` on suggestion and "View All Results" clicks. Never push the term. |
| C8 | **Store and location** (`header.js`) | Replace the bare `storeLocatorSubmit` push with `nav_store_search_submit` (keep both during the switch-over); push `nav_location_permission` from the geolocation callbacks. |
| C9 | **Nearest store card** | Build per Figma; push `nav_nearest_store_view` once per menu open (`state` = `card` or `prompt`), `nav_nearest_store_click` with `store_id`. |
| C10 | **Load GTM once** | `scripts.js` appends `gtm.js` directly and also injects the standard GTM snippet, so the page requests `gtm.js?id=GTM-MXQ3M2` twice. Keep only the standard snippet. |

## 7. Reference: what America's Best tracks today

America's Best runs the same EDS and Adobe Commerce header as Eyeglass World, so we tested it on 2026-12-09 with the same method to see whether there's existing header tracking to reuse.

| Site | GTM / GA4 | Header tracking today |
|---|---|---|
| **americasbest.com** | GTM-58BB9B v840 / G-T37KZ2G2LQ | Menu open, mobile drawer, search open: **nothing**. Every link click: generic **`link_click`** with `click_text` and `click_url`. AB's own `main_nav_click` and `find_a_store_click` are dead for the same reasons as EGW's (the selector and URL match 0 elements). |
| **eyeglassworld.com** | GTM-MXQ3M2 v382 / G-C2W8RN4B60 | Nothing (section 2), and no generic link tag. |

What this means:

1. **There is no working header schema to keep.** Neither site tracks menu opens, mobile drawer steps, search open, location permission or the nearest-store card, so those `nav_` events are new on both.
2. **Closest existing names for continuity:** `main_nav_click` (the dead tag on both sites) and AB's `link_click` with `click_text` / `click_url`.
3. **Quick win for the baseline the story asks for.** AB already collects a usable pre-redesign baseline through `link_click`; EGW collects nothing. Adding the same generic `link_click` tag to EGW now (G11), with a `link_area` variable that says whether the link was in the header, gives EGW a baseline before the `nav_` events go live. Retire it once the `nav_` events cover the same clicks.
4. **Recommendation stays the same:** use the `nav_` schema for the redesign, and record in the dictionary which old name each event replaces (`main_nav_click`, `link_click`), so reports can join old and new data.

## 8. Recommendations from the site's own JavaScript

We read the JavaScript the live site serves (`scripts/scripts.js`, `scripts/delayed.js`, `scripts/commerce.js`, `blocks/header/header.js`, `blocks/header-search/header-search.js`) on 2026-12-09. Each point below is tied to code we saw.

| # | What the code does today | Recommendation | Priority |
|---|---|---|---|
| J1 | **Precise location goes into the URL.** "Use Current Location" in `header.js` redirects to `/location/search/?inputStoreValue=<lat>,<lng>&latitude=<lat>&longitude=<lng>`; the store search box redirects with `?inputStoreValue=<typed text>&addressline=<typed text>`. On that page GA4 `page_view` sends the full URL (`page_location`) and `query_parameters`. Several ad pixels are already blocked on `/location/search` in GTM, but the GA4 tags are not. | Precise geolocation is "sensitive personal information" under several US state privacy laws. Redact `latitude`, `longitude`, `inputStoreValue` and `addressline` from `page_location` and `query_parameters` in GTM now (extends G6). Longer term, have the code pass coordinates in `sessionStorage` or round them before they reach the URL. | High |
| J2 | **Patient and appointment IDs in the Adobe data layer.** `delayed.js` `getBookingDetails()` reads `bookingDetails` from localStorage and adds `appointmentId`, `patientID` and `storeId` to `adobeDataLayer.shopperContext`, which the Adobe Commerce events collector (`commerce.adobedc.net`) reads. We did not inspect the outgoing collector payload (it only exists after a booking). | Have privacy / HIPAA review confirm whether `patientID` leaves the browser. If it does, remove it or replace it with a non-health identifier. | High (to verify) |
| J3 | **GTM is loaded twice.** `loadGTM()` in `scripts.js` appends `gtm.js?id=...` and then also injects the standard GTM snippet, which loads it again. | Keep only the standard snippet. | Medium |
| J4 | **GTM loads late.** `loadGTM()` runs in `loadDelayed()` (after the page is visible) and after OneTrust. Good for page speed, but GTM's own click listeners miss any click made before it loads, and very short visits may not send `page_view`. | Keep it delayed for performance, and rely on code pushes for the header events: `dataLayer` pushes made before GTM loads are queued and replayed when it loads, auto click listeners are not. If GA4 session counts look low against server logs, test moving `loadGTM()` to `loadLazy()` and compare Core Web Vitals. | Medium |
| J5 | **One codebase serves three brands.** `loadGTM()` maps the page's `brand` meta tag to `GTM-58BB9B` (America's Best), `GTM-MXQ3M2` (Eyeglass World) and `GTM-NMGRHQ8` (Military Optical). | Build the `nav_` events once in the shared header code and add `brand` from the existing `resolveBrand()`. AB and Military Optical then get the same events for free, so build their GTM containers from the same template (guide in [gtm-setup-guide.md](./gtm-setup-guide.md)). | High (saves work) |
| J6 | **Signed-in state already exists in code.** `delayed.js` sets `shopperContext.shopperId` to `logged-in` or `guest` from `getUserTokenCookie()`. | Reuse `getUserTokenCookie()` for `auth_state` in `pushNav()` and in the page-context push (C2), instead of building new logic. | Medium |
| J7 | **Two data layers.** Page type, store and shopper context go only to `adobeDataLayer` (for the Adobe collector); GTM's `dataLayer` gets none of it, which is why `page_view.store_number` is empty and `pageType` triggers are dead. | Push the same page context to `dataLayer` from the same values (C2), before `loadGTM()`. Keep `nav_` events in `dataLayer` only; don't mirror them into `adobeDataLayer` unless Adobe Experience Platform will use them. | High |
| J8 | **Consent is checked in two places.** `commerce.js` `getConsent()` maps OneTrust groups (1 essential, 2 experience, 3 functional, 4 targeting, 5 social) for the Adobe collector; GTM uses consent mode through OneTrust. | Don't gate `pushNav()` on consent in code: a `dataLayer` push sends nothing by itself, and GTM's consent checks decide what fires. Document the OneTrust group mapping once and use the same mapping in GTM. | Low |
| J9 | **`storeLocatorSubmit` is pushed after the redirect starts** (`window.location.href = ...` comes first) and carries no parameters. | Push first, then redirect, and send `nav_store_search_submit` with `method` (`text` / `geolocation`); the geolocation path pushes nothing today. | Medium |
| J10 | **Menus open on click and keyboard only.** `header.js` registers click (18) and keydown (18) listeners and no mouseenter / mouseover. | `trigger` values for `nav_menu_open` are `click` and `keyboard`; `hover` is removed from the spec. | Low |
| J11 | **Search waits on a network lookup before redirecting.** `searchRedirect()` fetches `/searchpages.json`, then redirects or falls back to `/catalogsearch/result/`. | Push `nav_search_submit` before the `await`, then set `result_type` from the lookup result, as in the spec example. | Medium |

## 9. Open points

These points come from checking the plan against the [NV Data Layer Implementation Standard](../../standards/data-layer-implementation-standard.pdf).

### 9.1 Exception to agree

- **G11 `link_click`** is a GTM link-click trigger (DOM based). Under the standard it is a temporary accommodation: use it only as a pre-redesign baseline and remove it once the `nav_` events ship.

### 9.2 Things to confirm

- **Scheduler names.** The live AB and EGW scheduler apps push `schedulerPageChange` with a `stateName` (checked 2026-12-08), not the standard's `scheduler_start` ... `scheduler_complete`. That is a gap outside this header story.
- **Ecommerce event source.** The standard says Adobe Commerce pushes ecommerce events through a GTM module's observers. The EGW storefront pages are rendered by Edge Delivery Services with Commerce drop-ins, and the live page shows Adobe's own `adobeDataLayer`. Confirm which code pushes `view_item` and `add_to_cart` to the GTM `dataLayer` on the EDS storefront. We did not test the ecommerce events in this audit.
- **Change management.** Add the standard's post-deployment steps to the rollout of these events: notify Adswerve (analytics monitoring) and Infinite Roar (Meta CAPI), then check DebugView, Realtime, Consent Mode and the funnels.
