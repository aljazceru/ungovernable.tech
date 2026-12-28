---
title: "Client-Side DPI Bypass: zapret2 and ByeDPI"
slug: client-side-dpi-bypass
type: explainer
pillars: [circumvention]
readiness: battle-tested
description: "How serverless client-side packet manipulation tools like zapret2 and ByeDPI defeat stateful Deep Packet Inspection without a remote VPN or proxy server."
dek: "When censors block VPN endpoints or you cannot rent a foreign VPS, client-side DPI bypass tools split and desynchronize TCP and TLS handshakes locally so direct connections slip past middleboxes at line speed — without hiding your IP."
updated: 2026-12-28
created: 2026-12-28
origin: original
related: [modern-anti-dpi-protocols, censorship-circumvention, pluggable-transports, self-hosted-circumvention-server, ooni]
aliases: ["zapret", "zapret2", "ByeDPI", "ciadpi", "Serverless DPI bypass"]
tags: ["dpi", "circumvention", "censorship-resistance", "tcp", "tls", "explainer"]
---

Most censorship-circumvention setups assume you can reach a trusted server outside the censor's network — a Tor bridge, a [VLESS REALITY or AmneziaWG server](/kb/modern-anti-dpi-protocols/), or a [self-hosted circumvention VPS](/guides/self-hosted-circumvention-server/). When censors mass-block foreign datacenter ranges, throttle encrypted tunnels, or cut off international payment rails, server-based tunnels become fragile or expensive.

**Client-side DPI bypass** takes a different approach: it exploits the gap between how a middlebox Deep Packet Inspection (DPI) appliance reassembles traffic and how the real destination server's TCP/IP stack does. No remote server is required.

## How packet desynchronization works

Inline DPI boxes must inspect millions of flows at line rate, so they rarely implement a full, stateful TCP/IP stack. Client-side bypass tools manipulate the first few packets of a connection — typically the plaintext **HTTP Host** header or the **TLS ClientHello** containing the Server Name Indication (SNI) — so the censor's parser fails to recognize the blocked domain while the remote server still accepts the handshake:

- **Packet splitting and out-of-order delivery:** Breaking the TLS ClientHello or SNI across multiple tiny TCP segments (or sending them out of order) breaks stateless or shallow DPI parsers that only inspect the first segment.
- **Low-TTL fake packets:** Injecting a decoy packet carrying a harmless SNI with a Time-To-Live (TTL) high enough to reach the ISP's DPI box but too low to reach the destination server. The DPI box updates its state with the fake packet and drops out; the fake packet expires in transit and the real server only sees the genuine ClientHello.
- **Bad-checksum or TCP-flag decoys:** Sending fake segments with invalid TCP checksums or unexpected sequence numbers that the DPI box parses without verifying, while the destination OS discards them cleanly.
- **QUIC / UDP manipulation:** Splitting or faking initial QUIC packets where censors filter HTTP/3.

## The two main open-source tools

### zapret2 (and legacy zapret)

- **[bol-van/zapret2](https://github.com/bol-van/zapret2)** (MIT license): The active successor to [bol-van/zapret](https://github.com/bol-van/zapret). The original `zapret` repository is explicitly marked **End-of-Life (bugfixes only)** in its README, with new development happening in `zapret2`. While the packet-desync technique and the `zapret` lineage are battle-tested at scale, `zapret2` itself is a newer codebase (about a year old) built around `nfqws2` and Lua-scripted desync strategies.
- **Platforms:** Linux (including OpenWrt routers via `nfqws2` / netfilter queues), FreeBSD and Windows (via WinDivert). Legacy `zapret` supported macOS via `pf`, but `zapret2` explicitly does **not** support macOS because macOS lacks a suitable packet interception and management mechanism.
- **Strengths:** Operates transparently at the OS or router level across all applications and supports fine-grained per-ISP and per-protocol desync strategies.

### ByeDPI

- **[hufrea/byedpi](https://github.com/hufrea/byedpi)** (MIT license, binary `ciadpi`): A lightweight C implementation of TCP/TLS DPI-bypass techniques that runs as a local **SOCKS5 proxy** (or transparent proxy on Linux/BSD) without requiring root privileges or kernel drivers in SOCKS mode.
- **Platforms:** Linux, BSD, Windows, and Android (via local VPN-mode wrapper apps that route traffic to a local `ciadpi` instance without root).
- **Strengths:** Simple deployment for individual browsers or apps, easy to run on unrooted Android phones, and minimal dependencies.

## Trade-offs: what client-side bypass does not do

Client-side DPI bypass is a narrow tool, not a replacement for VPNs or anonymity networks:

- **Zero anonymity and zero IP hiding:** Your real ISP IP address connects directly to the destination server. Your ISP still sees every destination IP you contact, and the destination sees your real IP. If you need anonymity, use [Tor](/kb/tor/) or a mixnet.
- **Useless against IP blacklists and full shutdowns:** If the censor blocks the destination's IP address or ASN at the BGP/routing layer — or shuts down external connectivity entirely — packet tricks cannot reach the server.
- **Brittle and ISP-specific:** Effective flags (exact TTL values, split offsets, disorder modes) vary by ISP, middlebox vendor and firmware version. Censors periodically patch specific desync tricks, requiring updated strategies.
- **Legal and operational risk:** Possession or use of circumvention tools is restricted in some jurisdictions, and unusual packet anomalies can themselves be logged by an adversary monitoring a specific subscriber.

In practice, many users pair client-side DPI bypass with [encrypted DNS](/kb/decentralized-dns/) (DoH/DoT) to avoid DNS poisoning, and keep a [modern anti-DPI proxy](/kb/modern-anti-dpi-protocols/) or Tor bridge as a fallback when IP blocking kicks in.

## Primary sources

- [bol-van/zapret2 repository and manual](https://github.com/bol-van/zapret2)
- [bol-van/zapret (legacy EOL repository)](https://github.com/bol-van/zapret)
- [hufrea/byedpi repository](https://github.com/hufrea/byedpi)
