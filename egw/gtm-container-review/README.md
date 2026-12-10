# EGW GTM container review (GTM-MXQ3M2)

This review covers the export of the default workspace, made 2026-12-09 21:46, which you shared on 2026-12-10. It is checked against the [NV Data Layer Implementation Standard](../../standards/data-layer-implementation-standard.pdf) and the [header audit](../header-navigation-analytics/live-audit-report.md).

The export is a workspace, so it can contain changes that aren't published yet. Findings marked **(live)** were also confirmed on www.eyeglassworld.com during the header audit. The rest come from reading the export. Every tag is listed in [tag-inventory.md](./tag-inventory.md).

## 1. Summary

| | Count |
|---|---|
| Tags | 118: 53 GA4 events, 22 Microsoft UET, 18 custom HTML, 7 Floodlight, 5 Meta, 4 Google Ads, 4 Pinterest, 2 Google tags, 1 each of TikTok, Clarity and conversion linker |
| Paused tags | 0 |
| Tags with no firing trigger (never fire) | 2 |
| Triggers | 134, of which **30 are unused** |
| Variables | 183, of which **44 are unused** |
| Tags fired by a data layer event (meets the NV standard) | 38 of 118 |
| Tags fired by clicks, CSS selectors, page text or URL patterns | 74 of 118 |
| GA4 tags still sending the Universal Analytics `ua_category` parameter | 42 |

Main points:

1. **Privacy risk on the exam booking confirmation.** Appointment details go to ad platforms: exam type, whether the patient had an exam before, the insurance answer and days to the appointment go to CM360. The booker's email goes to Google Ads and Pinterest. The site's own email variable also goes to Microsoft on every page. This needs privacy and legal review first (section 2).
2. **Broken tracking.** `site_search` never sends the search term, because it reads the wrong URL parameter **(live)**. Every trigger that uses `Page Type` is dead, because the site no longer pushes `pageType` **(live)**. The main navigation and Find a Store tags are dead **(live)** (section 3).
3. **Duplicate counting.** `add_to_cart` is sent to GA4 twice and to Microsoft twice. Checkout pages send two `page_view` events. Meta gets two exam-booked conversions. Find a Store sends three GA4 events for one action (section 4).
4. **Mostly DOM based.** Most tags depend on page markup, and much of that markup comes from the old site. The EDS rebuild has already broken several of them (section 5).
5. **Microsoft UET ignores consent.** All 22 UET event tags are set to "no additional consent". Unlike Google's tags, UET has no built-in Consent Mode check unless UET consent mode is set up. None of the tags sets it (section 2).

## 2. Privacy and consent (highest priority)

