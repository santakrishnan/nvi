# Live checks, americasbest.com, 2026-12-15

Run in Claude's built-in browser (desktop Chromium, US). OneTrust state on the profile: `groups=1:1,3:1,SSPD_BG:1,4:1,2:1` (everything granted), so no tag was held back by consent. Test click IDs were made-up values (`0000aaaatest…`), not real CJ clicks.

## C1. Home page, all network hosts

GTM containers on page: `GTM-58BB9B` only. 50 hosts loaded, including googletagmanager.com, analytics.google.com, doubleclick (Floodlight 8419184, Google Ads 969239184 / 958430214), bat.bing.com, analytics.tiktok.com, tr.snapchat.com, connect.facebook.net, clarity.ms, fullstory, optimizely, cookielaw.org (OneTrust), forter, boomtrain, zetaglobal, rfihub, assets.adobedtm.com (Adobe Launch), commerce.adobedc.net.

CJ hosts (`mczbf.com`, `emjcd.com`, `sjwoe.com`, `cj.dotomi.com`, `*.cj.com`, `idsync.rlcdn.com`): **none**. `window.cj`: undefined. `#cjapitag`: absent. Cookies containing "cj": none.

## C2. Published GTM containers

Searched the published `gtm.js` for: `mczbf`, `emjcd`, `sjwoe`, `dotomi`, `cjevent`, `cjapitag`, `cje`, `cjdata`, `cj.order`, `sitePage`, `commission`, `junction`, `1603199`, `524832`, `1459550040418`, `1603200`, `1459572858803`, `7997549`.

| Container | Site | Live version | Matches |
|---|---|---|---|
| GTM-58BB9B | America's Best | 842 | 0 |
| GTM-MXQ3M2 | Eyeglass World | 385 | 0 |
| GTM-WVS9RP | Discount Contacts | 400 | 0 |
| GTM-PLG6L8 | nationalvision.com | 55 | 0 |

Note: paused tags and unpublished workspace changes are not in the published file.

## C3. Adobe Launch (AB)

`launch-3ebf5bd3c5e3.min.js` and rule files `RCd2aca1d2d8144c10803cd23cc03bffe0`, `RCdd1e93e577754b5784426ccee3f4de76`: 0 matches.

## C4. Site JavaScript (AB)

All 146 first-party and loaded scripts on the home page (EDS blocks, Commerce drop-ins, `delayed.js`, `launch.js`, `alloy.js`, `forter.js`, commerce events SDK/collector) fetched and searched: 0 CJ matches (some third-party pixels could not be fetched cross-origin; they are not CJ).

## C5. Landing on an EDS page with CJ parameters

URL: `/eyeglasses?cjevent=0000aaaatest0000claudeaudit0001&cjdata=TESTCJDATA&utm_source=cj`

- Redirects: 0. Parameters kept in the URL.
- `cje` cookie: not set. localStorage / sessionStorage keys with "cj": none.
- dataLayer events: `gtm.js`, `productImpression`, `gtm.dom`, `OneTrustLoaded`, `OptanonLoaded`, `OneTrustGroupsUpdated`, `gtm.load`. No push contains the click ID.
- GA4 hits (`page_view`, `all_pageviews`): `dl` = full URL including `cjevent` and `cjdata`.

## C6. Landing on a Magento page with CJ parameters

URL: `/checkout/cart/?cjevent=0000bbbbtest0000claudeaudit0002`

- `cje` cookie: not set. No CJ requests.
- The click ID appears in the page URL sent to: Google Ads remarketing (`url=`), Floodlight 8419184 (`~oref=`), Zeta (`PageUrl=`), rfihub (`qs=`, `rqs=`).

## C7. Page platforms and order confirmation

| Path | Platform | Notes |
|---|---|---|
| `/`, `/eyeglasses` | EDS (`scripts/aem.js`) | Cloudflare |
| `/checkout/cart/` | Magento Luma (RequireJS) | Cloudflare, GTM-58BB9B |
| `/checkout/onepage/success/` | Magento Luma | Without a fresh order, redirects to `/checkout/cart/` |
| `/checkout`, `/order-confirmation` | 404 | |

No `Content-Security-Policy` header or meta tag on any of these.

## C8. Purchase data in GTM-58BB9B

Data layer variables read by the container: `ecommerce.purchase.actionField.id`, `.revenue`, `.productsTotal`, `.discount`, `.coupon`, `.tax`, `.shipping`, `.currencyCode`, `.insurance_status`, `.insurance_lookup_attempted`, `ecommerce.purchase.products`, `LastOrderId`. Tags on the `purchase` event include GA4 `purchase`, Google Ads conversion, Floodlight (`ecom-0`, counting = transactions), Bing UET, TikTok `CompletePayment`, Snap `PURCHASE`. Page-path lookup maps `checkout/onepage/success` to `/checkout/onepage/success`.

## C9. Discount Contacts landing

`https://www.discountcontacts.com/?cjevent=0000cccctest0000claudeaudit0003`: GTM-WVS9RP only, no `cje` cookie, no CJ request, `window.cj` undefined.

## C10. Page type available for CJ `pageType`

`adobeDataLayer.getState().pageContext.pageType` (the GTM `dataLayer` has no page type):

| Path | `pageContext.pageType` |
|---|---|
| `/` | `CMS` (same as content pages, so the home page needs a path rule) |
| `/eye-exams` | `CMS` |
| `/eyeglasses` | `Category` |
| `/checkout/cart/` | `Cart` |
| `/location/search/` | none (no `pageContext`) |
