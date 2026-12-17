# America's Best: CJ Universal Tag implementation guide (story 111880)

Build guide for the approach recommended in [live-audit-report.md](./live-audit-report.md#5-recommended-approach-for-ab): an edge-set `cje` cookie plus CJ's Universal Tag in GTM-58BB9B. IDs come from CJ's AB integration PDF (v4.3, 24 Nov 2026).

| Constant | Value |
|---|---|
| Enterprise ID | `1603199` |
| Action Tracker ID (Website Purchase) | `524832` |
| Tag ID (tag.js path) | `1459550040418` |
| Tag URL | `https://www.mczbf.com/tags/1459550040418/tag.js` |
| Cookie | `cje`, 13 months, `Domain=.americasbest.com`, `Secure`, not `HttpOnly` |

Items marked **TBC** depend on the open questions in the report (section 9).

## 0. Two ways to build the tags in GTM

CJ's own GTM guide ([CJ Docs: Google Tag Manager implementation](https://docs.cj.com/docs/google-tag-manager-implementation)) uses a **Community Template Gallery tag, "CJ Affiliate - Universal Tag"**:

| CJ's GTM method | Setting |
|---|---|
| Tag #1 "CJ Universal Tag Container" (Custom HTML) | Loads `https://www.mczbf.com/tags/1459550040418/tag.js`. **No trigger**; it runs through tag sequencing. |
| Tag #2 Site Page Tag (template, Data Type = Page Data) | Company ID `1603199`, Page Type = `{{CJ - Page Type}}`; Additional Tag Settings > Cross Journey Tracking = `{{CJ - Referring Channel}}` (only if CCJ is approved); Tag Sequencing: fire Tag #1 after this tag; trigger all pages, exception = the conversion trigger. |
| Tag #3 Conversion Tag (template, Data Type = Order Data) | Company ID, Action Tracker ID `524832`, Currency, Order ID, Coupon (empty string if none, not omitted), Whole Order Discount; Advanced > "I would like to track item level data", Product Array = `{{CJ - Items}}` with keys `itemId`, `unitPrice`, `quantity`, `discount`; Tag Sequencing as above; trigger on the confirmation page, **DOM Ready**. |

**Recommended: use CJ's template.** It is the method agreed with CJ on the 24 Nov call, Geoff can troubleshoot it, and GTM's template permissions limit what the code can do. The variables in section 2 are the same for both methods. The Custom HTML tags in section 4 are the fallback if the template is blocked by GTM policy or lacks a field we need (check how the template reads the `cje` cookie for `cjeventOrder` when you add it).

## 1. Cookie: Cloudflare Worker on `www.americasbest.com/*`

Route: `www.americasbest.com/*` (covers EDS and Magento). The Worker passes the request through unchanged and only adds a `Set-Cookie` when the URL has `cjevent`.

```js
// cj-cookie worker
const MAX_AGE = 60 * 60 * 24 * 395;            // 13 months, as in CJ's guide
const VALID = /^[A-Za-z0-9_-]{1,64}$/;         // blocks header injection
const RESPECT_OPT_OUT = true;                  // TBC with Legal (report R9)

export default {
  async fetch(request) {
    const url = new URL(request.url);
    let cjevent = null;
    for (const [k, v] of url.searchParams) {
      if (k.toLowerCase() === 'cjevent') { cjevent = v; break; }   // case-insensitive, like CJ's PHP
    }
    const response = await fetch(request);
    if (!cjevent || !VALID.test(cjevent)) return response;

    if (RESPECT_OPT_OUT) {
      const cookies = request.headers.get('Cookie') || '';
      const ot = decodeURIComponent((cookies.match(/(?:^|;\s*)OptanonConsent=([^;]*)/) || [])[1] || '');
      const groups = (ot.match(/groups=([^&]*)/) || [])[1] || '';
      const optedOut = /(^|,)4:0(,|$)/.test(groups) || /(^|,)SSPD_BG:0(,|$)/.test(groups)
        || request.headers.get('Sec-GPC') === '1';
      if (optedOut) return response;
    }

    const res = new Response(response.body, response);   // make headers mutable
    res.headers.append('Set-Cookie',
      `cje=${cjevent}; Domain=.americasbest.com; Path=/; Max-Age=${MAX_AGE}; Secure; SameSite=Lax`);
    return res;
  },
};
```

Notes:
- `SameSite=Lax` is enough: the cookie is set on a top-level navigation and only read first-party. CJ asks for `None` only if the cookie is needed cross-site.
- Don't let Cloudflare cache a response that carries `Set-Cookie`. The Worker runs in front of the cache, so the page itself stays cached.
- **Cache key:** add a Cache Rule that ignores `cjevent` and `cjdata` (and ideally `utm_*`, `gclid`, `fbclid`, `msclkid`) in the query string for HTML. Today every affiliate click is a cache miss.
- Staging: same Worker on the staging hostname with `Domain=` set to the staging parent domain.

Fallback only if a Worker is not possible: a Magento plugin on `/checkout/*` plus a GTM Custom HTML tag that writes `cje` with `document.cookie` on EDS pages. It does not meet CJ's server-side requirement (Safari caps it at 7 days). Record that as an accepted limitation.

## 2. GTM variables (GTM-58BB9B)

| Name | Type | Setting |
|---|---|---|
| `CJ - Enterprise ID` | Constant | `1603199` |
| `CJ - Action Tracker ID` | Constant | `524832` |
| `CJ - Tag URL` | Constant | `https://www.mczbf.com/tags/1459550040418/tag.js` |
| `Cookie - cje` | 1st-Party Cookie | `cje`, URI-decode on |
| `CJ - Page Type` | Custom JavaScript | below |
| `CJ - Referring Channel` | Custom JavaScript | below (only if Cross Channel Journey is in scope) |
| `DLV - purchase.actionField` | Data Layer Variable v2 | `ecommerce.purchase.actionField` |
| `DLV - purchase.id` | Data Layer Variable v2 | `ecommerce.purchase.actionField.id` |
| `DLV - purchase.currencyCode` | Data Layer Variable v2 | `ecommerce.purchase.actionField.currencyCode` |
| `DLV - purchase.coupon` | Data Layer Variable v2 | `ecommerce.purchase.actionField.coupon` |
| `DLV - purchase.products` | Data Layer Variable v2 | `ecommerce.purchase.products` |
| `CJ - Order Amount` | Custom JavaScript | below (**TBC** which field) |
| `CJ - Order Discount` | Custom JavaScript | below (**TBC** level) |
| `CJ - Items` | Custom JavaScript | below |

GTM-58BB9B already has data layer variables for `actionField.id`, `.coupon` and `.currencyCode`; reuse them and keep the names consistent in the tags below.

### `CJ - Page Type`

Path rules first, because AB's `adobeDataLayer` reports the home page as `CMS` and the store locator has no page type (evidence C10).

```js
function () {
  var p = {{Page Path}};
  if (p === '/' || p === '') return 'homepage';
  if (/^\/checkout\/onepage\/success/.test(p)) return 'conversionConfirmation';
  if (/^\/checkout\/cart/.test(p)) return 'cart';
  if (/^\/(location|locations|store-locator)\b/.test(p)) return 'storeLocator';
  if (/^\/(customer|account|sales\/order)\b/.test(p)) return 'accountCenter';
  if (/^\/customer\/account\/create/.test(p)) return 'accountSignup';
  if (/^\/(catalogsearch|search)\b/.test(p)) return 'searchResults';
  var t = '';
  try { t = (window.adobeDataLayer.getState().pageContext || {}).pageType || ''; } catch (e) {}
  t = String(t).toLowerCase();
  if (t === 'category') return 'category';
  if (t === 'product') return 'productDetail';
  if (t === 'cart') return 'cart';
  return 'information'; // content and scheduler pages; CJ Docs accept all page types in every vertical (confirm with Geoff, report Q8)
}
```

### `CJ - Referring Channel`

Only needed on the first page of a visit; CJ ignores it later.

```js
function () {
  var q = {{Page URL}}, r = document.referrer || '';
  var medium = ((q.match(/[?&]utm_medium=([^&#]*)/i) || [])[1] || '').toLowerCase();
  if (/[?&]cjevent=/i.test(q) || medium === 'affiliate') return 'Affiliate';
  if (/[?&](gclid|gbraid|wbraid|msclkid)=/i.test(q) || /^(cpc|ppc|paid_?search)$/.test(medium)) return 'Search';
  if (medium === 'email' || /[?&]bt_ee=/i.test(q)) return 'Email';
  if (/^(display|banner|cpm|programmatic)$/.test(medium)) return 'Display';
  if (/social/.test(medium) || /[?&](fbclid|ttclid|ScCid)=/i.test(q)
      || /(facebook|instagram|tiktok|pinterest|snapchat|twitter|x\.com|linkedin|youtube)\./i.test(r)) return 'Social';
  if (/(google|bing|yahoo|duckduckgo)\./i.test(r)) return 'Search';
  if (r && r.indexOf(location.hostname) === -1) return 'Affiliate'; // TBC: or a referral bucket CJ accepts
  return 'Direct_Navigation';
}
```

### `CJ - Order Amount` (TBC)

CJ `amount` = goods total **after discounts, without tax and shipping**.

```js
function () {
  var a = {{DLV - purchase.actionField}} || {};
  var base = a.productsTotal != null ? a.productsTotal
           : (parseFloat(a.revenue || 0) - parseFloat(a.tax || 0) - parseFloat(a.shipping || 0));
  var n = parseFloat(String(base).replace(/[^0-9.\-]/g, ''));
  return isNaN(n) ? undefined : n.toFixed(2);
}
```

### `CJ - Order Discount` (TBC)

Send the order-level discount only for discounts Magento does not split across items; otherwise `0` (report R5).

```js
function () {
  var a = {{DLV - purchase.actionField}} || {};
  var items = {{DLV - purchase.products}} || [];
  var itemLevel = items.some ? items.some(function (i) { return parseFloat(i.discount || 0) > 0; }) : false;
  if (itemLevel) return '0';
  var d = Math.abs(parseFloat(String(a.discount || 0).replace(/[^0-9.\-]/g, '')) || 0);
  return d.toFixed(2);
}
```

### `CJ - Items`

```js
function () {
  var p = {{DLV - purchase.products}} || [];
  var out = [];
  for (var i = 0; i < p.length && out.length < 100; i++) {
    var it = p[i] || {};
    var sku = String(it.sku || it.id || '').replace(/[^A-Za-z0-9_-]/g, '_').slice(0, 100);
    if (!sku) continue;
    out.push({
      itemId: sku,
      unitPrice: (parseFloat(String(it.price).replace(/[^0-9.\-]/g, '')) || 0).toFixed(2),
      quantity: String(parseInt(it.quantity || it.qty || 1, 10)),
      discount: (Math.abs(parseFloat(it.discount || 0)) || 0).toFixed(2)
    });
  }
  return out;
}
```

Check on staging which field holds the SKU (`sku` or `id`) and whether `price` is before or after the item discount. If `price` is already discounted, set item `discount` to `0`.

## 3. Triggers

| Name | Type | Fires on |
|---|---|---|
| `CJ - All Pages except Order Success` | Page View (Window Loaded or DOM Ready) | Page Path does not match RegEx `^/checkout/onepage/success` |
| `CJ - Purchase on Order Success` | Custom Event `purchase` | Page Path matches RegEx `^/checkout/onepage/success` |

Every NV trigger should use a data layer event (standard). The page-view trigger is a GTM built-in event; once pages push a standard `page_view`/`page_context` event with `page_type`, switch to it.

## 4. Tags

Both tags: **Consent settings > Require additional consent**: `ad_storage` (TBC with Legal, report R9; if OneTrust group IDs are used instead, block on group 4 off and `SSPD_BG` off). Tag firing: **Once per page**.

### `CJ - Site Page Tag` (Custom HTML)

```html
<script>
  window.cj = window.cj || {};
  window.cj.sitePage = {
    enterpriseId: {{CJ - Enterprise ID}},
    pageType: {{CJ - Page Type}},
    referringChannel: {{CJ - Referring Channel}}
  };
  (function (a, b, c, d) {
    a = {{CJ - Tag URL}};
    b = document; c = 'script'; d = b.createElement(c); d.src = a;
    d.type = 'text/java' + c; d.async = true; d.id = 'cjapitag';
    a = b.getElementsByTagName(c)[0]; a.parentNode.insertBefore(d, a);
  })();
</script>
```

No `userId` or `emailHash` (report R8). Drop `referringChannel` if Cross Channel Journey is out of scope.

### `CJ - Conversion Tag` (Custom HTML)

```html
<script>
  (function () {
    var orderId = String({{DLV - purchase.id}} || '').replace(/[^A-Za-z0-9_-]/g, '');
    if (!orderId) return;
    var key = 'cj_sent_' + orderId;
    try { if (sessionStorage.getItem(key)) return; sessionStorage.setItem(key, '1'); } catch (e) {}

    window.cj = window.cj || {};
    window.cj.order = {
      enterpriseId: {{CJ - Enterprise ID}},
      pageType: 'conversionConfirmation',
      orderId: orderId,
      actionTrackerId: {{CJ - Action Tracker ID}},
      currency: {{DLV - purchase.currencyCode}} || 'USD',
      amount: {{CJ - Order Amount}},
      discount: {{CJ - Order Discount}},
      coupon: {{DLV - purchase.coupon}} || '',
      cjeventOrder: {{Cookie - cje}} || '',
      items: {{CJ - Items}}
    };
    var b = document, c = 'script', d = b.createElement(c);
    d.src = {{CJ - Tag URL}}; d.type = 'text/java' + c; d.async = true; d.id = 'cjapitag';
    var a = b.getElementsByTagName(c)[0]; a.parentNode.insertBefore(d, a);
  })();
</script>
```

GTM writes variables into Custom HTML as JavaScript values (strings are quoted for you), so no quotes go around `{{...}}` here.

The conversion tag fires for every order (AC6); CJ attributes only orders whose `cjeventOrder` matches a click.

## 5. GA4 and other tags

- GA4 web stream G-T37KZ2G2LQ: Admin > Data streams > Redact data > add query parameters `cjevent`, `cjdata` (report 5.4).
- Leave the existing purchase tags unchanged (AC8).

## 6. Publishing checklist

1. Build in a separate GTM workspace named for 111880, and agree it with Joe (GTM owner) because other GTM changes are planned.
2. GTM Preview on staging with a CJ test link: site tag on EDS and Magento pages, conversion tag once on success, nothing on the success page from the site tag.
3. Record test orders (id, amount, discount, items) for Geoff.
4. Publish with version name `CJ Universal Tag (111880)` and a description listing the 2 tags, 2 triggers and new variables.
5. After release: notify Adswerve and Infinite Roar (NV standard), update the tag inventory and OneTrust cookie list (`cje`, CJ domains).

## 7. Phase 2 (separate stories)

- **Concurrent tracking:** a Magento observer on order placement copies the `cje` cookie onto the quote/order (custom attribute, for example `cj_event`). The order then carries its own attribution, which lets the backend send CJ's S2S postback or API call, drives cancellations and restatements by `orderId`, and can feed the NV data centralizer.
- **Discount Contacts:** the same GTM pattern works in GTM-WVS9RP with Enterprise `1603200`, Action `524833`, Tag `1459572858803`. CJ's Magento plugin is the other option; the email notes it supports fewer additional parameters.
- **EGW:** wait for a CID.
