---
title: "Amateur Radio for Resilience"
slug: amateur-radio-resilience
type: deep-dive
pillars: ["mesh"]
readiness: battle-tested
description: "Amateur radio as resilience infrastructure: what the licence buys and forbids, AREDN and LoRa APRS networks, and why the airwaves are public."
dek: "Amateur radio is the only licensed radio service where the operator is the network. The spectrum is licensed, the topology is the operator's own, and the payload is legally unencrypted — which makes it simultaneously the longest-range, most censorship-resistant, and least private comms path available to civilians."
updated: 2026-11-17
created: 2026-11-17
origin: vault
source: "05-Off-Grid-Networks/Amateur Radio for Resilience.md"
aliases: ["AREDN", "LoRa APRS", "Amateur Radio", "Ham Radio for Resilience"]
tags: ["amateur-radio", "ham-radio", "aredn", "lora-aprs", "aprs", "mesh", "off-grid", "deep-dive", "censorship-resistance"]
related: ["hf-data-modes", "aprs", "license-free-radio", "meshtastic", "compare-off-grid"]
---

[HF Data Modes](/kb/hf-data-modes/) is the sibling note for the skywave end of the amateur spectrum (Winlink, JS8Call, VARA, FLDIGI). This one covers the line-of-sight end and the licensing that governs both.

## Summary

| | AREDN® | LoRa APRS |
|---|---|---|
| What it is | An IP network: OpenWrt-based firmware on commodity Wi-Fi routers, meshed by the Babel protocol | A position/telemetry/messaging system: APRS payloads carried over LoRa, digipeated and bridged to APRS-IS |
| Frequency | 900 MHz, 2.4 GHz, 5.8 GHz amateur allocations (US: 5650–5925, 3300–3445, 2390–2450, 902–928 MHz) | 433.775 MHz standard (UK 439.9125, Poland 434.855); US ISM option 902–928 MHz |
| Range | Kilometres to tens of kilometres per hop, line of sight | Kilometres to tens of kilometres, no line of sight needed, but not reliable through dense clutter |
| Throughput | Multi-megabit, IP-native | 293 bit/s at the standard setting; 1256 bit/s at SF9/CR4:7 |
| Cost | A router plus antennas; supernodes need a fibre uplink | $20–35 all-in for a tracker; $20–35 for an iGate |
| Encryption | Prohibited by 97.113(a)(4) in practice — the project's own services guide says so | Prohibited by 97.113(a)(4); the payload format is openly documented |
| Registry | None needed for the mesh; ARDC-issued 44Net addresses are optional | None for RF; APRS-IS is optional and only bridges to the internet |
| Main failure mode | Line of sight and the Fresnel zone; a supernode is a single point of failure for inter-island traffic | The iGate is the chokepoint; a busy channel at SF12 halves capacity |
| Current state | Firmware 4.26.10.0 (2026-10-29); repo commits through 2026-11-16 | CA2RXU tracker v4.0.1 (2026-10-06), iGate v4.0.4 (2026-10-14) |

## Part 1 — The licence: what you get and what you give up

### United States (47 CFR Part 97)

Amateur radio in the US is not a spectrum-access fee market. There is no auction, no application queue, and no way to buy a callsign's worth of spectrum. There is an exam.

**Licence classes and exams.** 47 CFR 97.9(a) lists five operator licence classes — Novice, Technician, General, Advanced, and Amateur Extra. 47 CFR 97.503 sets the exam standard: the Technician and General written examinations are 35 questions each with a 26-correct pass mark, and the Amateur Extra examination is 50 questions with 37 correct. Examinations are administered by accredited Volunteer Examiner Coordinators, and a General or Extra holder can administer the Technician examination. There is no fee for the amateur licence itself; the FCC's own amateur radio page notes that a candidate who passes an examination for a class already held is credited for that class and does not repeat it.

**What the licence buys.** The amateur service is a *secondary* user in most bands, which is exactly why it is nearly impossible to shut down: commercial and safety-of-life services (aeronautical, maritime, cellular) sit on top of the same allocations and outrank amateur traffic in a conflict. Emergency use has its own authority — 47 CFR 97.503 is joined by 97.401 and 97.407, which permit transmissions necessary for the immediate safety of human life or protection of property when normal communications are unavailable.

