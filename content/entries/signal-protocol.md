---
title: "The Signal Protocol"
slug: signal-protocol
type: deep-dive
pillars: ["messaging"]
readiness: battle-tested
description: "The Signal Protocol, the reference for end-to-end encrypted messaging: X3DH and PQXDH key agreement, the double ratchet, and post-quantum upgrades."
dek: "The reference for asynchronous end-to-end encryption: forward secrecy, post-compromise security, deniability, and now post-quantum hybrid key exchange."
updated: 2026-10-25
created: 2026-04-25
origin: vault
source: "07-Encrypted-Messaging/Signal Protocol Technical.md"
aliases: ["Signal Protocol", "Double Ratchet"]
tags: ["signal", "e2ee", "double-ratchet", "x3dh", "pqxdh", "mls", "messaging", "deep-dive"]
---

## Why it's the reference

Most modern E2EE messengers (WhatsApp, Google Messages RCS, Skype Private Conversations, Wire 1.0, early Element) are direct or close ports of the Signal Protocol. The combination of:

- X3DH initial key agreement,
- Double Ratchet per-message key derivation,
- Sealed sender for metadata reduction,
- PQXDH post-quantum hybrid initial agreement (since 2023),

…produces a protocol with strong properties that few competitors match formally:

| Property | Means |
|----------|-------|
| Forward secrecy | Compromising current keys doesn't expose past messages |
| Post-compromise security | Future messages re-secure after key compromise once a ratchet step occurs |
| Deniability | No long-term signature on message content; recipients can't prove who sent what |
| Asynchronous start | Two parties can establish a session without both being online |
| Post-quantum forward secrecy | PQXDH protects current sessions against future quantum decrypt-later |

## X3DH (Extended Triple Diffie-Hellman)

Initial key agreement when Alice wants to message Bob who is offline. Bob's server hosts a pre-key bundle:

- `IK_B` — Bob's identity key (long-term)
- `SPK_B` — Bob's signed pre-key (medium-term)
- `OPK_B` — Bob's one-time pre-key (single-use)

Alice fetches the bundle and computes:

```
DH1 = DH(IK_A, SPK_B)
DH2 = DH(EK_A, IK_B)       (EK_A = ephemeral)
DH3 = DH(EK_A, SPK_B)
DH4 = DH(EK_A, OPK_B)      (if OPK present)
SK  = KDF(DH1 || DH2 || DH3 || DH4)
```

`SK` is the root key for the Double Ratchet. Alice attaches her ephemeral public key and identity key to her first message; Bob can re-derive `SK`.

## PQXDH (Post-Quantum Extended Triple Diffie-Hellman, 2023)

Adds an ML-KEM-1024 KEM to X3DH. Bob's pre-key bundle now includes a signed PQ pre-key (`PQPK_B`). Alice generates an ML-KEM ciphertext encapsulating to `PQPK_B`; the resulting shared secret is mixed into the X3DH KDF.

```
SK = KDF( X3DH_secrets  ||  ML-KEM-shared-secret )
```

The hybrid combines classical agreement with a post-quantum KEM. Signal’s initial 2023 deployment used CRYSTALS-Kyber-1024; calling that historical deployment ML-KEM would conflate the submission algorithm with the later standard.

### SPQR and the Triple Ratchet (2025)

PQXDH only covers session *initiation*. Signal announced the Sparse Post Quantum Ratchet (SPQR) on 2 October 2025, which adds a continuously-advancing post-quantum ratchet mixed into the Double Ratchet — Signal calls the combination the **Triple Ratchet**. SPQR is specified in the ML-KEM Braid protocol (Revision 1, 21 February 2025, last updated 26 September 2025), a Sparse Continuous Key Agreement protocol built on ML-KEM with incremental KEM semantics and Reed-Solomon erasure coding to chunk the large KEM messages; it replaces the Diffie-Hellman ratchet as the public ratchet part of the protocol. The reference implementation is `signalapp/SparsePostQuantumRatchet` (Rust), and the underlying Triple Ratchet construction is Dodis, Jost, Katsumata, Prest and Schmidt, ePrint 2025/078.

