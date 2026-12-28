---
title: "Reticulum in Practice"
slug: reticulum-in-practice
type: guide
pillars: ["mesh"]
description: "From the Reticulum overview to a working network: interfaces, transport nodes, LXMF propagation, RNode radios and the clients that speak the stack."
dek: "How to get from the Reticulum overview to a working network: interfaces, transport nodes, LXMF propagation, RNode, and the clients that actually speak the stack. Not legal advice. Radio spectrum is regulated; copying a frequency from a manual example can be illegal where you are."
level: intermediate
updated: 2026-11-05
created: 2026-11-05
origin: vault
source: "05-Off-Grid-Networks/Reticulum in Practice.md"
aliases: ["reticulum-setup", "lxmf", "rnode", "Reticulum Setup"]
tags: ["reticulum", "rns", "lxmf", "rnode", "off-grid", "mesh", "deep-dive"]
related: ["reticulum", "off-grid-power-and-antennas", "lora-mesh-field-guide", "reticulum-ble-and-bridges"]
---

[Reticulum](/kb/reticulum/) is the stack sketch. This note is the operating one. Reticulum is not a network you join and not a chat app. The manual's own line, in *Getting Started Fast* for 1.5.5: it is a toolkit. You choose the medium, the trust boundary, and whether a node forwards for others.

The protocol was dedicated to the public domain in 2016. The Python reference implementation is the spec. The 1.5.5 manual says compatibility means full interoperability with that implementation, and that a clone which does not interoperate is not Reticulum. Mark Qvist maintains it, identified in the manual by the Reticulum identity `<bc7291552be7a58f361522990465165c>`. The reference implementation is under the Reticulum License (copyright 2016–2026): MIT-like grant, plus two conditions that are not in OSI MIT. It must not be used in a system whose functions include purposefully harming human beings, and it must not be used, directly or indirectly, to create an AI, machine-learning, or language-model training dataset. RNode firmware is GPL-3.0. Liam Cottle's MeshChat is MIT.

