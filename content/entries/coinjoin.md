---
title: "CoinJoin and Payjoin"
slug: coinjoin
type: deep-dive
pillars: ["money"]
readiness: usable
description: "CoinJoin and Payjoin break the assumption that all inputs of a Bitcoin transaction belong to one person: implementations, trade-offs and legal context."
dek: "Collaborative Bitcoin transactions that break the common-input-ownership heuristic. The most important on-chain privacy technique."
updated: 2026-10-25
created: 2026-04-25
origin: vault
source: "06-Financial-Sovereignty/CoinJoin Implementation.md"
aliases: ["CoinJoin", "Wabisabi", "Payjoin"]
tags: ["coinjoin", "bitcoin", "privacy", "payjoin", "wabisabi", "joinmarket", "deep-dive", "financial"]
related: ["silent-payments", "zcash", "btcpay-server", "compare-p2p-bitcoin-acquisition", "payjoin-and-ark", "coinswap-openswap"]
---

## Why CoinJoin

Bitcoin transactions are public and traceable. Chain-analysis firms cluster addresses using two heuristics:

1. Common-input ownership: all inputs to a transaction are assumed to belong to one spender.
2. Change detection: outputs are bucketed into "spend" vs "change" by amount and script-type heuristics.

CoinJoin defeats heuristic 1 by having multiple unrelated spenders construct one transaction together. Done well (equal-amount outputs, multiple rounds, no input/output linkability) it pushes chain analysts back to off-chain signals: KYC at fiat on-ramps, IP correlation, address reuse.

## How it works

```
        Alice's input ──┐
        Bob's input ────┼──► Joint TX ──┬──► 0.1 BTC (Alice'?)
        Carol's input ──┘               ├──► 0.1 BTC (Bob'?)
                                        ├──► 0.1 BTC (Carol'?)
                                        └──► change outputs
```

All inputs are signed by their owners; signatures are valid only when all inputs are present. Each participant verifies that their own output is included before signing. The coordinator (which can itself be untrusted) handles registration, blind-signs output addresses, and broadcasts the final tx.

## Generations of CoinJoin

### 1. Joinmarket (2015–)

Order book of *makers* (always available, paid a small fee) and *takers* (initiating the join). Decentralized, no central coordinator. Trade-off: complex peer discovery, Sybil-prone fee market.

### 2. Wasabi 1.0 (ZeroLink, 2018)

Coordinator-driven, equal-output (0.1 BTC denomination), Chaumian-blinded outputs so the coordinator never sees who owns what. Around 100 participants per round.

### 3. Wasabi 2.0 / WabiSabi (2022)

WabiSabi (Keyless Anonymous Credentials Scheme) replaced equal-output denominations with arbitrary-amount mixing using zero-knowledge anonymous credentials. Effects:

- Variable amounts, much wider anonymity sets (no longer limited to a 0.1 BTC bucket).
- More efficient per user (one transaction can mix many denominations).
- The coordinator can charge fees without seeing user identity.

### 4. Whirlpool (Samourai, 2019–2024)

Equal-output (5 denominations) with Tor-only registration. Strict no-link between rounds. Operationally separate from Wasabi. Status: on 24 April 2024 the US Department of Justice, with Icelandic assistance, seized the Samourai servers and domain and removed the Android app from Google Play; founders Keonne Rodriguez and William Lonergan Hill were charged with conspiracy to commit money laundering and conspiracy to operate an unlicensed money-transmitting business, and the indictment alleged more than $2 billion in Bitcoin transactions.

### 5. Joinstr (2023–)

Nostr-based coordinator-less CoinJoin. Uses Nostr relays for coordination; PSBT exchange happens over Nostr DMs. Early-stage but interesting for sovereignty: there is no single party to coerce. **As of 2026-11-15 it is on mainnet**, per the project's own site, and ships more than a prototype: an Electrum plugin that needs no Bitcoin Core, a Flask web UI, a `joinstrd` daemon exposing a REST API, a `joinstr-cli`, a Sparrow Wallet fork, an Android app (`joinstr-kmp`) and a Rust library (`rust-joinstr`). The protocol is registered as NIP 2022 "Coinjoin Pool" in `nostr-protocol/nips`. Fees are the transaction fee plus an optional paid-relay fee — there is no coordinator taking a cut.

### 6. Payjoin (BIP-78, 2020–)

A two-party CoinJoin between sender and receiver. The receiver contributes their own inputs to the payment, breaking the common-input heuristic *for that single transaction* without needing a coordinator or anonymity set.

```
Without Payjoin:
   Alice (1.0) ──► Bob (0.5) + Alice change (0.5)
   Heuristic: input is Alice's. Smaller output is change.

With Payjoin:
   Alice (1.0) + Bob (0.3) ──► Bob (0.8) + Alice change (0.5)
   Heuristic now thinks: 1.3 BTC spender owns both inputs. Wrong.
```

Payjoin doesn't need a coordinator. The receiver runs a small endpoint. It disrupts the common-input-ownership heuristic, but additional inputs and outputs can increase transaction weight and fees.