**What the licence forbids — the encryption rule.** 47 CFR 97.113(a)(4) prohibits an amateur station from transmitting "messages encoded for the purpose of obscuring their meaning". 97.309(b) allows an *unspecified* digital code but repeats the same prohibition and adds that, when a Regional Director deems it necessary, the station must cease using the code, restrict its transmissions, and maintain a record convertible to the original information. 97.309(a) is the permissive half: Baudot, AMTOR and ASCII are named, and 97.309(a)(4) allows any technique "whose technical characteristics have been documented publicly" — CLOVER, G-TOR and PacTOR are the examples given. That public-documentation clause is exactly why LoRa qualifies as a specified digital code for US operation.

47 CFR 97.115 governs third-party traffic: a US station may relay a message for a third party to any station within US jurisdiction, but 97.115(c) says no station may transmit third-party communications while being automatically controlled, "except a station transmitting a RTTY or data emission". 97.115(d) requires the relay station to transmit the callsign of the station with which the third-party message was exchanged, at the end of the exchange.

The operational consequence, stated plainly: **there is no encrypted amateur radio.** Traffic is readable by anyone within radio range, including a state SIGINT operator, and this is a legal constraint rather than an implementation shortfall. Dual-licensed paths exist — MARS in the US, and commercial Part 90 allocations — and they are the correct answer when confidentiality is the requirement. Everything below inherits this ceiling.

**Repeaters.** 47 CFR 97.205 defines the repeater station and constrains where one may operate: a repeater may receive and retransmit only on the 10 m band and shorter, except for a list of excluded segments (28.0–29.5, 50.0–51.0, 144.0–144.5, 145.5–146.0, 222.00–222.15, 431.0–433.0 and 435.0–438.0 MHz). 97.205(d) permits automatic control, and 97.205(g) says the control operator of a repeater that inadvertently retransmits rule-violating communications is not accountable for them — the legal basis for digipeaters.

### Europe and elsewhere (CEPT)

CEPT Recommendation T/R 61-01 is the European radio-amateur licence: operators from member states may operate in each other's countries during short-term stays without a separate domestic licence. The DARC's guidance for Germany describes it as covering a stay of up to three months with no paperwork and no fee for visitors. The reciprocity is asymmetric in a way that matters: US Extra and Advanced class licencees receive full operating privileges under T/R 61-01, while US General class licencees get limited privileges only in countries that have adopted CEPT ECC Recommendation (05)06 — and the UK is not a party to that particular recommendation. Russia and Belarus are currently suspended from CEPT. Outside any agreement, an International Amateur Radio Permit or a reciprocal permit applies.

## Part 2 — AREDN®: an amateur IP network

### What it is

AREDN® — Amateur Radio Emergency Data Network, Inc. — is a firmware distribution. It turns a commodity Wi-Fi router into an amateur mesh node running an IP stack, and the nodes route between each other with the Babel protocol. The project's own overview states the goal plainly: to "empower licensed amateur radio operators to quickly and easily deploy high-speed data networks when and where they are needed", using FCC Part 97 bands, providing email, chat, phone service, document sharing, video conferencing and GPS tracking "to people who need to communicate across a wide area during an emergency or community event".

The development team was formed in February 2015 by former members of the BBHNDev team, and its stated mission is "to provide the Amateur Radio Community with a quality solution for supporting the needs of high speed data in the Amateur Radio and Emergency Communications field". The AREDN® name is a registered trademark of Amateur Radio Emergency Data Network, Inc.; the documentation is licensed CC BY-NC-ND 4.0.

### Why it is different from the mesh stacks in this library

The other meshes here ([Meshtastic](/kb/meshtastic/), [MeshCore](/kb/meshcore/), [Reticulum in Practice](/guides/reticulum-in-practice/), [OpenMANET](/kb/openmanet/)) are built on unlicensed spectrum: they need no licence, no callsign, no exam, and no rules about payload. AREDN sits on licensed spectrum, which buys three things they cannot have — access to 5650–5925 MHz and the 902–928 MHz amateur allocations where unlicensed gear is restricted or crowded, the legal standing to run as emergency-communications infrastructure for a served agency, and the ability to run services that a Part 15 device could not legally carry.

It also costs three things: an exam and a callsign; a network whose node names are broadcast on the air every five minutes; and a legal ceiling on encryption that makes AREDN a *transport* for plaintext or for applications that stay inside the rules.

### Spectrum and power

