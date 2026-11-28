---
title: "Metadata Resistance"
slug: metadata-resistance
type: explainer
pillars: ["messaging", "anonymity"]
readiness: usable
description: "Encryption hides what you say; metadata resistance hides whom you said it to, when and how often. Techniques, systems and their trade-offs."
dek: "Encryption hides what you say. Metadata resistance hides who you said it to, when, and how often. Few systems take it seriously; the ones that do trade convenience for it."
updated: 2026-10-25
created: 2026-04-25
origin: vault
source: "07-Encrypted-Messaging/Metadata Resistance.md"
aliases: ["SimpleX", "Session Messenger", "Cwtch"]
tags: ["metadata-resistance", "simplex", "session", "anonymity", "deep-dive", "messaging", "privacy"]
---

## What "metadata-resistant" means in practice

A messenger is metadata-resistant if a network observer (server, ISP, cloud provider, lawful intercept) cannot answer questions like:

| Question | Signal | Nostr (default) | SimpleX | Session | Cwtch |
|----------|--------|-----------------|---------|---------|-------|
| Who is the sender? | Sealed sender hides from server | Visible (npub) | Hidden (no user IDs) | Hidden | Hidden |
| Who is the recipient? | Visible to server | Visible | Hidden (queue ID) | Hidden | Hidden |
| How often does Alice talk to Bob? | Visible (frequency) | Visible | Per-queue, not per-pair | Per-mailbox | Per-Tor-circuit |
| Are Alice and Bob friends? | Contact list | Public follow list | Hidden | Hidden | Hidden |
| Where is Alice? | IP at server | IP at relay | IP at SMP server (or Tor) | Protected by onion requests | Hidden via Tor |
| When is Alice online? | Visible | Visible per relay | Polling-pattern visible | Mailbox check pattern | Tor-only |

The leading metadata-resistant designs sacrifice features (search, push notifications, group scale) for these properties.

## The designs

### SimpleX

The most architecturally radical. No user IDs. Pairs of users share a *queue ID* on a relay (SMP server). Alice and Bob each connect to the queue server via separate one-way connections; the server sees two anonymous connections, not "Alice ↔ Bob".

Properties:

- No user identifiers. Just per-relationship queue IDs.
- Unidirectional queues. Sender and recipient connect separately.
- Optional Tor for full IP anonymization.
- Push notifications via separate notification servers, also without user IDs.
- Multi-server by default; queues split across operators.

Trade-off: contact discovery is out-of-band (QR code or one-time link). No global directory.

### Session

Forked from Signal, dropped phone numbers. Uses onion requests through its service-node network. Identity is a public key (`05XXX…` Session ID).

- No phone, no email.
- Onion requests separate the originating client from the destination node; the entry node still sees the client connection.
- Mailbox-based delivery. Recipient pulls; sender pushes to a swarm of nodes hosting the mailbox.
- Onion-routed message envelopes.

Trade-off: smaller user base, less audited than Signal.

### Cwtch (Tor-only)

Tor v3 hidden services as the entire transport. No central server, no message storage, peers must be online to deliver in real time.

- Tor v3 client auth. Only authorized peers connect.
- No accounts, no servers.
- Async via "untrusted infrastructure" — message queueing nodes are blind, just hold ciphertext.
- Open Privacy Research Society project.

Trade-off: synchronous-only without untrusted infra; tiny ecosystem; battery hungry on mobile.

### Briar (P2P + Tor + offline)

Built around adversarial network conditions. Three transport modes: Tor, Bluetooth and local Wi-Fi. No servers at all.

- Direct peer-to-peer. No infrastructure.
- Forum / blog model for groups.
- Designed for journalists and activists in repressive regimes.

Trade-off: peers must be reachable (online over Tor, or physically nearby). Async via "Briar Mailbox" — a separate device that holds messages while peers are offline.

### Status / Waku v2

DApp-friendly P2P messaging over libp2p with relay-style propagation. Full nodes hold message queues; light nodes use Discovery and ephemeral identities.

## Comparing mechanisms

| Mechanism | Hides social graph | Hides timing | Battery / UX cost |
|-----------|--------------------|-------------|--------------------|
| Sealed sender (Signal) | From server | No | None |
| Gift wrap (NIP-17) | From relay | No | Low |
| Mixnet (Nym) | From global observer | Partially | High |
| Tor onion service (Cwtch, Briar) | From upstream | No | Medium |
| Per-relationship queue (SimpleX) | Architecturally | No | Medium |
| Constant-rate cover traffic | From timing analysis | Yes | High |

