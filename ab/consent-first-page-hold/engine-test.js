// Paste into the DevTools console on any americasbest.com page.
// Runs Google's own consent engine (the copy the page loaded) on its own,
// with no network involved, so the result is the same on every run.
// It sets ad_user_data to granted with the OneTrust template's 500 ms wait,
// then declares ad_user_data (what AW-958430214's EU user consent setting does)
// at different times, and reports whether consent is still "waiting".
(async () => {
  const C = google_tag_data.ics.constructor;
  const cfg = { delegatedConsentTypes: {}, usedContainerScopedDefaults: false, containerScopedDefaults: {} };
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function run(label, waitMs, declareAt, updateAt) {
    const s = new C();
    s.default('ad_user_data', 'granted', undefined, '', '', waitMs, cfg);
    if (declareAt != null) { await sleep(declareAt); s.declare('ad_user_data', 'granted', undefined, '', ''); }
    if (updateAt != null) { await sleep(updateAt); s.update('ad_user_data', 'granted', cfg); }
    await sleep(3000);
    return { case: label, stillWaitingAfter3s: !!s.entries.ad_user_data.quiet };
  }
  const results = [
    await run('500 ms wait, no declare', 500, null),
    await run('500 ms wait, declare at 100 ms', 500, 100),
    await run('500 ms wait, declare at 450 ms', 500, 450),
    await run('500 ms wait, declare at 550 ms', 500, 550),
    await run('500 ms wait, declare at 800 ms', 500, 800),
    await run('0 ms wait, declare at 200 ms', 0, 200),
    await run('500 ms wait, declare at 200 ms, then update', 500, 200, 100),
  ];
  console.table(results);
})();
