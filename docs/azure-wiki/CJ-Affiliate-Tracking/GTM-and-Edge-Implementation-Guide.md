[[_TOC_]]

Build steps for the design in [Implementation Design](./Implementation-Design.md): an edge-set `cje` cookie, CJ's community template in GTM, and order values supplied by the Magento CJ order mapper (`cj_purchase_ready`). Written for AB (GTM-58BB9B); DCL (GTM-WVS9RP) uses the same steps with its own IDs and cookie domain.

| Constant | AB | DCL |
|---|---|---|
| Enterprise / Company ID | `1603199` | `1603200` |
| Action Tracker ID (Website Purchase) | `524832` | `524833` |
| Tag ID | `1459550040418` | `1459572858803` |
| Tag URL | `https://www.mczbf.com/tags/1459550040418/tag.js` | `https://www.mczbf.com/tags/1459572858803/tag.js` |
| Cookie | `cje`, 13 months, `Domain=.americasbest.com`, `Secure`, not `HttpOnly` | same, `Domain=.discountcontacts.com` |

**One sender:** GTM is the only thing in the browser that sends to CJ. The Magento mapper only pushes values to `dataLayer`; it loads no CJ code. CJ's Magento plugin is not used.

Items marked **TBC** depend on the open decisions in [Implementation Design](./Implementation-Design.md) section 9.

## 0. Tags: CJ's community template (primary)

Per [CJ Docs: Google Tag Manager implementation](https://docs.cj.com/docs/google-tag-manager-implementation).

| Tag | Setting |
|---|---|
| **CJ Universal Tag Container** (Custom HTML) | CJ-supplied loader for `https://www.mczbf.com/tags/{{CJ Tag ID}}/tag.js` with `id='cjapitag'`. **No trigger**; it runs through tag sequencing. |
| **CJ Site Page Tag** (Community Template Gallery > "CJ Affiliate - Universal Tag", Data Type = Page Data) | Company ID `{{CJ Enterprise ID}}`; Page Type `{{CJ Page Type}}`; Order Subtotal `{{CJ Cart Subtotal}}` (cart only); Additional Tag Settings > Cross Journey Tracking = `{{CJ Referring Channel}}` (only if approved). Advanced > Tag Sequencing: fire CJ Universal Tag Container after this tag. Trigger `CJ - Site Pages`, exception `CJ - Order Confirmation`. |
| **CJ Conversion Tag** (same template, Data Type = Order Data) | Company ID, Action Tracker ID `{{CJ Action Tracker ID}}`, Currency `{{CJ Currency}}`, Order ID `{{CJ Order ID}}`, Coupon `{{CJ Coupon}}` (empty string if none, not omitted), Whole Order Discount `{{CJ Order Discount}}`; Advanced Tracking > "I would like to track item level data": Product Array `{{CJ Product Array}}`, keys `sku`, `unit_price`, `quantity`, `discount`. Tag Sequencing as above. Trigger `CJ - Order Confirmation`. Firing option: once per page. |

Check when the template is added: which field carries `cjeventOrder` (map `{{CJ Click ID}}` if the template exposes it; otherwise confirm with Geoff that the template reads the `cje` cookie itself), and how the order amount is set (template field, or computed by CJ from items).

Consent settings on both template tags: [Implementation Design](./Implementation-Design.md) section 6 (OneTrust group 4 and `SSPD_BG`, TBC with Legal).

## 1. Cookie: Cloudflare Worker on `www.americasbest.com/*`

Route: `www.americasbest.com/*` (covers EDS and Magento). The Worker passes the request through unchanged and only adds a `Set-Cookie` when the URL has `cjevent`.

```js
// cj-cookie worker
const MAX_AGE = 60 * 60 * 24 * 395;            // 13 months, as in CJ's guide
const VALID = /^[A-Za-z0-9_-]{1,64}$/;         // blocks header injection
const RESPECT_OPT_OUT = true;                  // TBC with Legal (design Appendix B, R9)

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

## 2. GTM variables

| Name | Type | Setting |
|---|---|---|
| `CJ Enterprise ID` | Constant | `1603199` |
| `CJ Action Tracker ID` | Constant | `524832` |
| `CJ Tag ID` | Constant | `1459550040418` |
| `CJ Click ID` | 1st-Party Cookie | `cje`, URI-decode on |
| `CJ Page Type` | Custom JavaScript | below |
| `CJ Referring Channel` | Custom JavaScript | below (only if Cross Channel Journey is approved) |
| `CJ Cart Subtotal` | Data Layer Variable v2 | Cart subtotal before discounts, tax and shipping, from the Magento/EDS cart data (**TBC** key; populate on cart pages only) |
| `CJ Order ID` | Data Layer Variable v2 | `cj.order_id` |
| `CJ Order Amount` | Data Layer Variable v2 | `cj.amount` |
| `CJ Currency` | Data Layer Variable v2 | `cj.currency`, default `USD` |
| `CJ Coupon` | Data Layer Variable v2 | `cj.coupon`, default empty string |
| `CJ Order Discount` | Data Layer Variable v2 | `cj.discount`, default `0` |
| `CJ Product Array` | Data Layer Variable v2 | `cj.items` |

The order values come from the Magento CJ order mapper's push ([Implementation Design](./Implementation-Design.md) section 4):

```js
dataLayer.push({ event: 'cj_purchase_ready', brand: 'americas_best', page_type: 'order_confirmation',
  cj: { order_id, currency, amount, discount, coupon, items: [{ sku, unit_price, quantity, discount }] } });
```

GTM does no maths on order values. The earlier plan to rebuild amount, discount and items in GTM from the legacy `ecommerce.purchase` push is dropped: that push has no merchandise subtotal or item discount, and `revenue` is the grand total.

### `CJ Page Type`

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
  return 'information'; // content and scheduler pages; CJ Docs accept all page types in every vertical (confirm with Geoff, design Q8)
}
```

### `CJ Referring Channel`

Only on the first page of a visit (use it with a trigger condition or a session-start check so later pages send blank). Only if Cross Channel Journey is approved ([Implementation Design](./Implementation-Design.md) section 7).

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
  if (r && r.indexOf(location.hostname) === -1) return ''; // unknown external referrer: blank, not Direct_Navigation
  return 'Direct_Navigation';
}
```

## 3. Triggers

| Name | Type | Fires on |
|---|---|---|
| `CJ - Site Pages` | Page View (DOM Ready) | All pages; exception below |
| `CJ - Order Confirmation` | Custom Event `cj_purchase_ready` | Page Path matches RegEx `^/checkout/onepage/success` (AB; DCL's confirmation path TBC) |

The mapper pushes `cj_purchase_ready` once per order; the Magento conversion record ([Implementation Design](./Implementation-Design.md) section 5) stops a refresh from pushing it again.

## 4. Fallback: Custom HTML tags

Use only if the community template is blocked by container policy or lacks a needed field. Variables are the same.

```html
<!-- CJ - Site Page Tag (Custom HTML), trigger CJ - Site Pages -->
<script>
  window.cj = window.cj || {};
  window.cj.sitePage = {
    enterpriseId: {{CJ Enterprise ID}},
    pageType: {{CJ Page Type}},
    referringChannel: {{CJ Referring Channel}}
  };
  (function (a, b, c, d) {
    a = 'https://www.mczbf.com/tags/' + {{CJ Tag ID}} + '/tag.js';
    b = document; c = 'script'; d = b.createElement(c); d.src = a;
    d.type = 'text/java' + c; d.async = true; d.id = 'cjapitag';
    a = b.getElementsByTagName(c)[0]; a.parentNode.insertBefore(d, a);
  })();
