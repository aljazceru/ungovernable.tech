---
title: "Modern Anti-DPI Protocols: REALITY, Hysteria2, AmneziaWG"
slug: modern-anti-dpi-protocols
type: deep-dive
pillars: ["circumvention", "anonymity"]
readiness: usable
description: "VLESS with REALITY, Hysteria 2, AmneziaWG and Shadowsocks 2022 compared as ways to pass censors that fingerprint Tor, OpenVPN and WireGuard."
dek: "What still gets through a censor that fingerprints Tor, OpenVPN, and WireGuard is usually a proxy that either looks like a real TLS site, looks like nothing, or mutates a known handshake. Not legal advice. Not a deployment recipe. Possession or operation of a circumvention tool is restricted in some jurisdictions."
updated: 2026-11-04
created: 2026-11-04
origin: vault
source: "08-Mix-Networks/Modern Anti-DPI Protocols.md"
aliases: ["xray-reality", "amneziawg", "hysteria", "compare-circumvention-tools", "shadowsocks", "censorship-circumvention"]
tags: ["mix-networks", "censorship-resistance", "dpi", "circumvention", "deep-dive"]
related: ["censorship-circumvention", "pluggable-transports", "self-hosted-circumvention-server", "ooni"]
---

These four are reachability tools. They are not anonymity systems. The server you connect to sees your IP and, unless you add another hop, the destinations you ask it to open. [Tor](/kb/tor/) and [I2P](/kb/i2p/) are the anonymity networks. [Nym](/kb/nym/) and the rest of [Overview - Mix Networks](/kb/mix-networks/) are the mixnet layer. [Metadata Resistance](/kb/metadata-resistance/) is the property these proxies do not provide on their own. [MOC - Censorship Resistance](/kb/map-censorship-resistance/) is the stack this note sits in: transport, under naming and above hosting.

A vendor page that says "undetectable" is a claim, not a measurement. The sections below separate protocol text, project docs, and dated measurements. Where no measurement newer than the cited paper exists in this note, the cell says so.

Versions below were read from GitHub on 2026-11-04.