True timing-attack resistance still requires constant-rate cover traffic. Only Loopix-derived mixnets ([Overview - Mix Networks](/kb/mix-networks/)) and academic systems (Vuvuzela, Pung) provide it for messaging.

## What even the best systems don't hide

- Endpoint compromise. Malware reads everything. Hardware security modules and runtime attestation help; software E2EE alone does not.
- You being a user. Even SimpleX needs *some* network presence at SMP servers; an adversary at your ISP knows you talk to SimpleX servers.
- Your contacts in non-adversarial settings. Real-world graphs (people you actually talk to in person) leak through phone records, photos, and posts.

The honest framing: metadata-resistance reduces leakage to specific adversaries. There is no "perfect anonymity for messaging" in deployed software.

## Composing for maximum privacy

```
Endpoint:    OS hardened, FDE, biometric or hardware key for unlock
   ↓
App:         SimpleX, Session or Briar (different identifier models)
   ↓
Transport:   Tor or the application’s onion-routing transport
   ↓
Identity:    Per-relationship keys; rotate; don't link to clearnet identity
   ↓
Backups:     Local encrypted; never to cloud
```

For ultra-high-stakes work (whistleblowing, journalism in repressive regimes), the recommended stack is Tails OS (amnesic) + Tor + (Cwtch or SecureDrop for source-journalist contact, depending on async needs) + an air-gapped device for handling content.

## Trade-offs summary

### Strengths

- Drastically reduces server-visible information.
- Resists subpoena. Servers literally don't have the data.
- Supports pseudonymity by design. Phone-number registration is impossible.

### Limitations

- Discovery is hard. No directory means out-of-band contact establishment.
- Push notifications are tricky. True push requires *some* identifier; clever workarounds exist.
- Smaller user bases. Network effects favor mainstream apps.
- No multi-device E2EE history sync in some systems.
- Battery cost from always-on Tor / mixnet routing.

## Attack surface

| Attack | Mitigation |
|--------|-----------|
| Endpoint compromise | Hardware-isolated keys (Secure Enclave, hardware tokens), runtime attestation |
| Server log correlation | Metadata-resistant queue model, multiple servers, Tor |
| Long-term timing analysis | Constant-rate cover traffic (Nym), random delays |
| Social-graph inference via volume | Pad messages; use multiple queues |
| Hardware fingerprinting | Tails / amnesic systems |
| Forced device unlock | Hidden volumes, duress wallets, plausible deniability |

## Currency — 2026-11-21: SimpleX Trail of Bits audit, and current version anchors

*Facts read 2026-11-21 from the `simplex-chat/simplex-chat` release feed and GitHub API, the SimpleX blog permalink dated 2026-11-21, simplex.chat, `session-foundation/session-desktop` releases, `session-foundation/session-android`, `waku-org/nwaku` releases, `briar/briar` tags, and the getsession.org FAQ.*

### SimpleX: a new Trail of Bits audit, and a fix that demands an upgrade

**SimpleX Chat v7.1.4 (published 2026-11-14T22:45:04Z)** is a security release, and the release notes are unusually direct: "New security audit by Trail of Bits! The report and our comments about fixes will be published soon… **Please ask your contacts to upgrade.**" The commit list includes a fix that reads as a security boundary rather than a crash: "core: accept group file chunks only from the member who sent the file (#8057)" — a group-file-chunk acceptance rule — plus "core: update simplexmq (prevent hanging on closed PostgreSQL store)" and a core protocol update to `simplexmq`.

The permalink for the audit, `simplex.chat/blog/20261121-simplex-chat-security-audit-trail-of-bits-security-process.html`, is dated **2026-11-21** and is a placeholder page that states it is "To be published: Nov 21, 2026" and will cover three things: "the fixes in SimpleX Chat app — please upgrade to **v7.1.4+**, and ask your contacts to upgrade too"; "the new security audit of SimpleX Chat apps and SimpleX Network protocols by Trail of Bits"; and "our security process: how we manage security reports, **Anthropic's OSS Scanner**, and vulnerability disclosure process."

This is the most significant currency event in this folder since the note was written, and it is a *privacy-protocol* audit rather than a chat-app audit — the SimpleX Network protocols are in scope, which is the part that carries the SMP server and XFTP server trust model described above.

