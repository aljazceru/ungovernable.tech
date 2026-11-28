---
title: "Satellite Datacasting"
slug: satellite-datacasting
type: deep-dive
pillars: ["mesh", "circumvention"]
readiness: usable
description: "One-way satellite datacasting, such as Blockstream Satellite, as a cheap way to deliver verified data where there is no terrestrial network."
dek: "One-way broadcast from orbit: the cheapest way to keep a piece of the network alive when the network itself is gone."
updated: 2026-11-19
created: 2026-11-19
origin: vault
source: "05-Off-Grid-Networks/Satellite Datacasting.md"
aliases: ["Blockstream Satellite", "Othernet", "Satellite Broadcasting", "One-Way Satellite"]
tags: ["off-grid", "satellite", "datacasting", "bitcoin", "broadcast", "censorship-resistance", "deep-dive"]
related: ["blockstream-satellite", "satellite-broadband", "starlink-risk"]
---

## What datacasting is, and what it is not

Datacasting means a transmitter uplinks data to a satellite, and the satellite re-broadcasts it to every receiver in a footprint. There is **no return path**. The receiver cannot ask for anything, cannot acknowledge anything, and cannot be individually addressed. Everything the receiver will ever learn, it must learn by listening.

That single fact is the entire trade-off table:

| Property | Datacasting | Terrestrial mesh ([Meshtastic](/kb/meshtastic/), [Reticulum](/kb/reticulum/)) | Satellite broadband ([Satellite Broadband and Starlink Risk](/kb/starlink-risk/)) |
|---|---|---|---|
| Return path | None | Full duplex | Full duplex |
| Works with all ground links cut | Yes | Yes (local only) | Yes |
| Receiver is individually identifiable | No (passive listening) | Yes, by address | Yes, by account and terminal |
| Traffic is verifiable end-to-end | Only if the payload is self-certifying | Depends on protocol | Depends on protocol |
| Cost per receiver | Dish + receiver ($500–900) | $25–150 | $149–1,999 + subscription |
| Operator can censor one user | No (but can censor everyone) | No | Yes |

The killer property of datacasting is that it needs **no ground infrastructure at all**. A dish, a power supply and a piece of hardware that validates what it hears is the whole requirement. If the only thing you need to survive an internet shutdown is a copy of a blockchain, a map archive, a keyset or a signed announcement list, datacasting is the only transport that delivers it under total ground failure.

The killer weakness is that it is **push-only, so you are at the mercy of whoever fills the feed**. There is no request channel, so you cannot ask for the thing you actually need, and you cannot make the feed respond to your situation.

## Blockstream Satellite — the system that is actually running

Blockstream Satellite broadcasts the Bitcoin blockchain worldwide, free of charge, over geosynchronous satellites. It is the only live commercial datacasting service with a documented hardware product and an open-source client.

### Architecture

Ground stations called **teleports** participate in the Bitcoin network themselves, upload blocks to geosynchronous satellites at 35,786 km, and the satellites re-broadcast those blocks across a wide footprint. Each teleport also receives blocks from the *other* teleports, so the teleports themselves cannot be partitioned from one another. The result is a ring of ground stations around the planet, which is the whole redundancy story: killing one teleport does not break the broadcast.

Anyone in a coverage area with a small antenna and a USB receiver can rebuild the chain from scratch, offline, with no internet. The receiver is not a client of a service — it is an independent Bitcoin full node whose blocks arrive by radio.

### The live beacon inventory

From the project's own frequency guide (checked 2026-11-19). Three bands are used depending on region: **C band 3.7–4.2 GHz**, **Ku low 10.7–11.7 GHz**, **Ku high 11.7–12.75 GHz**.

| Satellite | Band | Polarisation | Downlink frequency |
|---|---|---|---|
| Galaxy 18 | Ku high | Horizontal | 12035.1 MHz |
| Telstar 11N (Africa) | Ku low | Horizontal | 11470.3 MHz |
| Telstar 11N (Europe) | Ku low | Vertical | 11494.51 MHz |
| Telstar 18V (Ku) | Ku low | Horizontal | 11507.9 MHz |
| Telstar 18V (C) | C | Vertical | 4140.0 MHz |

