# America's Best: GA4 misses a new visitor's first page

On americasbest.com, GA4 (G-T37KZ2G2LQ), Google Ads and Floodlight can send nothing on a new visitor's first page. Consent is granted the whole time: the Google tags are waiting for an `ad_user_data` consent update that never arrives. One-page visits are lost, and for everyone else the landing page and traffic source are lost. This is the likely cause of the drop in active users after the consent change.

The full analysis, with the meeting notes, data request and fix options, is in the doc "America's Best active users dip after consent change".

## Mechanism

1. The `OT - CMP Template` tag in GTM-58BB9B (OneTrust's gallery template) sets the Google consent defaults at Consent Initialization with `wait_for_update: 500`. Google marks each consent type as waiting ("quiet") and starts a 500 ms timer. When the timer ends, Google clears the flag only if that type's consent record is still the same one.
2. The GTM tags `Google Ads Remarketing - Page View` and `Google Ads Remarketing - All Events` (conversion ID 958430214) load the Google tag `AW-958430214`. That Google tag has the EU user consent (DMA) default set to granted (`__ogt_dma`, `dmaDefault: GRANTED`). When it loads, it declares `ad_user_data`, which replaces the consent record.
3. If that declaration lands inside the 500 ms window, the timer can no longer clear the flag. Every Google tag on the page then waits for an `ad_user_data` update. On the first page nothing sends one: OneTrust updates only after the banner is closed, and outside California no banner is shown. From the second page on, the template reads the `OptanonConsent` cookie and sends an update, so tracking resumes.

Because it depends on timing, and any leftover `OptanonConsent` cookie hides it, manual tests look inconsistent. The two tests below make it repeatable.

## Test 1: consent engine, no network (deterministic)

Paste [`engine-test.js`](./engine-test.js) into the DevTools console on any americasbest.com page. It runs a separate copy of Google's consent engine that the page has already loaded. Expected result:

| Case | Still waiting after 3 s |
| --- | --- |
| 500 ms wait, no declare | false |
| 500 ms wait, declare at 100 ms or 450 ms | **true** |
| 500 ms wait, declare at 550 ms or 800 ms | false |
| 0 ms wait, declare at 200 ms | false |
| 500 ms wait, declare at 200 ms, then update | false |

## Test 2: fresh-visitor load test (Playwright)

[`consent-loadtest.mjs`](./consent-loadtest.mjs) loads the site many times, each in a brand-new browser context (no cookies), in three arms:

| Arm | What changes | Expected if AW-958430214 is the cause |
| --- | --- | --- |
| `allow` | Nothing, the site as it is | Mostly FAIL, with `declare=true quiet=true` |
| `block` | AW-958430214 script aborted | PASS |
| `late` | AW-958430214 held back 1.5 s, so it lands after the 500 ms wait | PASS, with `declare=true quiet=false` |

GA4, Google Ads and Floodlight requests are captured and answered locally with an empty 204, so the test adds no visits or conversions to production data.

### Run it

Needs Node 18 or later.

```bash
cd ab/consent-first-page-hold
npm install
npx playwright install chromium
node consent-loadtest.mjs --runs 20
```

Options: `--arms allow,block,late`, `--url https://www.americasbest.com/eye-exams`, `--wait 10000` (ms to wait for a GA4 hit), `--late-ms 1500`, `--headed` (shows the browser), `--out results.csv`.

The output is one line per run, then a summary table with the failure rate per arm. `results.csv` has every run. FAIL means no GA4 `page_view` was sent on the first page within the wait. `awAfterGtmMs` shows how long after `gtm.js` the AW-958430214 script finished loading.

Notes:

- Run it from a US location outside California. California has its own OneTrust rule, which turns analytics off on the landing page by design.
- If headless runs look different from a normal browser, try `--headed`.
- Each run takes about the `--wait` value plus page load, so 20 runs of 3 arms take about 12 minutes.

## Fix options

| Option | Change |
| --- | --- |
| A (recommended) | In Google Ads account 958430214, remove the Google tag's EU user consent default for `ad_user_data`. No code, and OneTrust stays the only source of consent. Rerun both tests afterwards. |
| B | GTM Custom HTML tag `OT - Consent Update on Load`, fired on the Custom Event `OneTrustGroupsUpdated`, which sends OneTrust's current decision as a consent update on every page. |
| C | Change `wait_for_update` from 500 to 0 in both places in the OneTrust CMP template code, and add a `us-ca` region override with analytics and ads off by default. This turns the gallery template into a custom copy. |