Two things a reader should note. First, this note's four-month-old claim that SimpleX is the most architecturally radical design still holds, and the audit's existence is evidence the project treats that architecture as something worth paying for. Second, the project's own homepage now carries usage figures that were not there in April: "**3M Downloads, 600K Monthly users**", "Tens of millions of messages delivered privately every day", and "More than 3 million people downloaded SimpleX apps." The roadmap block shows "2026: Scale to Large Communities", "Jun 2027: Sustainable Communities & Servers — Launching Community Credits", "Dec 2027: Make Your Communities Grow — Tools to promote your communities", with "the equity crowdfunding live" and a "Now 2026" marker. The `simplex-chat/simplex-chat` repository reads **19,729 stars**, pushed 2026-11-20.

### Version anchors for the other designs in this note

| Project | Current | Note |
|---|---|---|
| SimpleX Chat | **v7.1.4**, 2026-11-14 | Trail of Bits audit; 19,729 stars |
| Session (desktop) | **v1.18.5**, 2026-11-19 | `session-foundation/session-desktop`, 617 stars |
| Session (Android) | **1.33.9**, 2026-11-18 | `session-foundation/session-android`, 960 stars, pushed 2026-11-19 — actively maintained. The `oxen-io/session-android` repo is a **frozen legacy tree** (1,927 stars, last release 1.20.2 on 2024-10-14, last push 2025-03-20) and should not be cited as the current client |
| Session (iOS) | `session-foundation/session-ios`, 180 stars, pushed 2026-11-19 | Active |
| Waku | **v0.40.0**, 2026-11-13 (`waku-org/nwaku`, nightly the same day) | The "Status / Waku v2" section above is now a Nim implementation in `waku-org/nwaku`, 248 stars, pushed 2026-11-20 |
| Briar | `briar/briar`, 722 stars, pushed 2026-11-20; newest tag `release-1.5.24` | Releases are tagged but the repo publishes no GitHub release objects, so tag dates — not release dates — are the available anchor |

### One correction to the Session description

The Session entry above says it "Uses onion requests through its service-node network." The current Session FAQ describes the routing differently and more precisely: messages travel "through a decentralised onion routing network similar to Tor (with a few key differences), using a system we call **onion requests**." The FAQ states the guarantee as: "Onion requests protect user privacy by ensuring that no single server ever knows a message's origin and destination." Two other facts from the same FAQ are worth carrying into this note:

- **Session does not roll its own cryptography.** "Session uses Libsodium, a highly tested, widely used, and highly-regarded crypto library," and the answer to "Is Session rolling its own cryptography?" is a flat "No." The FAQ also states that contributors "are currently working on **Session Protocol V2**," whose plans "include support for post-quantum cryptography" and which will "re-implement perfect forward secrecy." So the PFS and PQ properties that this note's comparison table credits to Signal are, for Session, **planned rather than shipped** — a distinction the table does not currently draw.
- Audits: the FAQ states that "Session's desktop, Android, and iOS clients have been audited by **Quarkslab**."
- Local-at-rest protection: "Session allows users to encrypt their local Session database with a PIN code or password on Desktop."

### What did not change

The four structural claims in this note are untouched by any of the above, because they are architectural rather than versioned: SimpleX still has no user identifiers, only per-relationship queue IDs on SMP servers; Session still has no phone number and routes through onion requests; Cwtch is still Tor-v3-onion-only with blind untrusted queue nodes; and Briar still requires the peer to be reachable. The audits and version bumps change the risk surface, not the threat model.

## Primary sources

- [SimpleX Messaging Protocol](https://github.com/simplex-chat/simplexmq/blob/master/protocol/simplex-messaging.md)
- [Vuvuzela: Scalable Private Messaging Resistant to Traffic Analysis](https://pdos.csail.mit.edu/papers/vuvuzela:sosp15.pdf)
- [Pung: Unobservable Communication over Fully Untrusted Infrastructure](https://www.usenix.org/conference/osdi16/technical-sessions/presentation/angel)
- [Cwtch security design](https://docs.cwtch.im/security/intro/)
- [Briar protocol specifications](https://code.briarproject.org/briar/briar-spec/-/tree/master)
- [Session cryptographic design](https://arxiv.org/abs/2002.04609)
- [Briar: transports and peer-to-peer synchronization](https://briarproject.org/how-it-works/)

For the specific technique of hiding *when* and *how much* you send, see [Cover Traffic and Constant-Rate Padding](/kb/cover-traffic/).

Compare identifiers, delivery services and exposed metadata in [Choosing a private messenger](/kb/compare-messengers/), including [Delta Chat](/kb/delta-chat/), [XMPP with OMEMO](/kb/xmpp-omemo/) and [Jami](/kb/jami/). For submission workflows, see [OnionShare](/kb/onionshare/) and [SecureDrop](/kb/securedrop/).

Continue with [Mobile location privacy](/kb/mobile-location-privacy/).