The AREDN® Network Design Guide gives the US picture: 5 cm 5650–5925 MHz (54 channels), 9 cm 3300–3445 MHz (14), 13 cm 2390–2450 MHz (10), and 33 cm 902–928 MHz (varies). Channels are 5 MHz steps; width can be 5, 10 or 20 MHz. A warning that matters for planning: the FCC ruled in late 2020 to sunset the secondary amateur allocations in the 9 cm (3.3–3.5 GHz) band, and the documentation says to consider this before investing in 3.4 GHz gear.

Power limits are the ordinary amateur ones. 47 CFR 97.313(a) requires the minimum power needed; 97.313(b) caps transmitter output at 1.5 kW PEP; and 97.313(j) limits spread-spectrum (802.11b) equipment to 10 W PEP — which is why legacy AREDN nodes are power-capped while modern 802.11n nodes are not. In practice the hardware never reaches the legal ceiling without an external amplifier.

### The Babel routing protocol

AREDN® originally shipped with OLSR. The current protocol is Babel, which the project's how-to guide justifies on six grounds: it is loop-free by construction; it is primarily reactive, sending changes to neighbours rather than broadcasting state continuously; it distinguishes wired, wireless and tunnelled link types, which are the three AREDN transports; it is layer-3, matching how AREDN already operates; it is highly configurable; and it is simple. Babel was first deployed alongside OLSR in parallel, and the project reports that it outperformed OLSR in stability, routing decisions and overhead.

### Topologies, and the supernode problem

Nodes automatically join an ad hoc mesh on a matching SSID, channel and bandwidth; each node learns its neighbours and their neighbours, and periodic updates adjust routes on link-quality changes. The documented topologies are point-to-point, hub-and-spoke and tree, and the link taxonomy is backbone (permanent hilltop links, 10–30+ miles), relay/mid-mile (3–10+ miles) and endpoint/last-mile (3 miles or less).

The hard problem is mesh *islands*. AREDN's answer is the supernode network: a high-level mesh that links separate local networks without merging their routing tables, so a remote service is reachable without dragging all local routing traffic across every link. Supernodes tunnel with WireGuard, and the how-to guide is explicit that the UDP port range starts at 6526. The cost model is published: every node sends a management message to the supernode every five seconds, roughly 100 bytes, so about 20 bytes/second per node; at the 4,300 nodes registered world-wide at the time of the project's initial testing, that is 84 KB/s or 0.7 Mb/s per supernode. The operational guidance is to run one or two supernode peers, to connect each supernode to a single local network, and to expect a 99.999% uptime target with fibre and backup power.

### 44Net and the address space

Nodes can carry 44Net (AMPRNet) addresses, allocated by ARDC. The 44Net wiki records the history: the block was originally 44.0.0.0/8, roughly sixteen million addresses, reduced to about twelve million after the sale of 44.192.0.0/10 in 2019. A supernode automatically routes 44.0.0.0/9 and 44.128.0.0/10. Two facts from the wiki deserve emphasis for a resilience reader: **AMPRNet IP tunnels are not encrypted** ("as often the data is transferred over radio"), while a VPN in the same network is designed for privacy — the two are routinely confused; and **44.128.0.0/16 is routable**, not RFC1918-private, despite older documentation saying otherwise. It is reserved for testing.

### Hardware and firmware state

The supported-devices list (July 2026) covers MikroTik hAP ac²/ac³, LHG, LDF and SXTsq families, Ubiquiti LiteBeam/NanoBeam/PowerBeam/Rocket/MicroStation, TP-Link CPE210/510/605/610, Cudy TR1200/TR3000/WR3000, Zyxel NWA55AXE, OpenWRT One, MorseMicro and partner HaLow devices (HaLowLink 1/2, Heltec HT-HD01/HT-H7608, Alfa Tube-AHM), and x86 virtual machines for Proxmox, ESXi and VirtualBox. The project flags legacy 802.11n devices as no longer recommended for purchase in favour of 802.11ac.

