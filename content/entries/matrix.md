---
title: "Matrix and End-to-End Encryption"
slug: matrix
type: deep-dive
pillars: ["messaging"]
readiness: battle-tested
description: "Matrix, the federated communication protocol behind Element: how its end-to-end encryption works, and the metadata that federation exposes."
dek: "Federated, decentralized, eventually-consistent communication. Large-group E2EE at the cost of richer metadata exposure than Signal or Nostr."
updated: 2026-11-21
created: 2026-04-25
origin: vault
source: "07-Encrypted-Messaging/Matrix and E2EE.md"
aliases: ["Matrix", "Element", "Megolm"]
tags: ["matrix", "e2ee", "federation", "mls", "olm", "megolm", "messaging", "deep-dive"]
---

## What Matrix provides

Matrix is a federated open standard for real-time communication: chat, VoIP, IoT, file sharing. The unit of identity is `@user:homeserver.tld`; rooms span multiple homeservers via federation. Compared to Signal, it is more complex, more flexible, and leaks more metadata. Compared to Nostr, it has stronger consistency and weaker identity portability.

Pillars:

- Open spec — Matrix Specification (CS API, S2S API, AS API).
- Federated — homeservers exchange events; no single org runs the network.
- E2EE optional but default in Element — Olm (1:1) and Megolm (group).
- Rich room model — power levels, state events, persistent room state, threaded replies.
- Bridges — gateways to IRC, XMPP, Telegram, Discord, Signal, etc. (E2EE breaks at the bridge).

## Encryption: Olm and Megolm

### Olm — Double Ratchet variant

Per-device pairwise encryption. Equivalent design to Signal's Double Ratchet, adapted for Matrix's "many devices per user" model. Each user's devices have their own keys.

### Megolm — group ratchet

For rooms, a sender publishes a *session* (a ratcheting symmetric chain) to all members. Members encrypt incoming Megolm sessions per-device using Olm. Properties:

- Forward secrecy: yes, per ratchet step.
- Post-compromise security: only on session rotation (which clients do periodically and on member changes).
- Membership privacy: limited; the homeserver knows the room roster.

### Cross-signing and key verification

Identity verification across devices via cross-signed keys. UX is emoji or numeric short-code comparison. Reduces the TOFU footgun substantially since 2020.

### MLS migration

Matrix has an MLS profile in development that replaces Olm/Megolm with the IETF MLS standard (RFC 9420). Production rollout is staged; stable group E2EE with TreeKEM for large rooms.

## Federation model

```
homeserver A          homeserver B
   │                       │
@alice:A           @bob:B
   │                       │
   └── room !abc:A ────────┘
       events propagate via S2S API
```

The room is owned by its origin server and replicated to all servers with members. Server outages mean partial outages for that server's users; the room continues elsewhere.

### What homeservers see

| About own users | About remote users |
|-----------------|--------------------|
| Identity, login, devices | Their MXIDs (visible in room) |
| Encrypted message metadata (sender, time, room) | Same |
| Room rosters, membership changes | Same for federated rooms |
| Local IPs, login timing | Indirect (via S2S timing) |

E2EE protects content; room participation, timing, and topology are not hidden at the federation layer.

## Trade-offs vs Signal and Nostr

| Property | Signal | Matrix | Nostr |
|----------|--------|--------|-------|
| Identity | Phone | MXID `@u:server` | npub (key) |
| Account portability | None | MSC4133 in progress | Trivial |
| Federation | None | Yes | No formal federation; relays |
| Metadata exposure | Lower | Higher (homeservers) | Higher for unencrypted; gift-wrap fixes for DMs |
| Group scaling | Limited (Sender Keys) | Good (Megolm; MLS coming) | Application-layer rooms |
| Censorship-resistance | Low | Medium | High |
| Rich messaging features | Medium | Highest | Growing |

## Implementations

### Servers

The reference implementation moved. `matrix-org/synapse` and `matrix-org/dendrite` are **both archived** (Synapse's last push 2024-04-26, Dendrite's 2024-11-25) — the live trees are `element-hq/synapse` and `element-hq/dendrite`. Anyone still pointing at the `matrix-org` paths is reading a two-year-old snapshot.

