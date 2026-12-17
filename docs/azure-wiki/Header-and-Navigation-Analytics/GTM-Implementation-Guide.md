[[_TOC_]]

This guide builds the GTM side of the header analytics from scratch in **GTM-MXQ3M2** (Eyeglass World), sending to **GA4 G-C2W8RN4B60**. It covers two things:

- **Part A: the `nav_` events.** One trigger and one GA4 event tag route every `nav_*` event the header code pushes (contract: [datalayer-spec.md](./Data-Layer-Contract.md)).
- **Part B: a catch-all `link_click`.** A replica of the tag America's Best (GTM-58BB9B) already runs, plus a `link_area` parameter, so EGW starts collecting a baseline before the code work ships.

Every setting is listed field by field, in the same order as the GTM screens. An importable file with the same setup is in [gtm/egw-header-analytics-import.json](/.attachments/egw-header-analytics-import.json) (see section 9).

Naming convention used below: `DLV -` data layer variable, `CJS -` custom JavaScript variable, `CONST -` constant, `CE -` custom event trigger, `LC -` link click trigger, `GA4 -` GA4 tag.

---

## 0. Before you start

1. In GTM, open **GTM-MXQ3M2** and create a new workspace: **Workspaces > New**, name `EGW header analytics`. All changes stay in this workspace until you publish.
2. Check that the GA4 Google tag exists (type **Google Tag**, tag ID `G-C2W8RN4B60`, fires on **Initialization - All Pages**). Don't create a second one.
3. Consent: the container already runs OneTrust consent mode. The tags below are analytics-only, so each gets the `analytics_storage` consent check (section 4).

---

## 1. Built-in variables

**Variables > Built-In Variables > Configure**, and tick:

| Group | Variables |
|---|---|
| Pages | Page URL, Page Path, Page Hostname |
| Utilities | Event |
| Clicks | Click Element, Click Classes, Click ID, Click URL, Click Text |

---

## 2. User-defined variables

**Variables > User-Defined Variables > New** for each row.

### 2.1 Constant

| Name | Type | Value |
|---|---|---|
| `CONST - GA4 Measurement ID` | Constant | `G-C2W8RN4B60` |

(If the container already has a constant for the measurement ID, reuse it.)

### 2.2 Data layer variables for the nav events

Type **Data Layer Variable**, **Data Layer Version: Version 2**, leave "Set Default Value" off (empty values are then not sent).

| Variable name | Data Layer Variable Name |
|---|---|
| `DLV - nav_layout` | `nav_layout` |
| `DLV - nav_area` | `nav_area` |
| `DLV - auth_state` | `auth_state` |
| `DLV - menu` | `menu` |
| `DLV - group` | `group` |
| `DLV - label` | `label` |
| `DLV - link_text` | `link_text` |
| `DLV - link_url` | `link_url` |
| `DLV - trigger` | `trigger` |
| `DLV - product_brand` | `product_brand` |
| `DLV - brand` | `brand` |
| `DLV - source` | `source` |
| `DLV - state` | `state` |
| `DLV - from_label` | `from_label` |
| `DLV - icon` | `icon` |
| `DLV - term_length` | `term_length` |
| `DLV - result_type` | `result_type` |
| `DLV - position` | `position` |
| `DLV - method` | `method` |
| `DLV - store_id` | `store_id` |
| `DLV - result` | `result` |
| `DLV - page_type` | `page_type` |

### 2.3 Custom JavaScript variables for the catch-all link click

`CJS - link_area`: tells you where on the page the clicked link sits.

```js
function () {
  var el = {{Click Element}};
  if (!el || !el.closest) return 'unknown';
  if (el.closest('header')) {
    if (el.closest('.nav-drop, .navigation-column')) return 'mega_menu';
    if (el.closest('.header-search')) return 'search';
    return 'header';
  }
  if (el.closest('footer')) return 'footer';
  return 'body';
}
```

`CJS - link_url_path`: the destination as path plus query, without the domain (shorter values, and the same as `link_url`).

```js
function () {
  var u = {{Click URL}};
  if (!u) return undefined;
  try {
    var x = new URL(u, location.href);
    return x.hostname === location.hostname ? x.pathname + x.search : x.hostname + x.pathname;
  } catch (e) { return u; }
}
```

> The CSS classes in `CJS - link_area` (`.nav-drop`, `.navigation-column`, `.header-search`) are today's EDS header markup. They only make the baseline finer-grained; the `nav_` events in Part A do not depend on them.

---

## 3. Triggers

**Triggers > New**.

### 3.1 `CE - nav_ events`

| Field | Value |
|---|---|
| Trigger type | Custom Event |
| Event name | `^nav_` |
| Use regex matching | ticked |
| This trigger fires on | All Custom Events |

(When the footer story is built, change the event name to `^(nav|footer)_`.)

