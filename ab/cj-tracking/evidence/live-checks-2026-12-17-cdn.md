# CDN check across NV sites (2026-12-17)

Method: browser on a US profile. On each site, a same-origin `fetch()` with `cache: 'no-store'` read the response headers `server`, `cf-ray`, `cf-cache-status`, `via`, `x-cache` and `x-served-by`. `server: cloudflare` plus a `cf-ray` ID means Cloudflare answered the request. `x-served-by: cache-<pop>-...` and `via: varnish` are Fastly, Adobe's CDN for Edge Delivery Services and Commerce Cloud.

| Site | Page | Status | Cloudflare (`server`, `cf-ray`) | `cf-cache-status` | Origin behind Cloudflare |
|---|---|---|---|---|---|
| www.americasbest.com | `/` (EDS) | 200 | Yes | HIT | Fastly |
| | `/eyeglasses` (EDS) | 200 | Yes | DYNAMIC | Fastly |
| | `/checkout/cart/` (Magento) | 200 | Yes | DYNAMIC | Fastly |
| www.discountcontacts.com | `/` | 200 | Yes | DYNAMIC | Fastly |
| | `/checkout/cart/` | 200 | Yes | DYNAMIC | Fastly |
| www.eyeglassworld.com | `/` | 200 | Yes | HIT | Fastly |
| | `/checkout/cart/` | 200 | Yes | DYNAMIC | Fastly |
| www.findvistaoptical.com | `/` | 200 | Yes | HIT | Fastly |
| www.militaryoptical.com | `/` | 200 | Yes | HIT | Fastly |
| www.nationalvision.com | `/` | 200 | Yes | DYNAMIC | Heroku (`via: 2.0 heroku-router`) |

Result: every NV site is served through Cloudflare, on both EDS and Magento paths, so one Cloudflare Worker route per host can set the `cje` cookie. Not shown by headers: who owns each Cloudflare zone, the plan, and whether Workers or Snippets are enabled (Q2).