Two details from the specification worth recording for a protocol reference: the protocol uses FIPS 203 ML-KEM, whose encapsulation-key hash gives key-binding properties beyond standard IND-CCA security (the spec flags this for anyone evaluating an alternate KEM); and the Rust implementation is translated to F\* on every CI run using `hax`, with proofs that the crate is panic-free.

## Double Ratchet

After the initial `SK`, every message derives a fresh key. Two ratchets:

- DH ratchet: when Alice sends a new message after receiving from Bob, she generates a new ECDH keypair and includes the public key. Bob ratchets forward on receipt. Provides post-compromise security.
- Symmetric ratchet: within a "sending chain" between DH steps, message keys derive from a chained KDF. Provides forward secrecy.

```
Root chain:    K_root  ──(DH)──►  K_root'  ──(DH)──►  K_root''
               │                 │                  │
               KDF                KDF                KDF
               ▼                  ▼                  ▼
Send chain:   K_s, K_s', K_s''…  (each KDFed for forward secrecy)
```

The result: each message is encrypted under a unique key, deletable immediately after decryption.

## Sealed sender

By default the server knows `sender_id → recipient_id`. Sealed sender envelopes the sender identity inside the encrypted payload; the server sees only the recipient.

The service checks the recipient’s delivery token to control abuse. The receiving client verifies the sender certificate carried inside the encrypted envelope.

Limit: the server still sees connection metadata (IP, timing). For full metadata privacy, combine with Tor.

## Group messaging

Signal's original group protocol was pairwise: every group message sent N times. Modern Signal moved to a Sender Keys scheme (one symmetric chain per sender within the group). Limitations: leaving requires re-keying. Not as strong as MLS for very large groups.

MLS (RFC 9420) is the IETF standard for group E2EE: TreeKEM-based continuous group key agreement scaling to thousands. Wire and Cisco WebEx use it; Signal has not migrated yet. RFC 9750 (the MLS architecture, published 2025) adds the guidance RFC 9420 leaves to the application, including key rotation frequency and the Authentication Service / Delivery Service split.

MLS is now shipping in mainstream clients, which changes the comparison table for anyone choosing a group-messaging stack. Google and Apple began rolling out end-to-end encrypted RCS across Android and iPhone on 11 May 2026, built on the GSMA Universal Profile 3.0 and MLS, with encryption on by default for supported carrier/device combinations; Discord rolled out end-to-end encryption on voice and video calls using MLS for scalable group key exchange in 2026. Signal remains on Sender Keys, so the MLS-vs-Sender-Keys tradeoff in this note still describes Signal accurately, but "group E2EE without MLS" now means Signal, WhatsApp and Matrix-class deployments, not the whole market.

## Implementation surfaces

