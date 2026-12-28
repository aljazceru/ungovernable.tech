---
title: "CoinSwap and OpenSwap: Breaking Bitcoin Graph Heuristics"
slug: coinswap-openswap
type: explainer
pillars: [money]
readiness: experimental
description: "How the Maxwell-Belcher CoinSwap protocol and its Rust implementation OpenSwap break Bitcoin on-chain cluster analysis without looking like a CoinJoin."
dek: "CoinJoin hides which output belongs to which input, but the collaborative transaction itself is visibly flagged on-chain. CoinSwap atomically swaps UTXOs across separate, ordinary-looking transactions — and OpenSwap brings it to live Rust code."
updated: 2026-12-28
created: 2026-12-28
origin: original
related: [coinjoin, payjoin-and-ark, bitcoin-self-custody, bitcoin-contracts-and-escrow]
aliases: ["OpenSwap", "CoinSwap", "Maxwell-Belcher CoinSwap"]
tags: ["bitcoin", "privacy", "coinswap", "utxo", "p2p", "explainer"]
---

[CoinJoin](/kb/coinjoin/) improves Bitcoin privacy by merging many users' inputs and outputs into one large transaction, breaking the common-input-ownership heuristic. Its main drawback is visibility: anyone scanning the blockchain can immediately spot a CoinJoin transaction, and some exchanges or custodial services flag or freeze coins with CoinJoin history.

**CoinSwap** — originally conceived by Gregory Maxwell and formalized into a practical peer-to-peer protocol by Chris Belcher ([Maxwell-Belcher CoinSwap design](https://gist.github.com/chris-belcher/9144bd57a91c194e332fb5ca371d0964)) — takes a different path. Instead of mixing inside a single collaborative transaction, participants perform **atomic, trustless swaps across completely separate transactions** that look like ordinary single-party Bitcoin payments on-chain.

## How CoinSwap works

In a simplified multi-hop CoinSwap between a **Taker** (the user seeking privacy) and one or more **Makers** (liquidity providers advertising over Tor):

1. The Taker sends coins into a 2-of-2 multisig funding transaction with Maker A.
2. In parallel, Maker A (or a chain of Makers) funds a separate 2-of-2 multisig transaction paying the Taker's fresh destination address — for an equal amount minus routing fees, using completely unrelated UTXOs.
3. Timelocked refund contracts (HTLCs or scriptless adaptor signatures in newer designs) guarantee **atomicity**: either every leg of the swap completes and both sides receive their swapped coins, or every participant recovers their original funds after the timeout. Nobody can steal funds mid-swap.
4. On the cooperative happy path, the parties complete the swap via key-path/multisig spends so the timelock contract never even appears on-chain.

To an outside chain-analysis observer, the Taker's original UTXO went to one unrelated party, and the Taker's new UTXO arrived from a completely different history — with **no direct transaction-graph link** between them and no obvious CoinJoin fingerprint.

## OpenSwap: working P2P implementation

**[OpenSwap](https://openswap.live/)** ([citadel-foss/openswap](https://github.com/citadel-foss/openswap), dual-licensed MIT / Apache-2.0, **v0.2.3** released October 2026) is an actively developed Rust implementation of the Maxwell-Belcher CoinSwap protocol, shipping both libraries and minimal-viable binaries for Takers, Makers and directory servers.

- **Self-custodial and P2P:** Runs against your own Bitcoin node without a centralized coordinator that can censor swaps or log global liquidity graphs.
- **Honest maturity notice:** The OpenSwap repository explicitly states that the project is **in active beta with experimental Mainnet use**. Treat it as experimental software — test on signet/testnet first and never risk funds you cannot afford to lose to a bug.

## Trade-offs and caveats compared to CoinJoin and Payjoin

- **Higher on-chain footprint and fees:** A multi-hop CoinSwap creates multiple funding and spending transactions on-chain, making it more expensive in blockspace and mining fees than a single batched CoinJoin or a [Payjoin](/kb/payjoin-and-ark/) payment.
- **Amount and timing correlation:** If a Taker swaps an unusual exact amount (say `0.37184921 BTC`) in one single output and the outgoing leg confirms in the next block, an analyst can correlate the two unrelated transactions by value and timing. Multi-transaction splits and randomized delays are required to resist amount/timing correlation.
- **Interactive liveness and liquidity:** Both Taker and Makers must stay online during the swap protocol, and swap capacity depends on Makers locking up real Bitcoin liquidity (with fidelity bonds to deter Sybil/DoS attacks).
- **Privacy from Makers:** While outside observers cannot link the legs, a single Maker in a 1-hop swap knows the link between its incoming and outgoing UTXOs. Multi-hop swaps across independent Makers are needed so no single counterparty knows both ends.

For complementary Bitcoin privacy tools, see [CoinJoin](/kb/coinjoin/), [Payjoin and Ark](/kb/payjoin-and-ark/) and [Bitcoin Self-Custody](/guides/bitcoin-self-custody/).

## Primary sources

- [Chris Belcher: Design for a CoinSwap implementation for massively improving Bitcoin privacy and fungibility](https://gist.github.com/chris-belcher/9144bd57a91c194e332fb5ca371d0964)
- [OpenSwap site](https://openswap.live/) and [citadel-foss/openswap repository](https://github.com/citadel-foss/openswap)
- [Bitcoin Optech: CoinSwap topic](https://bitcoinops.org/en/topics/coinswap/)