</script>
```

```html
<!-- CJ - Conversion Tag (Custom HTML), trigger CJ - Order Confirmation -->
<script>
  (function () {
    var items = ({{CJ Product Array}} || []).slice(0, 100).map(function (i) {
      return { itemId: i.sku, unitPrice: String(i.unit_price), quantity: String(i.quantity), discount: String(i.discount || 0) };
    });
    window.cj = window.cj || {};
    window.cj.order = {
      enterpriseId: {{CJ Enterprise ID}},
      pageType: 'conversionConfirmation',
      orderId: {{CJ Order ID}},
      actionTrackerId: {{CJ Action Tracker ID}},
      currency: {{CJ Currency}} || 'USD',
      amount: {{CJ Order Amount}},
      discount: {{CJ Order Discount}} || 0,
      coupon: {{CJ Coupon}} || '',
      cjeventOrder: {{CJ Click ID}} || '',
      items: items
    };
    var b = document, c = 'script', d = b.createElement(c);
    d.src = 'https://www.mczbf.com/tags/' + {{CJ Tag ID}} + '/tag.js';
    d.type = 'text/java' + c; d.async = true; d.id = 'cjapitag';
    var a = b.getElementsByTagName(c)[0]; a.parentNode.insertBefore(d, a);
  })();
</script>
```

GTM writes variables into Custom HTML as JavaScript values (strings are quoted for you), so no quotes go around `{{...}}`.

## 5. GA4 and other tags

- GA4 web stream G-T37KZ2G2LQ: Admin > Data streams > Redact data > add query parameters `cjevent`, `cjdata` (design section 6).
- Leave the existing purchase tags unchanged (AC8).

## 6. Publishing checklist

1. Build in a separate GTM workspace named for 111880, and agree it with Joe (GTM owner) because other GTM changes are planned.
2. GTM Preview on staging with a CJ test link: site tag on EDS and Magento pages, conversion tag once on `cj_purchase_ready`, nothing on the confirmation page from the site tag, and CJ firing once although AB loads `gtm.js` twice. Follow [Implementation Design](./Implementation-Design.md) section 8.
3. Record test orders (id, amount, discount, items) for Geoff.
4. Publish with version name `CJ Universal Tag (111880)` and a description listing the 3 CJ tags, 2 triggers and new variables.
5. After release: notify Adswerve and Infinite Roar (NV standard), update the tag inventory and OneTrust cookie list (`cje`, CJ domains).

## 7. Phase 2 (separate stories)

- **Concurrent tracking:** see [Concurrent Tracking and Testing](./Concurrent-Tracking-and-Testing.md) and [Implementation Design](./Implementation-Design.md) section 5.
- **Discount Contacts:** same steps in GTM-WVS9RP with the DCL IDs above. The CJ Magento plugin is not used (design section 1).
- **EGW:** wait for a CID.