These are risks to raise with privacy and legal, not legal conclusions. An eye-exam booking ties a person to a health service. Regulators (HHS OCR for HIPAA-covered entities, the FTC, state health-privacy laws such as Washington's My Health My Data Act) have acted against sending this kind of data to ad platforms.

| # | Finding | Where | Recommendation |
|---|---|---|---|
| P1 | **Appointment and health details go to CM360.** On exam confirmation, Floodlight custom variables send: u3 exam type (eyeglasses / contact lenses), u4 days to appointment, u5 weekday, u6 "had an exam before" (new or existing patient) and u7 the insurance answer (read from the insurance radio button). | `IR - CM360 - Scheduled Exam Conversion Action`; variables `Appointment Confirmation - Exam Type`, `HadExam Cookie`, `Appointment Confirmation - Insurance`; tags `cHTML - CookieExamType` and `Cookie form variable keeper` save the answers in sessionStorage | Remove u3, u6 and u7 now; review u4 and u5. Keep only a count conversion. |
| P2 | **Email sent with exam conversions.** Google Ads enhanced conversions and Pinterest `em` send the booker's email on exam confirmation. | `Ad - Google - Schedule Exam Conversion Action - MCC`; `Ad - Pinterest - Scheduled Exam Confirmation` | Privacy review. If kept, send only hashed values and only with ad consent. Pinterest also labels this conversion `lead_type = Newsletter`, which is wrong. |
| P3 | **Email to Microsoft on every page.** `Bing Ads - Enhanced Conversions Script` pushes `{{emailAddressDataLayerVariable}}` to UET on the All Pages trigger. | Custom HTML | Send it only on the conversion, only with consent, and confirm UET hashes it. |
| P4 | **Appointment reference number in GA4 and Google Ads.** `exam_reference_number` goes to GA4, and `referenceNumber` is the Google Ads order ID. | Scheduler GA4 tags; Google Ads MCC tag | Confirm the reference can't identify a patient. If it can, hash it or drop it. |
| P5 | **Location and search text in GA4 (live).** `page_view` sends `query_parameters = {{url query}}`, which includes the store-search address or ZIP and the exact `latitude` and `longitude` from "Use Current Location". See J1 in the header audit. | `PV - All Pages (GA4)` | Remove those keys before sending. |
| P6 | **22 Microsoft UET event tags ignore consent.** They are set to "no additional consent" and don't set UET consent mode. The UET base tag requires `ad_storage`, but the event tags load UET themselves. | All `baut` tags | Set them to require `ad_storage`, or add UET consent mode (`uetq.push('consent','default',...)` from OneTrust). |
| P7 | **Consent not set** on 4 tags: Meta Exam Scheduled (IR), `scheduler_exam_review`, `Insurance` (`^insurance_` events) and `cHTML - CookieExamType`. | | Set them to require consent. The Insurance tag also sends `provider` and `error_message`: check that neither can contain personal data. |
| P8 | **Exam bookings go to six ad tags:** Google Ads, Meta (twice), Pinterest, CM360 and Movable Ink. Bing UET and TikTok load on all pages, scheduler pages included. | Tags on the `scheduler.examConfirmation` trigger | Have privacy decide which platforms may get an exam-booked conversion at all. Many health brands now send these server-side only, with no health details. |

## 3. Broken or dead tracking

| # | Finding | Fix |
|---|---|---|
| B1 | **`site_search` never sends the search term (live).** `searchQuery` reads the URL parameter `text`, but the site uses `q` (`/catalogsearch/result/?q=`). | Point it at the search box's own data layer event. Per the header audit, push `nav_search_submit` with `term_length`, not the raw term. |
| B2 | **`Page Type` is dead (live).** The variable reads `pageType` from the data layer, but EDS doesn't push it (it only exists in `adobeDataLayer`). 13 triggers need it, covering all PDP clicks, PLP favorites, the home campaign and prodstory, Movable Ink on PDP/PLP, and two content tags. | Push the page context (C2 / J7 in the header audit), then rebuild these triggers on it. |
| B3 | **Main nav and Find a Store CTA are dead (live).** The selector `li.yCmsComponent.nav__link--secondary a` and links containing `/store-locations` no longer match anything. Affected: GA4 `main_nav_click`, UET Main Nav, GA4 `find_a_store_click` and UET Find a Store CTA. | Replace them with the `nav_` events. |
| B4 | **Markup from the old site.** Triggers and tags expect URLs and markup from the old site, such as `/store-list/`, `/p/[0-9]+`, `/checkout/onepage/success/`, `/lens-wizard`, jQuery `$`, `#homePrimaryBanner`, `a#egw-campaign` and `div.c-footer__link-lists`. Some of these may no longer exist on the EDS pages. | Test each in GTM Preview on the live site. Retire what doesn't fire. Move the rest to data layer events. |
| B5 | **`scheduler_pageviews` only fires on the exit popup.** Its triggers need `stateName = scheduler.exitPopup` and a hostname containing `sap`, so it can't fire as a page view. The conversion linker also uses this trigger. | Fire it on every `schedulerPageChange`, or retire it if `page_view` covers the steps. |
| B6 | **Two tags have no trigger and never fire:** `Content - Hurricane Banner` and `PV - Browsing Behavior`. | Delete them, or keep them in a paused "archive" folder. |
| B7 | **The EGW domain regex** `eyeglassworld.com\|eyedoctorexams.com\|nationalvision.com` sends EGW pixels on nationalvision.com, and its dots aren't escaped. | Use the exact hostnames. |

## 4. Duplicates

| # | Duplicate | Fix |
|---|---|---|
| D1 | **GA4 `add_to_cart` twice:** `Ecom - Add to Cart (GA4)`, with items and value, and `Event - Checkout - Add to Cart (GA4)`, without, both on `addToCart`. `Event - PDP - Clicks (GA4)` also fires on `addToCart`. | Keep only the Ecom tag. Remove `addToCart` from the PDP clicks tag. |
| D2 | **UET add to cart twice:** `Ad - Bing - Add To Cart` and `Event - Checkout - Add to Cart(Microsoft UET)`. | Keep one. |
| D3 | **Two `page_view` events on checkout:** `PV - All Pages (GA4)` and `PV - Checkout - Pageviews (GA4)` both send `page_view` on `/checkout`. The Google tag has `send_page_view = false`, so the second one is the extra. | Delete the checkout `page_view` tag. Put `clean_page_path` on the main page view (it's already there). |
| D4 | **Meta exam booked twice:** `Ad - FB Pixel - Exam Scheduled - IR` (CompleteRegistration) and `Ad - FB Pixel - Exam Scheduled (Rise)` (custom HTML `trackCustom 'Appointments Booked'`), on the same trigger. | Agree one conversion with the agencies (Infinite Roar handles Meta CAPI under the NV standard). |
| D5 | **Find a Store sends three GA4 events:** `find_a_store` fires on the same triggers as `find_a_store_click` and `find_a_store_submit`. | Keep one event with a `method` parameter. This becomes `nav_store_search_submit` in the header spec. |
| D6 | **"Pageview" events next to `page_view`:** `checkout_pageviews`, `lenswizard_pageviews`, `store_pageviews` and `scheduler_pageviews` repeat `page_view` with a category. | Use `page_view` plus `page_type`. Build funnels in GA4 from the path. |
| D7 | **Pinterest `event_id` is hard-coded** to `eventId0001`. With a server-side (CAPI) setup, every conversion is deduplicated against that one ID. | Use a unique ID per event, or remove it. |

## 5. Gaps against the NV Data Layer Implementation Standard

| Standard | Container today | Action |
|---|---|---|
| Interactions reach GTM through `dataLayer` pushes; DOM scraping only as temporary legacy | 38 of 118 tags use data layer events; 74 use clicks, selectors, text or URLs | Replace the click tags area by area (header first, via PR 1), then checkout, PDP and store pages. |
| Every GTM trigger references a data layer event | 20 of 134 triggers are custom events | Same. |
| snake_case event names | GA4 events are snake_case ✓. Data layer events are camelCase (`addToCart`, `productDetail`, `schedulerPageChange`, `storeLocatorSubmit`). | Move to GA4 names in the data layer (`add_to_cart`, `view_item`) and the `scheduler_*` names. |
| `brand` and `page_type` on every event | Neither is sent | Add them as Google tag config parameters from the page-context push, so every GA4 event gets them. |
| No consent logic in code; consent in GTM | GTM side partly done (P6, P7). Custom HTML tags set their own sessionStorage and cookies (`gclid` cookie, exam answers). | Fix the consent settings. The custom `gclid` cookie duplicates the conversion linker: remove it, or require `ad_storage`. |
| Same structure across brands | EGW-specific triggers and names; UA-style `ua_category` on 42 GA4 tags | Drop `ua_category` (GA4 reports don't need it) and build one template for AB, EGW and Military Optical. |

## 6. Hygiene

- **Unused:** 30 triggers and 44 variables. That includes a `PV - DEV`, `PV - QAS`, `PV - STG` and `PV - UAT Domain` set that nothing uses, and old Spark, Amobee and Umbraco variables. Delete them after a version snapshot. The lists are in section 8.
- **Site content in GTM:** 7 of the 8 `Content -` tags change the page (hide buttons, add banners, rewrite text, CSS). Move them into EDS blocks. GTM loads late, so they flicker, and they break silently when the markup changes.
- **Loaded through GTM but belong in the page:** `Speed - DNS Prefetch` (preconnect hints added after load do nothing) and `Optimizely` (testing loaded late causes flicker; it belongs in the page head).
- **Folders:** 16 folders, many by old category, plus `GA4 (Requires Code Change)`. Re-file into: Config, GA4 - Ecommerce, GA4 - Scheduler, GA4 - Site (nav, search, store), Media - Google, Media - Microsoft, Media - Meta/Pinterest/TikTok, Content (to retire), Archive.
- **Naming:** use one pattern, such as `GA4 - Event - <event>`, `Media - <platform> - <event>` and `CE - <event>`. Today it mixes `Event -`, `Ecom -`, `Ad -`, `IR -` and `PV -`.
- **Measurement ID:** `measurementIDlookupTable` sends only `www.eyeglassworld.com` to the live property `G-C2W8RN4B60`. Every other host goes to `G-5ZJMQ7S6PZ`, so `eyedoctorexams.com` traffic also lands in the test property. Confirm that's intended.

## 7. Suggested order of work

1. **This week (privacy):** P1, P3, P5, P6 and P7 in GTM. Take P2, P4 and P8 to privacy and legal.
2. **Quick fixes:** B1 (one-variable change), D1, D2, D3, D5 and D7, then B6 and B7.
3. **With PR 1 (header):** retire the B3 tags, add the page-context push (fixes B2), and move `brand` and `page_type` onto the Google tag.
4. **Clean-up release:** delete unused triggers and variables, drop `ua_category`, retire or move the content tags, and re-file folders.
5. **Next code stories:** move checkout, PDP, PLP and store-page tracking to data layer events under the standard.

Notify Adswerve and Infinite Roar before each publish, per the standard's change-management steps.

## 8. Unused items

**Triggers (30):** PV - Non-EGW Domain; Click - Header - Exam Button; Form Submit - Store Page - FaS Textfield; Clicks - Store Page - Spanish Version; PV - Scheduler - Exam Confirmation; PV - Scheduler Pages; PV - Content - Offers Page; Click - FaS - Header - Exam CTA; Click - FaS - Header - FaS CTA - Mobile; Form Submit - FaS - Header Input - Desktop; Form Submit - FaS - InContent; PV - Homepage; PV - Scheduler - dataLayer Event - AboutYou; PV - PPC - All Pages; PV - UAT Domain; PV - STG; PV - QAS; PV - DEV; PV - Scheduler - Confirmation Page - Backup Tag; PV - Checkout - Shipping Pageviews; Click - Checkout - In-Store Pickup Option; PV - Account Pages; PV - Cart; PV - History Change - All Pages; Event - Ecommerce - View Item; PV - AutoLoginAuthentication; View - PDP - DOM Ready; TG - Exam Schedule Start; All Page Views(MS Ads); PV - Cloudflare Test.

**Variables (44):** event; element target; history new url fragment; history old url fragment; history new state; history old state; history change source; gaDomain; AB Testing Group; Store Number - Scheduler URL; Store Number - Umbraco Field; Appt Ref Number - Scheduler URL; schedulerPageTitleDataLayerVar; schedulerURLDataLayerVar; subleasePopupOptions2; pdpVariantSKU; gaAnalyticsSettings; transactionTotal; transactionTotalCssSelector; transactionIdCssSelector; spanishPageLinkType; checkoutEventCleanPageTitle; storeNumberSchedulerLink; findAstoreCTAtype; accountCreateLocation; checkoutEventType; schedulerSignInType; loggedInStatusConfirmationURL; floodlightTagConversionType; locatorClickEventLabel; locatorElementsByClass; locatorElementsByClickElement; sparkStoreNumDataLayer; egwTwoPointOhStoreList; oneTrustActiveCookieVariable; numberOfExamsScheduledDataLayer; numberOfExamsFailedDataLayer; sparkAmobeePixelLookup; transactionID; Search Term; Onetrust Active Groups; ecommerceDataLayerProductsDetail; ecomDataLayerViewItem.Name; DLV - ecommerce.remove.product.

"Unused" means no tag, trigger or variable in the export refers to it. GTM's built-in variables that are switched on are not counted here.
