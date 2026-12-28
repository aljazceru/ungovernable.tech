---
title: "HTTP 402 Agent Payments: Cashu NUT-24, L402 and x402"
slug: http-402-agent-payments
type: comparison
pillars: [money, compute, apps]
readiness: usable
description: "Comparing Cashu NUT-24, L402 (Aperture) and x402 — three protocols using HTTP 402 Payment Required for permissionless per-request API and AI-agent payments."
dek: "Autonomous software agents cannot open bank accounts or pass KYC to buy API calls. Three live protocols — Cashu NUT-24, L402 and x402 — revive HTTP 402 so clients pay per request inside standard HTTP headers, with very different privacy and trust models."
updated: 2026-12-28
created: 2026-12-28
origin: original
related: [cashu-ecash, lightning-network, stablecoin-issuer-risk, ai-agent-identity-nostr, value-for-value]
aliases: ["Cashu NUT-24", "L402", "x402", "HTTP 402 micropayments"]
tags: ["http-402", "cashu", "lightning", "stablecoins", "agents", "micropayments", "comparison"]
---

HTTP status code `402 Payment Required` sat unused for decades because the web standardized around accounts, credit cards and API keys. That model breaks down for sovereign users and autonomous AI agents: every new API requires sign-up, billing details, identity verification and ongoing account correlation.

Three open protocols now use HTTP `402` to turn API access into a stateless, per-request cash transaction: **[Cashu NUT-24](https://github.com/cashubtc/nuts/blob/main/24.md)**, **[L402](https://github.com/lightninglabs/aperture)** and **[x402](https://x402.org/)**.

## How the flow works

All three share the same basic HTTP handshake:

1. The client sends an ordinary HTTP request to a paid endpoint.
2. The server responds with `402 Payment Required` and a header describing the price, accepted payment rail and payment instructions.
3. The client attaches proof of payment (or a bearer token) in a header and retries the request.
4. The server verifies payment and serves the response — no user account or long-lived API key required.

## The three protocols compared

| Protocol | Settlement Rail | Privacy Model | Trust & Operational Trade-Offs | Reference / Status |
| --- | --- | --- | --- | --- |
| **[Cashu NUT-24](https://github.com/cashubtc/nuts/blob/main/24.md)** | [Cashu](/kb/cashu-ecash/) Chaumian ecash | Strongest: blind-signed bearer tokens unlink payment from withdrawal | Custodial mint risk; client and server must agree on an accepted mint | Optional NUT spec (MIT), depends on NUT-18 & NUT-26 |
| **[L402 (Aperture)](https://github.com/lightninglabs/aperture)** | [Lightning Network](/kb/lightning-network/) + macaroons | Good: onion-routed Lightning payments, no on-chain link | Non-custodial, but requires Lightning node/wallet liquidity; macaroons allow reusable session capabilities | Production reverse proxy (MIT, v0.6.4); used by Lightning Loop |
| **[x402](https://x402.org/)** | Stablecoins (e.g. USDC) and other crypto schemes | Weakest on public chains: on-chain addresses and facilitator logs are traceable | Broad web/SDK adoption ([x402-foundation/x402](https://github.com/x402-foundation/x402), Apache-2.0), but inherits [stablecoin issuer freeze risk](/kb/stablecoin-issuer-risk/) | Active open standard & middleware |

## Protocol details

### Cashu NUT-24: bearer ecash in HTTP headers

[NUT-24](https://github.com/cashubtc/nuts/blob/main/24.md) specifies an `X-Cashu` HTTP header carrying a payment request encoded in NUT-18 (`creqA`) or NUT-26 (`creqB`) format — specifying the amount, currency unit (such as `sat` or `usd`) and the list of mint URLs the server accepts. The client retries with a Cashu token in the `X-Cashu` header. Because the server redeems a blind-signed bearer token directly, there is no on-chain footprint, no Lightning channel setup for the client, and minimal latency. The catch is standard ecash trust: holding balances at a mint is custodial until melted back to Bitcoin or Lightning.

### L402: Lightning invoices and macaroons

Originally called LSAT, L402 pairs a Lightning Network invoice with a **macaroon** (a bearer capability token with caveatable permissions such as rate limits, endpoint scope or expiry). [Aperture](https://github.com/lightninglabs/aperture) sits in front of existing REST or gRPC backends as a reverse proxy, issuing a `402` challenge containing a macaroon and BOLT11 invoice; paying the invoice reveals the preimage, which unlocks the macaroon for subsequent requests. Unlike one-shot bearer tokens, macaroons cleanly support pre-paid multi-call sessions without creating user accounts.

### x402: HTTP-native stablecoin and multi-rail middleware

Originally developed by Coinbase and now governed under the x402 Foundation at [x402-foundation/x402](https://github.com/x402-foundation/x402) (Apache-2.0), [x402](https://x402.org/) provides drop-in HTTP middleware so servers can declare per-route prices across multiple networks and payment schemes — most commonly stablecoins on low-fee L2s, often settled via a facilitator service. Its strength is developer ergonomics and USD-denominated pricing for mainstream APIs. Its weakness from a sovereignty perspective is clear: centralized stablecoins can freeze addresses, public chains leak spending graphs, and hosted facilitators can censor or log requests.

## Choosing between them

- **Privacy-first per-call payments:** Cashu NUT-24 (keep only small working balances in untrusted mints).
- **Non-custodial Bitcoin micropayments and session budgets:** L402 via Aperture.
- **Interoperating with mainstream USD-priced agent APIs:** x402 — while budgeting for issuer censorship risk and zero on-chain privacy.

## Primary sources

- [Cashu NUT-24: HTTP 402 Payment Required](https://github.com/cashubtc/nuts/blob/main/24.md)
- [Lightning Labs Aperture (L402 reverse proxy)](https://github.com/lightninglabs/aperture)
- [x402 project site](https://x402.org/) and [x402-foundation/x402 repository](https://github.com/x402-foundation/x402)