Note the geometry: **Telstar 18V transmits two separate beams in two different bands**, so parts of the Asia-Pacific region can hear two satellites simultaneously and run two receivers for roughly double the block transfer rate. Everywhere else, coverage is a single beam.

### Software state (2026-11-19)

The client is `blocksat-cli` / `blocksat-gui`, GPL-3.0, on GitHub as `Blockstream/satellite` (1,046 stars, last push 2026-06-02).

A version-anchor trap worth recording: **the GitHub "Releases" list still shows v2.5.1 (published 2025-05-08) as the latest release, while the tag list and the CHANGELOG both show v2.5.2**. The CHANGELOG gives the v2.5.2 release date as **2026-05-26**, and the two commits that produced it are `0c128b51` "Update G18 downlink frequency" (2026-05-26) and `a7f69be4` "Update v2.5.2 release date" (2026-06-02). The release-feed ordering is stale, not the version. v2.5.2's only substantive change is the **Galaxy 18 downlink frequency**, which means an old receiver simply tunes to the wrong frequency and appears dead.

Installation is via an Ubuntu PPA (`blockstream/satellite`), a Fedora COPR, or Blockstream's own apt repository at `aptly.blockstream.com` (Debian and Raspberry Pi OS), or `pip3 install blocksat-cli blocksat-gui`.

Four receiver paths are supported: the **Novra S400** standalone (two independent RF channels, so it can hold two satellites at once with a single box), the **TBS 5927 / 5520SE** USB receiver, a **Selfsat>IP22** Sat-IP flat-panel antenna, and a plain **SDR receiver** running Gqrx — the SDR path needs no dedicated demodulator hardware at all, only a software-radio dongle and a 1.2 MHz-wide signal to point at.

### Hardware reality: the store is sold out

Checked directly against the Blockstream store on 2026-11-19:

| Product | Price | State |
|---|---|---|
| Blockstream Satellite Pro Kit | $900 | **Sold out** |
| Blockstream Satellite Base Station | $500 | **Sold out** |

This is the single most consequential practical fact about the system today. The hardware exists, the software is maintained, the beacons are broadcasting — and there is no way to buy a receiver from the vendor. Anyone planning a datacasting build is sourcing second-hand or building an SDR receiver from parts.

The marketing pages under `blockstream.com/satellite/` also now redirect to the corporate homepage; the **live documentation is the GitHub Pages site** at `blockstream.github.io/satellite`, which is current (it carries the 2026 Galaxy 18 frequency).

### The Satellite API — the only return path

The uplink side is a paid service, and it is the interesting part of the design. `Blockstream/satellite-api` (MIT, 38 stars, last push 2026-08-26) is a Lightning App built on c-lightning and lightning-charge, running as a docker-compose stack of API server, transmitter daemon, lightning-charge and Redis.

The flow: a sender POSTs an order with a **bid in millisatoshis**, receives a Lightning invoice, pays it, and the message is queued for the next teleport transmission window. The Lightning payment is not a metaphor — it *is* the queue priority mechanism, and it is what makes the uplink economically survivable without an advertiser or a state funder.

The REST surface is small and documented: `POST /order`, `POST /order/:uuid/bump` (raise your bid), `GET /order/:uuid`, `DELETE /order/:uuid`, `GET /orders/:state`, `GET /message/:seq_num`, `GET /info`, `GET /subscribe/:channels`. Errors are explicit: `BID_TOO_SMALL` (102), `MESSAGE_FILE_TOO_SMALL` (117), `MESSAGE_FILE_TOO_LARGE` (118), `MESSAGE_MISSING` (126), `ORDER_CHANNEL_UNAUTHORIZED_OP` (130).