**Read this before using it.** The v1 shape above requires both parties to be online at once and the receiver to run a server; BIP 77 (v2) removes both by relaying end-to-end encrypted messages through a blind store-and-forward directory. And the implementation risk is now the dominant risk: a malicious receiver can exploit a sender that does not verify the signature-hash type and walk away with the whole payment. Wasabi removed Payjoin sending in v2.8.5 (2026-10-27) and JoinMarket was archived on 2026-11-04 with an explicit "you can lose all the funds" advisory. [Payjoin and Ark](/kb/payjoin-and-ark/) has the details, the current implementation list, and Ark as a different answer to the same problem.

## Privacy math

For an equal-output CoinJoin with `n` participants, the per-output anonymity set is `n` *for that round*. Multi-round mixing (Whirlpool, Wasabi 2.0 cascades) compounds: 3 rounds × 100 users = 1M combinations.

But:

- Address reuse kills it instantly.
- Spending unmixed change with mixed coins re-links them (the "change link" attack).
- Unique amount fingerprints in subsequent spends can re-link.
- Coordinator-side timing analysis can correlate registration to broadcast.
- Exchange and merchant deposits identify individual outputs.

Wallet hygiene matters as much as the join itself.

## Tools

| Tool | Status (2026-11-15) | Notes |
|------|-------------------|-------|
| Wasabi 2.8.x | Active, but **Payjoin removed** | v2.8.5 (2026-10-27) dropped sending BIP 78 payjoin to reduce attack surface, and added stricter transaction verification against malicious servers. WabiSabi itself is still there. See [Payjoin and Ark](/kb/payjoin-and-ark/). |
| JoinMarket (`joinmarket-clientserver`) | **Archived** (last push 2026-11-04) | Final release v0.9.12. The repo is read-only and will not be fixed. Active successor: `joinmarket-ng`. See [Payjoin and Ark](/kb/payjoin-and-ark/). |
| Sparrow Wallet | Active | 2.5.6 (2026-10-29) |
| Joinstr | Mainnet | Electrum plugin, web UI, `joinstrd` daemon, Android app, Sparrow fork. See [Payjoin and Ark](/kb/payjoin-and-ark/). |
| Payjoin support | Narrowing, not spreading | BIP 78 v1 and BIP 77 v2 both exist, but the two most-cited senders left in 2026: Wasabi dropped it, and JoinMarket shipped a fund-loss advisory. BTCPay Server, Bull Bitcoin, Cake Wallet and Bitcoin Core still implement it. See [Payjoin and Ark](/kb/payjoin-and-ark/). |
| Whirlpool | Frozen | Coordinator and servers seized 2024-04-24; founders charged |

## Trade-offs

### Strengths

- On-chain privacy without a separate chain. Stays under Bitcoin's settlement guarantees.
- No trusted coordinator. Modern coordinators are blind; even compromised coordinators cannot link.
- Composable with Lightning, hardware wallets, and exchange withdrawals.

### Limitations

- Fee cost. CoinJoin transactions are larger and pay coordinator fees.
- Slow. Wasabi rounds take minutes; JoinMarket can take longer waiting for makers.
- Operational pitfalls. One mistake (address reuse, mixing with KYC'd coins) collapses the privacy gain.
- Regulatory exposure. Several jurisdictions and exchanges flag CoinJoin outputs; chain-analysis vendors tag mixing transactions.
- Anonymity set is not anonymity. A 100-person set narrows further with off-chain context.

## Attack surface

| Attack | Description | Mitigation |
|--------|-------------|------------|
| Sybil coordinator | Coordinator runs N-1 inputs in your round | WabiSabi blinding, multi-round mixing, decentralized coordinators |
| Change-link | Spending mixed + unmixed together | Strict UTXO segregation, never re-merge |
| Amount fingerprinting | Unique amounts make outputs identifiable | Equal-output rounds, splitting before spending |
| Network correlation | Coordinator sees IP at registration | Tor mandatory; some coordinators enforce |
| Exchange flagging | Surveillance vendor tags coins | Use non-KYC on-ramps; consider Lightning intermediation |
| Tx malleability via signature | Edge cases in PSBT exchange | Standard PSBTs and signed roundtrip |

## Operational recipe

1. Withdraw from a KYC source to a fresh address.
2. CoinJoin (multiple rounds) via Wasabi 2.0 or Joinmarket.
3. Spend mixed UTXOs only; never co-spend with non-mixed UTXOs.
4. For payments to merchants, prefer Lightning (next-best privacy) or Payjoin if accepted.
5. Avoid exchange round-trips that link mixed back to KYC.

## Primary sources

- [Maxwell: CoinJoin, Bitcoin privacy for the real world](https://bitcointalk.org/index.php?topic=279249.0)
- [ZeroLink: The Bitcoin Fungibility Framework](https://github.com/nopara73/ZeroLink)
- [WabiSabi: Centrally Coordinated CoinJoins with Variable Amounts](https://eprint.iacr.org/2021/206)
- [BIP 78: Payjoin](https://github.com/bitcoin/bips/blob/master/bip-0078.mediawiki)
- [Joinstr documentation](https://docs.joinstr.xyz/)
- [JoinMarket implementation](https://github.com/JoinMarket-Org/joinmarket-clientserver)

For related payment-privacy choices, see [Silent Payments](/kb/silent-payments/) for reusable Bitcoin addresses, [Zcash](/kb/zcash/) for shielded pools, and [BTCPay Server](/kb/btcpay-server/) for running a payment processor. The [P2P acquisition comparison](/kb/compare-p2p-bitcoin-acquisition/) covers custody and identity disclosure when obtaining bitcoin.