| Component | Library | Notes |
|-----------|---------|-------|
| Core protocol | [libsignal](https://github.com/signalapp/libsignal) | Rust core, language bindings. `v0.107.0` (2026-11-10) |
| Post-quantum ratchet | [SparsePostQuantumRatchet](https://github.com/signalapp/SparsePostQuantumRatchet) | Standalone Rust crate for SPQR, mixed into the Double Ratchet |
| Group | Sender Keys (in libsignal) | Signal proprietary group |
| Server-side | Signal-Server (Java) | KGB / contact discovery |
| Contact discovery | Private discovery using SGX | `Overview - Private Information Retrieval` |
| Sealed sender certificates | Signal-issued, time-limited | Operationally tied to Signal |
| Key transparency | [key-transparency-server](https://github.com/signalapp/key-transparency-server), [key-transparency-auditor](https://github.com/signalapp/key-transparency-auditor) | Append-only log, IETF `draft-ietf-keytrans-protocol` |
| Secure backups | SecureValueRecovery2 | Supplemental daily-rotating key held in a TEE |

## Key transparency and automatic key verification (2026)

Signal shipped "automatic key verification" on 11 August 2026, which is the user-facing half of a key transparency system. The problem it addresses is the Mallory-in-the-middle attack on the key directory: the server distributes public keys, so a malicious or compromised directory could swap a contact's key and read or tamper with messages.

The mechanism is an append-only, cryptographically protected, globally consistent log of identifier-to-key mappings, with a binary-search structure over successive index snapshots so a client can verify that the key it was given matches the one in the log. Signal runs two services: `key-transparency-server` maintains the log, `key-transparency-auditor` runs the third-party auditing, and Cloudflare and Trail of Bits are named as independent auditors. The server implements the IETF `draft-ietf-keytrans-protocol` with Signal-specific modifications.

The honest limits are in Signal's own documentation. Automatic verification is deliberately unavailable where the phone number is stale (a contact changed number), where a contact's number is not discoverable by number, or where the connection has chosen not to expose their number — in those cases Signal falls back to manual safety numbers. Users who do not want to rely on any third party, including Signal and the auditors, can disable the feature under Privacy > Advanced. It is an addition to the safety-number system, not a replacement for it.

## Backups (2025-2026)

Signal Secure Backups went from announcement to general availability across every platform over a year: Android beta in September 2025, iOS 8.30 and a revamped cross-platform on-device backup in September 2026, with Desktop, Linux, macOS and Windows covered by the cross-platform format. It is opt-in and end-to-end encrypted, and the design mirrors Signal's group system — backups are stored without a direct link to a payment plan or Signal account, and media is re-encrypted under a key unique to the backup and padded so that file sizes do not leak group membership.

Two structural facts matter for a protocol reference. First, the hosted service adds a layer of forward secrecy that the user-held recovery key alone does not: a supplemental key that rotates daily, held in a TEE, and clients use remote attestation to confirm the old key was discarded on replacement. Second, on-device backups do **not** get that property, because the storage layer is arbitrary — a personal drive, a NAS, a third-party cloud — so the on-device recovery key can decrypt all past backups, not just the most recent one. Either way, a backup archive excludes disappearing messages scheduled to vanish within 24 hours, and a free account keeps text messages plus the last 45 days of media.

## What Signal doesn't solve

- Server-controlled identity (phone number). Signal requires a phone for registration; usernames since 2024 mitigate display, not registration.
- Centralized infrastructure. Signal-Server is one organization; takedown removes the messaging fabric.
- Backups. Signal Secure Backups are now end-to-end encrypted and opt-in, but enabling them still trades deletability for recoverability: a recovery key held by the user is a standing decryption capability over the archive, and on-device backups over a user-controlled store give that key access to every past snapshot.
- Group membership privacy. Signal’s private-group design aims to keep group membership and attributes hidden from the service; network metadata remains a separate concern.
- Endpoint compromise. Malware on the phone reads everything pre-encryption.

These motivate the federated and decentralized alternatives: [Matrix and E2EE](/kb/matrix/), [Nostr Deep Dive](/kb/nostr-protocol/), SimpleX.

## Trade-offs

### Strengths

- Best-in-class cryptographic core, formally analyzed (CRYPTREC, ProVerif).
- Smooth UX: sealed sender, disappearing messages, view-once.
- Production PQ readiness: PQXDH shipped years before most peers.

### Limitations

- Centralization: single org, single jurisdiction.
- Phone-number identity: non-pseudonymous registration.
- No multi-device peer-to-peer: secondary devices link to a primary.
- Backups outside the protocol undermine deletability if used.

## Primary sources

- [The X3DH Key Agreement Protocol](https://signal.org/docs/specifications/x3dh/)
- [The Double Ratchet Algorithm](https://signal.org/docs/specifications/doubleratchet/)
- [The PQXDH Key Agreement Protocol](https://signal.org/docs/specifications/pqxdh/)
- [A Formal Security Analysis of the Signal Messaging Protocol](https://eprint.iacr.org/2016/1013)
- [RFC 9420: Messaging Layer Security](https://www.rfc-editor.org/rfc/rfc9420.html)
- [libsignal implementation](https://github.com/signalapp/libsignal)
- [Signal private group system](https://signal.org/blog/signal-private-group-system/)
- [Signal: PQXDH deployment](https://signal.org/blog/pqxdh/)
- [Signal: sealed sender](https://signal.org/blog/sealed-sender/)
- [Signal private contact discovery](https://signal.org/blog/private-contact-discovery/)

For the distinction between the Signal app and other messenger architectures, see [Choosing a private messenger](/kb/compare-messengers/). Compare [XMPP with OMEMO](/kb/xmpp-omemo/) and [Delta Chat](/kb/delta-chat/).