**Encryption is on by default.** `blocksat-cli api cfg` generates a GPG keypair, and every message is encrypted to the recipient's key fingerprint (`-r [fingerprint]`) and optionally signed (`--sign`). Two things follow from that. First, the API server sees ciphertext but still sees the metadata — who ordered, when, how big, which channel. Second, `--plaintext` exists as a documented mode, in which the message is visible to every listener on that channel, and every listener's client saves it to disk. Plaintext mode is fine for public announcements and is a data leak for anything else.

**Forward error correction (`--fec`)** adds redundancy so a receiver can reconstruct a message that was partially lost — the satellite channel is the unreliable part, not the sender.

**Channels** are numbered and separated: channel 1 is the default user channel, channel 4 carries Lightning gossip snapshots (so a Lightning node can sync channel state over satellite), and channel 5 carries Bitcoin and Bitcoin Core source code (so a node can bootstrap itself offline). The gossip snapshot and source-code channels are the quiet genius of the design: they turn "we sent you some bytes" into "you can now operate a full node with zero terrestrial dependency".

**`blocksat-cli api listen --exec`** runs a command on a successfully decrypted message. The safety design is worth understanding: it requires *both* successful decryption (the message was addressed to your key) *and* a valid signature from a chosen sender. There is an `--insecure` variant that drops the signature requirement and executes any decrypted file. The tool documents it as "use at your own risk" and it means what it says — this is remote code execution by design, and the only thing standing between a hostile message and your shell is your own keyring configuration.

The API listener also multiplexes: **the incoming stream mixes every user's transmissions**, and a listener is expected to fail decryption on almost everything it receives.

### The monitoring server and satellite-borne 2FA

There is an opt-in receiver telemetry channel (`--report` on every receiver type) that reports performance metrics to a Blockstream-hosted server, and its registration procedure performs a **two-factor authentication over the satellite itself**: the client sends a registration request over the internet with the user's GPG public key, and completes the authentication by receiving and signing a challenge that arrives over the satellite downlink. That is a genuinely nice piece of design — it proves the receiver is actually receiving radio, and it does so without trusting the internet path.

## Othernet — the same idea, and why it died

Othernet is the important precedent. It is the only other serious attempt to make datacasting a consumer product, and its collapse is the honest counterweight to Blockstream's success.

### What it tried

Founded 1 February 2014 by Syed Karim, initially funded by the Media Development Investment Fund (MDIF). The stated goal was a worldwide library of the "core archive of human knowledge" delivered by satellite to people with no internet, free of charge and anonymously.

The technical line was datacasting from the start: content pushed into conventional **geostationary** satellite transponders, received by small dishes, with Wi-Fi hotspots distributing it locally. The band history is a series of reversals:

- **Ku band first**, broadcasting over Galaxy 19, Eutelsat 113 West A, Hot Bird, Intelsat 20, AsiaSat 5 and ABS-2.
- **2016: switched to L band**, using three Inmarsat satellites (F1 for Asia-Pacific, F3 for the Americas, F4A for Europe/Middle East/Africa).
- **2017: switched back to Ku**, this time receiving without needing a dish at all.
- **2018: LoRa modulation over a Ku-band link** to a geostationary satellite, 71,572 km round trip, raising the download rate from 2 kb/s to **30 kb/s**.

The data-volume promises shrank as fast as the hardware changed. The original L-band plan was 1,600 Mbit/day. By the 2015 Indiegogo campaign the headline figure had been cut to **16 Mbit/day (2 MB)** with a stated cap of 800 Mbit/day, and the hardware was a Raspberry Pi.

### The hardware graveyard

Othernet shipped and abandoned receivers at a rate that is instructive in itself: **Pillar** receivers, **Lantern** units (solar-powered, 12 hours as a receiver and 4 hours as a Wi-Fi hotspot), the cheaper **Lighthouse** DIY kits from July 2015 at $35–135, the **SDRx** kit, the **Dreamcatcher**, the **moRFeus** RF converter crowdfunded on Crowd Supply in 2018, and a **Bullseye 10 kHz LNB** in 2020 for Es'hail 2. The company's own receiver generations obsoleted each other, and stock was sold on eBay once superseded.