- Synapse (reference, Python) — most-deployed; matures slowly. Now at `element-hq/synapse`; **v1.165.0 (2026-11-10)**, v1.166.0rc1 tagged 2026-11-17.
- Dendrite (Go, microservices) — now at `element-hq/dendrite`; last tagged release **v0.15.2 (2025-08-15)**, repo pushed 2026-09-17. Slowest-moving of the three.
- Conduit (Rust, single-binary) — the project **renamed and forked twice**: Conduit → Conduwuit → **Tuwunel** (`matrix-construct/tuwunel`, 2,798 stars, pushed 2026-11-21, described as "Official successor to conduwuit"). The `matrix-org/conduit` repo is gone.
- MAS (Matrix Authentication Service, OIDC bridge) — replaces password login for newer Synapse. Now `element-hq/matrix-authentication-service`; **v1.29.0 (2026-11-10)**, v1.30.0-rc.0 on 2026-11-17.

### Clients

- Element (web, desktop, iOS, Android) — reference client. `element-hq/element-web` at **v1.12.35 (2026-11-12)**, v1.12.36-rc.1 on 2026-11-19.
- FluffyChat (Flutter) — multi-platform.
- Cinny (web) — Discord-like UI.
- Element X (Matrix Rust SDK) — newer, faster, sliding-sync-based. Android at **v26.11.1 (2026-11-17)**. The SDK itself is `matrix-org/matrix-rust-sdk` at **matrix-sdk-0.19.1 (2026-09-18)**; the JavaScript SDK `matrix-org/matrix-js-sdk` at **v45.1.0 (2026-11-11)**.

## Operational concerns

### Self-hosting

A 100-user Synapse homeserver is feasible on a $10/month VPS, until it joins a popular room with thousands of remote members and storage explodes (the classic "join Matrix HQ" gotcha). Plan disk, plan database (Postgres), plan media storage (S3-compatible).

### Privacy hardening

- Disable URL previews (the homeserver fetches URLs, leaking room contents).
- Disable presence unless needed.
- Use ephemeral or disposable MXIDs for sensitive joins.
- Pair E2EE with Tor SOCKS for the client.
- Audit room state for unwanted user-impersonating bots.

### Account recovery

Cross-signing plus key backup means recovery is possible from a Recovery Key (essentially a passphrase-encrypted backup of decryption keys). Lose it AND all devices, and you cannot decrypt history.

## Trade-offs

### Strengths

- Rich, well-specified protocol. No reverse engineering.
- Federation removes single-org control. Matrix.org is *one* server, not the only one.
- Bridges to legacy networks. Pragmatic interoperability.
- Open, audited E2EE. Megolm has had bugs; they get fixed in the open.
- Strong group support. Multi-thousand-member encrypted rooms.

### Limitations

- Metadata via federation. Homeservers see who is in which room.
- Complexity. Synapse is heavyweight; running it correctly takes care.
- Identity portability is poor today. Rebinding `@old:A` to `@new:B` loses follower-equivalent context.
- E2EE off by default in legacy contexts. Old public rooms are unencrypted; bridged rooms break encryption.
- Inconsistent client crypto correctness. Bugs surface at the boundary of Olm/Megolm and the room state machine.

## Attack surface

| Attack | Description | Mitigation |
|--------|-------------|------------|
| Compromised homeserver | Inject device keys, exfiltrate metadata | Cross-signing, key verification, self-host |
| Federation poisoning | Malicious S2S claims | Server-key signing, ACLs |
| Bridge injection | Bridge logs unencrypted plaintext | Don't bridge sensitive rooms; treat bridges as "not E2EE" |
| Key-reuse via room rejoin | Stale Megolm session compromise | Periodic rotation, member-change rotation |
| Unsigned device additions | Malicious device added via account takeover | Cross-signing verification on every new device |
| Room state poisoning | Attacker promotes themselves via crafted state event | Bug class, fixed by spec; audit power-level events |

## Recent developments (2024-2026)

- MLS migration profile: partial rollout in Element X.
- Sliding Sync (MSC3575): dramatically faster client cold-start; deployed.
- Element X stable releases: Rust SDK reaches feature parity.
- MAS / OIDC: modern auth replacing password login.
- Account migration spec: **still not MSC4133** — see the correction below.

