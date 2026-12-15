// Repeatable test: does the Google tag AW-958430214 stop GA4 from sending on a
// new visitor's first page of americasbest.com?
//
// Each run opens a brand-new browser context (no cookies, no storage), loads one
// page, waits, and records:
//   - when gtm.js and AW-958430214 finished loading (ms after navigation start)
//   - Google's consent state for ad_user_data (declare / quiet) and usedUpdate
//   - whether GA4 tried to send page_view (G-T37KZ2G2LQ) within the wait
//
// Arms (run each one N times):
//   allow  - site as it is today
//   block  - AW-958430214 script aborted
//   late   - AW-958430214 script held back by --late-ms (default 1500 ms), so it
//            lands after the OneTrust template's 500 ms wait_for_update
//
// GA4, Google Ads and Floodlight hits are captured and answered locally with an
// empty 204, so the test does not add visits or conversions to production data.
//
// Usage: node consent-loadtest.mjs [--runs 20] [--arms allow,block,late]
//        [--url https://www.americasbest.com/] [--wait 10000] [--late-ms 1500]
//        [--headed] [--out results.csv]

import { chromium } from 'playwright';
import { writeFileSync } from 'node:fs';

const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, a, i, all) => {
    if (a.startsWith('--')) {
      const next = all[i + 1];
      acc.push([a.slice(2), next && !next.startsWith('--') ? next : 'true']);
    }
    return acc;
  }, []),
);

const RUNS = Number(args.runs || 20);
const ARMS = (args.arms || 'allow,block,late').split(',');
const URL = args.url || 'https://www.americasbest.com/';
const WAIT_MS = Number(args.wait || 10000);
const LATE_MS = Number(args['late-ms'] || 1500);
const HEADED = args.headed === 'true';
const OUT = args.out || 'results.csv';

const AW_PATTERN = /googletagmanager\.com\/gtag\/(destination|js)\?id=AW-958430214/;
const GTM_PATTERN = /googletagmanager\.com\/gtm\.js\?id=GTM-58BB9B/;
const GA4_HIT = /\/g\/collect\?.*tid=G-T37KZ2G2LQ/;
// Measurement hits we capture but never let reach Google.
const SINK = /(\/g\/collect\?|\/ccm\/collect|\/pagead\/|doubleclick\.net|\/rmkt\/collect|googleadservices\.com)/;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function runOnce(browser, arm) {
  const context = await browser.newContext(); // fresh cookies and storage
  const page = await context.newPage();
  const t0 = Date.now();
  const rec = { gtmMs: null, awMs: null, ga4PageView: false, ga4Hits: 0, gcs: '' };

  await context.route(AW_PATTERN, async (route) => {
    if (arm === 'block') return route.abort();
    if (arm === 'late') await sleep(LATE_MS);
    return route.continue();
  });
  await context.route(SINK, async (route) => {
    const u = route.request().url();
    if (GA4_HIT.test(u)) {
      rec.ga4Hits += 1;
      if (/[?&]en=page_view/.test(u)) rec.ga4PageView = true;
      const gcs = u.match(/[?&]gcs=([^&]+)/);
      if (gcs && !rec.gcs) rec.gcs = gcs[1];
    }
    // GA4 also batches events in the POST body.
    const body = route.request().postData() || '';
    if (GA4_HIT.test(u) && /en=page_view/.test(body)) rec.ga4PageView = true;
    return route.fulfill({ status: 204, body: '' });
  });

  page.on('response', (res) => {
    const u = res.url();
    if (rec.gtmMs === null && GTM_PATTERN.test(u)) rec.gtmMs = Date.now() - t0;
    if (rec.awMs === null && AW_PATTERN.test(u)) rec.awMs = Date.now() - t0;
  });

  let error = '';
  try {
    await page.goto(URL, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await sleep(WAIT_MS);
  } catch (e) {
    error = String(e.message || e).split('\n')[0];
  }

  const consent = await page
    .evaluate(() => {
      const ics = window.google_tag_data && window.google_tag_data.ics;
      const e = (ics && ics.entries && ics.entries.ad_user_data) || {};
      return {
        declare: !!e.declare,
        quiet: !!e.quiet,
        usedUpdate: !!(ics && ics.usedUpdate),
        waitPeriodTimedOut: !!(ics && ics.waitPeriodTimedOut),
      };
    })
    .catch(() => ({}));

  await context.close();
  const gap = rec.gtmMs !== null && rec.awMs !== null ? rec.awMs - rec.gtmMs : null;
  return {
    arm,
    ...rec,
    awAfterGtmMs: gap,
    ...consent,
    result: rec.ga4PageView ? 'PASS' : 'FAIL',
    error,
  };
}

const browser = await chromium.launch({ headless: !HEADED });
const rows = [];
for (let i = 1; i <= RUNS; i += 1) {
  // Interleave arms so network conditions affect every arm the same way.
  for (const arm of ARMS) {
    const r = await runOnce(browser, arm);
    r.run = i;
    rows.push(r);
    console.log(
      `${String(i).padStart(3)} ${arm.padEnd(5)} ${r.result}  ` +
        `gtm=${r.gtmMs}ms aw=${r.awMs ?? '-'}ms gap=${r.awAfterGtmMs ?? '-'}ms ` +
        `declare=${r.declare} quiet=${r.quiet} update=${r.usedUpdate} ga4Hits=${r.ga4Hits}` +
        (r.error ? `  ERROR ${r.error}` : ''),
    );
  }
}
await browser.close();

console.log('\nSummary (FAIL = no GA4 page_view on the first page)');
console.log('arm    runs  fail  fail%  stuck(declare+quiet)');
for (const arm of ARMS) {
  const a = rows.filter((r) => r.arm === arm);
  const fail = a.filter((r) => r.result === 'FAIL').length;
  const stuck = a.filter((r) => r.declare && r.quiet).length;
  console.log(
    `${arm.padEnd(6)} ${String(a.length).padStart(4)} ${String(fail).padStart(5)} ` +
      `${String(Math.round((100 * fail) / Math.max(1, a.length))).padStart(5)}% ${String(stuck).padStart(6)}`,
  );
}

const cols = ['run', 'arm', 'result', 'gtmMs', 'awMs', 'awAfterGtmMs', 'declare', 'quiet',
  'usedUpdate', 'waitPeriodTimedOut', 'ga4Hits', 'ga4PageView', 'gcs', 'error'];
writeFileSync(
  OUT,
  [cols.join(','), ...rows.map((r) => cols.map((c) => JSON.stringify(r[c] ?? '')).join(','))].join('\n'),
);
console.log(`\nWrote ${rows.length} rows to ${OUT}`);
