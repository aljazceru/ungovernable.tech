---
title: "Social Protocol Comparison"
slug: compare-social-protocols
type: comparison
pillars: ["identity"]
description: "Nostr, AT Protocol, ActivityPub, Pubky and Secure Scuttlebutt compared on one question: where your account lives and who can take it away."
dek: "Comparison of the five social-publishing protocols that matter to ungovernable.tech readers: Nostr, AT Protocol (atproto/Bluesky), ActivityPub (Fediverse/Mastodon), Pubky, and Secure Scuttlebutt. They differ on one question above all: where does your account actually live, and who can take it away?"
updated: 2026-11-28
created: 2026-11-28
origin: vault
source: "11-Identity/Social Protocol Comparison.md"
aliases: ["compare-social-protocols", "Nostr vs AT Protocol vs ActivityPub vs Pubky vs Scuttlebutt"]
tags: ["comparison", "nostr", "atproto", "activitypub", "pubky", "scuttlebutt", "identity", "decentralization"]
related: ["nostr-identity", "at-protocol", "activitypub", "pubky", "secure-scuttlebutt"]
---

## Overview

"Decentralized" social protocols are not one design space but four:

1. **Key-rooted, unhosted events** — the user's signature is the account; third parties (relays) merely store and forward what they choose. Nostr.
2. **Key-rooted, offline-first gossip** — each user's feed is an append-only log they sign; content spreads peer-to-peer. Secure Scuttlebutt.
3. **Key-rooted identity + replaceable hosting** — the key is the identity, data lives on a homeserver the key can migrate away from. Pubky.
4. **DID identity + federated hosting + indexing services** — identity is portable by design, but the reading experience is assembled by services most users do not control. AT Protocol.
5. **Server-bound accounts** — the account is a record on a server; servers federate with each other; the user holds no key. ActivityPub.

The practical question for a sovereignty-minded reader is not which is "most decentralized" in the abstract, but: which failure — server takedown, relay dropout, DHT partition, key loss, moderator pressure — actually costs you your identity, and which only costs you a hosting bill.

## Protocol sketches

### Nostr

- Identity: **secp256k1 / Schnorr keypair** (`npub…`); the key *is* the user. Delegation (NIP-26) and remote signing (NIP-46 bunkers, hardware signers) separate custody from clients. See [Nostr](/kb/nostr-identity/) and [Nostr Key Custody and Recovery](/guides/nostr-key-custody/).
- Data model: append-only signed JSON events (kinds) published to **relays** over WebSockets. Relays are dumb stores; clients assemble the feed by querying several relays.
- Discovery: relays chosen by client; NIP-65 outbox model advertises which relays a user writes/reads; NIP-05 gives a DNS-based alias.
- Moderation: no protocol-level moderation. Clients filter; relays can refuse; NIP-29 relay-enforced groups give the relay moderation power inside a group.
- Governance: no spec owner beyond the `nostr-protocol/nips` repository, where NIPs merge by rough consensus (fiatjaf and collaborators frequently rewrite proposals within days — see the NIP-A3 rewrite of 2026-08-26→27).

### AT Protocol (atproto, Bluesky)

- Identity: a **DID** (`did:plc` for most accounts) whose DID document declares the signing key, handle, and current PDS. Handles are ordinary DNS domains. See [AT Protocol and did-plc](/kb/at-protocol/).
- Data model: **signed data repositories** (MST — Merkle search tree, "Git for records") hosted on a Personal Data Server; record schemas defined in Lexicon (`com.atproto.*`, `app.bsky.*`).
- Network roles: PDS (hosting) → **Relay** (aggregates everything into one firehose) → **AppView** (indexes the firehose into feeds, search, social counts), plus feed generators and labelers.
- Portability: account migration between PDSs is live on the network (worked since early 2025) but per Bluesky protocol engineer Bryan Newbold remains "a job for developers"; migration steps sit outside the formal protocol. Adversarial migration (old PDS offline or uncooperative) is possible via `did:plc` rotation keys — recommended practice is to add a **self-controlled rotation key** to your PLC operation.
- Concentration: Bluesky PBC runs the PDS most people sign up on, the dominant relay, and the main AppView. The PLC directory is a single primary instance (read replicas with real-time audit shipped 2026-02-18 as mitigation; independent governance in progress).

### ActivityPub (Fediverse)