### The criticism that was correct

At the 2016 Chaos Computer Club conference in Hamburg, Daniel Estévez demonstrated that **Othernet had left the HTTP port open on its satellite modem, exposing the login page** to anyone on the local network. A separate measurement found the actual data stream delivered **15.14 MB/day against a claimed 20 MB/day**. That pattern — a broadcast product whose own network hygiene is weaker than the open-source alternatives — is the reason the project never became infrastructure.

The structural criticism was also correct: content was curated by a single US-based company, which collided head-on with net neutrality, and the curation model meant a community could not vote content off the air. Wired reported the sponsored-content conflict directly; BuzzFeed News criticised one-way transmission as a poor distribution method for the kind of material Othernet wanted to send.

### Verified current state (2026-11-19)

- **Karim announced on the Othernet forums that the transmission would end by 31 December 2024.**
- **Othernet Inc. is listed as out of business as of 1 November 2025** (company registry data via Pitchbook).
- The GitHub organisation `Othernet-Project` still lists 164 public repositories, but the most recent pushes are old: `Dreamcatcher` 2024-04-02, `dreamcatcher-chat` 2022-04-07, `open-ondd` 2021-04-14, `dir2fat32` 2021-04-13, `uploads` 2021-03-26. Nothing from the active era is still being built.
- **The organisation's listed blog domain `othernet.is` no longer resolves.** `othernet.org` still resolves but is now an unrelated IRC community site that describes itself as founded in 1997 — the domain outlived the company and was repurposed. Anyone following an old Othernet link today lands somewhere else entirely.

### What Othernet teaches

1. **Curation is a political liability.** A single-curator broadcast is a single point of censorship and a single target for criticism. Blockstream's answer — broadcast only data that validates itself cryptographically, and let anyone run the receiver — is why it survived where Othernet did not.
2. **One-way without a verifier is just an RSS feed from orbit.** Othernet's content could not be checked by the receiver. Bitcoin blocks can. Verifiability is what turns a broadcast into a trust anchor.
3. **A datacasting service needs a revenue model that does not depend on advertising.** Othernet leaned on philanthropy and sponsorship; Blockstream sells API uplink capacity by the millisatoshi. The payment rail became the business.
4. **Band-hopping is expensive.** Ku → L band → Ku cost years and a hardware generation each time. GEO transponder access is a business, not a checkbox.

## Starlink is not datacasting (but it is the thing people confuse it with)

Starlink is a **two-way** LEO broadband constellation. It has a return path, it identifies each terminal, it meters and bills per subscriber, and it can be switched off per terminal — the opposite of datacasting's properties on every axis except the one that matters in a shutdown: it keeps working when the ground network is gone.

The genuinely datacasting-shaped development inside Starlink is **direct-to-cell**: an ordinary unmodified phone becomes the satellite terminal, with the satellite acting as a cell tower. The FCC granted SpaceX the underlying authorisation in November 2024 for supplemental coverage from space, and in October 2026 authorised a dedicated 15,000-satellite direct-to-device constellation (see [Satellite Broadband and Starlink Risk](/kb/starlink-risk/) for the regulatory detail).

The operational difference that matters: direct-to-cell inherits the mobile network's identity model. Your phone's IMEI and your carrier account are the identity, and the operator sees them. Datacasting has no identity at all. For a reader whose threat model includes "the operator should not know it was me", those are opposite answers.

## Attack surface

### The feed is a single point of censorship and a single point of failure

Blockstream operates the teleports. There is no second operator, no competing feed, and no protocol-level way to detect that the feed has been quietly re-curated or re-pointed. Killing one teleport is survivable by design; killing the operator is not survivable at all.

### Downlink jamming and spoofing