| Project | Repo | Stars | Latest tag | Tag date | Pushed |
|---------|------|------:|------------|----------|--------|
| Reticulum | [markqvist/Reticulum](https://github.com/markqvist/Reticulum) | 7,674 | 1.5.5 | 2026-09-29 | 2026-09-30 |
| LXMF | [markqvist/LXMF](https://github.com/markqvist/LXMF) | 812 | 1.2.0 | 2026-09-30 | 2026-09-30 |
| Nomad Network | [markqvist/NomadNet](https://github.com/markqvist/NomadNet) | 2,638 | 1.4.4 | 2026-09-30 | 2026-09-30 |
| Sideband | [markqvist/Sideband](https://github.com/markqvist/Sideband) | 1,901 | 2.2.0 | 2026-10-01 | 2026-10-01 |
| MeshChat | [liamcottle/reticulum-meshchat](https://github.com/liamcottle/reticulum-meshchat) | 1,320 | v2.4.0 | 2026-07-06 | 2026-10-06 |
| RNode Firmware | [markqvist/RNode_Firmware](https://github.com/markqvist/RNode_Firmware) | 734 | 1.86 | 2026-04-24 | 2026-09-27 |

Sideband 2.2.0's release notes say it bundles RNS 1.5.5, LXMF 1.2.0, and LXST 0.5.4. MeshChat v2.4.0's release notes say it updated `rns` to 1.3.7 and `lxmf` to 1.0.1. That is two RNS releases and one LXMF release behind the reference tags above. Treat MeshChat and Sideband as different points on the wire, not as the same client with a different skin.

## Summary

| Piece | What it is | What it is not |
|-------|------------|----------------|
| RNS | Cryptographic network stack. Destinations, announces, paths, links, interfaces. Reference code is `rns` on PyPI. | An app. An IP network. A single global mesh. |
| Transport node | An instance with `enable_transport` that forwards, caches paths, and answers path requests. | Something every phone should be. The manual says too many transport nodes usually makes the network worse. |
| LXMF | Signed message format on RNS. 16-byte destination, 16-byte source, 64-byte Ed25519 signature, msgpack payload. Overhead stated in the LXMF README: 111 bytes. | Email. A mixnet. Store-and-forward unless a propagation node is in the path. |
| Propagation node | An LXMF router (`lxmd -p`, or the same role inside a client) that stores messages for offline destinations and peers with other propagation nodes. | A required server. LXMF works without one when the peer is reachable. |
| RNode | Open firmware plus a supported LoRa board. Raw LoRa, not LoRaWAN. | A brand you must buy. A guarantee of range. |
| AutoInterface | Local Ethernet/WiFi peer discovery. IPv6 link-local for discovery, UDP for packets. No DHCP, no router required. | A path off your LAN. |

## Identity and cryptography

An identity is a key, not a person. The manual: any agent that can act or be acted on can be an identity, and one identity can create any number of destinations. The private keys are the account. Whoever holds them controls every destination that identity created. There is no recovery service.

A destination hash is 16 bytes, displayed like `<13425ec15b621c1d928589718000d814>`. The 1.5.5 *Building Networks* chapter: it is a 128-bit value derived from SHA-256 over the destination's identifying characteristics, including the public key. Two nodes can both name a destination `messenger.user.inbox` and still have different hashes. No registry allocates them.

The authoritative primitive list, from the 1.5.5 *Cryptographic Primitives* section, is the spec. Anything that claims to be Reticulum and does not use these is not Reticulum:

- Ed25519 signatures
- X25519 for ECDH
- HKDF for key derivation
- Token encryption based on the Fernet spec, with modifications: ephemeral keys from an ECDH on Curve25519, AES-256-CBC with PKCS7, HMAC-SHA256, IVs from `os.urandom` or better, and no Fernet version or timestamp fields
- SHA-256 and SHA-512

Default installs take X25519, Ed25519, and AES-256-CBC from OpenSSL via PyCA/cryptography. SHA-256 and SHA-512 come from Python `hashlib`. HKDF, HMAC, the token construction, and PKCS7 are internal. The `rnspure` package swaps in pure-Python primitives. The manual warns that those have not had the scrutiny of OpenSSL. A normal `pip install rns` is not supposed to land on that path.

AES-256 has been the default link and packet mode since RNS 0.9.6 (2025-05-15). RNS 1.0.0 removed the legacy AES-128 handlers. The LXMF 1.2.0 README still says link delivery uses ephemeral AES-128. That sentence is stale. `LXMF/LXMessage.py` at tag 1.2.0 sets `ENCRYPTION_DESCRIPTION_AES = "AES-256"`, and the RNS changelog is the wire-format authority. Do not configure anything from the README's AES-128 sentence.

Forward secrecy is two different mechanisms, both in the 1.5.5 reference code:

- A link does its own ephemeral key exchange at establishment. `Destination.enable_ratchets` says ratchets are not required for that path.
- Single packets get forward secrecy only if the destination has ratchets enabled. Ratchets are X25519 keys, announced with the destination, rotated no faster than `RATCHET_INTERVAL` (default 30 minutes), with `RATCHET_COUNT` of 512 retained. Peers remember a received ratchet for `RATCHET_EXPIRY`, 30 days, then drop it. Enabling ratchets adds 32 bytes to every announce.

Initiator anonymity, as the manual states it: packets do not carry a source address, and there is no source field to filter on. That is not radio anonymity and not IP anonymity. An observer on the medium sees who is transmitting. A destination hash is still on addressed traffic. A TCP or I2P hop sees the IP or the I2P destination of the Reticulum peer it is connected to, not the LXMF plaintext.

There is no post-quantum suite in this primitive list. There is no independent audit claimed in the RNS 1.5.5 README, and the LXMF README still says the protocol has not been externally security audited and should be treated as experimental on that point. The primitives are old and studied. The composition is not.

## Interfaces

Config lives at `~/.reticulum/config` unless you pass another path. First start writes a default with one live interface: AutoInterface. `rnsd --exampleconfig` prints the commented catalogue. Interface types in the 1.5.5 *Configuring Interfaces* chapter:

| Type | Carrier | Use |
|------|---------|-----|
| `AutoInterface` | Ethernet or WiFi. UDP ports 29716 and 42671. Link-local IPv6 required. | Same broadcast domain. No DHCP. A firewall that drops those UDP ports kills it. Cheap ISP routers sometimes block device-to-device discovery. |
| `BackboneInterface` | TCP, IPv4 or IPv6. Linux and Android only in this release. Kernel-event I/O. | Preferred fast interconnect where the OS supports it. Compatible with the TCP server and client types. Listeners block fast-flapping clients (default: 5 flaps under 20 seconds, then 12 hours). |
| `TCPServerInterface` / `TCPClientInterface` | TCP. | Same job as Backbone on systems that lack it. `i2p_tunneled = yes` if you wrap them in I2P yourself. |
| `UDPInterface` | UDP. | Local peers when you want an explicit UDP socket rather than AutoInterface. |
| `I2PInterface` | A local I2P router, typically `i2pd`. | Inbound reachability without a public IP. First start generates a `.b32.i2p` address. Peers are a comma-separated list. Setup can take minutes. Interoperable with a manually tunneled TCP interface. |
| `RNodeInterface` / `RNodeMultiInterface` | Serial, `tcp://`, or `ble://` to an RNode. | Raw LoRa. Not LoRaWAN. |
| `SerialInterface` | Raw serial. | Radios and links that only expose a serial port. |
| `PipeInterface` | A local process. | Odd carriers. The manual points at an ICMP guide that uses this. |
| `KISSInterface` | KISS TNC over serial. OpenModem is the cited example. | Packet radio without AX.25. Optional callsign beacon. |
| `AX25KISSInterface` | KISS plus AX.25 encapsulation and your callsign. | Amateur-radio identification. The manual says use it only if you must: AX.25 is overhead Reticulum does not need. |
| Custom | A Python interface module. | Anything else that moves bytes. |

Yggdrasil is not an interface type. The manual's pattern is a Backbone or TCP interface bound to the Yggdrasil `tun` device, or a client pointed at a Yggdrasil IPv6 address. See [Yggdrasil](/kb/yggdrasil/).

`mode` changes announce behaviour. Default is `full`. `gateway` is for the interface that faces clients who should learn paths along a chain. `access_point` (or `ap`) stays quiet and expires paths faster; the manual's example is a wide-area radio that people use and leave. `roaming` is the external radio on a moving vehicle, not the WiFi inside it. `boundary` is the hop into a very different segment, such as a public internet transport node attached to a LoRa network. `internal` does not receive announces from a `boundary` interface, but can still resolve paths by request. Discoverable interfaces are forced to `gateway` (server-style) or `access_point` (radio) if you do not set the mode.

`announce_cap` defaults to 2% of interface bandwidth. Excess announces queue. Nearby destinations go first. A destination that re-announces too often is moved to the back. That is the control that stops a gigabit backbone from filling a LoRa channel, and it only works if you do not also set the LoRa interface to swallow every announce from the fast side. The *Building Networks* chapter says Reticulum will try to obey a bad config while still respecting bandwidth limits, and the LoRa segment will still work badly.

`network_name` and `passphrase` are Interface Access Codes. They split one physical channel into virtual segments and can authenticate a legacy modem that has no other auth. `ifac_size` defaults to a size the interface already picked; the manual says leave it. Publishing the passphrase in a discovery announce (`publish_ifac = yes`) without `discovery_encrypt = yes` hands the passphrase to anyone who hears the announce.

## Transport nodes and a first network

Every running stack is an instance. A transport node is an instance you have explicitly told to forward. The manual's placement rule: stationary, well connected, on most of the time, and only as many as the topography needs.

A phone, a laptop, and a sensor should usually stay instances and reach the wider network through one transport node. A Raspberry Pi that is also an LXMF propagation node and a NomadNet page host is an example the manual calls viable. Enabling transport on every handset is the failure mode.

Path to a working network, from the 1.5.5 getting-started chapter, not from a third-party blog:

1. Install the stack or a client that embeds it. Standalone: `pip install rns`. Some distributions need `--break-system-packages` or `pipx`. If pip cannot find binary wheels, the manual's fix is the platform's build tools (`build-essential`, `base-devel`, or Fedora's Development Tools group), then pip again.
2. Start it. The first run creates `~/.reticulum/config` and brings up AutoInterface only. Two machines on the same Ethernet or WiFi can see each other. They cannot see a peer on the internet yet.
3. Check with `rnstatus`. `rnpath` and `rnprobe` are the path and connectivity tools. `rnsd` is the shared daemon so Sideband, NomadNet, and `lxmd` are not each running a private stack.
4. Leave the LAN by adding one interface, or by turning on discovery. The manual's warning: hard-coding the same public IP list on every node recreates a brittle centre. Prefer a `bootstrap_only` interface. That link is watched and detached once auto-connected discovered interfaces hit `autoconnect_discovered_interfaces`. The bootstrap finds peers. It is not the network.
5. Interface discovery requires the `lxmf` package. Set `discoverable = yes` on the interface you are willing to advertise. Default announce interval is 360 minutes. Minimum is 5; the manual says expect throttling below one hour. Discovery announces are stamped. Default stamp value is 14. Stamps are cached until the interface data changes or the instance restarts.
6. Do not enable transport on the clients. Enable it on the one box that should forward.

The 1.5.5 getting-started page names [directory.rns.recipes](https://directory.rns.recipes/) and [rmap.world](https://rmap.world/) as places to find interface definitions. Both returned HTTP 200 on 2026-11-05 from this host. That is a liveness check, not an endorsement of any peer listed there. A TCP peer sees your IP. An I2P peer sees your I2P destination. Neither sees LXMF plaintext. Both see that you are a Reticulum peer and can observe destination hashes on traffic they forward.

RNS 1.5.5 (2026-09-29) added live `--attach`, `--detach`, and `--reload` on `rnstatus`, and interface-discovery auto-connect on Windows and macOS. It also fixed `I2PInterface` discovery snippets that omitted `.b32.i2p`.

## LXMF

LXMF is a format and a delivery protocol on top of RNS. Current tag 1.2.0 (2026-09-30). User-facing clients named in the LXMF README: Sideband, MeshChatX, Nomad Network, Columba. The README also warns that LLM-generated fakes of LXMF are circulating and that the authors do not recognise their license claims. The manual's *Programs Using Reticulum* chapter is the list the project points at.

Wire format, from the LXMF README, confirmed as the structure the 1.2.0 code still packs:

- Destination hash, 16 bytes
- Source hash, 16 bytes
- Ed25519 signature, 64 bytes, over destination, source, payload, and message-id
- msgpack payload: timestamp (seconds since the Unix epoch, float), title, content, fields

The message-id is SHA-256 of destination, source, and payload. It is not sent; it is recomputed. A propagation node holding an encrypted message for an offline user cannot always recompute that id, so it uses a transient-id while the message is stored. Content, title, and fields may be empty. Fields is a free dictionary: attachments, commands, telemetry.

Delivery, from the same README, with the AES width corrected against `LXMessage.py` and the RNS changelog:

- Over a Reticulum link, the default. Ephemeral keys, forward secrecy from the link.
- Opportunistic, one packet, no link. Per-packet ephemeral key. LXMF 1.2.0 fixed a regression that let opportunistic messages exceed the single-packet content limit.
- Group destination. The symmetric key of that group. Not the same property as a single-destination link.

Propagation nodes are optional store-and-forward. The README: they peer with each other by default and synchronise, so a message can be fetched from any propagation node that has it, not only the one the sender used. They can also carry bulletin boards. They are not required when the destination is reachable. `pip install lxmf` installs `lxmd`. `lxmd -p` runs a propagation node. `lxmd --exampleconfig` prints the config. Sideband and MeshChat can run the same role inside the app. MeshChat's README lists syncing from propagation nodes and running a local one.

Stamps are proof-of-work, not a privacy feature. `LXStamper.py` at tag 1.2.0 expands a workblock with HKDF (3000 rounds for a normal stamp, 1000 for a propagation-node stamp, 25 for peering) and then searches for a stamp whose hash meets a cost. Propagation nodes can demand a stamp so a stranger cannot fill the store. A ticket path exists in `LXMessage.py` for peers that already have an outbound ticket. That is anti-spam cost on the sender's CPU. It does not hide the destination hash from the propagation node.

Paper transport is real and narrow. An encrypted LXMF message can be a QR code or an `lxm://` URI. The LXMF README ships a worked example, including a demo identity string. Do not import that string. It is a published private key for a demo address, not an account. The useful fact is the mechanism: a message can move on paper when no radio path exists, and Sideband on Android registers the URI handler.

LXMF 1.2.0's own release note: medium-aware timeouts for very slow links (credited to Zenith), version signalling in propagation-node announce metadata, and better failure handling. Nomad Network 1.4.4 and Sideband 2.2.0 both moved onto this tag.

## RNode

RNode is a platform, not a product line you have to buy from one vendor. The 1.5.5 hardware chapter: install the open firmware on a supported board and Reticulum speaks to it through `RNodeInterface`. It uses raw LoRa modulation. It does not speak LoRaWAN and has no LoRaWAN network server. High-level protocol is Reticulum.

Firmware tag 1.86 (2026-04-24) added Heltec V4.3 with the PA/LNA front-end, an interference display on the waterfall, and SX1262 errata 15.4 and 15.1. The repo had commits after that tag (pushed 2026-09-27). The tag is what `rnodeconf` installs until a newer release exists. The repo README says this GitHub tree is a public mirror.

Boards the 1.5.5 manual lists for the auto-installer: LilyGO T-Beam Supreme, T-Beam, T3S3, LoRa32 v1.0 / v2.0 / v2.1, T-Deck, T-Echo; RAK4631; OpenCom XL (SX1262 plus SX1280); unsigned.io RNode v2.x; Heltec T114, LoRa32 v4.0, v3.0, v2.0. Transceivers are Semtech SX1262, SX1268, SX1276, SX1278, or SX1280 depending on the board. Platforms are ESP32 or nRF52. The same boards are used by [Meshtastic](/kb/meshtastic/) and [MeshCore](/kb/meshcore/). Flashing RNode firmware replaces that firmware. It does not make the device speak both stacks.

Install path in the manual: `pip install rns`, then `rnodeconf --autoinstall`. Sideband and MeshChatX also ship offline flashers. After provisioning, the interface section names a `port` (`/dev/ttyUSB0`, `tcp://`, or `ble://` by name, MAC, or first paired device) and the on-air parameters. The manual's example, which is an example and not a recommendation for your licence: 867.2 MHz, 125 kHz bandwidth, spreading factor 8, coding rate 5, 7 dBm. Spreading factor 7 is the fastest, 12 the longest range, valid range 7–12. Coding rate 5 is the fastest, 8 the longest, valid range 5–8. This note does not state a kilometre figure. The hardware chapter does not give one, and terrain, antenna, duty cycle, and the legal power cap dominate any number a blog prints.

Airtime limits exist in the interface options: a short window of about 15 seconds and a rolling 60-minute window, both in percent. The commented example in the manual is 33% short and 1.5% long. Callsign identification (`id_callsign`, `id_interval`) is optional and off by default. Turn it on when the rules that apply to you require identification. Leave it off when they do not. AX.25 encapsulation is a separate choice and costs bytes on every packet.

A useful shape from the hardware chapter: high-capacity point-to-point WiFi or Ethernet as the backbone, RNodes as the wide-area client layer, one transport node bridging them, LoRa interface in `access_point` or `roaming` as appropriate, backbone interface in `boundary` if it reaches a much faster segment. Direction-finding still finds the transmitter. Encryption does not change that. See [Off-Grid Messaging](/kb/off-grid-messaging/).

## Clients

| Client | Tag read 2026-11-05 | Role | Limit |
|--------|---------------------|------|-------|
| Sideband | 2.2.0 (2026-10-01) | LXMF and LXST. Android, Linux, macOS, Windows. PTT and real-time voice, files, telemetry, plugins. Android can load custom interfaces from a plugins directory and can act as a transport instance. | Not on iOS. The project says it will not ship through a store that does not let the developer hold the signing key. Android builds avoid Google APIs and are aimed at GrapheneOS-class ROMs. |
| Nomad Network | 1.4.4 (2026-09-30) | Terminal client for Micron pages, files, and LXMF. `nomadnet`. | 1.4.4 fixed a Windows start failure (`termios` missing) and a crash on a bad Micron divider. Still a terminal. |
| MeshChat | v2.4.0 (2026-07-06) | Web UI. LXMF to Sideband and NomadNet, files, images, local propagation node, NomadNet page browse. | Release notes pin RNS 1.3.7 and LXMF 1.0.1. Audio calls are codec2 between MeshChat peers, and the README says they were tested over one LoRa hop. That is not the LXST path Sideband 2.2.0 uses. |
| MeshChatX | Listed in the 1.5.5 manual, no tag read here | Manual describes messaging, LXST, a NomadNet browser, and an offline flasher. | Do not treat the marketing site as the spec. No version was verified for this note. |
| Columba | Listed in the 1.5.5 manual | Android LXMF, LXST calls, NomadNet browser. | Separate from Sideband. |
| `rnsh` | Inside the Reticulum tree (`RNS/Utilities/rnsh`) | Remote shell over RNS, including a line mode for very slow links. | The standalone `markqvist/rnsh` repo is archived (pushed 2026-04-26). The utility that ships in RNS is the one the 1.5.5 manual documents. |
| LXST / Partyline | LXST 0.5.4 via Sideband 2.2.0 | Real-time streams. Partyline, in the manual, wants a transport above 6 kbit/s. | A LoRa link at a high spreading factor will not carry a voice call. LXMF text still will. |

Other programs the 1.5.5 manual lists and this note does not review: Ren Browser and RNS Page Node (Go implementation, called alpha in the manual), Retipedia (zim files, including Wikipedia, served to NomadNet clients), Reticulum Relay Chat (live rooms, no history), RetiBBS, Modem73 (software modem for HF/VHF/UHF with 2400 Hz of audio bandwidth), LXMFy (bots). A Go or C++ port is Reticulum only to the extent it interoperates with the Python reference. The manual is explicit about that.

## Trade-offs

Strengths, from the manual and the code rather than from the marketing line:

- One address space across LoRa, KISS, serial, Ethernet, TCP, I2P, and a Yggdrasil tun device.
- No address plan. Destinations are hashes of keys.
- Encryption is not a mode you turn on. The primitive list has no plaintext packet type for destination traffic.
- Apps share identities. Sideband, NomadNet, and MeshChat can exchange LXMF.
- A propagation node is ordinary software on a Pi, not an account with a provider.
- Slow segments are supposed to prefer local announces. That is a designed property, not a hope.

Limits:

- Unaudited composition. AES-256-CBC plus HMAC is a known shape. It is not an AEAD, and nobody independent has published a review of this stack's use of it.
- Curve25519 only. No PQC migration in 1.5.5.
- A public TCP entrypoint is a directory and a metadata observer. The manual tells you not to make that the topology.
- Propagation nodes learn who is offline and which destination hashes have mail waiting. Sync between propagation nodes spreads that.
- Discovery with coordinates publishes a radio site. `publish_ifac` without encryption publishes a passphrase.
- MeshChat's pinned RNS is behind Sideband. Voice is not one protocol across those two apps.
- Firmware 1.86 is older than the firmware repo's last push. "Latest GitHub commit" and "what rnodeconf flashes" are not the same thing.
- Smaller install base than [Meshtastic](/kb/meshtastic/). Harder to get a neighbour on the air. More of the stack is yours to operate, which is the point and the cost.

## Attack surface

| What an adversary can do | What the stack actually does | What it does not do |
|--------------------------|------------------------------|---------------------|
| Read a forwarded packet | Link and single-packet payloads are AES-256-CBC under keys from X25519 ECDH, authenticated with HMAC-SHA256. Group traffic uses the group key. | Hide the destination hash. Hide the fact of a transmission. |
| Impersonate a destination | Ed25519 on announces and on LXMF. The hash includes the public key. | Stop a stolen identity file. There is no second factor. |
| Replay a link | Per-link ephemeral exchange. Ratchets, if enabled, rotate packet keys and are enforced only if the destination calls `enforce_ratchets`. | Protect old captures if you never enabled ratchets and the identity key later leaks. Link FS does not cover a packet that was not sent on a link. |
| Flood announces or a propagation store | `announce_cap`, down-ranking of rapid re-announces, Backbone fast-flap blocks, LXMF stamps. | Stop a dense local radio attacker who is inside your IFAC, or a peer you invited onto a `full` interface. |
| Join a radio channel | IFAC name and passphrase. | Help if `publish_ifac = yes` on an unencrypted discovery announce. |
| Map the network | Discovery announces, and rmap-style collectors that listen for them. | Stay hidden while `discoverable = yes` and coordinates are set. Encrypted discovery still reveals that a node exists. |
| Find the transmitter | Nothing in RNS. | Defeat direction-finding. Use low duty cycle, move, or do not transmit. |
| Substitute a weaker stack | The primitive list is normative. `rnspure` is the supported weaker-scrutiny path. | Detect a malicious firmware on the RNode. Verify what you flash. |
| Take the transport node | Forwards ciphertext and path metadata. Sees interface peers. | Read LXMF contents. A compromised transport node is a routing observer, not a mailbox reader, unless it is also the propagation node and the message was stored there. |

## Evidence at a glance

| Claim | Source | Date | What it supports |
|-------|--------|------|------------------|
| RNS 1.5.5 is the current reference tag; wire format and API are called stable, with additions still expected | GitHub release 1.5.5; *What is Reticulum?* in the 1.5.5 manual | Tag 2026-09-29; manual last-modified on reticulum.network 2026-09-29 | Version pin for this note |
| AES-256-CBC is the default; AES-128 handlers are gone | RNS Changelog 0.9.6 and 1.0.0; `RNS/Cryptography/AES.py` in the 1.5.5 tree | 2025-05-15 and the 1.0.0 removal | Corrects older AES-128 descriptions, including the LXMF README |
| LXMF labels its transport AES-256 | `LXMF/LXMessage.py` at tag 1.2.0, `ENCRYPTION_DESCRIPTION_AES` | 2026-09-30 | README/code disagreement resolved in favour of the code |
| Destination hash is 16 bytes from SHA-256; no source address on packets | *Building Networks* and *What is Reticulum?*, manual 1.5.5 | 2026-09-29 | Addressing and the limit of "initiator anonymity" |
| Ratchets are optional, 32 extra announce bytes, 30-minute minimum rotation, 30-day peer memory | `RNS/Destination.py`, `RNS/Identity.py` in the 1.5.5 tree | Tree of tag 1.5.5 | Forward secrecy is not one switch |
| Propagation nodes peer and sync by default; `lxmd -p` is the daemon | LXMF README and `lxmd --help` as published on GitHub | Page read 2026-11-05; tag 1.2.0 | Store-and-forward is optional infrastructure you run |
| Stamps are HKDF workblocks plus a hash-cost search | `LXMF/LXStamper.py` at tag 1.2.0 | 2026-09-30 | Anti-spam, not anonymity |
| Sideband 2.2.0 platforms are Android, Linux, macOS, Windows; bundles LXST 0.5.4 | Sideband README and 2.2.0 release notes | 2026-10-01 | Corrects an earlier claim of an iOS Sideband |
| MeshChat v2.4.0 pins RNS 1.3.7 and LXMF 1.0.1 | MeshChat v2.4.0 release notes | 2026-07-06 | Do not assume client interoperability at the voice layer |
| RNode is raw LoRa, firmware 1.86, listed boards as in the hardware chapter | RNode 1.86 release; *Communications Hardware*, manual 1.5.5 | Firmware 2026-04-24; manual 2026-09-29 | Hardware path, and the gap between tag and later repo pushes |
| No external audit stated by the LXMF authors | LXMF README, Caveat Emptor | Page read 2026-11-05 | `audits: none` |
| directory.rns.recipes and rmap.world answered | HTTP GET from this host | 2026-11-05 | The manual's bootstrap directories were up. Contents not reviewed. |

## Primary sources

- Reticulum Network Stack 1.5.5 manual: [Getting Started Fast](https://reticulum.network/manual/gettingstartedfast.html), [Configuring Interfaces](https://reticulum.network/manual/interfaces.html), [Building Networks](https://reticulum.network/manual/networks.html), [Communications Hardware](https://reticulum.network/manual/hardware.html), [Programs Using Reticulum](https://reticulum.network/manual/software.html), [Cryptographic Primitives](https://reticulum.network/manual/understanding.html#cryptographic-primitives). Manual last-modified 2026-09-29.
- RNS 1.5.5 source tree: `RNS/Cryptography/AES.py`, `RNS/Destination.py`, `RNS/Identity.py`, `Changelog.md`. Tag 2026-09-29.
- [LXMF 1.2.0](https://github.com/markqvist/LXMF) README, `LXMF/LXMessage.py`, `LXMF/LXStamper.py`. Tag 2026-09-30.
- [Sideband 2.2.0](https://github.com/markqvist/Sideband/releases/tag/2.2.0) release notes and README. 2026-10-01.
- [Nomad Network 1.4.4](https://github.com/markqvist/NomadNet/releases/tag/1.4.4). 2026-09-30.
- [reticulum-meshchat v2.4.0](https://github.com/liamcottle/reticulum-meshchat/releases/tag/v2.4.0) and README. Tag 2026-07-06.
- [RNode Firmware 1.86](https://github.com/markqvist/RNode_Firmware/releases/tag/1.86). 2026-04-24.
- Reticulum License, `LICENSE` on `markqvist/Reticulum` master, copyright 2016–2026.