- Identity: **no user-held key**. An actor is a URI (`https://server/users/alice`) with an inbox and outbox; the account is a row on the server. Server-to-server federation authenticates deliveries with HTTP signatures of the *servers*, not users. W3C Recommendation, 23 January 2018.
- Data model: ActivityStreams 2.0 JSON-LD activities (`Create`, `Follow`, `Like`, …) delivered server-to-server.
- Portability: the spec defines a `Move` activity for actor alias migration, but full data portability is not standardized; in Mastodon, account migration works only between accounts on servers that cooperate and does not move posts. Your identity ends when the server does (or when its admin deletes you).
- Moderation: per-server blocklists and content policies; the server admin is the actual sovereign. Larger servers are themselves takedown targets.
- Ecosystem: Mastodon is the dominant implementation; many niche servers exist; interoperability is managed through the FEP process, not the frozen W3C spec.

### Pubky

- Identity: **Ed25519 keypair**; the public key is published as signed DNS-style records in the **Mainline DHT via PKARR**. See [Pubky](/kb/pubky/) and [PKARR](/kb/pkarr/).
- Data model: signed key-value records on a **homeserver** (HTTP API, port 6287 with Pubky TLS); the homeserver pointer lives in the PKARR record, so the user re-points it at will.
- Portability: "credible exit" by design — change the PKARR pointer, migrate the data; the key never changes. Signup tokens, Ring grants, and Nexus trust are covered in [Running a Pubky Homeserver](/guides/running-a-pubky-homeserver/).
- Concentration: Pubky Nexus (indexing/social graph) and the hosted homeservers re-introduce centralization at the application layer; the identity layer has no registrar, TLD, or directory.

### Secure Scuttlebutt (SSB)

- Identity: **Ed25519 keypair = feed ID**; each feed is an append-only log of signed messages. Lose the key, lose the identity (classic SSB has no rotation; **metafeeds** and fusion identity proposals add multi-key trees, but they are not deployed in the classic clients). Per the protocol guide: *"If a user loses their secret key or has it stolen they will need to generate a new identity."*
- Data model: gossip replication of whole feeds between peers (createHistoryStream, then EBT); private messages via NaCl box streams; blobs by content hash.
- Discovery: **local network UDP broadcasts** (every second), invite codes to **pubs** (relay servers), and **rooms** (tunnels). Pubs and rooms are the practical availability layer — a pure P2P SSB experience is slow and mostly offline.
- State: the classic JS stack (Patchwork, ssb-db2 lineage) and the ecosystem are largely dormant; **Manyverse** is the maintained mobile client. SSB remains the best reference design for offline-first social, more than a living network.

## Comparison table

| Dimension | Nostr | AT Protocol | ActivityPub | Pubky | SSB |
|---|---|---|---|---|---|
| Identity root | secp256k1/Schnorr key | DID (`did:plc` / `did:web`) | Server account URI | Ed25519 key (PKARR) | Ed25519 key = feed |
| User holds key? | Yes (signers/bunkers optional) | Optional (PLC rotation key) | **No** | Yes | Yes |
| Data lives on | Relays (redundant copies) | PDS (MST repo) | One server | Homeserver (KV) | Your device + peers |
| Hosting switch cost | None (write to other relays) | Migration flow, developer-grade; identity survives | Not standardized; posts lost | Re-point PKARR; key survives | N/A (no hosting) |
| Real-time/global feed | Yes, via relay queries | Yes, via relay firehose + AppView | Yes, per-server federation | Via Nexus indexer | No (gossip, hours–days) |
| Works offline / off-grid | No (relays are networked) | No | No | No (DHT resolve + HTTP) | **Yes, by design** |
| Protocol fingerprintable? | Yes (clearnet WebSockets) | Yes (plain HTTPS) | Yes (plain HTTPS) | Yes (HTTPS + DHT traffic) | Less (P2P, but local UDP broadcast is loud) |
| Moderation locus | Clients + relay policy | Labelers + AppView + relay | Server admin | App layer (Nexus), homeserver | Friend-graph (subjectivity) + pubs/rooms |
| Metadata exposure | Relays see client queries | PDS, relay, AppView all see you | Your server + every federated server | Homeserver + DHT nodes | Peers you sync with |
| Identity loss mode | Key loss (mitigated: NIP-46, FROST) | DID compromise; PLC primary failure | Server shutdown / admin action | Key loss | Key loss (no rotation in classic clients) |
| Governance | Open NIPs repo, rough consensus | Bluesky Social PBC (+ PLC governance effort) | W3C spec (2018, frozen) + FEPs | Synonym / Pubky team | Scuttlebutt Consortium, dormant |
| Ecosystem size | Large and active | Large (Bluesky), one dominant company | Large (Fediverse), many servers | Small, growing | Dormant |

