[[_TOC_]]

This is the contract between the storefront code (EDS header blocks on Adobe Commerce) and GTM `GTM-MXQ3M2`. Code pushes these events; GTM routes them to GA4, the NV data centralizer and any media tag. Nothing in GTM should scrape the header DOM.

This contract already includes the recommended schema changes (S1 to S10). The reason for each one is in [Live audit and gap report, section 4.1](./Live-Audit-and-Gap-Report.md#41-changes-we-recommend-to-the-spreadsheets-events).

## 1. Helper

The format follows the [National Vision Data Layer Implementation Standard](https://dev.azure.com/NVIDevOps/Unified%20Commerce/_wiki/wikis/Unified-Commerce.wiki/3182/Data-Layer-Implementation-Standard): lowercase snake_case event names, flat parameters at the top level of the push, and `brand` plus `page_type` on every custom event.

```js
// scripts/analytics.js
import { getUserTokenCookie } from './initializers/index.js'; // already used by delayed.js
const MOBILE_QUERY = '(max-width: 1023px)'; // use the same breakpoint the header block uses

// Standard brand values (Data Layer Implementation Standard, "Brand Values").
const BRAND_VALUES = {
  americasbest: 'americas_best',
  eyeglassworld: 'eyeglass_world',
  militaryoptical: 'military_optical',
};
export const getBrand = () => BRAND_VALUES[resolveBrand()] || resolveBrand(); // resolveBrand() exists in scripts.js
// PROPOSED, not on the live site. The only page type the live site has today is in the Adobe
// data layer (adobeDataLayer pageContext.pageType, e.g. 'CMS' on the home page). Read it from there,
// mapped to lowercase, until the page types listed below are agreed with the developers.
export function getPageType() {
  const entry = (window.adobeDataLayer || []).filter((e) => e && e.pageContext).pop();
  return (entry?.pageContext?.pageType || 'cms').toLowerCase();
}

export function getNavLayout() {
  return window.matchMedia(MOBILE_QUERY).matches ? 'mobile' : 'desktop';
}

// Every parameter any nav_ event can carry. GTM keeps flat keys between pushes,
// so each push resets them all to undefined first; values never leak to the next event.
const NAV_KEYS = ['nav_area', 'menu', 'group', 'label', 'link_text', 'link_url', 'trigger',
  'product_brand', 'source', 'state', 'from_label', 'icon', 'term_length', 'result_type',
  'position', 'method', 'store_id', 'result'];
const RESET = Object.fromEntries(NAV_KEYS.map((k) => [k, undefined]));

export function pushNav(event, params = {}) {
  window.dataLayer = window.dataLayer || [];
  const layout = getNavLayout();
  window.dataLayer.push({
    ...RESET,
    event,
    brand: getBrand(),           // required by the standard
    page_type: getPageType(),    // required by the standard
    nav_layout: layout,
    nav_area: layout === 'mobile' ? 'mobile_drawer' : 'header',
    auth_state: getUserTokenCookie() ? 'signed_in' : 'signed_out', // same check delayed.js uses
    ...params,
  });
}

export const toKey = (text = '') => text.trim().toLowerCase()
  .replace(/&/g, 'and').replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '');
```

Page context, pushed in `scripts.js` before the GTM snippet, so `page_view` and every trigger can read it:

```js
window.dataLayer = window.dataLayer || [];
window.dataLayer.push({
  brand: getBrand(),                                             // eyeglass_world | americas_best | military_optical
  page_type: getPageType(),                                       // proposed values: home | plp | pdp | cart | checkout | cms | scheduler | store
  auth_state: getUserTokenCookie() ? 'signed_in' : 'signed_out',
  store_id: '1234',                                              // selected or nearest store, when known
});
```

## 2. Events

Common parameters on every event: `brand`, `page_type` (both required by the standard), `nav_layout` (`desktop` | `mobile`), `nav_area` (`header` | `mega_menu` | `mobile_drawer`), `auth_state`. All keys are snake_case; `label`, `menu`, `group`, `product_brand` are stable keys built with `toKey()` or a `data-nav-*` attribute, never translated text.

| Event | When (code hook) | Event-specific parameters | AC |
|---|---|---|---|
| `nav_menu_open` | Desktop mega-menu becomes visible; once per open (`navigation.js`) | `menu`, `trigger` (`click` \| `keyboard`) | AC1 |
| `nav_menu_link_click` | Link in a menu column | `menu`, `group`, `label`, `link_text`, `link_url` | AC2 |
| `nav_menu_cta_click` | "Shop all Glasses", "Shop All Brands", "Find A Store" etc. | `menu`, `label`, `link_url` | AC3 |
| `nav_brand_click` | Brand logo or brand name | `menu`, `product_brand`, `source` (`logo` \| `list`), `link_url` | AC4 |
| `nav_promo_click` | Promo tile CTA in a menu | `menu`, `label`, `link_url` | sheet |
| `nav_primary_click` | Top-level link that navigates without a menu (Book Exam) | `label`, `link_url` | AC5 |
| `nav_logo_click` | Header logo | `link_url` | sheet |
| `nav_mobile_menu_toggle` | Hamburger open, X / overlay close | `state` (`open` \| `close`) | AC6 |
| `nav_mobile_level_open` | Level 1 row opens level 2 | `label` | AC7 |
| `nav_mobile_back` | Back chevron on level 2 | `from_label` | AC7 |
| `nav_mobile_group_toggle` | Level 2 accordion (Shape, Type, ...) | `menu`, `group`, `state` | new |
| `nav_utility_click` | Find a Store, Favorites, Account, Cart, Login | `icon` (`store_locator` \| `favorites` \| `account` \| `cart`) | AC8 |
| `nav_search_open` | Search field opened | (none) | AC9 |
| `nav_search_submit` | Enter or search button, **before** redirect | `term_length`, `result_type` (`redirect` \| `results_page`) | AC9 |
| `nav_search_suggestion_click` | Suggestion or "View All Results" | `position`, `result_type` (`suggestion` \| `product` \| `view_all`) | new |
| `nav_store_search_submit` | Find a Store dropdown search (replaces `storeLocatorSubmit`) | `method` (`text` \| `geolocation`) | new |
| `nav_nearest_store_view` | Nearest-store card or prompt shown; once per menu open | `state` (`card` \| `prompt`), `store_id` when card | AC10 |
| `nav_nearest_store_click` | Card tapped | `store_id` | AC10 |
| `nav_location_permission` | Geolocation result | `result` (`granted` \| `denied` \| `dismissed`) | AC11 |
| `nav_promo_bar_click` | Link in the top promo carousel | `label`, `link_url`, `position` | new |

Never send: the search term, email, name, phone, address, latitude or longitude.

## 3. Code examples

These are reference patterns, not the full implementation. The complete list of events the code must push is the table in section 2, and each event's code hook is listed in [Live audit and gap report, section 6 (C1 to C10)](./Live-Audit-and-Gap-Report.md#6-changes-in-the-header-code-eds-blocks-on-adobe-commerce). The extra events recommended in the report (S11 to S15) are not in section 2 yet; add them once they are approved.

```js
// navigation.js: desktop menu open, once per open
let openMenu = null;
function onMenuOpen(menuEl, trigger) {
  const menu = menuEl.dataset.navMenu || toKey(menuEl.querySelector('p, span').textContent);
  if (openMenu === menu) return;           // AC1: once per open
  openMenu = menu;
  pushNav('nav_menu_open', { area: 'mega_menu', menu, trigger });
}
function onMenuClose() { openMenu = null; }

// navigation.js: one delegated listener for links inside a menu
menuRoot.addEventListener('click', (e) => {
  const a = e.target.closest('a');
  if (!a) return;
  const menu = a.closest('[data-nav-menu]')?.dataset.navMenu;
  const group = a.closest('[data-nav-group]')?.dataset.navGroup;
  const url = new URL(a.href, location.origin);
  const base = { area: 'mega_menu', menu, link_url: url.pathname + url.search };
  if (a.classList.contains('primary')) return pushNav('nav_menu_cta_click', { ...base, label: toKey(a.textContent) });
  if (a.closest('.promo')) return pushNav('nav_promo_click', { ...base, label: toKey(a.textContent) });
  if (a.dataset.navBrand) return pushNav('nav_brand_click', { ...base, product_brand: a.dataset.navBrand, source: a.querySelector('img') ? 'logo' : 'list' });
  return pushNav('nav_menu_link_click', { ...base, group, label: toKey(a.textContent), link_text: a.textContent.trim() });
});
```

```js
// header-search.js: before searchRedirect() navigates
async function onSearchSubmit(inputValue) {
  const matched = await findSearchPage(inputValue); // existing searchpages.json lookup
  pushNav('nav_search_submit', {
    term_length: inputValue.trim().length,
    result_type: matched ? 'redirect' : 'results_page',
  });
  // then navigate exactly as today
}
```

```js
// header.js: "use my location"
navigator.geolocation.getCurrentPosition(
  (pos) => { pushNav('nav_location_permission', { result: 'granted' }); /* existing redirect */ },
  async (err) => {
    let result = 'denied';
    if (err.code === err.PERMISSION_DENIED && navigator.permissions) {
      // Browsers report a dismissed prompt as PERMISSION_DENIED; the permission state stays "prompt".
      const status = await navigator.permissions.query({ name: 'geolocation' });
      if (status.state === 'prompt') result = 'dismissed';
    }
    pushNav('nav_location_permission', { result });
  },
);
```

Push before navigating. GA4 flushes queued hits when the page unloads (beacon / keepalive), so a push immediately before `window.location.href = ...` is delivered. Verify this in T9.

## 4. Test cases (GTM Preview + GA4 DebugView)

| Test | Steps | Expected |
|---|---|---|
| T1 | Desktop, open Glasses menu by click, move the mouse inside it | One `nav_menu_open` (`menu=glasses`, `trigger=click`, `nav_layout=desktop`) |
| T2 | Open Glasses, select Shape > Cat Eye | `nav_menu_link_click` `menu=glasses`, `group=shape`, `label=cat_eye`, `link_url=/category/eyeglasses?frame_shape=6343` |
| T3 | Open Brands, select Shop All Brands | `nav_menu_cta_click` `menu=brands`, `label=shop_all_brands` |
| T4 | Open Brands, select Nike (list) | `nav_brand_click` `product_brand=nike`, `source=list` (logo case once built) |
| T5 | Select Book Exam | `nav_primary_click` `label=schedule_exam`; no `nav_menu_open` |
| T6 | Mobile, open then close menu | `nav_mobile_menu_toggle` `open`, then `close` |
| T7 | Mobile, tap Glasses then back | `nav_mobile_level_open label=glasses`, `nav_mobile_back from_label=glasses` |
| T8 | Signed out, select account icon | `nav_utility_click icon=account auth_state=signed_out` |
| T9 | Open search, submit "aviator" | `nav_search_open`, then `nav_search_submit term_length=7 result_type=redirect`; the term appears nowhere in the GA4 request (payload and `dl`) |
| T10 | Submit a non-matching term | `result_type=results_page`; results page `page_location` has `q` redacted |
| T11 | Mobile, menu open with nearest store | One `nav_nearest_store_view state=card` per open; tap gives `nav_nearest_store_click store_id=...` |
| T12 | Use my location: allow, block, dismiss | `result=granted`, `denied`, `dismissed` |
| T13 | Any two events in a row | No parameter from the first appears on the second |