### Correction: MSC4133 is not the account-migration proposal

The earlier version of this note cited "MSC4133" for account migration and account portability. That is wrong, and the citation did not survive a check against the proposal repository.

**MSC4133 is "Extending User Profile API with Custom Key:Value Pairs"** — it adds arbitrary `key:value` fields to global user profiles, on the model of `avatar_url` and `displayname`. It has nothing to do with moving an account between homeservers.

There is no account-migration proposal in the `matrix-org/matrix-spec-proposals` proposals directory. Of the **281** proposal filenames read on 2026-11-21, **none** is an account-migration proposal and no file's title contains "migrat". The number usually cited in the wild, **MSC4162**, is in fact "One-Time Key Reset Endpoint" — GitHub PR `matrix-org/matrix-spec-proposals#4162`, opened 2024-07-02 by kegsay, still **open** and never merged. The two proposals nearest the topic are both about *portable identities* rather than account migration, and both are also still open:

- **MSC2787 "Portable Identities"** — PR #2787, opened 2020-09-23.
- **MSC4348 "Portable and serverless accounts in rooms"** — PR #4348, opened 2025-09-09 by Gnuxie.

The Foundation's own tracker is the clearest statement of the state of play. `matrix-org/matrix.org#3158` ("consider writing an account migration guide", opened 2026-01-15) and `matrix-org/matrix.org#3213` ("Add account migration guide", opened 2026-02-12) are **both still open**. The Matrix Foundation's 2024-03-14 post "Why matrix.org" explains why: "The Foundation will implement an account migration tool to allow people to migrate to another server. A proper portable identity mechanism would be better — however, the Foundation had to pause its development due to a lack of funding. Such a mechanism would also rely on a new room version. It would only allow migrating conversations that happened after a room upgrade to that hypothetical new version, which results in data loss." That post also notes "Portable identities are very desirable but will take time to materialise" and that "P2P Matrix depends on a portable identity mechanism and is further away in the future."

Practical consequence: **"account portability" is still theoretical for Matrix.** The newest spec release, **v1.19 (2026-07-08)**, contains no account-migration endpoint, and any guide telling you to rebind `@old:A` to `@new:B` is describing something that does not exist in a shipped specification. The v1.19 changelog is where the real 2026 additions live:

- `GET /_matrix/client/v1/mutual_rooms` (MSC2666) — new endpoint.
- **Encrypted history sharing** (MSC4268) — the first spec-level work on letting a user share previously-sent encrypted history with a new device or new member. This is the direction the "Migration" heading above was really pointing at, and it is the relevant primitive for anyone who wants a successor device to read old messages.
- `m.key_backup` account data (MSC4287) — key-backup state becomes user-controlled account data rather than a server-side opaque blob.
- Image packs (MSC2545) — `m.room.image_pack` and `m.image_pack.rooms` for custom emoticons and stickers.
- Room directory ordering (MSC4423) — the directory no longer returns rooms in a server-defined order rather than largest first.
- `unsigned.replaces_state` specified in client-formatted events.
- SAS commitment calculation for `m.key.verification.accept` clarified.

The sliding-sync line is also broader than the note implied: MSC4186 (**simplified sliding sync**) and a family of sliding-sync extension MSCs landed in 2026 — 4508 (typing), 4538 (to-device), 4543 (E2EE), 4548 (account data) and 4551 (receipts) — with MSC4222 covering "sync v2 state after".

## Primary Sources

- Matrix Specification — [spec.matrix.org](https://spec.matrix.org)
- *Olm specification* — [gitlab.matrix.org/matrix-org/olm](https://gitlab.matrix.org/matrix-org/olm)
- *Megolm specification* — same repo.
- Hodgson, *Matrix.org: an open standard for decentralised communication*, FOSDEM talks 2014–2024.
- Matrix Foundation reports — [matrix.org/blog](https://matrix.org/blog)
- RFC 9420, *Messaging Layer Security* — for the MLS migration.

Compare [XMPP with OMEMO](/kb/xmpp-omemo/) and [Delta Chat](/kb/delta-chat/) in [Choosing a private messenger](/kb/compare-messengers/).