## What "decentralized" buys you here — and what it does not

The honest reading of the table:

- **Nostr** gives real key custody and cheap relay redundancy, but no protocol-level hiding: relays see your IP and queries, and the network's censorship resistance depends on you knowing enough relays. It also has no canonical content-moderation story — the client is the moderator.
- **AT Protocol** has the strongest *identity* portability story (DID + adversarial migration) of any hosted design, and the weakest *infrastructure* story: most users live on a Bluesky-run PDS, read a Bluesky-assembled AppView, and flow through a Bluesky relay. The PLC directory is a single point whose read replicas (Feb 2026) audit but do not replace it.
- **ActivityPub** is the most institutionally legitimized (W3C) and the least sovereign: you hold no key, and your account is an admin's database row. The Fediverse's per-server moderation is good governance for communities and bad design for adversaries of states.
- **Pubky** is the cleanest "one key, replace everything else" design, but the application layer (Nexus, hosted homeservers) is young, and `/pub/` data is world-readable — homeserver choice changes who *serves* you, not who *reads* you.
- **SSB** is the only one that works with no infrastructure at all, and the price is a stale network, day-scale replication, and the classic-SSB fact that a stolen or lost key is unrecoverable.

None of the five provides sender anonymity against a global network observer. All the hosted designs (atproto, ActivityPub, Pubky, Nostr-over-clearnet) ride HTTPS/WebSockets and inherit TLS-level traffic analysis; combining any of them with Tor or a VPN is a client-side property, not a protocol property.

## Trade-offs

### Strengths (per protocol)

- **Nostr** — self-custodied identity; live network with real-time delivery; the richest plural implementation ecosystem of the key-rooted designs; zaps/Lightning and marketplaces ([P2P Markets over Nostr and Lightning](/kb/p2p-markets-nostr-lightning/)) build directly on the same keys.
- **AT Protocol** — DID identity that outlives any PDS; signed repositories make integrity verifiable; labeler/feed-generator separation lets users pick aggregators.
- **ActivityPub** — W3C standard, enormous server diversity, mature server software; strong community-moderation tooling for ordinary users.
- **Pubky** — no registrar/TLD/CA dependency in the identity layer; first-party SDKs in four languages; homeserver exit without identity change; PKARR rides the 15-year-old Mainline DHT.
- **SSB** — fully offline-capable; local-first data ownership; private messages are end-to-end encrypted by default (box stream).

### Limitations

- **Nostr** — relay metadata exposure (IP, queries, social graph); key loss without signer infrastructure; NIP process moves fast and breaks clients; moderation is whoever's client you use.
- **AT Protocol** — operational concentration in Bluesky PBC; migration is real but developer-grade; PDS-managed signing keys by default (self-controlled rotation key is opt-in).
- **ActivityPub** — no user-held keys at all; deplatforming = deletion; server-level federation makes surveillance cheap (any server in the federation graph receives public deliveries).
- **Pubky** — small ecosystem; Nexus re-centralizes discovery; homeservers see all `/pub/` traffic and can be compelled; no PQ path (Ed25519).
- **SSB** — effectively dormant development; classic single-key identity with no rotation deployed; replication latency; discovery leaks presence on LANs.

## Attack surface and threat model

| Threat | Nostr | AT Protocol | ActivityPub | Pubky | SSB |
|---|---|---|---|---|---|
| State blocks protocol | Relay WebSockets are blockable; hide with transport | HTTPS indistinguishable from web | Same | HTTPS + DHT, both blockable at IP level | P2P traffic varies; pub/room use re-exposes |
| Compelled infrastructure | Relay operators (data loss per relay) | Bluesky relay/AppView; PLC primary | Server admin (full account) | Homeserver + Nexus | Pubs/rooms only |
| Key theft | Full identity theft (mitigate: hardware signer, bunker, FROST) | Signing key forgery; PLC rotation key theft worse | N/A — no key | Full identity theft | Full identity theft, unrecoverable in classic clients |
| Metadata harvest | Relays see query patterns | PDS/relay/AppView see everything the web sees | Every federated server receives deliveries | Homeserver + DHT nodes | Sync peers |
| Sybil / spam | Cheap keys; WoT and paid relay admission are the mitigations | Invite codes, AppView filtering | Server signup controls | Homeserver signup tokens | Follow-graph gating (slow by construction) |
| Silent censorship | Relay refusal is visible-ish (missing events); client-level shadow-filtering is hard to detect | AppView ordering/labeling is invisible to users | Server moderation visible to that server's users | Nexus indexing choices | N/A |