The downlink is a wideband, fixed-frequency broadcast in the Ku and C bands — precisely the bands where uplink jamming is easy and downlink jamming is a known capability of state actors with access to the relevant frequencies. There is no authentication of the *carrier*: a receiver that gets a valid Bitcoin block chain accepts it, because the chain validates itself. That is the strength and the weakness at once:

- **Strength:** a forged block is rejected by the node's own consensus rules. You cannot inject a transaction or a lie.
- **Weakness:** you can silence the receiver. A node that stops receiving blocks does not know whether the network is quiet or the downlink is being jammed, and it will simply stop syncing.

### The API uplink is where the metadata is

A datacast downlink reveals nothing about who is listening. The **uplink** reveals everything: order time, size, bid, recipient fingerprint, and — in plaintext mode — content. The API server is operated by the same party that operates the teleports. If your threat model includes the feed operator, then the uplink is where you are exposed, and the mitigation is end-to-end GPG encryption to a recipient key rather than trusting the transport.

### Key management is entirely on you

GPG keyrings live in `~/.blocksat/.gnupg` inside the receiver config directory. There is no recovery, no escrow, no second factor by default. Lose the private key and the messages addressed to you are gone. Recipients are identified by **fingerprint**, so a fingerprint-substitution attack against a naive user is a realistic social-engineering target.

### `--exec` is remote code execution by design

The listener will execute a shell command on a decrypted, signed message. This is a feature — it is how you get a script pushed over the satellite with no internet — but it means the security boundary is your own keyring and your sender allowlist. Treat the `--exec` path as an equivalent of running whatever a stranger emails you.

### Supply chain

Installation reaches a third-party apt repository (`aptly.blockstream.com`) and a COPR, verified by GPG key `87D07253F69E4CD8629B0A21A94A007EC9D4458C` on the Debian and Raspberry Pi OS paths. That key is the trust anchor for the whole receiver stack.

## Trade-offs

| You get | You give up |
|---|---|
| Zero-cost reception of the full Bitcoin chain, offline | No return path — you cannot request anything |
| Cryptographic verifiability without trusting the operator | You still trust the operator for *availability*; they can be jammed or stopped |
| Independence from every ground link | Independence from every ground link for *content selection* too — the feed is push-only |
| A $0 marginal cost per listener | A $500–900 receiver, currently sold out |
| Blockchain, gossip snapshots and source code over radio | Everything else — no web, no email, no general internet |

## Evidence at a Glance