### 3.2 `LC - All links` (replica of AB's trigger)

| Field | Value |
|---|---|
| Trigger type | Click - Just Links |
| Wait for Tags | off |
| Check Validation | off |
| This trigger fires on | All Link Clicks |

These are exactly AB's settings (GTM-58BB9B, link click listener with Wait for Tags and Check Validation both off, firing on all pages). Leaving "Wait for Tags" off means the link opens without delay, and GA4 still delivers the hit on page unload.

---

## 4. Tags

**Tags > New**.

### 4.1 `GA4 - Event - nav_* (dynamic)`

| Field | Value |
|---|---|
| Tag type | Google Analytics: GA4 Event |
| Measurement ID | `{{CONST - GA4 Measurement ID}}` |
| Event Name | `{{Event}}` |
| Event Parameters | see table below |
| Advanced Settings > Consent Settings | Require additional consent for tag to fire: `analytics_storage` |
| Advanced Settings > Tag firing options | Once per event |
| Triggering | `CE - nav_ events` |

Event parameters (Parameter Name : Value):

| Parameter name | Value |
|---|---|
| `nav_layout` | `{{DLV - nav_layout}}` |
| `nav_area` | `{{DLV - nav_area}}` |
| `auth_state` | `{{DLV - auth_state}}` |
| `page_type` | `{{DLV - page_type}}` |
| `menu` | `{{DLV - menu}}` |
| `group` | `{{DLV - group}}` |
| `label` | `{{DLV - label}}` |
| `link_text` | `{{DLV - link_text}}` |
| `link_url` | `{{DLV - link_url}}` |
| `trigger` | `{{DLV - trigger}}` |
| `brand` | `{{DLV - brand}}` |
| `product_brand` | `{{DLV - product_brand}}` |
| `source` | `{{DLV - source}}` |
| `state` | `{{DLV - state}}` |
| `from_label` | `{{DLV - from_label}}` |
| `icon` | `{{DLV - icon}}` |
| `term_length` | `{{DLV - term_length}}` |
| `result_type` | `{{DLV - result_type}}` |
| `position` | `{{DLV - position}}` |
| `method` | `{{DLV - method}}` |
| `store_id` | `{{DLV - store_id}}` |
| `result` | `{{DLV - result}}` |

Why one tag: the event name comes from the data layer (`{{Event}}`), so every new `nav_` event the code adds is collected without another GTM change. The container already uses this pattern for its `insurance_` events. GA4 drops parameters whose value is undefined, so each event only carries its own parameters.

### 4.2 `GA4 - Event - link_click` (replica of AB, plus link_area)

| Field | Value |
|---|---|
| Tag type | Google Analytics: GA4 Event |
| Measurement ID | `{{CONST - GA4 Measurement ID}}` |
| Event Name | `link_click` |
| Event Parameters | `click_text` = `{{Click Text}}`, `click_url` = `{{CJS - link_url_path}}`, `link_area` = `{{CJS - link_area}}` |
| Consent Settings | Require `analytics_storage` |
| Triggering | `LC - All links` |

AB's tag sends `click_text` = `{{Click Text}}` and `click_url` = `{{Click URL}}` (the full URL). This replica keeps the same event and parameter names so the two brands can be reported together, uses the shorter path for `click_url`, and adds `link_area`.

**Overlap with the nav events.** Once the `nav_` events are live, header links would be counted twice (`link_click` and `nav_menu_link_click`). Then either add an exception trigger to `link_click` (Click - Just Links, fires on Some Link Clicks, `{{CJS - link_area}}` matches RegEx `^(header|mega_menu|search)$`), or keep both for one release to compare the numbers and add the exception afterwards.

---

## 5. GA4 admin: custom definitions

GA4 only shows event parameters in reports once they are registered. **GA4 > Admin > Data display > Custom definitions > Create custom dimension**, Scope **Event**:

| Dimension name | Event parameter |
|---|---|
| Nav layout | `nav_layout` |
| Nav area | `nav_area` |
| Auth state | `auth_state` |
| Page type | `page_type` |
| Nav menu | `menu` |
| Nav group | `group` |
| Nav label | `label` |
| Link URL | `link_url` |
| Nav trigger | `trigger` |
| Site brand | `brand` |
| Product brand (Brands menu) | `product_brand` |
| Nav source | `source` |
| Nav state | `state` |
| Nav from label | `from_label` |
| Nav icon | `icon` |
| Search result type | `result_type` |
| Store ID | `store_id` |
| Location permission result | `result` |
| Click text | `click_text` |
| Click URL | `click_url` |
| Link area | `link_area` |

Register `term_length` and `position` as **custom metrics** (Event scope, Standard unit) if they will be averaged; otherwise as dimensions. That is 21 to 23 of the 50 event-scoped custom dimensions a standard GA4 property allows. Custom definitions only apply to data collected after they are created, so do this before publishing.