| Project | Repo | Stars | Latest tag | Tag date | Pushed |
|---------|------|------:|------------|----------|--------|
| Xray-core | [XTLS/Xray-core](https://github.com/XTLS/Xray-core) | 42,602 | v26.10.31 | 2026-10-31 | 2026-11-04 |
| REALITY | [XTLS/REALITY](https://github.com/XTLS/REALITY) | 5,594 | (repo, not a release train) | — | 2026-10-14 |
| Hysteria | [apernet/hysteria](https://github.com/apernet/hysteria) | 22,846 | app/v2.13.0 | 2026-10-05 | 2026-10-27 |
| AmneziaWG | [amnezia-vpn/amneziawg-go](https://github.com/amnezia-vpn/amneziawg-go) | 1,949 | v3.1.20260828 | tag, not a GitHub Release | 2026-09-20 |
| shadowsocks-rust | [shadowsocks/shadowsocks-rust](https://github.com/shadowsocks/shadowsocks-rust) | 10,966 | v1.25.0 | 2026-08-26 | 2026-11-02 |

## Summary

| Protocol | On the wire | Hides the proxy from whom | Does not hide |
|----------|-------------|---------------------------|---------------|
| Shadowsocks 2022 (SIP022) | Random bytes. TCP and UDP. Pre-shared key, no handshake | A censor whose only rule is a regex on a known header | The server (it holds the key). A censor that blocks "looks like nothing" on TCP. Replay of an old AEAD edition |
| VLESS + REALITY | A TLS 1.3 session whose certificate is borrowed from a real site, or a fall-through to that site | A passive observer who only checks SNI and the certificate chain. An active prober who is not a configured client | The proxy server. A censor who blocks the camouflage destination, or who already blocks that destination's IP. Nested TLS if you put a second TLS inside without Vision |
| Hysteria 2 | QUIC (RFC 9000) plus an HTTP/3 auth request. Optional Salamander or Gecko wrapper | An observer who expects a normal HTTP/3 server, if masquerade is real. An observer who blocks QUIC but not all UDP, if obfuscation is on | The proxy server. A network that drops UDP, or that drops the obfuscated shape. A bandwidth-greedy flow is itself a signal |
| AmneziaWG | WireGuard's Noise_IK handshake, with mutated headers, prefixes, junk, and (in 3.1) header protection and timing ranges | A DPI rule that matches WireGuard message types 1–4 and the fixed 148/92/64 byte handshakes | The peer (it has your static key). A censor that blocks all unusual UDP, or that has learned the new statistical shape. Cryptanalysis of WireGuard still applies |

## What "anti-DPI" means here

Deep packet inspection, in this note, means a middlebox that looks past the IP header. Three different tests get confused in vendor copy.

**Fingerprint.** The first bytes match a known protocol. WireGuard's handshake initiation is a fixed layout. OpenVPN and IKEv2 have their own. A rule can drop those and leave HTTPS alone.

**Looks-like-nothing.** The payload has no header the censor recognizes. Shadowsocks, VMess, and obfs4 were built on that idea. China's Great Firewall does not need to name the protocol. Since November 2021 it has blocked TCP flows that fail a short list of exemptions and therefore look fully encrypted. See Wu et al., USENIX Security 2023, below.

**Active probe.** The censor replays or invents a client handshake and watches whether the server answers like a proxy. Shadowsocks has been probed this way since May 2019 (Alice et al., IMC 2020). A server that answers a stranger the same way it answers a user is the tell. A server that falls through to a real website is the defense REALITY and Cloak-style designs share. This note does not cover Cloak; Amnezia's own protocol page still recommends OpenVPN-over-Cloak, and that page contradicts its newer AmneziaWG page. That contradiction is in the attack-surface section.

None of these tests is anonymity. None of them is a mix. A working proxy is a single next hop with your traffic.

## Shadowsocks 2022

[SIP022](https://shadowsocks.org/doc/sip022.html) is the 2022 edition. It replaces the 2017 AEAD construction (SIP004) and the older stream-cipher edition. The spec's own abstract: the proxy traffic is indistinguishable from a random byte stream, and therefore can circumvent firewalls that rely on DPI. That sentence is the design goal. It is also the property Wu et al. showed a censor can punish without identifying the protocol.

What SIP022 actually changed, from the spec:

- AEAD with a pre-shared key. Required methods are AES-GCM. ChaCha20-Poly1305 is optional.
- Session subkeys come from BLAKE3 key derivation, not HKDF-SHA1. The salt is as long as the PSK and is random per stream.
- Full replay protection is mandatory. Each message has a type and cannot be reused for another purpose. The 2017 edition was replayable; shadowsocks-libev's replay filter only stopped exact replay, which IMC 2020 showed was not enough against probes that flipped bytes.
- UDP is session-based. A session ID and packet ID ride in a separate header encrypted under the PSK with AES as a block cipher. The body uses the session AEAD.
- No forward secrecy. The spec says so, and says a handshake-free PSK is believed to be right for the use case. A stolen PSK decrypts recorded sessions. There is no Noise-style ephemeral.

TCP maps one proxy connection to one TCP connection, with a request stream and a response stream. That shape matters for China: Wu et al. observed that Shadowsocks opens a new TCP connection per proxied connection, so a censor does not need to catch every flow. Residual censorship on one caught 3-tuple does the rest.

### What China measured

Two papers, not one.

Alice, Bob, Carol, Beznazwy, and Houmansadr, IMC 2020 ([gfw.report writeup](https://gfw.report/publications/imc20/en/)): since May 2019 the GFW used the length and entropy of the first data packet to guess Shadowsocks, then sent active probes. The earlier GFW Report blog (experiments 5 July–11 November 2019, shadowsocks-libev 3.3.1) counted five probe shapes, including identical replay and replay with bytes changed, plus random probes of 7–50 bytes and of exactly 221 bytes. In one experiment, 13 genuine connections were enough to trigger probing. Across those experiments, 35,477 probes came from 10,547 China IP addresses, but TCP timestamps collapsed onto a handful of linear sequences (one slope of 250 Hz). Probing did not mean blocking: of 33 servers, 3 were blocked. The authors' hypotheses included a human gate, an implementation-specific response, and datacenter bias. They did not pick a winner.

Wu, Sippe, Sivakumar, Burg, Anderson, Wang, Bock, Houmansadr, Levin, and Wustrow, USENIX Security 2023 ([paper page](https://gfw.report/publications/usenixsecurity23/en)): in early November 2021 the GFW started blocking fully encrypted TCP in real time, passively. Affected protocols named in the abstract include Shadowsocks, VMess, and obfs4. The censor does not define "random." It exempts flows that fail crude tests, and blocks the rest. The inferred exemptions, which the authors say may not be exhaustive:

- Ex1: popcount per byte at or below 3.4, or at or above 4.6. Random bytes sit near 4 and are not exempted.
- Ex2: the first six or more bytes are printable ASCII (`0x20`–`0x7e`).
- Ex3: more than half the bytes are printable.
- Ex4: more than 20 contiguous printable bytes.
- Ex5: a common-protocol fingerprint. A TLS Client Hello is exempted when the first three bytes match `[\x16-\x17]\x03[\x00-\x09]` (record type and version).

After a trigger, residual censorship blocks the same 3-tuple (client IP, server IP, server port) for 180 seconds. Internet scans in the paper found the system watching 26% of connections, and only toward IP ranges of popular datacenters. Applied to a university tap, the inferred rules would have blocked about 0.6% of ordinary connections. The active-probing system still runs, and uses the same traffic analysis plus extra packet-length rules. A server that survives probing is still exposed to the passive block.

SIP022's replay protection does not touch that passive test. A correct 2022 session still looks like random TCP. The Geneva/GFW Report note from November 2021 also recorded that the new system, at that time, did not trigger on UDP. Shadowsocks sends UDP over UDP. That split is a 2021 observation, not a 2026 guarantee.

Amnezia's [protocols page](https://docs.amnezia.org/documentation/protocols-info) says a Shadowsocks connection is "virtually identical to a normal HTTPS connection." SIP022 says the opposite: indistinguishable from a random byte stream. HTTPS has a TLS header. Ex5 exists because TLS is recognizable and random is not. Do not use that Amnezia sentence as a description of the protocol.

## VLESS and REALITY

VLESS is the lightweight proxy protocol in Xray. The [Project X inbound page](https://xtls.github.io/en/config/inbounds/vless.html) describes it as stateless, authenticated by UUID, and not dependent on system time (the explicit contrast with VMess). The same page warns that VLESS must sit under a transport-security layer unless the peer is on a private address and the link is trusted, or unless VLESS Encryption is enabled. `decryption: "none"` is the explicit off switch, not a default you should leave on a public listener.

VLESS Encryption, on that page, is a dotted string. The first block is the handshake. The only method listed is `mlkem768x25519plus` (ML-KEM-768 with X25519). The second block is traffic appearance: `native`, `xorpub`, or `random`. That hybrid handshake is not REALITY. Encryption is the documented alternative that allows `security: "none"`. It is not, in the text this note read, a layer the REALITY example turns on.

REALITY is a server-side fork of Go's `crypto/tls`. The English README ([XTLS/REALITY](https://github.com/XTLS/REALITY/blob/main/README.en.md)) and the Xray example note ([REALITY.ENG.md](https://github.com/XTLS/Xray-examples/blob/main/VLESS-TCP-XTLS-Vision-REALITY/REALITY.ENG.md)) say the same things:

- It is meant to replace a normal TLS terminator. The server does not need its own certificate or its own domain. It points at someone else's site.
- The intended property is a TLS handshake indistinguishable from a connection to the specified SNI, including the certificate the middlebox sees.
- An unauthenticated Client Hello is redirected to the target site. The prober gets that site's real certificate and that site's data.
- The configured client expects a temporary certificate signed by a temporary authentication key. Three cases yield the real certificate instead: the REALITY server rejected the Client Hello, a middleman redirected it, or there is a man-in-the-middle (including a certificate-chain attack, possibly with the target site's help). The client treats a temporary certificate as success, a real certificate as spider mode, and an invalid certificate as a TLS alert and a disconnect.
- The example flow, when set, is `xtls-rprx-vision`. The README says REALITY can carry protocols other than XTLS, and recommends against it, because those combinations show TLS-in-TLS, which has already been targeted.
- Minimum target, in the README's words: a site outside China's GFW, TLSv1.3 and HTTP/2, and a name that is not itself a redirect (the apex may redirect to `www`). Closer IP, encrypted handshake messages after Server Hello, and OCSP stapling are listed as bonuses. An uncommon target IP is listed as a bonus because a popular target is a shared tell.
- The README still lists "prebuilt mode" (collect the target's characteristics ahead of time) and XTLS 0-RTT as next goals. That sentence can be stale. Xray's v26.10.31 release notes (2026-10-31) still link the December 2024 discussion [XHTTP: Beyond REALITY](https://github.com/XTLS/Xray-core/discussions/4113). XHTTP, in that discussion, carries the proxy as HTTP requests: sequenced POSTs for upload, a GET presented with `Content-Type: text/event-stream` for download, and padding in headers so the header length is not fixed. It is a different shape from one long REALITY session. This note does not treat XHTTP as the default, and does not treat the README's "next goal" line as a roadmap dated 2026.

The project claims REALITY removes the server-side TLS fingerprint and resists certificate-chain attacks better than a normal TLS proxy. The mechanism that is actually specified is narrower and checkable: the client will not treat the target's real certificate as a successful proxy session. A censor who terminates TLS and presents that real certificate looks, to the client, like spider mode, not like the proxy. A censor who can sign with the temporary key is outside that story. Forward secrecy is a project claim about the temporary handshake. It is not a property of VLESS-with-`decryption: none` by itself.

Xray-core v26.10.31 (published 2026-10-31) is an emergency release that turns MPTCP off by default. The release note says a Linux kernel bug made listening on IPv4 MPTCP remotely exploitable for root, and that Go 1.24+ enables MPTCP by default. v26.10.29 was withdrawn. That is an operator bug, not a change to REALITY. It is in the attack surface because a circumvention host is still a Linux host.

## Hysteria 2

The [protocol specification](https://v2.hysteria.network/docs/developers/Protocol/) covers Hysteria from version 2.0.0 (internally "v4"). It must run on QUIC (RFC 9000) with the unreliable-datagram extension (RFC 9221). Numbers are big-endian. Varints are QUIC's.

The censorship-relevant part is the masquerade, not the proxy framing. A server must implement HTTP/3 (RFC 9114) and answer ordinary requests as a web server would. The spec says implementations should host real content or reverse-proxy another site, so an active prober does not learn a shared response pattern. A real client sends one HTTP/3 request:

```
:method: POST
:path: /auth
:host: hysteria
Hysteria-Auth: [string]
Hysteria-CC-RX: [uint]
Hysteria-Padding: [string]
```

Success is HTTP status 233, with `Hysteria-UDP`, `Hysteria-CC-RX`, and padding. Any other status is failure, and the client must disconnect. On failure the server must either behave as a web server that does not understand the request, or forward it upstream. Only after status 233 does the QUIC connection become a proxy connection.

TCP proxying is a QUIC bidirectional stream: a TCPRequest (id `0x401`, address, padding) and a one-byte status. UDP rides in QUIC datagrams, with a session ID, packet ID, and fragment fields. There is no explicit UDP close. The server is told to recycle the port after idle time.

Congestion is the other half of the design. The client sends its receive rate in `Hysteria-CC-RX`. Zero means unknown, and the server must then use a normal controller. The [server config page](https://v2.hysteria.network/docs/advanced/Full-Server-Config/) names Brutal as the controller used when a bandwidth value is set, unless the server sets `ignoreClientBandwidth`. Brutal has a loss-compensation mechanism: on packet loss it tries to send slightly faster than the configured bandwidth so the target rate is still met. The same page says that compensation can make things worse, and that `disableLossCompensation` pins the rate exactly. When Brutal is not selected, the local controller is BBR v1 by default, or New Reno. Brutal is the feature aimed at a link that throttles or drops until the sender backs off. It is also a flow that does not share the way Cubic or BBR does. A network that rates "too steady under loss" has a signal the spec does not claim to hide.

Obfuscation is optional and off by default. The config page: by default the protocol mimics HTTP/3. If the network blocks QUIC or HTTP/3 but not UDP in general, two wrappers exist, both keyed by a shared password. Salamander scrambles every packet into bytes with no pattern. The protocol page specifies the construction: an 8-byte salt, `BLAKE2b-256(key || salt)`, then XOR of the QUIC packet with that hash. Gecko, marked experimental, wraps Salamander and splits long-header QUIC packets (the `0x80` bit set) into 2–8 fragments with random padding, so the handshake datagram is not one recognizable Initial. Short-header packets pass through Salamander only. The masquerade section of the config page says there is no evidence that a government or commercial firewall uses "missing TCP HTTP/HTTPS" to detect Hysteria, and that the TCP masquerade option is for people who want the extra mile.

app/v2.13.0 (published 2026-10-05) updates QUIC sniffing for ClientHellos that span packets, moves TUN to sing-tun v0.9.6, sets Chrome QUIC fingerprint parroting to Chrome 154, and bumps quic-go to v0.63.0. Sniffing here is the server reading the destination SNI of traffic it is proxying, for ACL rules. It is not the same thing as the GFW's QUIC SNI censor.

### QUIC is readable

Zohaib, Zao, Sippe, Alaraj, Houmansadr, Durumeric, and Wustrow, USENIX Security 2025 ([paper page](https://gfw.report/publications/usenixsecurity25/en)): since 7 April 2024 the GFW has blocked QUIC connections to specific domains by decrypting the Initial packet. The Initial key is derived from the Destination Connection ID and a version-specific salt, both in the clear (RFC 9001). The decrypted CRYPTO frames carry a TLS 1.3 Client Hello, including SNI. The paper's abstract: this is the first nation-scale inspection and targeted censorship of QUIC. As of the paper's June 2025 knowledge, China was the only country doing SNI-based QUIC blocking. The QUIC blocklist was about 60% the size of the DNS blocklist, and many listed names do not speak QUIC. The inspector ignores packets whose source port is lower than the destination port. The same paper records an availability flaw: the decryption work can be overwhelmed, and the mechanism can be turned around to disrupt UDP between arbitrary hosts. They disclosed that to China's CERT. This note does not repeat the method.

Table 7 of that paper: quic-go v0.52.0 (23 May 2025) added SNI slicing; Hysteria 2.6.2 (7 June 2025) picked it up, as did Xray 25.6.8 (6 June 2025). That is a 2025 integration, not a statement about what v2.13.0 does on 2026-11-04. Default Hysteria, with obfuscation off, is a QUIC Initial. It is in scope for that censor. Salamander is the project's documented answer to a network that blocks QUIC but not all UDP. This note has no measurement that Salamander evades the April 2024 system, or that it survives the November 2021 random-byte idea once the outer packet is no longer a QUIC header. Salamander's output is an XOR of a hash over the payload. On UDP. The 2021 detector was specified for TCP.

The same USENIX 2025 background section cites a March 2022 finding (ValdikSS, via Xue et al.) that Russia's TSPU blocked QUIC version 1 (`0x00000001`) to port 443 when the payload was at least 1001 bytes. That is a version, port, and size rule, not an SNI rule. It is a 2022 measurement.

## AmneziaWG

AmneziaWG is a fork of WireGuard. The cryptographic core is unchanged. [WireGuard's protocol page](https://www.wireguard.com/protocol/) specifies Noise_IK, Curve25519, ChaCha20-Poly1305 (RFC 7539), BLAKE2s, and an optional pre-shared key mixed into the handshake. Handshake packets are UDP. Message type 4 is transport data. Message type 3 is the cookie reply, sent when the server is under load and `mac2` is missing or bad. The server is otherwise silent to a handshake that fails `mac1`. That silence is the active-probe property WireGuard already had. The cookie reply is the exception, and Amnezia treats it as a fingerprint.

The fixed sizes follow from the struct. Initiation is 148 bytes: type and three reserved bytes (4), sender index (4), ephemeral (32), encrypted static (48), encrypted timestamp (28), mac1 (16), mac2 (16). Response is 92 bytes. Cookie reply is 64 bytes: type and reserved (4), receiver index (4), 24-byte nonce, 32-byte encrypted cookie. Transport payloads are padded to a multiple of 16. Amnezia's [3.1 page](https://docs.amnezia.org/documentation/amnezia-wg/) states the same sizes and says a DPI box can drop on them.

What the fork adds, from that page and from the [amneziawg-go README](https://github.com/amnezia-vpn/amneziawg-go):

- **H1–H4.** Ranges (or a single value) substituted for the four message-type words: initiation, response, cookie, data. Ranges must not overlap. On send, a value is picked from the range; on receive, any value in the range is accepted. The 3.1 page says that when header protection is on, leave H1–H4 at the compatibility values 1, 2, 3, 4, because the custom-header path is then off and the type is hidden by header protection instead.
- **S1–S4.** Prefix lengths. `len(init) = 148 + S1`, and the same for 92, 64, and the transport payload. Header protection requires each S value to be at least 12, because the nonce is the first 12 bytes of the prefix.
- **I1–I5.** Up to five UDP packets sent before every handshake, in order, every 120 seconds on the docs page. CPS tags: static hex (`<b>`), Unix timestamp (`<t>`), random bytes (`<r>`), random letters (`<rc>`), random digits (`<rd>`). The go README recommends these on the client only. A packet larger than the path MTU fragments, which the README calls suspicious.
- **Jc, Jmin, Jmax.** After the I-packets, `Jc` junk packets of length between `Jmin` and `Jmax`. Recommended `Jc` on the go README is 4–12. Junk carries no session data. Same MTU warning.
- **Header protection (3.1).** ChaCha20 over the unencrypted service bytes after the prefix (148, 92, 64, and 16 bytes of a data header). Key is `HeaderProtectionKey` (`awg genkey`). The docs say this is not payload encryption. Payload encryption remains WireGuard's AEAD.
- **Content padding, random trailers, timing ranges, DisableCookies (3.1).** `ContentPaddingAddition` adds a random trailer inside the MTU, aimed at the 16-byte padding rhythm. Timing parameters (`RekeyAfterTime`, `RekeyTimeout`, `RejectAfterTime`, `KeepaliveTimeout`, `MaxHandshakeAttempts`, persistent keepalive) may be ranges; a value is drawn when the timer is set. `DisableCookies` stops the server sending cookie replies. Incoming cookies still work. The docs' reason: cookie behavior is usable as an active-probe fingerprint.

Version history on the same page, which is a vendor narrative: 1.5 changed headers and handshake sizes and could imitate QUIC, DNS, and other UDP. 2.0 replaced static headers with ranges and extended the signature packets. 3.1 "was developed in response to widespread blocking in Russia in June and July 2026," and adds variation of sizes, sequences, timings, and some metadata, plus the cookie change. The git tag `v3.1.20260828` exists on amneziawg-go. This note did not find an independent measurement of that June–July 2026 blocking. Treat the sentence as Amnezia's account of why 3.1 exists, not as a confirmed census of Russian networks.

The older [protocols page](https://docs.amnezia.org/documentation/protocols-info) still says AmneziaWG is "not recognised by DPI analysis systems, resistant to blocking," and tells readers in high-censorship countries to use only AmneziaWG. The 3.1 page exists because that claim failed in the vendor's own telling. Prefer the 3.1 page.

With masking parameters off, the docs say the configuration is wire-compatible with WireGuard. That mode is the fingerprint you were trying to leave.

## Per-censor comparison

Rows are dated measurements or explicit project claims. "No measurement in this note" means this run did not find a primary measurement, not that the protocol works.

| Censor fact | Date | What it hits | What it does not decide |
|-------------|------|--------------|-------------------------|
| China, Shadowsocks active probing (length and entropy of the first data packet, then probes). IMC 2020 | From May 2019; experiments through November 2019 | Shadowsocks and variants whose first packet matches the guess, and whose server answers a probe like a proxy | Whether a 2026 server with SIP022 replay protection is probed. Probing and blocking were already decoupled in 2019 |
| China, passive block of fully encrypted TCP. USENIX Security 2023 | From early November 2021 | Shadowsocks, VMess, obfs4, and anything else on TCP that fails Ex1–Ex5. Residual 180 seconds on the 3-tuple. Concentrated on popular datacenter ranges (26% of connections in their scans) | UDP, in the November 2021 report. REALITY, if the first bytes are a TLS record (Ex5). A Hysteria flow, which is UDP |
| China, QUIC SNI. USENIX Security 2025 | From 7 April 2024; paper's "only country" claim is as of June 2025 | Default Hysteria and any other QUIC Initial whose decrypted SNI is listed. Xray 25.6.8 and Hysteria 2.6.2 integrated a library workaround in June 2025 | Salamander or Gecko, which are not QUIC Initials on the wire. Whether v2.13.0 still uses the June 2025 workaround. REALITY, which is TCP TLS |
| Iran, QUIC and HTTP/3 drop to near zero. OONI / ISOC / Cloudflare multi-stakeholder report, window 16 September–16 October 2022 | From 22 September 2022 | Default Hysteria, and any other QUIC, on the networks Cloudflare could see in that window. The report calls it a blanket QUIC block | Whether that block is still in place on 2026-11-04. REALITY (TCP). AmneziaWG (not QUIC unless a CPS packet imitates it). The same report's mobile-network curfews are a shutdown, not a DPI rule; a protocol does not answer a network that is off |
| Russia, TSPU QUIC rule. Cited in USENIX Security 2025 from ValdikSS, March 2022 | March 2022 | QUIC version 1, destination port 443, payload at least 1001 bytes | SNI-based QUIC blocking (the paper says China was first, as of June 2025). A QUIC flow that is not version 1, or not port 443, or under that size — and also says nothing about whether TSPU still uses that rule |
| Russia, TSPU as decentralized DPI with central blocklists. OONI, 1 September 2023–1 September 2024 | 2024 report | News-media domains, mostly by TLS interference (timeout or RST after Client Hello), consistent across networks | Which proxy protocols TSPU fingerprints. OONI's web-connectivity test is not a VLESS or AmneziaWG test |
| Russia, AmneziaWG 3.1 motivation | Vendor page, read 2026-11-04; tag v3.1.20260828 | Amnezia's statement that June–July 2026 blocking showed per-header masking was not enough | An independent packet capture. Do not promote 3.1 to "works in Russia" from this row |

Amnezia's protocols page says REALITY "is currently being used in China and Iran." That is a vendor usage claim. It is not a measurement of blocking rates. The REALITY README's target-site rule ("outside China's GFW") is a deployment constraint aimed at China, which is evidence the authors had the GFW in mind, not evidence of a success rate.

A comparison that ranks the four as "best for China / Iran / Russia" would be invented. The honest split is by the test each censor has been shown to run:

- If the censor drops known VPN handshakes and leaves TLS alone, REALITY's design matches that test, and plain WireGuard does not. AmneziaWG is an attempt to leave the WireGuard test without leaving UDP.
- If the censor drops fully encrypted TCP, Shadowsocks on TCP matches the victim class in Wu et al., and a TLS-looking REALITY session matches an exemption (Ex5), until the censor starts blocking the camouflage name or the server IP.
- If the censor reads QUIC Initial SNI, default Hysteria matches the victim class in Zohaib et al. Obfuscation is the project's escape hatch, and it moves the flow into "unusual UDP," which is a different test.
- If the network drops UDP, or drops the path entirely, Hysteria and AmneziaWG stop, and a TCP REALITY session does not, until TCP is dropped too.

## Trade-offs

**Forward secrecy versus probe resistance.** WireGuard and REALITY's temporary handshake rotate keys. Shadowsocks 2022 refuses a handshake on purpose. A seized PSK decrypts past Shadowsocks sessions. A seized WireGuard static key does not decrypt past sessions, but it does identify the peer and allow impersonation within the Noise_IK assumptions on the protocol page. AmneziaWG inherits that, and adds a second long-term secret (`HeaderProtectionKey`) that is obfuscation, not a session key.

**One hop versus anonymity.** All four end at a server you, or a stranger, operate. That server is a compromise point and a seizure point. Layering [Tor](/kb/tor/) on top changes the threat model and may be the fingerprint the censor already blocks. These are not substitutes for each other.

**Shared camouflage.** REALITY and Hysteria both want the unauthenticated path to look like a real site. The REALITY README and Amnezia's protocols page both warn that the site owner can complain of phishing. A popular camouflage destination is also a list: many proxies "to" the same name, from datacenter IPs, is a pattern neither spec removes. The README's own bonus is an uncommon destination IP.

**Datacenter concentration.** Wu et al. found the fully-encrypted detector aimed at popular datacenter ranges, not at every IP. A residential or unusual prefix can fall outside a given rule. It can also be the entire rule next year. Do not treat "not a famous VPS ASN" as a property of the protocol.

**Brutal versus being a good network citizen.** A fixed-rate sender that speeds up under loss is the point of Brutal, and it is visible to anyone counting bytes. It is also hostile to other flows on a shared link. The config page provides `ignoreClientBandwidth` for operators who do not want that.

**UDP versus TCP.** UDP avoids the 2021 TCP random-byte detector and loses to a network that only forwards TCP/443. Iran's September 2022 QUIC drop and Russia's March 2022 QUIC rule are both UDP-facing. A user who can only pick one protocol has already lost the network that blocked that transport.

**Obfuscation parameters are a shared secret.** AmneziaWG's H, S, I, and header-protection values have to match, except where the docs explicitly say client-only (junk, I-packets). A leaked client config is a DPI rule for that server. Jc/Jmin/Jmax may differ by side; the header ranges may not. Header protection and ranged H1–H4 are alternative mechanisms in the 3.1 text, not a stack you turn on together without reading that warning.

**Vendor pages disagree with each other.** Amnezia's protocols page calls Shadowsocks HTTPS-like, calls AmneziaWG unrecognised, and calls REALITY undetectable. The spec and the 3.1 page do not support those sentences. Cite the spec.

## Attack surface

**Passive classification.** First-packet length and entropy (IMC 2020). Exemption failures on TCP (USENIX 2023). QUIC Initial decryption (USENIX 2025). Fixed WireGuard sizes and message types (WireGuard protocol page; Amnezia 3.1 page). None of these require breaking ChaCha20 or AES-GCM.

**Active probing.** Replay and mutated replay against Shadowsocks (IMC 2020). A REALITY or Hysteria server that answers a stranger with a proxy handshake instead of the camouflage site fails its own spec. A WireGuard server that answers an unauthenticated initiation at all has left the protocol; the cookie reply is the documented exception, which is why AmneziaWG 3.1 can suppress it. Probes from many source addresses can still be one process (IMC 2020 timestamp sequences). Filtering "China IPs" does not describe that system.

**Residual and IP blocking.** 180 seconds on the 3-tuple after a fully-encrypted trigger (USENIX 2023), and the older pattern of dropping a port or a whole server IP after a probe (GFW Report Shadowsocks blog). One user's caught flow can make the server useless for everyone behind the same client, or for everyone on that port.

**TLS-in-TLS.** REALITY's own README tells you not to put a non-XTLS proxy inside it. A censor that sees a TLS Client Hello inside an already-established TLS session is not fooled by the outer certificate.

**Camouflage and phishing complaints.** You are completing a handshake that names a site you do not operate. The client is supposed to notice when it got the real certificate. A third party, including the site owner and the client's network, may not.

**Key compromise.** Shadowsocks: no forward secrecy. REALITY: the temporary authentication key is what distinguishes a client from a prober; loss of that key, or of the UUID, lets the holder speak as a client. AmneziaWG: WireGuard static key plus the obfuscation parameters. Hysteria: the auth string and, if used, the obfuscation password. None of these is a passphrase you can rotate without distributing a new config.

**Host, not protocol.** Xray v26.10.31 exists because Go 1.24+ turned MPTCP on and a Linux kernel bug made that listener dangerous. A hardened proxy protocol on an unpatched VPS is still an unpatched VPS. The release tells operators to upgrade Xray and the kernel.

**Over-claim as an operational hazard.** A user who believes Amnezia's protocols page, and runs Shadowsocks because it "looks like HTTPS," is running the protocol Wu et al. showed China blocking on TCP in 2021. A user who believes "AmneziaWG is not recognised" and keeps a 1.5 or 2.0 config after the vendor's own June–July 2026 account is betting on a shape the vendor says was not enough. This note cannot tell you which 3.1 parameter set is currently unblocked. It can tell you that a static parameter set is a fingerprint the moment it is popular.

**What this note will not do.** It will not rank a "works this week" protocol, publish a server config, or repeat the QUIC-censor availability attack from the 2025 paper. Those are different jobs from recording how the protocols are specified and what the measurements showed.

## Evidence at a glance

| Claim | Source | Date | What it supports |
|-------|--------|------|------------------|
| Shadowsocks 2022 is a random byte stream, PSK, no forward secrecy, mandatory replay protection, BLAKE3 subkeys, AES-GCM required | [SIP022](https://shadowsocks.org/doc/sip022.html) | Spec, read 2026-11-04 | Protocol facts. Not a claim that random bytes evade a 2021-or-later GFW |
| GFW probed Shadowsocks from May 2019 using first-packet length and entropy, then seven probe types; thousands of source IPs, centralized timestamp sequences | [IMC 2020 page](https://gfw.report/publications/imc20/en/) | Paper 2020; experiments 2019 | Active probing exists and is not the same as immediate blocking |
| From November 2021 the GFW passively blocks fully encrypted TCP via Ex1–Ex5; 180-second residual censorship on (client IP, server IP, server port); 26% of connections, popular datacenters; ~0.6% collateral on a university tap | [USENIX Security 2023 page](https://gfw.report/publications/usenixsecurity23/en) | Release 2023-04-28; phenomenon from 2021-11 | Why "looks like nothing" on TCP is the victim class, and why a TLS header is an exemption |
| REALITY redirects unknown Client Hellos to a target site; client distinguishes temporary cert, real cert (spider), invalid cert (alert) | [REALITY README.en.md](https://github.com/XTLS/REALITY/blob/main/README.en.md), [REALITY.ENG.md](https://github.com/XTLS/Xray-examples/blob/main/VLESS-TCP-XTLS-Vision-REALITY/REALITY.ENG.md) | Read 2026-11-04 | Active-probe fall-through and the TLS-in-TLS warning. "Security exceeds TLS" is their claim, not a vault conclusion |
| VLESS is UUID-authenticated and must have an outer security layer or VLESS Encryption; encryption handshake listed as `mlkem768x25519plus` | [VLESS inbound docs](https://xtls.github.io/en/config/inbounds/vless.html) | Read 2026-11-04 | Encryption is not REALITY. `decryption: none` on a public listener is outside the warning |
| Xray-core v26.10.31 disables MPTCP by default after a Linux kernel IPv4 MPTCP remote-root bug; Go 1.24+ had MPTCP on | [Release v26.10.31](https://github.com/XTLS/Xray-core/releases/tag/v26.10.31) | Published 2026-10-31 | Operator attack surface, not a protocol change |
| Hysteria 2 is QUIC + HTTP/3; auth is `POST /auth` and status 233; failure must look like a normal web server | [Protocol spec](https://v2.hysteria.network/docs/developers/Protocol/) | Read 2026-11-04 | Masquerade and the auth tell (status 233 is not a normal web status) |
| Brutal is the controller when bandwidth is set; it compensates for loss by sending slightly faster; that can make things worse | [Full server config](https://v2.hysteria.network/docs/advanced/Full-Server-Config/) | Read 2026-11-04 | Throughput-under-loss is a design goal and a traffic signal |
| Salamander is XOR with BLAKE2b-256(key \|\| 8-byte salt); Gecko fragments long-header packets into 2–8 chunks | Protocol spec, same page | Read 2026-11-04 | Obfuscation is optional. Default remains HTTP/3 |
| GFW decrypts QUIC Initials and blocks by SNI since 2024-04-07; Hysteria 2.6.2 integrated quic-go SNI slicing on 2025-06-07 | [USENIX Security 2025 page](https://gfw.report/publications/usenixsecurity25/en) | Paper 2025 | Default Hysteria is in scope. No claim here about Salamander or about v2.13.0 |
| Hysteria app/v2.13.0, quic-go v0.63.0, Chrome 154 parroting | [Release app/v2.13.0](https://github.com/apernet/hysteria/releases/tag/app/v2.13.0) | Published 2026-10-05 | Current tag. Sniffing in the notes is server-side destination sniffing |
| WireGuard message types include 3 (cookie) and 4 (transport); initiation layout sums to 148 bytes, response to 92, cookie reply to 64 | [WireGuard protocol](https://www.wireguard.com/protocol/) | Read 2026-11-04 | The fingerprint AmneziaWG is mutating. Crypto core is Noise_IK, Curve25519, ChaCha20-Poly1305 |
| AmneziaWG 3.1 adds header protection, content padding, timing ranges, random trailers, and optional suppression of cookie replies; vendor attributes 3.1 to Russian blocking in June–July 2026 | [AmneziaWG docs](https://docs.amnezia.org/documentation/amnezia-wg/) | Read 2026-11-04; git tag v3.1.20260828 | Mechanism list. The blocking sentence is the vendor's, not an independent measurement |
| Amnezia protocols page calls Shadowsocks HTTPS-like and AmneziaWG unrecognised | [Protocols info](https://docs.amnezia.org/documentation/protocols-info) | Read 2026-11-04 | Stale relative to SIP022, Wu et al., and Amnezia's own 3.1 page |
| Iran: HTTP/3 and QUIC traffic dropped to near zero from 22 September 2022 | [OONI / ISOC multi-stakeholder report](https://ooni.org/post/2022-iran-technical-multistakeholder-report/) | Window through 16 October 2022 | A blanket QUIC block in that window. Not a 2026 status |
| Russia: TSPU, decentralized deployment, blocks often by TLS SNI; 279 news domains confirmed blocked in the study year | [OONI Russia report](https://ooni.org/post/2024-russia-report/) | Measurements 2023-09-01 to 2024-09-01 | How Russian blocking of sites is done. Not a protocol-fingerprint census |
| Russia: TSPU blocked QUIC v1 to port 443 with payload ≥ 1001 bytes | USENIX Security 2025 background, citing ValdikSS / Xue et al. | March 2022 | A size-and-version rule, three years before the 3.1 narrative |
