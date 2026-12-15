# Validation screenshots: what fires on the live EGW header

Captured 2026-12-09 (17:48 to 17:52 UTC) on https://www.eyeglassworld.com, production, GTM-MXQ3M2 v382, GA4 G-C2W8RN4B60.

**How they were taken.** A small audit panel (yellow border, bottom right) was injected into the page. It logs every `dataLayer.push` event and every GA4 hit leaving the browser for `/g/collect` (including batched hits sent with `fetch` and `sendBeacon`), grouped by test step. Header link navigation was suppressed so the page stayed put; GTM's click listeners still received each click. Each screenshot was taken at least 5 seconds after the action so batched GA4 hits had time to send. Step 6 is a control test that proves the panel does show GA4 hits when a GTM tag fires.

## Desktop (800 x 600)

| # | Step | Result | Screenshot |
|---|---|---|---|
| 0 | Page load (home) | `page_view` sent with `store_number` empty; no `pageType` / `storeNumber` in GTM dataLayer | ![](d00-page-load.jpg) |
| 1 | Open Glasses mega-menu (AC1) | `gtm.click` only; no GA4 hit | ![](d01-menu-open-glasses.jpg) |
| 2 | Click Cat Eye under Shape (AC2) | `gtm.click`, `gtm.linkClick`; no GA4 hit; legacy `main_nav_click` selector matches 0 elements | ![](d02-menu-link-cat-eye.jpg) |
| 3 | Click O'Neill in Brands list (AC4) | `gtm.click`, `gtm.linkClick`; no GA4 hit; no brand logos in live menu | ![](d03-brand-list-click.jpg) |
| 4 | Click Book Exam (AC5) | `gtm.click`, `gtm.linkClick`; no GA4 hit | ![](d04-primary-book-exam.jpg) |
| 5 | Click Find a Store utility (AC8) | `gtm.click`; no GA4 hit; 0 links to `/store-locations` (legacy tag trigger) | ![](d05-utility-find-a-store.jpg) |
| 6 | **Control:** `dataLayer.push({event:'storeLocatorSubmit'})` | GA4 `find_a_store_submit` and `find_a_store` captured, so the panel works | ![](d06-control-store-locator-submit.jpg) |
| 7 | Open search and type "aviator" (AC9) | `gtm.click` only; no GA4 hit; suggestion popover shown (S4) | ![](d07-search-open.jpg) |
| 8 | Press Enter on "aviator" (AC9) | Only `user_engagement` on unload; redirected to `/eyeglasses?frame_shape=6475`; no search event | ![](d08-search-submit-redirect.jpg) |
| 9 | Results page `/catalogsearch/result/?q=tortoise` (AC9) | `page_view` with `query_parameters = q=tortoise`, `site_search`; both carry `?q=tortoise` in page_location | ![](d09-search-results-term-leak.jpg) |

## Mobile (375 x 812, touch)

| # | Step | Result | Screenshot |
|---|---|---|---|
| M1 | Tap hamburger (AC6) | `gtm.click` only; no GA4 hit; no nearest-store card (AC10) | ![](m01-hamburger-open.jpg) |
| M2 | Tap Glasses, level 1 (AC7) | `gtm.click` only; no GA4 hit | ![](m02-level-open-glasses.jpg) |
| M3 | Tap back chevron (AC7) | `gtm.click` only; no GA4 hit | ![](m03-back-chevron.jpg) |
| M4 | Tap X to close (AC6) | `gtm.click` only; no GA4 hit | ![](m04-menu-close.jpg) |

## EGW footer (desktop)

| # | Step | Result | Screenshot |
|---|---|---|---|
| F1 | Click footer "Contact Us" | `gtm.click`, `gtm.linkClick`; only GA4 `scroll` (from scrolling down); no footer tag exists. The desktop footer has no email signup field. | ![](d10-footer-link.jpg) |

## NVI corporate site: www.nationalvision.com (GTM-PLG6L8 v55, GA4 G-XWP23FRHML)

| # | Step | Result | Screenshot |
|---|---|---|---|
| N1 | Click "Company" in main nav | GA4 `main_nav_click` {category=Main Nav, action=Click to /company/, label=COMPANY} | ![](nvi-01-main-nav-click.jpg) |
| N2 | Click "Contact" in top utility bar | GA4 `blue_nav_click` {category=Blue Nav, action=Click to /contact/, label=Contact} | ![](nvi-02-utility-nav-click.jpg) |
| N3 | Type "careers" in search, click search button | GA4 `search_submit` {category=Search Submit}; the term is not in the event | ![](nvi-03-search-submit.jpg) |
| N4 | Click footer "Company" (internal) | `gtm.linkClick` only; no GA4 hit (no footer tag) | ![](nvi-04-footer-internal-link.jpg) |
| N5 | Click footer LinkedIn icon (external) | GA4 `outbound_link` {category=Outbound Link Click, action=linkedin URL, label=LinkedIn} | ![](nvi-05-footer-outbound-link.jpg) |

## America's Best: www.americasbest.com (GTM-58BB9B v840, GA4 G-T37KZ2G2LQ)

| # | Step | Result | Screenshot |
|---|---|---|---|
| A1 | Open "Glasses" mega-menu | `gtm.click` only; no GA4 hit | ![](ab-01-menu-open.jpg) |
| A2 | Click "Cat Eye" under Shape | GA4 `link_click` {click_text=Cat Eye, click_url=/category/eyeglasses?frame_shape...}; legacy `main_nav_click` selector matches 0 elements | ![](ab-02-menu-link-cat-eye.jpg) |
| A3 | Click "Book Exam" | GA4 `link_click` {click_text=Book Exam, click_url=/location/search} | ![](ab-03-book-exam.jpg) |
| A4 | Click footer "Contact Us" | GA4 `link_click` {click_text=Contact Us, click_url=/contact-us} | ![](ab-04-footer-link.jpg) |
