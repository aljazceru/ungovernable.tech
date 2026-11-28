---
title: "Value for Value"
slug: value-for-value
type: explainer
pillars: ["money", "identity"]
description: "Paying strangers without a platform: Nostr zaps (NIP-57), Nostr Wallet Connect (NIP-47) and the Podcasting 2.0 value tag, and their shared weakness."
dek: "Three ways to pay a stranger without a platform: NIP-57 zaps inside Nostr, NIP-47 Nostr Wallet Connect as the wallet-connection standard underneath them, and the Podcasting 2.0 podcast:value tag that carries the same idea into RSS."
updated: 2026-11-22
created: 2026-11-22
origin: vault
source: "06-Financial-Sovereignty/Value for Value.md"
aliases: ["value-for-value", "Value 4 Value", "value4value", "NIP-47", "Nostr Wallet Connect", "NWC", "NIP-57", "zaps", "podcast:value"]
tags: ["financial", "lightning", "nostr", "bitcoin", "self-custody", "privacy", "explainer"]
related: ["lightning-network", "cashu-ecash", "p2p-markets-nostr-lightning", "lnbits"]
---

*Three ways to pay a stranger without a platform: NIP-57 zaps inside Nostr, NIP-47 Nostr Wallet Connect as the wallet-connection standard underneath them, and the Podcasting 2.0 `podcast:value` tag that carries the same idea into RSS. They share one threat model and one weakness — the payment rail is decentralized, the *receipt* is not proof. Facts below were read on 2026-11-22 from `nostr-protocol/nips` (NIP-47, NIP-57, NIP-59, NIP-60, NIP-98), the `nostr-wallet-connect/nwc` extension repository, `Podcastindex-org/podcast-namespace`, `lnurl/luds` (LUD-05, LUD-06, LUD-16), the `getAlby/awesome-nwc` index, and from live Nostr relay measurements taken on three public relays. Not legal advice. Not investment advice.*

Companion notes: [P2P Markets over Nostr and Lightning](/kb/p2p-markets-nostr-lightning/) for marketplaces and escrow over the same rails, [Lightning Network Deep Dive](/kb/lightning-network/) for the channel layer underneath, [Cashu and Chaumian Ecash](/kb/cashu-ecash/) for the mint-based alternative to zaps, [Payjoin and Ark](/kb/payjoin-and-ark/) for the privacy-preserving side of a Bitcoin payment, and [Nostr Deep Dive](/kb/nostr-protocol/) for what relays see.

## Summary

| | NIP-57 zaps | NIP-47 NWC | Podcasting 2.0 `podcast:value` |
|---|---|---|---|
| What it is | A record of a Lightning payment between Nostr users, plus a comment | A protocol for an app to drive a remote Lightning wallet | An RSS tag naming where a listener's money should go during playback |
| Core events | kind `9734` zap request, kind `9735` zap receipt | kind `13194` info, `23194` request, `23195` response | `<podcast:value>` with `<podcast:valueRecipient>` children |
| Transport | LNURL-pay callback over HTTPS, then Nostr relays for the receipt | E2E-encrypted Nostr DMs over a relay | Plain RSS. No relay, no Nostr, no wallet |
| Who holds the money | The recipient's LNURL server / node | A wallet service (custodial or a bridge to your own node) | The recipient's Lightning Address or node |
| What proves payment | **Nothing.** The receipt is a self-signed claim | The `preimage` in the response | **Nothing.** No receipt at all |
| Status in the spec | `draft` `optional` | `draft` `optional` | Podcast Namespace, 495 stars, CC0-1.0, not a Nostr NIP |
| Measured activity 2026-11-22 | 1,500 receipts / 128 distinct publishers sampled; 1,036 zap requests from 124 distinct senders | 1,104 info events from 1,003 distinct wallet-service pubkeys | 8 applications listed as supporting `<podcast:value>` |

The one-line version: **NIP-47 is the wallet socket, NIP-57 is the payment record, and `podcast:value` is the same idea aimed at podcast RSS.** A creator can now take money without a platform, a processor, an account, or a KYC form — but in all three cases the thing that proves the money moved is a statement by the party being paid.

## NIP-47 — Nostr Wallet Connect: the wallet socket