The recurring pattern: **where the user holds the key, the infrastructure can be compelled but not impersonated** (Nostr, Pubky, SSB, atproto-with-rotation-key). **Where the user holds nothing, any compulsion of the host is total** (ActivityPub, and atproto on default PDS-managed keys for account-level matters).

## Choosing one (for this audience)

| Goal | Best fit |
|---|---|
| Pseudonymous publishing you can survive a relay/host purge with | Nostr (multi-relay + own signer) or Pubky |
| Publishing where identity must outlive hosting *and* the UX must be mainstream | AT Protocol with a self-controlled PLC rotation key |
| Community spaces with human moderation, low technical demands | ActivityPub (accept that the server is the sovereign) |
| Communications that must work through shutdowns and off-grid periods | SSB design principles; in practice, pair any social protocol with the off-grid stack ([Reticulum in Practice](/guides/reticulum-in-practice/), [LoRa Mesh Field Guide](/guides/lora-mesh-field-guide/)) |
| Building applications (markets, zaps, agent identity) on social keys | Nostr — the NIP surface (zaps, NIP-15/NIP-99 markets, kind 30085 agent identity) is the most developed |

No protocol listed removes the need for [Nostr Key Custody and Recovery](/guides/nostr-key-custody/)-grade key discipline where keys are the identity.

## Evidence

```yaml
evidence:
  cryptographic: strong        # Schnorr/Ed25519 event signing, MST commits, PLC ops — all well-studied primitives
  implementation: production   # Nostr, atproto/Bluesky, ActivityPub/Mastodon in production; Pubky beta-production; SSB legacy
  audits: none                 # no protocol-level audits of the five as a whole; component audits vary
  track_record: years          # ActivityPub 2018, SSB 2014-era, Nostr 2020+, atproto 2022+, Pubky 2023+
```

Claims kept deliberately conservative: atproto migration facts per atproto.com guides (migration live since early 2025, "not a formal part of the protocol", PLC read replicas 2026-02-18); ActivityPub facts per W3C Recommendation (2018-01-23); SSB facts per the Scuttlebutt Protocol Guide (ssbc.github.io) and scuttlebutt.nz docs; Pubky facts per docs.pubky.org and this library's own notes checked 2026-11-10; concentration assessment sourced from Bluesky's own transparency reporting as summarized in the atproto stack guide.

## Primary sources

### Specs
- Nostr NIPs — [github.com/nostr-protocol/nips](https://github.com/nostr-protocol/nips) (NIP-01 events, NIP-65 outbox, NIP-26 delegation, NIP-46 remote signing).
- AT Protocol — [atproto.com/guides/overview](https://atproto.com/guides/overview), [specs/account](https://atproto.com/specs/account), [guides/account-migration](https://atproto.com/guides/account-migration), [guides/the-at-stack](https://atproto.com/guides/the-at-stack), [blog/plc-replicas](https://atproto.com/blog/plc-replicas) (2026-02-18).
- ActivityPub — [W3C Recommendation, 23 January 2018](https://www.w3.org/TR/activitypub/) (Lemmer-Webber, Tallon, Shepherd, Guy, Prodromou).
- Secure Scuttlebutt — [Scuttlebutt Protocol Guide](https://ssbc.github.io/scuttlebutt-protocol-guide/), [scuttlebutt.nz/docs/protocol](https://scuttlebutt.nz/docs/protocol/).
- Pubky — [docs.pubky.org](https://docs.pubky.org), [github.com/pubky/pubky-homeserver](https://github.com/pubky/pubky-homeserver).

### Assessments and status
- Bryan Newbold on PDS migration maturity (atproto blog, Oct 2025), and Bluesky 2025 transparency reporting on hosting concentration.
- Manyverse ([github.com/staltz/manyverse](https://github.com/staltz/manyverse)) — maintained SSB client.