Firmware **4.26.10.0**, released 2026-10-29, brought: a 4 MB reduction in the Babel memory footprint plus 2–4 MB more headroom on 64 MB devices; simultaneous multi-mesh radios on multi-radio nodes; multi-station radios able to configure multiple channels and pick the best (useful on mobile nodes); a rewrite of how supported channel and bandwidth combinations are discovered; tunnel configuration that no longer embeds IP addresses, with new tunnels defaulting to a 1280-byte MTU (the same default Tailscale uses, for cellular-ISP compatibility); a group of nodes sharing one node's WAN; and an **Internet opt-out**, where a node declines to carry traffic to or from the internet while still routing mesh-bound traffic. Its known issue is worth repeating: AC radios no longer support channels 48, 52, 56 and 64, because supporting too many channels crashed some radios.

Repository activity is current — `aredn/aredn` commits through 2026-11-16 include restoring firmware and backup together via CLI (#3033), txpower in sysinfo data (#3031), and adoption of `draft-ietf-intarea-v4-via-6` (#3025). The project also runs a release-candidate train, and the September 2026 announcement of that process was paired with a warning that 4.26.7.0 carries a Linux kernel bug that freezes a subset of MikroTik IPQ40xx hardware.

### Node operation

Installing firmware is a PXE/TFTP operation from a laptop with a static IP — and the documentation is emphatic that the computer should connect through a dumb Ethernet switch rather than a router, so the link survives the reboot. A fresh node answers at 192.168.1.1 or `http://localnode.local.mesh`. The node name must begin with the callsign in capitals followed by a dash, and **the node beacons its name every five minutes**, because amateur operators are required to identify transmitting stations. The admin password is set at first boot; a five-second press of the reset button resets the admin password and DHCP (the documented default is `hsmm`), and a fifteen-second press returns the node to first-boot state.

Two operational points with security weight. First, the services guide says plainly to avoid applications that "use encryption or proprietary compression algorithms, which may be interpreted as 'encoding messages for the purpose of obscuring their meaning' (FCC Part 97.113-a-4)" — the project's own guidance is that AREDN is a plaintext transport, and services should run on separate LAN-connected computers (a Raspberry Pi is the usual answer) rather than on the nodes themselves. Second, the metrics endpoint is plain HTTP: the Prometheus exporter is served at `http://<NODE>.local.mesh/cgi-bin/metrics`, and the documentation notes the node runs no metrics service, so the resource cost of being scraped is minimal — but the endpoint is unauthenticated and unencrypted on the local network. Vulnerabilities are handled through a published responsible-disclosure channel at `securityteam@arednmesh.org`.

## Part 3 — LoRa APRS: position, telemetry and messaging on 433 MHz

### APRS, briefly

APRS was developed by Bob Bruninga, WB4APR, and differs from ordinary packet radio in concentrating on the graphic display of station and object locations and movements. It operates in an unconnected broadcast fashion using unnumbered AX.25 frames, rather than as connected streams with acknowledgements and retransmission. In its most widely used form it runs over 1200 bit/s Bell 202 AFSK in the 2 m band. Bruninga's own framing is the one to keep: "APRS is not a vehicle tracking system… APRS is a LOCAL RF network."

### What LoRa changes

LoRa carries the same APRS application payloads over chirp spread spectrum, at 11 bit/s to 62.5 kbit/s depending on spreading factor, with the ability to decode well below the noise floor. The application layer stays interoperable with conventional 2 m APRS: the same position reports, messages and telemetry appear on aprs.fi and aprs.to next to legacy AFSK stations, and both directions work — a LoRa digipeater and a 2 m digipeater can be bridged with `aprx` or Dire Wolf on a Raspberry Pi with no internet at all.

The standard parameters, per the LoRa-APRS project, are **433.775 MHz, 125 kHz bandwidth, SF12, coding rate 4/5**. The IARU Region 1 VHF Handbook 8.50 recommends 433.775 and 433.900 MHz at 125 kHz bandwidth. There is a documented regional exception: some iGate infrastructure in Arizona and southern California runs SF11 or 250 kHz bandwidth, which is incompatible with the global standard — check local settings before deploying.

Over-the-air rates at those settings: BW125/SF12/CR4:5 gives 293 bit/s; BW125/SF9/CR4:7 gives 1256 bit/s. The payload format is a three-byte sequence `0x3c 0xff 0x01` distinguishing it from other LoRa applications, followed by the APRS packet in TNC-2 monitoring format.

Typical boards transmit at +20 to +22 dBm (100–140 mW); newer products reach +30 to +34 dBm (1–2.5 W), which matters for digipeaters and mobiles. Because the air time is so much shorter than an AFSK packet, a high-power LoRa radio and a low-power one consume comparable energy per transmission.

**The United States caveat.** FCC Part 97 restricts transmission bandwidth to 100 kHz in the 70 cm band, so the standard 125 kHz setting is not legal there on 70 cm. US hams use 902–928 MHz instead, which is an unlicensed ISM band also available for amateur use but shared with Part 15, Part 18 and Part 90 services, with a higher noise floor. For US hams the 70 cm band remains the better propagation choice — lower noise and more than 6 dB better propagation than 2 m — but the bandwidth rule is the constraint, not the physics.

### The firmware

The dominant implementation is by Ricardo Guzman, CA2RXU, in two repositories under the GPL-3.0 licence: **LoRa_APRS_Tracker** (532 stars, 153 forks, 1,090 commits) and **LoRa_APRS_iGate** (532 stars, 161 forks, 1,337 commits). The predecessor project, `lora-aprs/LoRa_APRS_Tracker` by Peter, OE5BPA, was archived in September 2025 with a pointer to the CA2RXU fork.

Tracker release v4.0.1 (2026-10-06) added LoRa TX power control from the web UI plus the Hydra board; v4.0 (2026-09-30) added GPS baud-rate auto-detection, channel activity detection (CAD) and a CAD timeout, with new board support. The tracker's feature set includes a full on-device menu, reading and deleting messages, weather queries, OLED display of altitude/speed/course or BME280 sensor data, Bluetooth TNC operation (BLE or Bluetooth Classic, KISS/TNC2) so a phone app can use it as a TNC, Wx telemetry via BME280, Winlink mail through APRSLink, and three switchable regional frequency profiles. The beacon format is Base91-encoded to shorten the air time, and "smartBeacon" computes the beacon interval from speed, course, time, distance and turn angle. Configuration lives in `tracker_conf.json`, and the guidance on frequency, spreading factor, bandwidth, coding rate and power is to change them only to comply with local RF rules.

The iGate is the other half: it receives LoRa frames, injects them into APRS-IS over the internet, and digipeats. Its release v4.0.4 (2026-10-14) added the T-Beam 1W board; **v4.0.3 (2026-10-05) is the security-relevant one — "LoRa Power and many security updates"**, including a fix for stored XSS in received packets, a warning when the WiFi password is bad, a date stamp on received packets, and an mDNS KISS-TNC endpoint for phone apps. The iGate timeline also shows CAD with a 10-second busy-channel timeout that drops late packets, a digipeater mode that sleeps the board until a packet arrives (EcoMode, roughly 10% of idle current), a callsign blacklist, a tactical callsign option, and MQTT publish/subscribe support. Packet injection from APRS-IS back onto the air is formatted as third-party traffic — corrected in June 2024 by the upstream developers.

### Why it matters for a resilience reader

The LoRa-APRS project reports roughly 8,800 active stations globally, with dense European coverage running SF12 without reported congestion. The economics are extreme: a complete tracker or iGate is $20–35, transmitting ~100 mW against the 5–50 W of a VHF APRS radio, with a claimed 40 dB sensitivity advantage over 1200-baud VHF APRS and the ability to decode signals 20 dB below the noise floor. That combination — a 433 MHz link that ignores terrain, a board that runs for weeks on a small battery, and a payload format that every ham and every map already understands — is why LoRa APRS has become the default position-and-message layer for walkers, SOTA operators, balloons and remote sensors.

## Trade-offs

| Decision | Gain | Cost |
|---|---|---|
| Amateur spectrum vs unlicensed ISM | Access to the 5650–5925 MHz and 902–928 MHz amateur allocations; legal standing for emergency-service use; no auction, no queue | An exam, a callsign, a licensed operator per station; traffic readable by anyone in range |
| AREDN mesh vs LoRa mesh | Multi-megabit IP: VoIP, video, CAD, file transfer, ordinary applications | Line of sight is mandatory and the Fresnel zone must be clear; every node is a router to maintain; the supernode is a single point of failure for cross-island traffic |
| Babel vs OLSR | Loop-free by construction; reactive; link-type aware; lower overhead | Younger deployment than OLSR; the memory-leak history (patched in 4.26.7.0/4.26.10.0, upstream fix imported via packages PR #288) shows the cost of a young router stack |
| LoRa APRS vs VHF APRS | ~40 dB sensitivity advantage; 100 mW instead of 5–50 W; $20–35 hardware; weeks on a small battery | 293 bit/s at the standard setting; SF12 air time means a busy channel halves capacity; requires an iGate for internet bridging |
| LoRa APRS over LoRa mesh ([LoRa Mesh Field Guide](/guides/lora-mesh-field-guide/)) | Mature ecosystem, live maps, interoperable with conventional APRS, no mesh to configure | Broadcast, not mesh: no native group key, no encryption, positions are public by default, and the iGate is a chokepoint you do not control |
| APRS-IS bridge vs RF-only | Maps, messaging apps and APRSLink mail work out of the box | Every bridged frame is on the clear internet; iGate operators see metadata; the bridge is a dependency for anything beyond local range |
| Supernode vs isolated mesh | Remote services reachable; local routing tables stay small | Supernode must be up 99.999% of the time with fibre; it can see the traffic it carries; 44Net routing depends on one operator's infrastructure |

## Attack surface

**Direction finding and identification.** The AREDN node name is beaconed every five minutes, callsign included, and the location of the node is in the node's own descriptor. A licensed radio operator can map the mesh by listening. This is a legal requirement, not a design flaw, and it is the single most important privacy fact about AREDN.

**Passive reading.** No encryption, by rule. Every AREDN frame and every APRS payload is readable in cleartext by anyone with a receiver — a $25 LoRa board is a perfectly adequate eavesdropping device for a 433.775 MHz APRS channel. APRS beacons carry position, altitude, course and speed on a predictable schedule; treat every tracker as a location disclosure device.

**The iGate as a single point of failure and as an observer.** An iGate operator receives the RF frames, sees the calling signs and positions, and forwards them to APRS-IS. If the iGate goes down, RF-only messaging still works; if it is compromised or hostile, the position feed is. A digipeater adds a second hop of trust: LoRa digipeaters and conventional APRS digipeaters alike relay traffic they did not originate.

**Third-party traffic rules.** 97.115(c) and (d) constrain what an automatically controlled station may relay and require the callsign exchange to be identified. The iGate firmware's own changelog shows a 2024 correction to format APRS-IS-injected packets as third-party traffic, "as they should have been since the beginning" — evidence that this is a live compliance surface, not a theoretical one.

**Web UI and firmware supply chain.** The AREDN node web interface, the Prometheus metrics endpoint (plain HTTP) and the CA2RXU web flashers are all local-network attack surface, and the iGate's October 2026 stored-XSS fix in received packets is the concrete example: a malicious packet on the air was a path to script execution in an operator's browser. Flashers also mean the operator's browser writes the firmware; a compromised flash host or a man-in-the-middle on the download is a path to owning every node flashed.

**Legacy hardware and long support windows.** Sunset- and frozen-status Ubiquiti devices remain in the supported list. A node that never gets updated is a node with an unpatched web interface on a roof.

**Availability attacks.** LoRa APRS at SF12 has low capacity: a busy channel means lost packets and a 10-second CAD timeout that drops late arrivals. Jamming is trivial for an adversary with a transmitter, and the frequency is public, fixed and globally standardised — the perfect target for a cheap denial-of-service.

**Regulatory risk.** Operating on an amateur allocation without a licence, or operating a digipeater or iGate that relays traffic it should not, is enforcement-able. In a jurisdiction that treats the amateur service as a monitored channel — and several do — participation in the mesh is participation in a database.

## Evidence at a glance

| Item | Source | Date read | What it supports |
|---|---|---|---|
| 47 CFR 97.113(a)(4) — no messages encoded to obscure meaning | eCFR, Part 97 subpart E | 2026-11-17 | The encryption ceiling on every amateur-band path in this note |
| 47 CFR 97.309(a)/(b) — specified digital codes; undocumented codes must not obscure meaning | eCFR / Cornell LII | 2026-11-17 | LoRa's public documentation is what makes it a specified code |
| 47 CFR 97.115(c)/(d) — third-party traffic, automatic control, callsign exchange | eCFR | 2026-11-17 | Why an iGate's injected packets are formatted as third-party traffic |
| 47 CFR 97.205(b)/(d)/(g) — repeater bands, automatic control, operator liability | Cornell LII | 2026-11-17 | The legal basis for digipeaters |
| 47 CFR 97.503 — Technician 35/26, General 35/26, Extra 50/37 | eCFR Part 97 | 2026-11-17 | The exam an operator actually sits |
| 47 CFR 97.9(a) — five licence classes | eCFR Part 97 | 2026-11-17 | Class ladder and privileges |
| CEPT T/R 61-01, ECC (05)06, UK not a party, Russia/Belarus suspended | ARRL, RSGB, DARC | 2026-11-17 | Cross-border operation asymmetry |
| AREDN 4.26.10.0 release notes — Babel −4 MB, multi-mesh, MTU 1280, internet opt-out, channel 48/52/56/64 removed | arednmesh.org | 2026-11-17 | Current firmware features and the AC-radio channel regression |
| `aredn/aredn` commits through 2026-11-16 (#3033, #3031, #3025) | GitHub commit feed | 2026-11-17 | Project is actively maintained |
| Band/channel table — 5 cm 54 channels, 9 cm 14, 13 cm 10, 33 cm varies; 9 cm sunset | docs.arednmesh.org Network Design Guide | 2026-11-17 | US spectrum plan and the 3.4 GHz risk |
| Babel replaces OLSR; six stated properties; parallel-deployment results | docs.arednmesh.org how-to | 2026-11-17 | Routing design and its evidence base |
| Supernode model — WireGuard from UDP 6526; 5-second management messages; 4,300 nodes → 84 KB/s; 99.999% target | docs.arednmesh.org how-to | 2026-11-17 | Supernode cost model and single-point-of-failure framing |
| 44Net history, ~12M addresses after the 2019 sale, tunnels not encrypted, 44.128.0.0/16 routable | 44Net wiki (wiki.ampr.org) | 2026-11-17 | Address-space and privacy facts about the optional IP overlay |
| Node name beaconed every five minutes; reset defaults (`hsmm`); 192.168.1.1 firstboot | docs.arednmesh.org Getting Started | 2026-11-17 | Identification and endpoint-management facts |
| Prometheus exporter at `http://<NODE>.local.mesh/cgi-bin/metrics`, no metrics service | docs.arednmesh.org Services Guide | 2026-11-17 | Unauthenticated local endpoint as attack surface |
| Responsible disclosure at securityteam@arednmesh.org | docs.arednmesh.org appendix | 2026-11-17 | Vulnerability-reporting route |
| Standard LoRa APRS parameters: 433.775 MHz / 125 kHz / SF12 / CR4:5; UK 439.9125; Poland 434.855; AZ/SoCal non-standard SF11 or BW250 | lora-aprs.org | 2026-11-17 | Interoperability and the regional trap |
| 8,800+ active stations; 40 dB sensitivity advantage; $20–35 hardware; 20 dB below noise floor | lora-aprs.org | 2026-11-17 | Adoption and performance claims (project's own) |
| Payload format `0x3c 0xff 0x01` + TNC-2 monitoring; 293 bit/s at SF12, 1256 bit/s at SF9/CR4:7; +20 to +34 dBm output | how.aprs.works (WB2OSZ, N7UV) | 2026-11-17 | Wire format and rate arithmetic |
| US: 100 kHz bandwidth cap on 70 cm; 902–928 MHz ISM shared with Part 15/18/90; 70 cm has >6 dB better propagation than 2 m | how.aprs.works | 2026-11-17 | The US frequency and legality constraint |
| IARU Region 1 VHF Handbook 8.50 recommends 433.775 and 433.900 MHz at 125 kHz | RAAG PDF, via how.aprs.works | 2026-11-17 | Band-plan authority |
| Tracker v4.0.1 (2026-10-06), v4.0 (2026-09-30); iGate v4.0.4 (2026-10-14), **v4.0.3 (2026-10-05) security updates, stored-XSS fix** | GitHub release feeds | 2026-11-17 | Firmware currency and the RF-to-browser attack path |
| Tracker and iGate repos: GPL-3.0, 532 stars each, 1,090 / 1,337 commits; OE5BPA project archived Sept 2025 with pointer to CA2RXU | GitHub | 2026-11-17 | Fork lineage and maintenance status |
| "APRS is a LOCAL RF network" — Bob Bruninga, WB4APR | how.aprs.works | 2026-11-17 | Correct mental model for APRS |
| APRS operates as unconnected broadcast using unnumbered AX.25 frames | Wikipedia, Automatic Packet Reporting System | 2026-11-17 | Protocol shape and why no ack/retry semantics apply |