NIP-47 was simplified on 2026-08-01 (PR #2419, merged by frnandu), which split the core protocol from a family of optional extensions maintained in a separate `nostr-wallet-connect/nwc` repository (created 2026-07-02, last push 2026-11-05, 5 stars, 8 open issues). That repository reserves `01.md` for a future standalone core spec and starts extensions at `02.md`.

### The shape of it

The spec's own framing is worth quoting because it is unusually honest about the privacy properties: communication between a **client** and a **wallet service** happens "by the means of E2E-encrypted direct messages over a nostr relay. The relay knows the kinds and tags of notes, but not the content of the encrypted payloads."

Critically, **the user's identity key is not used**, "to avoid linking payment activity to the user. Ideally unique keys are used for each individual connection." The connection URI carries the client's own secret, so the wallet service learns about the connection but not which of the user's identities is paying.

Three event kinds:

- `13194` — **info**, a replaceable event published by the wallet service listing supported capabilities as space-separated plaintext (`pay_invoice get_balance make_invoice lookup_invoice get_info`), with optional `encryption` and `extensions` tags.
- `23194` — **request**, from client to wallet service.
- `23195` — **response**, back to the client, carrying an `e` tag referencing the request.

### The connection URI is a bearer credential

The URI scheme is `nostr+walletconnect://<wallet-service-pubkey>?relay=...&secret=...&lud16=...`. The `secret` is a 32-byte random hex value that the client "MUST use to sign events and encrypt payloads." The spec's justification for it is worth keeping: "Authorization does not require passing keys back and forth… The key is harder to leak since it is not shown to the user and backed up. It improves privacy because the user's main key would not be linked to their payments."

That last sentence is the vulnerability. The URI is a bearer token for spending authority, and it is designed to be copied, pasted, QR-scanned, and backed up. Anyone holding it can request payments from the wallet within its granted scope.

### Encryption negotiation, and the legacy path

The wallet service advertises supported schemes in an `encryption` tag on the info event, e.g. `nip44_v2 nip04`. The client picks the best mutually supported one. The spec's table is blunt about the fallback: `nip44_v2` is "Required"; `nip04` is "Deprecated and only here for backward compatibility"; and **`<not present>` means NIP-04**. The absence of the tag implies NIP-04.

NIP-04 is the old unauthenticated ChaCha20 scheme, replaced by NIP-44's versioned, HMAC-authenticated v2 cipher. A live measurement on 2026-11-22 shows the deprecation is not yet finished: of **1,104 NWC info events** sampled across three relays, **208 (18%) carried no `encryption` tag at all**, which under the spec's own rule means those wallet services only speak NIP-04. Only **5 events advertised `nip44_v2` alone**. A further **9 events had a JSON-shaped `content`** instead of the space-separated plaintext the spec requires — a non-conformant variant that a strict client would mis-parse.

### Measured capability spread

From the same 1,104-event sample (1,003 distinct wallet-service pubkeys):

| Capability | Events advertising it |
|---|---|
| `get_info` | 596 |
| `make_invoice` | 584 |
| `get_balance` | 568 |
| `pay_invoice` | 560 |
| `list_transactions` | 541 |
| `lookup_invoice` | 475 |
| `get_budget` | 161 |
| `multi_pay_invoice` | 106 |
| `notifications` | 104 |
| `make_hold_invoice` / `settle_hold_invoice` / `cancel_hold_invoice` | 52 each |
| `pay` / `receive` / `make_offer` (BOLT12, BIP-321) | 34 / 44 / 44 |
| `pay_keysend` | 12 |
| `sign_message` | 7 |

Two things stand out. First, **`multi_pay_invoice` is not in the NIP-47 core spec at all** — it appears in 106 live info events, so it is a de-facto extension with no written spec, which is exactly the condition that produces interop bugs. Second, the extension-advertising sets are fragmented: the most common `extensions` tag value was `03 05 06 08 09 12 321` (17 events) and `02 03 05 06 08 09 12 321` (15 events). A client that supports only a subset must discover what is granted from the `get_info` response, as NWC-08 requires — it cannot assume.

### The extension family (NWC-02 … NWC-321)

| Spec | Title | What it adds |
|---|---|---|
| NWC-02 | Notifications | Notification discovery and transport; `payment_received`, `payment_sent` |
| NWC-03 | Hold Invoices | `make_hold_invoice`, `cancel_hold_invoice`, `settle_hold_invoice` |
| NWC-04 | Keysend Payments | `pay_keysend` |
| NWC-05 | Transaction History | `list_transactions` |
| NWC-06 | Metadata Conventions | Common metadata keys and limits |
| NWC-07 | Deep Links | Mobile pairing deep-link conventions |
| NWC-08 | Client-Initiated Connection Creation | 1-click: the client generates its own secret; authorization page or Nostr auth URI |
| NWC-09 | Payment Lookup | `lookup_payment` and a common payment-record envelope |
| NWC-12 | BOLT12 Offers | `make_offer` and BOLT12 details for `lookup_payment` |
| NWC-13 | Connection Budgets | `get_budget` — a per-connection spending limit, queried separately from `get_balance` |
| NWC-321 | BIP-321 Lightning Payments | `pay` and `receive` over BIP-321 URIs, mixing BOLT11 and BOLT12 |

**NWC-08 is the most consequential**, because it removes the paste-the-secret step. The client generates a fresh keypair and a `state` value with at least 128 bits of entropy, and the secret never leaves the client. It also lets the client *ask* for limits: `max_amount` (cumulative outgoing millisatoshis per period), `renewal_period` (`never`, `daily`, `weekly`, `monthly`, `yearly`), `expires_at`, `request_methods` versus `optional_request_methods`, `notification_types`, and `isolated=true` for a sub-wallet with its own balance.

The wallet service's obligations are strict, and they are the actual security boundary:

- "If `request_methods` is present, the wallet service MUST grant every listed method or decline the connection request."
- "If `max_amount` is present, the wallet service MUST enforce it with the requested `renewal_period` or decline the connection request; **it MUST NOT silently create a connection without the requested spending limit**."
- "The wallet service MUST ensure concurrent payments cannot collectively exceed `max_amount`."
- "The wallet service MUST NOT grant request methods or notification types the client did not request."

**NWC-13** adds the read side: `get_budget` returns the budget used, the total limit, and the renewal schedule. The spec is explicit that "Permission to call `get_budget` MUST be independent of permission to call `get_balance`" and that "The response MUST describe only the requesting connection's budget" — so an app can show its own allowance without learning the wallet's balance. Note this means a budget is *disclosed*, not enforced by the protocol; enforcement lives in the wallet service, and a user must trust that the service honours it.

**NWC-321** is the newest and the least mature: it depends on BIP-321 payment URIs, which can carry `lightning` (BOLT11) and `lno` (BOLT12) instructions in one URI. The spec requires the wallet to "make sure that the Bitcoin network matches before payment" and to reject a URI for a different network, to select and pay only one instruction, and — notably — to "apply the BIP-321 rules for `pop` and `req-pop`. The NWC response does not replace a required proof-of-payment callback." A wallet that cannot safely open a `req-pop` URI "MUST reject the request before payment."

## NIP-57 — zaps: a payment record, not a payment proof

NIP-57 defines two events. The `9734` **zap request** is a signed event that is *not* published to relays; it is sent to the recipient's LNURL-pay callback URL as a GET parameter. The `9735` **zap receipt** is published to the relays the request named.

The spec is unusually direct about what a receipt is worth:

> "The zap receipt is **not a proof of payment**, all it proves is that some nostr user fetched an invoice. The existence of the zap receipt implies the invoice as paid, but it could be a lie given a rogue implementation."

And on the optional `preimage` tag:

> "This isn't really a payment proof, there is no real way to prove that the invoice is real or has been paid. You are trusting the author of the zap receipt for the legitimacy of the payment."

The receipt carries a `bolt11` tag with the description-hash invoice, a `description` tag with the JSON-encoded request, and optionally a `preimage`. Clients MUST validate: the receipt's `pubkey` must equal the `nostrPubkey` the LNURL server published at `/.well-known/lnurlp/<user>`; the invoice amount must equal the request's `amount` tag; and the request's `lnurl` tag should equal the recipient's LNURL.

The flow requires the LNURL server to publish `nostrPubkey` and set `allowsNostr` to true at its well-known endpoint. The `description` field of the invoice must contain **the zap request note and this note only** — "No additional lnurl metadata is included in the description."

### Measured activity

Sampled on 2026-11-22 from three public relays (`nostr.mom`, `nos.lol`, `relay.primal.net`):

| | Zap receipts (9735) | Zap requests (9734) |
|---|---|---|
| Events retrieved | 1,500 | 1,036 |
| Distinct pubkeys | 128 publishers | 124 senders |
| Carry `bolt11` | 1,491 | — |
| Carry `description` | 1,498 | — |
| Carry `preimage` | 888 (59%) | — |
| Carry `P` (sender) tag | 1,359 | — |
| `created_at` range | 2026-11-20 → 2026-11-22 | 2026-03 → 2026-11 |

Decoded BOLT11 amounts across 992 receipts with a parseable invoice: minimum 10 sat, median 21,000 sat, 90th percentile 77,000 sat, maximum 11,628,000 sat, total 118,100,230 sat (≈118.1 BTC) across the sample. The distribution is bimodal in practice — a small mass of 1,000-sat tips and a long tail of five-figure amounts that look like boosts and tips to specific high-traffic posts.

The 59% `preimage` rate is worth pausing on. Since the preimage is the only field that could indicate a settled invoice rather than a claimed one, its absence in 41% of receipts means those receipts carry no payment evidence at all.

### A spec-compliance finding

NIP-57 states that the `9734` zap request "is **not** published to relays, but is instead sent to a recipient's lnurl pay callback url." Yet **1,036 kind-9734 events were retrieved from three public relays on 2026-11-22**, from 124 distinct senders, with `created_at` spread across March through November 2026 — 503 in October 2026 alone.

The sampled events carry the expected `p`, `amount`, `relays` and `k` tags, so they are well-formed zap requests, not a different kind. At least some implementations publish requests to relays in addition to sending them to the callback, which the spec does not describe.

The privacy consequence is direct: a zap request names the recipient, the amount, the target event, and the sender. If it is on a public relay, anyone can see *who paid whom how much for what* — including the payment comment, which is where the sender's words live. NIP-57's own Future Work section anticipates the fix ("Zaps can be extended to be more private by encrypting `zap request` notes to the target user, but for simplicity it has been left out of this initial draft"), and there is no such encryption in the spec today.

Related: PR #556 "NIP-57 - Zap Proofs / Partially complete zap receipts" (Egge21M), which would add a complete-receipt companion event, was **still open, not merged** as of 2026-11-22 (last updated 2026-11-07). PR #2112 "NIP-47: Add support for Arkade and non-BOLT11 addresses" (LastDegenBtc) was **closed without merging** on 2026-10-07 — so Arkade support is not in NIP-47, and BOLT12 support arrives only via the NWC-12/NWC-321 extensions rather than the core spec.

## Podcasting 2.0 `podcast:value` — the same idea in RSS

The Podcast Namespace (`Podcastindex-org/podcast-namespace`, 495 stars, CC0-1.0, last push 2026-10-10) extends RSS 2.0 with a value block. It is not a Nostr NIP and does not involve relays.

The companion specification is **version 1.4 by Dave Jones, with Gigi (dergigi), Evan Feenstra and Paul Itoi, dated 1 September 2021**. Its stated purpose is to give podcasters "a way to receive direct payments from their audience in response to the action of viewing or listening to a created work" using "Layer 2 cryptocurrency networks like Lightning" so that "near real-time micropayments can be directly sent from listener or viewer to the creator **without the need for a payment processor or other 'middle men'**."

### Play-to-pay, and the one-minute interval

The model is explicitly "Play-to-pay, rather than the traditional Pay-to-play paywall approach." When a listener presses play on an episode whose feed carries a value block, a compatible app "will be expected to begin streaming micro-payments to the designated recipients on a time interval." Two rules make this workable:

- "The amount of each payment can be any amount the listener chooses, including zero. If the listener chooses not to pay to listen to this media, then the app can ignore the value block of that feed."
- "The 'time interval' for calculating payments is **always 1 minute**… if the micro-payment is sent every 15 minutes, it should be calculated as 15 payments batched together in a single transaction."

Playback speed does not affect the calculation — "the minutes that make up the total runtime of the content." So a 60-minute episode at 2× offers one hour of micro-payment value, not two.

### The three tags

**`<podcast:value>`** — the parent. `type` (required) is the service slug of the cryptocurrency or protocol layer; `method` (required) is the transport; `suggested` (optional) is an advisory amount. It may appear at `<channel>` level or `<item>` level, where it overrides the channel-level block for that episode.

**`<podcast:valueRecipient>`** — the children, with no limit on count. `type` (required) is either `node` (a hex-encoded Lightning node pubkey) or `lnaddress` (an email-like Lightning Address). `address` (required) is the receiving address. `split` (required) is the recipient's share count. `name` is recommended. `fee` (optional) marks a recipient whose share is a hosting provider's fee. `customKey`/`customValue` (optional) pass a custom record along with the payment.

**`<podcast:valueTimeSplit>`** — the interesting one. It allows the split to change during playback: `startTime` (required, seconds) and `duration` (required) define a window, with alternative recipients. It can also point at a `<podcast:remoteItem>` with a `remotePercentage`. This is what lets a show route a tip to whoever is being interviewed during a specific segment. The spec is precise about precedence: "Fees from the default `<podcast:valueRecipient>` tags should remain to be calculated before anything is taken out from `<podcast:valueTimeSplit>`," and when referencing a remote value block, "only the root level block splits should be used."

The registered value slugs (`valueslugs.txt`) are `bitcoin`, `lightning`, `keysend`, `lnaddress`, `amp`, `wallet`, `node` — a small list, of which `lightning` is the only type "currently in active use."

### The keysend → Lightning Address pivot

This is the sharpest thing in the whole spec, and it is a lesson about how real deployments kill a technically elegant design. The namespace's own metadata document states it plainly:

> "Originally the `<podcast:value>` spec used keysend to facilitate payments. However there is now consensus within the Podcasting 2.0 community that **keysend is not a long-term solution because many of the most popular Lightning Wallets such as Strike, CashApp, Primal, Wallet of Satoshi do not support it**."

Keysend is attractive because it needs no invoice — the sender pays a node pubkey directly with a custom record. But the wallets ordinary listeners actually use do not implement it. So the spec moved to `type="lightning"` with `method="lnaddress"`, and podcasters publish a Lightning Address instead of a node pubkey.

The Lightning Address path resolves through LNURL: for `user@domain`, the wallet fetches `https://domain/.well-known/lnurlp/user` (LUD-16), which returns a `payRequest` with a callback, `minSendable`/`maxSendable`, and a `metadata` array. For keysend, the companion document specifies `https://example.com/.well-known/keysend/<username>`. Both live endpoints were checked on 2026-11-22:

- `https://getalby.com/.well-known/lnurlp/dan` returned `{"status":"OK","tag":"payRequest",...,"nostrPubkey":"79f00d3f5a19ec806189fcab03c1be4ff81d18ee4f653c88fac41...}` — note the `nostrPubkey`, which is exactly the field NIP-57 requires for zap receipts.
- `https://fountain.fm/.well-known/lnurlp/merryoscar` returned `"allowsNostr":true,"nostrPubkey":"6538925ebfb661f418d8c7d074bee2e8afd778701dd89070c2da936d571e55c3"`.

So the same LNURL infrastructure serves zaps, Lightning Addresses, and podcast value blocks. That convergence is the reason a podcast feed can carry a `podcast:value` and a Nostr profile can carry a `lud16` and end up in the same wallet.

### Metadata over Lightning Address: the 200-character constraint

The problem with Lightning Addresses is that "Lightning Address payments have a maximum description size of around 200 characters." That is not enough for episode metadata plus a sender message. The namespace's answer is the `rss::payment` convention: a prefix in the payment comment field plus an HTTP header carrying the full metadata.

```
rss::payment::boost https://fountain.fm/show/2JCkApiUwyBj2eOG7JJI?payment=DBBhBwUise1bcfoHRCC3 Great episode!
```

The linked URL returns an `x-rss-payment` HTTP header containing URI-encoded JSON with the full structured metadata — show/episode identity, sender info, and message. The design goal is stated as: "for sending wallets — should work out of the box without requiring any changes," and for receiving wallets "should give users some basic information about what the payment is related to without the wallet needing to make any changes."

This is a genuinely good protocol decision: it degrades to a readable comment on any wallet, and only wallets that opt in get the structured version.

### Who actually supports it

The namespace's own `element-support.md` lists eight applications under `<podcast:value>`: Castos, RSS Blue, Alby, RSS.com, CastGarden, Podhome, blubrry, and the PowerPress WordPress Plugin. Host-side support (blubrry/PowerPress) is what makes the tag reachable for most independent podcasters without touching their host.

The `type` list is broader than the receiver-type list. `valueRecipient` types are only `node` and `lnaddress`; the parent `type` attribute can be `lightning`, `bitcoin`, or others from the slug list.

### The macro-economic framing

Podhome's own V4V documentation states the version of this that reaches listeners: "Value 4 Value means that your listeners can contribute to your show with **Time, Talent or Treasure**." The money path is the "Treasure" branch — "for podcasting (at the moment), Value 4 Value monetization uses Bitcoin Lightning to send small pieces of Bitcoin (called satoshis, or sats) from listeners to you."

Note the parenthetical. Value-for-value in podcasting is not primarily a money system; it is a *framework* in which the money branch is one of several ways to reciprocate. The framework is what a creator adopts; the Lightning wallet is an implementation detail of the Treasure branch. That framing explains why the `podcast:value` spec supports a `split` with named recipients like "Alice (Podcaster)", "Carol (Producer)" and "Hosting Provider" — the value block is a revenue-split declaration, and Lightning is one transport for it.

## Where the three meet, and where they diverge

| | Zaps (NIP-57) | NWC (NIP-47) | `podcast:value` |
|---|---|---|---|
| Discovery | Recipient's `lud16` or LNURL | Wallet service's info event | RSS feed, read by any app |
| Identity of payer | Nostr pubkey, in a `P` tag on the receipt | Ephemeral per-connection key, not linked to identity | Whatever the wallet's address says |
| Amount decided by | Sender, in millisats | Sender, or `make_invoice` | App proposes `suggested`; listener may pay zero |
| Comment channel | `9734` content field | NWC-06 metadata conventions | Lightning Address comment, ~200 chars |
| Comment privacy | **Not encrypted** in the spec; request not meant to be public | NIP-44 encrypted | Plain text in the payment comment |
| Proof of payment | None — self-signed receipt | `preimage` in the response | None |
| Fee split | N/A | N/A | `split` shares + `fee` flag |
| Server in the middle | LNURL server (usually the recipient's) | Wallet service | None, unless the recipient's Address provider is custodial |

The three rails are complementary rather than competing, and they compose in a specific order: a podcast feed advertises `podcast:value` with a Lightning Address; the listener's podcast app resolves that Address over LNURL; the wallet pays via Lightning; and a NIP-57-capable listener can additionally leave a signed zap record on Nostr for the same creator. The `nostrPubkey` field at the LNURL endpoint is the join point — it is what lets a zap receipt be validated against the same identity that receives podcast payments.

## Trade-offs

| You want | You pay |
|----------|---------|
| Creator income with no platform, no processor, no account | No chargeback, no refunds, no customer support, and no proof the money arrived |
| A payment record visible in a public protocol | The recipient's own server signs the receipt — a rogue implementation can lie |
| An app that can drive a wallet without touching funds | A bearer credential (the NWC secret) that grants spending authority inside its scope |
| Per-app spending limits and expiry on that credential | Enforcement is by the wallet service, not by the protocol — you must trust it honours `max_amount` |
| Privacy of the payer identity from the payment rail | The relay still sees event kinds, tags, sizes and timing; the secret link is one stolen URI away |
| Payments from listeners who have no Lightning wallet | The keysend route was abandoned for exactly this reason; `lnaddress` needs a Lightning-Address-capable wallet |
| Splitting a payment among several recipients in one feed | Splits are declared in the feed, so the recipient set is public and the split is fixed by the publisher |
| No fee on the payment | The LNURL server and the node each take their cut before the recipient sees anything |

## Attack surface

| What fails or leaks | Why | What actually helps |
|--------------------|-----|---------------------|
| Anyone drains the connected wallet | The NWC `secret` is a bearer token in a URI meant to be copied and backed up | NWC-08 client-initiated connections so the secret never leaves the app; per-connection `max_amount`, `renewal_period` and `expires_at`; NWC-13 `get_budget` to see the allowance |
| A malicious app gets more than it asked for | Wallet services that over-grant methods or ignore `max_amount` | Treat the NWC-08 confirmation page as the trust boundary; check `get_info` for the granted method set; prefer services that refuse connections they cannot constrain |
| Encrypted payloads still leak | The relay sees kinds, tags, sizes and timing even though it cannot read the content | Run your own relay, or one that authenticates; note NIP-47 says using a custodial service's own relay "might make sense… The relay may then enforce authentication to prevent metadata leaks" |
| Deprecated encryption in the wild | 18% of sampled info events had no `encryption` tag, which the spec says means NIP-04 only | Prefer a wallet service that advertises `nip44_v2`; treat NIP-04 traffic as unverified |
| A rogue client mis-parses a non-conformant info event | 9 sampled events used JSON-shaped `content` instead of the spec's plaintext | Client-side tolerant parsing; do not assume `content` is space-separated without validating |
| `multi_pay_invoice` behaves differently per implementation | It is live in 106 wallet services and specified nowhere | Treat undocumented capabilities as unsupported until a spec exists |
| A false zap receipt is accepted as payment | NIP-57 says in terms that the receipt "could be a lie given a rogue implementation" | Validate the receipt's `pubkey` against the LNURL server's `nostrPubkey`; cross-check the `bolt11` invoice against the node; treat a missing `preimage` as unproven (41% of sampled receipts) |
| Payment comments leak who paid whom | 1,036 `9734` requests were found on public relays, though the spec says they are not published there | Do not put identifying text in a zap comment; expect the amount and target to be visible if a client publishes the request; the spec's own fix (encrypting the request to the recipient) is not implemented |
| Recipient identity is deanonymised by the payment rail | The LNURL server learns the payer's IP from the callback request | Use a wallet that routes through Tor or a proxy; be aware the LNURL server is a real third party even when it is "yours" |
| A podcast value block declares a split the creator cannot change | `split` and `fee` are static in the feed | Audit the feed's value block; a host-side change is the only way to change the split |
| Keysends reach nobody | `keysend` is not supported by Strike, CashApp, Primal or Wallet of Satoshi | Use `lnaddress`; treat keysend as a legacy path |
| Lightning Address metadata is truncated | Description fields cap at roughly 200 characters | Use the `rss::payment` convention so full metadata travels in the `x-rss-payment` header, not the comment |

## Evidence at a glance

| Claim | Source | Date read or published | What it supports |
|-------|--------|------------------------|------------------|
| NIP-47 is `draft` `optional`; three kinds 13194 / 23194 / 23195; info content is space-separated capabilities; `encryption` tag with `nip44_v2` / `nip04`; absence of tag implies NIP-04; error codes RATE_LIMITED, NOT_IMPLEMENTED, INSUFFICIENT_BALANCE, QUOTA_EXCEEDED, RESTRICTED, UNAUTHORIZED, INTERNAL, UNSUPPORTED_ENCRYPTION, OTHER; core commands `pay_invoice`, `make_invoice`, `lookup_invoice`, `get_balance`, `get_info` | [NIP-47](https://github.com/nostr-protocol/nips/blob/master/47.md) | Read 2026-11-22 | The core protocol, the encryption negotiation, and the error taxonomy |
| The relay "knows the kinds and tags of notes, but not the content of the encrypted payloads"; the user's identity key is not used; unique keys per connection are preferred | [NIP-47](https://github.com/nostr-protocol/nips/blob/master/47.md) | Read 2026-11-22 | The privacy model and its limits |
| The URI carries the client's `secret` (32-byte random hex); "the key is harder to leak since it is not shown to the user and backed up"; "improves privacy because the user's main key would not be linked to their payments" | [NIP-47](https://github.com/nostr-protocol/nips/blob/master/47.md) | Read 2026-11-22 | The bearer-credential property |
| PR #2419 "NIP-47: simplify core spec and introduce extensions" merged 2026-08-01 | [nostr-protocol/nips PR #2419](https://github.com/nostr-protocol/nips/pull/2419) | Merged 2026-08-01; read 2026-11-22 | The split of core spec from extensions |
| The `nostr-wallet-connect/nwc` repo was created 2026-07-02, last pushed 2026-11-05, 5 stars, 8 open issues; files 02–09, 12, 13, 321; `01.md` reserved for a future core spec | [nostr-wallet-connect/nwc](https://github.com/nostr-wallet-connect/nwc) | Read 2026-11-22 | The extension family's existence and shape |
| NWC-08: client generates its own secret; `max_amount` MUST be enforced or the connection declined; "it MUST NOT silently create a connection without the requested spending limit"; concurrent payments must not collectively exceed `max_amount`; `renewal_period` of never/daily/weekly/monthly/yearly; `isolated=true`; `state` with ≥128 bits of entropy | [NWC-08](https://github.com/nostr-wallet-connect/nwc/blob/main/08.md) | Read 2026-11-22 | The 1-click flow and the enforcement obligations |
| NWC-13: `get_budget`; "Permission to call `get_budget` MUST be independent of permission to call `get_balance`"; the response describes only the requesting connection's budget | [NWC-13](https://github.com/nostr-wallet-connect/nwc/blob/main/13.md) | Read 2026-11-22 | Per-connection budget disclosure |
| NWC-321: BIP-321 `pay`/`receive`; must check the Bitcoin network matches; must apply `pop`/`req-pop` rules; must reject before payment if a `req-pop` URI cannot be opened safely | [NWC-321](https://github.com/nostr-wallet-connect/nwc/blob/main/321.md) | Read 2026-11-22 | The newest extension and its safety rules |
| NIP-57: kinds 9734 and 9735; the request "is not published to relays"; validation steps D1–D8; receipt tags `bolt11`, `description`, optional `preimage`; "The zap receipt is not a proof of payment"; "You are trusting the author of the zap receipt"; the `zap` tag with weights for splitting | [NIP-57](https://github.com/nostr-protocol/nips/blob/master/57.md) | Read 2026-11-22 | The zap protocol and its explicit trust model |
| NIP-57 Future Work: "Zaps can be extended to be more private by encrypting `zap request` notes to the target user, but for simplicity it has been left out of this initial draft" | [NIP-57](https://github.com/nostr-protocol/nips/blob/master/57.md) | Read 2026-11-22 | The known privacy gap in zap requests |
| PR #556 "NIP-57 - Zap Proofs / Partially complete zap receipts" is **open, not merged** (last updated 2026-11-07) | [nostr-protocol/nips PR #556](https://github.com/nostr-protocol/nips/pull/556) | Read 2026-11-22 | Corrects an earlier vault claim that it had merged |
| PR #2112 "NIP-47: Add support for Arkade and non-BOLT11 addresses" was **closed without merging** (updated 2026-10-07) | [nostr-protocol/nips PR #2112](https://github.com/nostr-protocol/nips/pull/2112) | Read 2026-11-22 | Arkade is not in NIP-47 |
| Live relay measurement, 2026-11-22, three relays: 1,500 zap receipts from 128 distinct publishers; 1,491 with `bolt11`; 1,498 with `description`; 888 (59%) with `preimage`; 1,359 with a `P` sender tag; receipts dated 2026-11-20→22 | Direct `["REQ","g",{"kinds":[9735],"limit":500}]` over `wss://nostr.mom`, `wss://nos.lol`, `wss://relay.primal.net` | Measured 2026-11-22 | Zap receipt volume and field completeness |
| Same measurement: 1,036 kind-9734 zap **requests** retrieved from public relays, 124 distinct senders, months 2026-03 → 2026-11, 503 in October 2026 alone, carrying the expected `p`/`amount`/`relays`/`k` tags | Same direct relay query, kind 9734 | Measured 2026-11-22 | The spec-compliance gap: requests appear on relays although the spec says they are not published there |
| Same measurement: BOLT11 amounts across 992 parseable receipts — min 10 sat, median 21,000 sat, p90 77,000 sat, max 11,628,000 sat, total 118,100,230 sat | Same direct relay query, decoded from `bolt11` tags | Measured 2026-11-22 | The value distribution of zaps |
| Same measurement: 1,104 NWC info events from 1,003 distinct pubkeys; **208 (18%) with no `encryption` tag** (⇒ NIP-04 only per spec); 5 advertising `nip44_v2` alone; 9 with JSON-shaped non-conformant `content`; `multi_pay_invoice` in 106 events though it is in no spec; top extension sets `03 05 06 08 09 12 321` (17) and `02 03 05 06 08 09 12 321` (15) | Same direct relay query, kind 13194 | Measured 2026-11-22 | NWC deployment size, encryption drift, and spec gaps |
| The Podcast Namespace value block is "version 1.4 by Dave Jones with Gigi, Evan Feenstra & Paul Itoi, September 1st, 2021"; play-to-pay; "The 'time interval' for calculating payments is always 1 minute"; playback speed is not a factor; the listener may pay zero | [The "podcast:value" specification](https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/examples/value/value.md) | Published 2021-09-01; read 2026-11-22 | The core design and its economics |
| `<podcast:value>` attributes `type` (required), `method` (required), `suggested` (optional); `<podcast:valueRecipient>` `type` (node or lnaddress), `address`, `split`, `name`, `fee`, `customKey`/`customValue`; `<podcast:valueTimeSplit>` `startTime`, `duration`, `remoteStartTime`, `remotePercentage` | [Value](https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/tags/value.md), [Value Recipient](https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/tags/value-recipient.md), [Value Time Split](https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/tags/value-time-split.md) | Read 2026-11-22 | The tag grammar |
| "there is now consensus within the Podcasting 2.0 community that keysend is not a long-term solution because many of the most popular Lightning Wallets such as Strike, CashApp, Primal, Wallet of Satoshi do not support it"; the spec moved to `type="lightning"` with `method="lnaddress"` | [RSS Payment Metadata](https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/examples/value/metadata.md) | Read 2026-11-22 | Why `lnaddress` won and keysend did not |
| The `rss::payment::{action} {url} {truncated message}` prefix plus the `x-rss-payment` response header carrying URI-encoded JSON metadata, because "Lightning Address payments have a maximum description size of around 200 characters" | [RSS Payment Metadata](https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/examples/value/metadata.md) | Read 2026-11-22 | The metadata-over-Lightning-Address solution |
| Eight applications listed under `<podcast:value>`: Castos, RSS Blue, Alby, RSS.com, CastGarden, Podhome, blubrry, PowerPress WordPress Plugin | [Application Support by Element](https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/element-support.md) | Read 2026-11-22 | Real-world deployment of the tag |
| The Podcast Namespace repo has 495 stars, CC0-1.0, created 2020-10-08, last push 2026-10-10 | [Podcastindex-org/podcast-namespace](https://github.com/Podcastindex-org/podcast-namespace) | Read 2026-11-22 | The spec's maturity and licensing |
| LUD-06 `payRequest` response shape (`callback`, `minSendable`, `maxSendable`, `metadata`, `tag`) and LUD-16's `https://<domain>/.well-known/lnurlp/<username>` resolution for Lightning Addresses | [lnurl/luds 06.md](https://github.com/lnurl/luds/blob/luds/06.md), [16.md](https://github.com/lnurl/luds/blob/luds/16.md) | Read 2026-11-22 | The resolution layer under every value-for-value path |
| Live LNURL endpoints: `getalby.com/.well-known/lnurlp/dan` and `fountain.fm/.well-known/lnurlp/merryoscar` both returned `payRequest` with a `nostrPubkey`; Fountain's also returned `allowsNostr:true` | Direct HTTPS GET 2026-11-22 | Measured 2026-11-22 | The join point between LNURL, zaps and podcast payments is live |
| The `getAlby/awesome-nwc` index lists NWC wallets, wallet services, apps, libraries and relays, including Alby Hub, LND/CLN/Cashu/Phoenixd backends, the Alby NWC relay and NWCLay | [getAlby/awesome-nwc](https://github.com/getAlby/awesome-nwc) | Read 2026-11-22 | The implementation landscape |
| `nostr-tools` at 854 stars, last pushed 2026-11-19; `@getalby/sdk` at 25,550 npm downloads in the last week; `nostr-tools` at 650,053 | [nostr-tools](https://github.com/nbd-wtf/nostr-tools), npm downloads API | Read 2026-11-22 | Developer-side adoption of the client libraries |

## Primary sources

- Specifications: [NIP-47 Nostr Wallet Connect](https://github.com/nostr-protocol/nips/blob/master/47.md), [NIP-57 Lightning Zaps](https://github.com/nostr-protocol/nips/blob/master/57.md), [NIP-59 Gift Wrap](https://github.com/nostr-protocol/nips/blob/master/59.md), [NIP-60 Cashu Wallets](https://github.com/nostr-protocol/nips/blob/master/60.md), [NIP-98 HTTP Auth](https://github.com/nostr-protocol/nips/blob/master/98.md), [NWC extension specs](https://github.com/nostr-wallet-connect/nwc) (`02.md`–`09.md`, `12.md`, `13.md`, `321.md`).
- LNURL: [LUD-05](https://github.com/lnurl/luds/blob/luds/05.md), [LUD-06 payRequest](https://github.com/lnurl/luds/blob/luds/06.md), [LUD-16 Lightning Addresses](https://github.com/lnurl/luds/blob/luds/16.md), [Lightning Address](https://lightningaddress.com/).
- Podcasting 2.0: [The "podcast:value" specification v1.4](https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/examples/value/value.md), [Value](https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/tags/value.md), [Value Recipient](https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/tags/value-recipient.md), [Value Time Split](https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/tags/value-time-split.md), [RSS Payment Metadata](https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/examples/value/metadata.md), [Application Support by Element](https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/element-support.md), [podcasting2.org](https://podcasting2.org/).
- Implementation landscape: [getAlby/awesome-nwc](https://github.com/getAlby/awesome-nwc), [Nostr Wallet Connect developers](https://nwc.dev/).