Don't mark any of these events as key events.

---

## 6. Test in Preview mode

1. Click **Preview** in the workspace, enter `https://www.eyeglassworld.com/`, and connect Tag Assistant.
2. In GA4, open **Admin > DebugView**; the Preview session shows up as a debug device.

### 6.1 Test the catch-all link click (works now, no code needed)

| Step | In Tag Assistant | In GA4 DebugView |
|---|---|---|
| Click "Cat Eye" in the Glasses menu | Event `Link Click`: `GA4 - Event - link_click` under **Tags Fired** | `link_click` with `click_text = Cat Eye`, `click_url = /category/eyeglasses?frame_shape=6343`, `link_area = mega_menu` |
| Click "Book Exam" | Same tag fired | `link_area = header` |
| Click footer "Contact Us" | Same tag fired | `link_area = footer` |
| Click a product tile on the home page | Same tag fired | `link_area = body` |

### 6.2 Test the nav tag before the developers ship (simulated pushes)

The `nav_` tag can be tested now by typing pushes into the browser console of the Preview window:

```js
dataLayer.push({ event: 'nav_menu_open', brand: 'eyeglass_world', page_type: 'home', nav_layout: 'desktop', nav_area: 'mega_menu', menu: 'glasses', trigger: 'click', auth_state: 'signed_out' });

// pushNav() resets every nav key to undefined first; do the same by hand here
dataLayer.push({ event: 'nav_search_submit', menu: undefined, trigger: undefined, brand: 'eyeglass_world', page_type: 'home', nav_layout: 'desktop', nav_area: 'header', term_length: 7, result_type: 'redirect' });
```

Expected: in Tag Assistant, `GA4 - Event - nav_* (dynamic)` under **Tags Fired** for each push; on the **Variables** tab the `DLV - *` values match; in DebugView `nav_menu_open` with `menu = glasses`, `trigger = click`, and the second event has **no** `menu` parameter (proves values don't carry over).

### 6.3 Test with the real code

When the developers deploy to a test environment, run test cases T1 to T13 in [datalayer-spec.md](./Data-Layer-Contract.md#4-test-cases-gtm-preview--ga4-debugview) on desktop and on a phone (or the browser's mobile emulation), and tick each acceptance criterion in [story.md](./Story-and-Acceptance-Criteria.md).

### 6.4 What a failure usually means

| Symptom | Likely cause |
|---|---|
| Tag under **Tags Not Fired** | Event name doesn't start with `nav_`, or regex matching not ticked |
| Tag fired, parameter empty | Data layer key differs from the spec (check the push on the **Data Layer** tab) or the DLV is not Version 2 |
| Tag fired, nothing in DebugView | Consent: `analytics_storage` denied in the OneTrust banner; accept performance cookies in the Preview window |
| A value from an earlier event appears | The code didn't reset the nav keys to `undefined` in the push (the `RESET` object in `pushNav()`) |

---

## 7. Publish

1. **Submit** in the workspace.
2. Choose **Publish and Create Version**.
3. Version name: `EGW header analytics: link_click baseline + nav_ events`. Description: list the tags, triggers and variables added, and link this guide.
4. If the container has a staging environment, publish there first and repeat section 6.3; otherwise publish to Live.
5. Within 24 to 48 hours, check **GA4 > Reports > Engagement > Events** for `link_click` (and `nav_*` once the code is live).
6. Rollback if needed: **Versions**, open the previous version, **Actions > Publish**.

Suggested order: publish Part B (`link_click`) now to start the baseline; publish Part A any time, since it stays idle until the code pushes `nav_` events.

---

## 8. Clean-up of the old header tags (after the nav events are live)

From [live-audit-report.md](./Live-Audit-and-Gap-Report.md) action G5: pause, then delete after one release, `main_nav_click` + Bing "Main Nav", `find_a_store_click`, the `/store-locations` branch of `find_a_store`, and the Bing "Find a Store" click tag. They match 0 elements on the live site, so pausing them changes no data.

---

## 9. Importing instead of building by hand

[gtm/egw-header-analytics-import.json](/.attachments/egw-header-analytics-import.json) contains the variables, triggers and tags from sections 2 to 4.

1. **Admin > Import Container**, choose the file.
2. Workspace: **New** (name it `EGW header analytics import`).
3. Import option: **Merge**, then **Rename conflicting tags, triggers, and variables**. Never choose Overwrite, which replaces the whole container.
4. GTM shows a preview of what will be added; it should list 2 tags, 2 triggers and 25 variables, and no deletions.
5. Confirm, then open each tag and check it against sections 2 to 4 before Preview.

The file was written for this guide and hasn't been imported into a real container yet, so treat step 5 as required.
