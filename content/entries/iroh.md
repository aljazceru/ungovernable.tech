---
title: "Iroh: Public-Key Peer-to-Peer Networking over QUIC"
slug: iroh
type: explainer
pillars: [apps, mesh]
readiness: usable
description: "How Iroh lets peer-to-peer apps dial Ed25519 public keys instead of IP addresses using QUIC, automatic NAT hole-punching and encrypted relay fallback."
dek: "IP addresses break whenever a device moves between Wi-Fi, cellular and NAT. Iroh is a Rust QUIC networking library that dials public keys directly, hole-punches NATs, and falls back to encrypted relays when direct UDP fails."
updated: 2026-12-28
created: 2026-12-28
origin: original
related: [yggdrasil, local-first-crdts, pear-runtime, syncthing, sovereign-applications, reticulum]
aliases: ["n0-computer/iroh", "Iroh QUIC P2P"]
tags: ["p2p", "quic", "nat-traversal", "rust", "local-first", "networking", "explainer"]
---

Building sovereign, peer-to-peer applications usually fails on a mundane networking problem: most user devices sit behind consumer NATs, carrier-grade NAT (CGNAT) and shifting mobile IP addresses. Developers either give up and route everything through a central cloud backend, or spend months wrestling with fragile hole-punching and custom TLS setups.

**[Iroh](https://iroh.computer/)** ([n0-computer/iroh](https://github.com/n0-computer/iroh), dual-licensed MIT / Apache-2.0, **v1.7.0** released December 2026) is a Rust networking library designed to make direct peer-to-peer connections behave like ordinary client-server sockets — except you dial a **public key** instead of an IP address or domain name.

## How Iroh works

- **Public-key addressing:** Every Iroh endpoint is identified by an **Ed25519 public key** (`EndpointId`). Connections are authenticated and encrypted end-to-end with TLS 1.3 over **QUIC** using those keys — no Certificate Authorities or DNS required for authentication.
- **Direct connection with automatic NAT hole-punching:** When two peers connect, Iroh establishes an initial path over a lightweight **relay server** (similar in concept to Tailscale's DERP relays) while simultaneously attempting UDP hole-punching to upgrade the connection to a direct peer-to-peer QUIC link.
- **Seamless migration:** Because QUIC decouples connection identity from source IP and port, sessions survive switching from Wi-Fi to cellular or changing NAT mappings without dropping streams.
- **Modular protocol ecosystem:** The core `iroh` crate handles transport; companion crates add content-addressed blob sync (`iroh-blobs`), gossip pub/sub (`iroh-gossip`) and multi-writer key-value docs (`iroh-docs`), with FFI bindings for non-Rust languages.
- **Self-hostable relays and discovery:** While n0 operates public default relays and discovery services (using DNS/Pkarr or local mDNS), applications can run their own relay servers and plug in custom peer-discovery backends.

## How Iroh compares to other P2P layers

| System | Primary Goal | Transport | Anonymity? | Best Fit |
| --- | --- | --- | --- | --- |
| **Iroh** | Direct encrypted P2P sockets for apps | QUIC (UDP) + relay fallback | No | [Local-first apps](/kb/local-first-crdts/), device sync, P2P tools |
| **[Yggdrasil](/kb/yggdrasil/)** | Global IPv6 mesh overlay | TCP/TLS/QUIC routing tree | No | Drop-in IPv6 overlay across existing TCP/UDP apps |
| **[Reticulum](/kb/reticulum/)** | Extreme-constraint & off-grid mesh | LoRa, packet radio, serial, BLE, IP | Minimal metadata, not Tor | Off-grid radio and intermittent links |
| **[Tor](/kb/tor/) onion services** | Strong sender/receiver anonymity | 3+ hop onion circuits over TCP | Yes | Hiding network location and identity |

## Threat model and caveats

- **Not an anonymity network:** Direct QUIC connections expose your IP address to your peer, and fallback relay servers observe which `EndpointId`s are communicating and from which IP addresses (though payloads remain end-to-end encrypted). Do not use Iroh where IP-level anonymity is required.
- **Default infrastructure dependency unless configured:** Out of the box, Iroh's default relay and discovery configuration uses infrastructure operated by n0. Sovereign deployments should self-host relays or configure local-only/custom discovery (such as mDNS on LANs) so a third party cannot observe connection metadata or become a single point of failure.
- **UDP blocking:** Restrictive corporate or censored networks that block UDP force Iroh onto HTTPS/WebSocket relay fallback, adding latency and losing direct P2P performance.

For application-level architectures that pair well with Iroh, see [Local-First CRDTs](/kb/local-first-crdts/), [Pear Runtime](/kb/pear-runtime/) and [Sovereign Applications](/kb/sovereign-applications/).

## Primary sources

- [Iroh project site and documentation](https://iroh.computer/)
- [n0-computer/iroh repository](https://github.com/n0-computer/iroh)