| Item | Source | Date | What it supports |
|---|---|---|---|
| "Broadcasts the Bitcoin blockchain around the world 24/7 for free"; teleports uplink to GEO satellites; teleports receive from each other | blockstream.com/satellite | checked 2026-11-19 | Core architecture and the ring-redundancy design |
| Beacon table: Galaxy 18 Ku high 12035.1 MHz; Telstar 11N 11470.3 / 11494.51 MHz; Telstar 18V Ku 11507.9 MHz and C 4140.0 MHz | blockstream.github.io/satellite/doc/frequency.html | checked 2026-11-19 | Exact downlink frequencies for all five beams |
| v2.5.2 release date 2026-05-26; only change "Galaxy 18 downlink frequency"; commits `0c128b51`, `a7f69be4` | Blockstream/satellite CHANGELOG and commit log | 2026-05-26 / 2026-06-02 | Current software version; explains "dead receiver" reports after a retune |
| GitHub Releases list still shows v2.5.1 (2025-05-08) as newest | api.github.com/repos/Blockstream/satellite/releases | 2026-11-19 | Release-feed ordering is stale; use tags + CHANGELOG |
| Pro Kit $900 and Base Station $500 both **Sold out** | store.blockstream.com/collections/satellite-kits | 2026-11-19 | Hardware unavailability is the practical blocker today |
| Satellite API is a c-lightning + lightning-charge Lapp; `POST /order` with a bid in msat; error codes 102/117/118/126/130 | Blockstream/satellite-api README | 2026-08-26 | Lightning payment as the queue and business model |
| GPG encryption by default, `-r` recipient fingerprint, `--sign`, `--plaintext`, `--fec`, `--exec` needing both decryption and signature | blockstream.github.io/satellite/doc/api.html | checked 2026-11-19 | Client security model, including the RCE-by-design path |
| Channel 1 user / channel 4 Lightning gossip / channel 5 Bitcoin source code | same | checked 2026-11-19 | What the API is actually for |
| Two-factor authentication performed over the satellite downlink with the user's GPG key | blockstream.github.io/satellite/doc/monitoring.html | checked 2026-11-19 | Proof-of-reception design in the telemetry registration |
| "The transmission would end by 31 December 2024"; company "listed as out of business as of 1 November 2025" | en.wikipedia.org/wiki/Othernet (citing Pitchbook and Karim's forum announcement) | 2026-11-01 / 2024 | Othernet's death, verified |
| Othernet bands Ku → L (Inmarsat F1/F3/F4A, 2016) → Ku (2017); LoRa over 71,572 km raised 2 kb/s → 30 kb/s | en.wikipedia.org/wiki/Othernet | 2026-11-19 | Band-hopping cost and the technical ceiling |
| Open HTTP port on the satellite modem; 15.14 MB/day measured vs 20 MB/day claimed | Wikipedia, citing Estévez, CCC Hamburg 2016 | 2016 | Security and honesty failure of the earlier project |
| `Othernet-Project` most recent repo pushes 2024-04-02 / 2022-04-07 / 2021 | api.github.com/orgs/Othernet-Project/repos | 2026-11-19 | Project is dormant, not merely quiet |
| `othernet.is` does not resolve; `othernet.org` is now an unrelated 1997 IRC community | DNS lookup + page fetch | 2026-11-19 | Old links now point somewhere unrelated |

## When to use which

| Situation | Use |
|---|---|
| You need a Bitcoin node that keeps verifying with the internet gone | Blockstream Satellite receiver + SDR or Novra S400 |
| You run a Lightning node and want channel state without a server | Blockstream Satellite API channel 4 (gossip snapshots) |
| You need to push a signed alert or document to a dead zone | Blockstream Satellite API, encrypted to a recipient GPG key, with `--fec` |
| You want a general internet connection in a blackout | Starlink or another LEO broadband system — see [Satellite Broadband and Starlink Risk](/kb/starlink-risk/) |
| You want a general internet connection in a blackout **and** to stay unidentifiable | LoRa mesh ([LoRa Mesh Field Guide](/guides/lora-mesh-field-guide/)) or [Reticulum](/kb/reticulum/) over local links — datacasting cannot do this |
| You want a mapping and reference kit that survives a shutdown | [Offline Maps and Knowledge Kit](/guides/offline-maps-and-knowledge-kit/) — a satellite receiver is the wrong tool for the payload size |
| You want to send messages in a shut-down area | [Reticulum in Practice](/guides/reticulum-in-practice/), [Briar](/kb/briar/), or LoRa APRS — see [Amateur Radio for Resilience](/kb/amateur-radio-resilience/) |

## Primary sources

- Blockstream Satellite — https://blockstream.com/satellite/
- Blockstream Satellite documentation — https://blockstream.github.io/satellite/
- Frequency guide — https://blockstream.github.io/satellite/doc/frequency.html
- Satellite API — https://blockstream.github.io/satellite/doc/api.html
- Monitoring server — https://blockstream.github.io/satellite/doc/monitoring.html
- Quick reference guide — https://blockstream.github.io/satellite/doc/quick-reference.html
- Receiver software — https://github.com/Blockstream/satellite (GPL-3.0)
- Satellite API server — https://github.com/Blockstream/satellite-api (MIT)
- Blockstream store, satellite kits — https://store.blockstream.com/collections/satellite-kits
- Othernet — https://en.wikipedia.org/wiki/Othernet
- Othernet source repositories — https://github.com/Othernet-Project
