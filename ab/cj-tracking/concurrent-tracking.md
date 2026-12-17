# America's Best: CJ concurrent (server-side) tracking and how to test it

Source: CJ Docs, *Concurrent Tracking & Server-Side* section (read 2026-12-15): [Overview](https://docs.cj.com/docs/concurrent-tracking-overview), [New Orders API](https://docs.cj.com/docs/neworders-api) ([implementation](https://docs.cj.com/docs/neworders-api-implementation), [testing](https://docs.cj.com/docs/neworders-api-validation)), [Server-to-Server](https://docs.cj.com/docs/s2s) ([implementation](https://docs.cj.com/docs/s2s-implementation), [testing](https://docs.cj.com/docs/s2s-testing)), [New Orders Data File](https://docs.cj.com/docs/neworders-datafile), [GTM Server-Side](https://docs.cj.com/docs/googletagmanager-serverside), [Server-side click ID storage](https://docs.cj.com/docs/server-side-noncookie), [API authentication](https://docs.cj.com/docs/api-authentication). Also page 14 of CJ's AB integration PDF.

Story status: out of scope for 111880 and proposed as a child story. This page is the input for that story. Design decisions: [design.md](./design.md) section 5.

## 1. What it is

The Universal Tag reports an order **from the customer's browser**. It is lost when the browser blocks it: ad blockers, privacy browsers, a JavaScript error, a customer who closes the tab before the success page finishes loading, or a consent setting that stops the tag.

Concurrent tracking sends **the same order a second time, from National Vision's servers**, at the moment Magento creates the order. CJ receives both and **de-duplicates them**. An order is unique on *order ID + action tracker ID + enterprise ID*, so it is never commissioned twice. If the browser tag was blocked, the server copy still gets the order credited.

```
Affiliate click ─► www.americasbest.com/?cjevent=XYZ ─► edge sets cookie cje=XYZ
                                                                  │
                        customer checks out on Magento (/checkout/*), cookie sent with every request
                                                                  │
                          Magento creates order 100045 and saves cj_event=XYZ on it
                               │                                          │
            Browser: success page ─► GTM CJ Conversion Tag      Server: queue job ─► CJ (S2S or API)
            (can be blocked)                │                             │
                                            └────────► CJ de-duplicates on orderId ◄┘
                                                        one commission for order 100045
```

What it does **not** fix: the click ID still has to reach the site and be saved. If `cjevent` never gets stored (cookie missing), the server copy has nothing to attribute to. That is why the server-set `cje` cookie and **saving `cj_event` on the Magento order** are the foundation for this work.

## 2. The three CJ methods (plus a partner route)

| Method | How it works | Timing | Also handles | Fit for AB |
|---|---|---|---|---|
| **Server-to-Server (S2S) postback** | Magento calls `https://www.emjcd.com/u?CID=1603199&TYPE=524832&METHOD=S2S&CJEVENT=…&OID=…&CURRENCY=USD&eventTime=…&ITEM1=…&AMT1=…&QTY1=…&DCNT1=…&DISCOUNT=…&COUPON=…` | Real time | Nothing else | Simplest build. No token needed. |
| **New Orders API (GraphQL)** | Magento posts a `createOrders` mutation to `tracking.api.cj.com/graphql` with a Personal Access Token | Real time (processing up to about 1 hour) | Same API has `cancelOrders` and restatements, and returns a `submissionId` per order | **Recommended.** One integration also covers the returns and cancellations child story. |
| **New Orders Data File** | Nightly CSV of orders (with `cjEvent`) to CJ | Batch | Bulk reconciliation | Good if the data team prefers a warehouse export; slower. |
| sGTM partner (Stape, Addingwell) | Server-side GTM container with a ready CJ tag | Real time | Can also set the `cje` cookie | Only if NV adopts server-side GTM (see the tag-strategy plan). Adds hosting. |

**Decision open ([design.md](./design.md) Q15, Atit).** Koushik's design recommends the **S2S postback** (real time, simple, no token); this page originally recommended the **New Orders API** because the same API handles cancellations and restatements and returns a `submissionId`. Choose S2S for launch if corrections will stay manual or bulk-file; choose the API if the returns/cancellations story follows soon. Either way, send asynchronously through Magento's message queue so checkout never waits on CJ; the Magento work is the same, only the final call differs.

## 3. What has to be built

| # | Piece | Owner (from story) | Notes |
|---|---|---|---|
| B1 | `cje` cookie set by the server (edge Worker or Magento endpoint) | Frontend + infra | See [live-audit-report.md](./live-audit-report.md) section 5.1. Same cookie the tag uses. |
| B2 | CJ conversion record | Backend (Kamalesh) | On order placement (for example `sales_order_place_after`), create a record keyed by **website + order increment ID** holding the `cje` value read from the request cookie, the capture time, the payload hash and delivery state. Magento pages run on the same host, so the cookie is sent with checkout requests. The same record stops the browser `cj_purchase_ready` push from repeating on refresh. |
| B3 | Send job | Backend | Queue consumer builds the payload with the **same CJ order mapper** that feeds `cj_purchase_ready` (design section 4), from the order record, and calls CJ. Only orders with a stored `cje` value are sent (CJ fails orders with no `cjEvent`). Virtual orders (no shipping address) must not fail. |
| B4 | Same values as the tag | Backend | Because the browser and server payloads come from one mapper, `orderId`, `amount`, `discount`, SKUs and prices match by construction, including the agreed frame + lens item representation (design Q13). Use the order increment ID in both. |
| B5 | `eventTime` | Backend | Order creation time in UTC, ISO 8601 (for example `2026-12-15T23:10:05Z`). Must not be in the future. |
| B6 | Logging and retry | Backend | Store CJ's response on the conversion record (API `submissionId`, or the S2S "received" reply). Retry non-200 responses with back-off; never resend an order marked delivered. **Release gate:** keep the sender switched off until CJ confirms the endpoint and de-duplication for the account. |
| B7 | Secret handling | Backend / DevOps | The API's Personal Access Token lives in Magento's encrypted config or a secrets store, never in front-end code or the repo. |
| B8 | Consent | Legal decision | Server-side sending skips the browser's consent tools. If Legal rules that a CJ opt-out applies (report R9), save the customer's OneTrust state (groups 4 and `SSPD_BG`) on the order at checkout and skip the send when opted out. |
| B9 | Same data hygiene as the tag | Backend | No email, name, `userId`, insurance or exam data in the payload. |

Example API payload for AB (values illustrative):

```graphql
mutation {
  createOrders(newOrders: [{
    enterpriseId: 1603199,
    actionTrackerId: 524832,
    eventTime: "2026-12-15T23:10:05Z",
    orderId: "100045",
    cjEvent: "a2d5f1109a2b11ef9b21002590943fe4",
    amount: 149.98,
    discount: 0.00,
    coupon: "HOLIDAY20",
    currency: "USD",
    items: [
      { sku: "AB-FRAME-1234", unitPrice: 79.99, quantity: 1, discount: 10.00 },
      { sku: "AB-LENS-SV",    unitPrice: 39.99, quantity: 2, discount: 0.00 }
    ]
  }]) {
    orders { submissionId orderId }
    errors { message fields }
  }
}
```

## 4. How to test it (staging, then production)

### 4.1 Before you start

1. **Test link.** Ask Geoff for a link to the staging URL, or create one yourself: CJ Account Manager > Account > **Tag Testing** > Create Test Link > enter the https staging URL > Save > **Place Test Order**. Each click opens the site with a **new `cjevent`**.
2. **Endpoint.** While AB is still onboarding (not live on CJ), CJ says to send test orders to the **live** endpoint `tracking.api.cj.com/graphql`; they are routed for review and pay nothing. **After go-live, use `tracking.api.cj.com/graphqltest`** for QA. Test orders sent to the live endpoint after go-live become real commissions and must be cancelled with `cancelOrders`.
3. **Tools.** Browser DevTools (Application > Cookies, Network), GTM Preview, access to the Magento admin order view and the CJ send log, and a way to block a domain (DevTools > Network > Block request domain, or an ad blocker).
4. **Results take time.** Allow 15 to 20 minutes for the tag and up to an hour for the API before checking CJ's **Commission Detail** report (or the Commission Detail API). Geoff validates S2S and API submissions on CJ's side.

### 4.2 Test cases

CJ's retail scenarios require **at least 2 products, one with quantity 2**, and a screenshot of the confirmation page showing order ID, product prices, discounts and taxes. Keep a sheet of order ID, `cjevent`, amount, discount, items and the CJ response for each test.

| # | Scenario | Steps | Expected |
|---|---|---|---|
| C1 | No discount, both paths on | Test link > 2 products (one qty 2) > place order | Cookie `cje` = link's `cjevent`; order record has `cj_event` = same value; tag request to `mczbf.com`; server log shows one CJ call with `submissionId`; CJ shows **one** order (de-duplicated). |
| C2 | Whole-order discount | As C1 with a cart-wide coupon | Order `discount` sent once; amounts match the confirmation page in tag and server payloads. |
| C3 | Item-level discount | As C1 with an item coupon | Item `discount` on the right SKU; order `discount` 0. |
| C4 | Both discount types | Item + cart coupon | Both levels populated, no double counting; CJ amount = confirmation subtotal before tax and shipping. |
| C5 | **Tag blocked** (the reason this exists) | Block `mczbf.com` in DevTools, then test link > order | No tag request; server call still sent; CJ records the order. Proves the backup works. |
| C6 | **Server call off** | Disable the queue consumer (staging only) > test link > order | Tag alone records the order. Re-enable and process the queue: no duplicate in CJ. |
| C7 | No affiliate click | Open staging directly (no `cjevent`) > order | `cj_event` empty on the order; **no** server call; tag fires with empty `cjeventOrder`; nothing attributed. |
| C8 | Last click wins | Click test link A, then test link B > order | Cookie and order hold B's `cjevent`; CJ credits B. |
| C9 | Returning visitor | Test link > leave > come back days later (or keep the cookie and use a new tab) > order | Cookie still present (13-month expiry); order attributed. |
| C10 | Retry | Make CJ unreachable (wrong host in staging config) > order > restore | Job retries and succeeds once; one `submissionId`; no duplicate. |
| C11 | Opt-out (if Legal requires) | Turn off OneTrust groups 4 / `SSPD_BG` > test link > order | No tag and no server call. |
| C12 | Payload hygiene | Inspect the logged payload | No email, name, customer ID, insurance or exam fields; SKUs only letters, digits, `-`, `_`. |

### 4.3 What "pass" looks like

- Every test order with a click shows **once** in CJ's Commission Detail with the right amount and items.
- C5 proves the server path alone is enough; C6 proves the tag alone is enough.
- Server sends = orders with `cj_event` (no gaps, no extras); every send has a stored `submissionId`.
- Geoff signs off, then CJ tests production before the program goes live.

### 4.4 After go-live

- Weekly parity check: orders with `cj_event` in Magento vs. orders in CJ's Commission Detail. A growing gap between "tag seen" and "server seen" shows how much the tag alone would have missed.
- Cancellations and returns use the same API (`cancelOrders`, restatements) keyed on `orderId`.
