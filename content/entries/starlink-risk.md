---
title: "Satellite Broadband and Starlink Risk"
slug: starlink-risk
type: threat-model
pillars: ["mesh", "endpoint"]
readiness: cautionary
description: "Starlink and other LEO broadband as a lifeline and a liability: terminal location records, billing, per-terminal and regional shutoff, and compelled access."
dek: "Low-Earth-orbit broadband is the only way to get the real internet when the ground network is gone — and it is also the most legible service in the off-grid world. Starlink keeps a physical record of where every dish on earth is, bills it, can switch it off per-terminal, and can be compelled to switch it off per-region. This note is the honest accounting: what the service actually is, what the operator can do to you, and what the hardware's own attack surface looks like. For the one-way broadcast picture, see Satellite Datacasting."
updated: 2026-11-19
created: 2026-11-19
origin: vault
source: "05-Off-Grid-Networks/Satellite Broadband and Starlink Risk.md"
aliases: ["Starlink", "Satellite Broadband", "Starlink Risk", "LEO Broadband"]
tags: ["off-grid", "satellite", "starlink", "broadband", "geolocation", "threat-model", "deep-dive"]
related: ["satellite-broadband", "satellite-datacasting", "blockstream-satellite", "internet-shutdown-preparedness"]
---

## What Starlink is (verified 2026-11-19)

From Starlink's own technology page and product documentation:

- **Starlink's technology page says "over 6,750" satellites**, a stale snapshot (independent trackers counted roughly 10,000 working satellites in October 2026, per [Orbital Radar](https://orbitalradar.com/blog/satellites-in-orbit-count-explainer)), in low Earth orbit at roughly 550 km, versus geostationary at 35,786 km. That altitude is why the latency is around **25 ms instead of 600+ ms**.
- Each satellite carries **3 optical space lasers** (optical inter-satellite links) operating at up to **200 Gbps**, forming a global mesh so traffic can route around a failed satellite or a blocked ground station.
- Each satellite uses **5 Ku-band phased-array antennas** plus 3 dual-band (Ka/E-band) antennas.
- **Argon thrusters** — Starlink describes itself as the first argon-propelled spacecraft ever flown in space.
- **Satellites are produced and operated in Redmond, Washington; Starlink Kits are manufactured in Bastrop, Texas.**
- Hardware lines: the round **Starlink V4** dish with Router 3 (residential), the portable **Starlink Mini**, and **High Performance / Priority** kits for enterprise and mobility.

The Mini is the model that matters for off-grid use: built-in router, laptop-sized, low power draw, Roam-plan only, and priced in the low hundreds (secondary sources put the 2026 street price at $149–199 depending on market). It is the cheapest way to put a real TCP/IP stack in a pack.

**The honest framing:** Starlink is not a censorship-resistance product. It is a consumer broadband service that happens to survive a ground-network shutdown. Its resilience property is real and unmatched; its exposure properties are the worst in this entire section of this library.

## The identity problem: your dish knows where you are

This is the part the marketing does not say, and it is the whole reason to be careful with Starlink.

### What the Terms of Service actually say

The US Terms of Service (document DOC-1020-91087-64) bind you to a **service address** and make the terminal's location a contractual fact:

> You acknowledge that you are only authorized to access Services at the location identified on your Order or otherwise authorized by Starlink, and you will not divert the Starlink Kit or Services to any other locations, or to users or for uses that are prohibited under International Trade Laws.

Consequences that follow directly from the contract:

- **Service address binding.** Moving the service address is a contractual act. During a 12- or 24-month Service Commitment, changing your service address, cancelling, changing plan, or transferring the kit triggers a **$249 or $325 change fee**. After the commitment period you are free, but the kit still only works where Starlink licenses the service.
- **Outside Region Fee.** A kit activated outside the region it was purchased in "may be subject to an Outside Region Fee" whose amount varies with foreign exchange and local taxes. Roaming is a priced feature, not a right.
- **Demand Surcharge.** Your order may carry a one-time charge depending on the location of your service address, your plan and your kit model, and you may be charged it again if you later change address or plan.
- **In-motion use is conditional.** Services on a vehicle, vessel or aircraft via an unauthorised kit or in an unauthorised country "will void the limited warranty of your Starlink Kit, and may be grounds for immediate termination."
- **Export controls.** Custom modifications for military end-uses or military end-users may make the kit a controlled item under **ITAR (22 C.F.R. §§ 120-130)** or the **EAR (15 C.F.R. §§ 730-774)**, requiring US government authorisation for export, support or use outside the US. Starlink's aftersales support is limited to "standard commercial service support," and refusing technical support for a modified product "is grounds for termination of this Agreement."

### What the privacy policy collects

The Global Privacy Policy (DOC-1000-41799-67, **last updated January 15, 2026**) enumerates what is gathered. The relevant categories:

- **Customer Technical Data**: "throughput delivered to you over time, service connectivity, latency, quality metrics, **sky obstruction data, device orientation and location**, WiFi quality metrics, WiFi device information, and **the public IP address information assigned to you over time**."
- **Location Data**: "your general location (not precise geolocation) in order to provide you with appropriate goods and services."
- **Contact Data**: service delivery address, email, phone.

Two facts deserve emphasis. First, **"sky obstruction data"** is a distinctive and revealing field: a receiver's view of the sky is a physical fingerprint of its surroundings, and collecting it over time builds a detailed picture of the environment around an installation. Second, the policy authorises using personal information **"to train our machine learning or artificial intelligence models"**, with an opt-out available in user settings for training by third-party collaborators.

Retention: **"Starlink account information is generally retained for the life of the account + 2 years."** Regional overlays exist for the EEA+, UK and Switzerland, Mexico, Brazil, Nigeria and South Korea.

### Starlink's own description of where the location stops

Starlink's security whitepaper *Starlink Welcomes Security Researchers (Bring On The Bugs)* is unusually candid about the architecture, and contains the sentence that matters most for this note:

> A Starlink user terminal knows its own location precisely, but the satellite only needs to know what cell the user is in — the user terminal doesn't share its precise location information with the satellite.

Read that carefully. The satellite does not learn your precise position — but **Starlink, the operator, absolutely does**, both from the service address you contracted to and from the device orientation and obstruction telemetry the terminal reports. The privacy boundary here is not between you and the sky; it is between you and SpaceX.

The same document also states that Starlink runs "a rapidly-growing user base in 37 countries and counting" at the time of writing, that "we deploy new software roughly weekly to well more than a million Linux devices across our fleet", and that device identity uses standard public-key cryptography with digitally signed certificates and hardware-based secure key storage, designed to be **easy for Starlink to revoke**.

**Revocable identity is the key property.** A device identity that the operator can revoke is an identity the operator holds. That is the correct design for a licensed network — and it is precisely why Starlink is not an anonymity system.

## The kill switch: you can be turned off

Starlink's Terms of Service, §6.6, is the most important paragraph in this note:

> Starlink may, **at any time, without prior notice**, immediately terminate or suspend all or a portion of your account and/or access to the Services for: (a) a violation of these Terms, including the Acceptable Use Policy; **(b) a request and/or order from law enforcement, a judicial body, or other government agency**; (c) unexpected technical or security issues or problems...; **(d) a failure to obtain or maintain the necessary governmental authorizations required to bring Services**; (e) your participation in fraudulent or illegal activities; (f) your withdrawal of consent to allow Starlink to use your personal data to comply with applicable laws; (g) your failure to pay any fees... within 24 days; or (h) **its convenience after proper notice**.

Read (b) and (h) together. A lawful order from a government agency ends your service, and so does Starlink's own convenience on notice. This is a contractual right, not a suspicion of abuse.

### It has been used

- **Ukraine, September 2022.** Reuters' July 2025 investigation documents that during the Kherson counteroffensive, Musk ordered a senior SpaceX engineer to cut coverage in areas including Kherson. The engineer, Michael Nicolls, told colleagues "We have to do this." Staff **deactivated at least a hundred Starlink terminals**, their cells going dark on an internal coverage map. Ukrainian troops faced a communications blackout; long-range artillery units that relied on Starlink to aim could not hit targets. A Ukrainian military official said of one failed encirclement: **"The encirclement stalled entirely. It failed."**
- **Russia, and sanctioned use.** Starlink stated publicly on 8 February 2024: *"Starlink is not active in Russia, meaning service will not work in that country... If Russian stores are claiming to sell Starlink for service in that country, they are scamming their customers."* And on enforcement: *"If SpaceX obtains knowledge that a Starlink terminal is being used by a sanctioned or unauthorized party, we investigate the claim and take actions to deactivate the terminal if confirmed."* That is an explicit, published commitment to per-terminal deactivation on sanctions grounds — confirmed as policy by SpaceX itself.
- **Sudan.** Starlink has never been licensed for Sudan. Reuters reported in March 2024 that Sudanese civilians and militia bought terminals through an underground market at roughly $2.5 per hour of access, after weeks of blackouts — and that SpaceX moved to disable service.
- **Divasion networks.** A Sayari investigation traced Starlink terminals being funnelled to Russian-controlled territory through 16+ companies across 10 countries using dropshipping, mail forwarding and transshipment — the export-control problem is not the end user, it is the distribution channel.
- **Government pressure is documented and ongoing.** Reuters reported in October 2026 that US authorities "have for years asked Musk to alter Starlink service in Ukraine, Middle East."

The pattern for an operator is unmistakable: the same lever that can silence one terminal can silence a region, and the party holding it answers to a single CEO and to US legal compulsion.

## Regulatory exposure: the hardware itself can be de-authorised

Starlink's routers are the interesting case because the US government has recently treated the *router inside the dish* as a supply-chain risk to the whole country.

- **On 23 March 2026** the FCC added to the Covered List "routers produced in a foreign country, except routers which have been granted a Conditional Approval by DoW or DHS" (Public Notice DA 26-278). The Covered List is the list of equipment deemed to "pose an unacceptable risk to the national security of the United States."
- Starlink's router immediately fell inside that category. The FCC's own public notices then carried the exemption: **DA 26-957 (9 Sep 2026), DA 26-996 (18 Sep 2026) and DA 26-1130 (21 Oct 2026)** each list, in Appendix B, **"SpaceX Services, Inc.'s Starlink routers — July 27, 2026 – January 17, 2028"** as holding a Department of War Conditional Approval.
- The exemption is **conditional and time-limited**. It runs to 17 January 2028 and is tied to an onshoring plan; the FCC states that failure to comply with the plan, or a false statement in the application, "could result in termination of the Conditional Approval and return of the equipment to the FCC's Covered List."

The practical meaning: **the legal status of your Starlink router is not a permanent fact, and it is decided by a national-security determination rather than by any technical property of the router.** Second-hand routers imported before the March 2026 listing were unaffected, but new authorisations have depended on a carve-out that has an expiry date.

### Direct-to-cell: the next authorisation frontier

The FCC's Space Bureau and Wireless Telecommunications Bureau authorised SpaceX's direct-to-device constellation in **DA 26-1078 (adopted and released 6 October 2026)**:

- **15,000 satellites** in NGSO shells at 326–335 km with inclinations from 26° to 96.87°, call sign S00735, licence to Space Exploration Technologies Corp.
- Nature of service: **Mobile Satellite Service (MSS), Supplemental Coverage from Space (SCS), and Fixed Satellite Service (FSS)** — granted in part, deferred in part, with conditions.
- **Inside the United States**: SCS and MSS. **Outside the United States**: MSS and direct-to-cell, subject to foreign regulatory approvals. FSS backhaul and TT&C are authorised on Ka, V, E and W bands.
- **Deployment obligations**: SpaceX must launch and operate **50% of the maximum authorised space stations by 7 October 2032**, and the complete constellation by **7 October 2035**. The authorisation runs for **15 years** from the first D2D satellite reaching its authorised orbit.
- **Interference conditions**: operations outside the US must not cause harmful interference and must not claim protection from interference caused by stations operating under the ITU Radio Regulations; SpaceX must **certify to the Space Bureau and the Office of International Affairs** before operating with earth stations outside the US.
- The grant sits on top of the November 2024 order that authorised SpaceX and T-Mobile's supplemental coverage from space and cleared direct-to-cell operations outside the US using the previously authorised 7,500 Gen2 satellites.

Separately, on **15 July 2026**, FCC Chairman Brendan Carr proposed an NPRM to let **part 15 unlicensed devices** (Wi-Fi, Bluetooth, medical imaging, wireless microphones, garage-door remotes, IoT sensors) talk directly to satellites, drawing on more than 225 MHz of unlicensed spectrum. The proposal would also allow unlicensed devices to operate **on board and between spacecraft**. It is a proposal, not a rule, and it was before the Commission at the August 2026 Open Meeting.

Carr's accompanying release also gives the money: **more than $40 billion** has moved through the US space economy for D2D since the SCS framework was adopted; SpaceX acquired **65 MHz of D2D spectrum from EchoStar for $19.6 billion** in 2025; AST announced a $550 million agreement for Ligado's leased L-band; and Amazon and RocketLab struck separate deals totalling nearly $20 billion to acquire Globalstar and Iridium respectively, including their D2D portfolios.

**What direct-to-cell means for a reader in this library:** an ordinary phone with no special hardware becomes a satellite terminal. That is the end of the "bring your own dish" era for messaging — and simultaneously the end of any claim that the operator does not know who you are. The mobile operator's identity model, the carrier's spectrum lease and the satellite operator's records all apply at once.

## The hardware's own attack surface

A note on the terminal that most off-grid readers will actually hold. Two independent public research efforts have examined it.

### Voltage fault injection on the dish (Black Hat 2022)

Lennert Wouters of KU Leuven demonstrated that a Starlink user terminal — "Dishy McFlatface" — could be broken with roughly **$25 of off-the-shelf hardware** by injecting faults on the power rails at the right moment during boot, bypassing secure-boot signature verification and gaining arbitrary code execution at all privilege levels.

Starlink's own response, published as *Starlink Welcomes Security Researchers*, concedes the finding and states the impact assessment:

> This vulnerability allows for persistent and arbitrary code execution on a Starlink user terminal at all privilege levels, **but only if you have invasive physical access** to the user terminal. This vulnerability does not allow Starlink user terminals to be exploited remotely over their Starlink connection or over the local network. This vulnerability does not directly affect Starlink satellites... does not allow a compromised user terminal to exploit other components of the Starlink network, such as other user terminals or satellites. **This vulnerability did not expose other users' information.**

Starlink's stated design principles are worth recording because they are a good template: secure boot with cryptographic validation of every layer; weekly software deployment across the fleet; device identity that is impossible to create, difficult to copy and easy for the operator to revoke; and least privilege, where one terminal cannot address another terminal's control plane. Starlink says the kit is "the user's entry point" and that it treats user terminals as "inherently untrusted."

The uncomfortable truth: for the person holding the dish, the terminal is the *provider's* computer on your roof, and physical compromise of it yields the provider's cryptographic identity. That identity is revocable, and revocation is the mechanism by which the operator controls the device.

### Denial of service via the admin interface (Oxford, 2023)

The paper *"Dishing out DoS: How to Disable and Secure the Starlink User Terminal"* (arXiv:2303.00582v2, 8 March 2023; Smailes, Salkield, Köhler, Birnbach, Martinovic, University of Oxford) audited the terminal's web admin interface at `http://192.168.100.1:9201/`.

Findings:

- The interface speaks **gRPC encapsulated in HTTP POST** to `SpaceX.API.Device.Device/Handle`.
- **Most commands require no password authentication** — including telemetry, status, logging, and the commands that move the physical dish.
- The gRPC payloads are **2–5 bytes**, which makes exhaustive fuzzing of the command space cheap: the authors enumerated every 2-byte command (65,536 of them), then focused on 3-byte commands ending in a zero byte.
- Of the 2-byte commands, 63,586 returned "cannot parse invalid wire-format data" and 1,949 returned "unimplemented" — but the fuzzer found the **`kill` command `00 00 00 00 03 EA 3E 00`**, which crashes the command handler. The modem then stops responding to commands, freezing the terminal's state **until it is physically power-cycled**.
- Chaining `stow` (rotate the dish away from the sky) with `kill` produces a denial of service that persists until someone walks to the roof with a power switch.
- The authors note the impact is greatest where the attacker can maintain a presence on the local network — **and largest where Starlink is the only internet access**: maritime traffic, aviation, internet cafés, isolated organisations.
- Their recommendation is that satellite routers need the same hardening terrestrial routers earned the hard way — and that the physical nature of these systems makes it more important, not less.

**The operational takeaway:** a Starlink terminal on a shared network, in a café, or on a boat is remotely disableable by anyone on the same LAN. If your dish is your only link, treat the LAN as part of your attack surface and firewall `192.168.100.0/24` from guests.

## Threat model summary

| Risk | What actually happens | Mitigation |
|---|---|---|
| **Geolocation** | Service address, device orientation, obstruction telemetry and assigned IP are all operator-held; the terminal's precise position is known to Starlink even though satellites only see a cell | Use Starlink as a transport, not as a location-hiding tool. Run everything through Tor or a VPN you control. Do not present it as "anonymous internet" |
| **Per-terminal deactivation** | Contractual, immediate, on government order or Starlink's convenience; already exercised in Ukraine, Sudan and against sanctioned users | Assume the link can vanish. Keep an offline plan — [Offline Maps and Knowledge Kit](/guides/offline-maps-and-knowledge-kit/), [License-Free Radio](/kb/license-free-radio/), LoRa — and never make Starlink the only route to a decision |
| **Regional shutdown** | Coverage is licensed country by country; an unlicensed country is a country where the service does not work | Check the Starlink service map for your jurisdiction before relying on it. In a shutdown, licensed-country status may change overnight |
| **Export-control exposure** | Modified kits and military end-users trigger ITAR/EAR obligations; sanctions use is investigated and deactivated | Keep the kit unmodified; do not resell or supply terminals into sanctioned jurisdictions |
| **Hardware de-authorisation** | Starlink's router sat on the FCC Covered List from 23 March 2026; exemption runs only to 17 January 2028 | Do not treat the exemption as permanent. If the terminal becomes unsellable or unimportable, your link dies with it |
| **Admin-interface DoS** | Unauthenticated gRPC on `192.168.100.1:9201` can stow and freeze the terminal until physical power-cycle | Segment the terminal's management network; never expose it to untrusted clients |
| **Physical compromise** | Voltage fault injection with ~$25 of parts yields full-privilege code execution on the terminal | Assume the dish is provider property. If seizure is a risk, treat the terminal as compromised and expect revocation |
| **Traffic analysis** | Per-cell positioning plus per-IP timing plus throughput patterns | Tor/VPN overlay; avoid distinctive usage patterns; note that Starlink's own traffic is encrypted but the metadata is not hidden from the operator |
| **Availability during disaster** | LEO satellites are numerous but the ground segment, power and licensing all fail together in some regions | Dual-path: satellite for data, local mesh for coordination. See [Off-Grid Power and Antennas](/guides/off-grid-power-and-antennas/) |

## Trade-offs

| You get | You give up |
|---|---|
| The real internet when everything else is down | A named, geolocated, revocable subscriber identity at a US operator |
| ~25 ms latency, 100–400 Mbps, global coverage | Country-by-country licensing — the service is not available everywhere |
| Portable hardware that fits in a pack (Mini) | Subscription cost plus per-region fees; a Roam bill is not a flat rate |
| A provider with a legal duty to comply with lawful orders | No guarantee of service against a lawful order aimed at you |
| Supply chain at consumer scale | Regulatory exposure of the router itself, with an expiry date |

## Evidence at a Glance

| Item | Source | Date | What it supports |
|---|---|---|---|
| Technology page says over 6,750 satellites (stale; trackers count roughly 10,000 working); ~550 km LEO; ~25 ms latency; 3 space lasers at up to 200 Gbps each; 5 Ku phased-array antennas; argon thrusters; kits built in Bastrop TX; satellites operated in Redmond WA | starlink.com/technology | checked 2026-11-19 | The constellation and hardware baseline |
| "only authorized to access Services at the location identified on your Order"; International Trade Laws; ITAR 22 CFR 120-130 and EAR 15 CFR 730-774; Support refusal for modified kits is grounds for termination | Starlink ToS DOC-1020-91087-64 | checked 2026-11-19 | Address binding and export-control exposure |
| §6.6: "at any time, without prior notice… immediately terminate or suspend… (b) a request and/or order from law enforcement… (d) a failure to obtain or maintain the necessary governmental authorizations… (h) its convenience after proper notice" | same | checked 2026-11-19 | The kill switch, contractually |
| $249 / $325 change fee on address, plan, cancellation or transfer during a 12/24-month commitment; Outside Region Fee; Demand Surcharge; in-motion use grounds for termination | same | checked 2026-11-19 | The cost of moving, roaming and mobilising |
| Collects "sky obstruction data, device orientation and location… and the public IP address information assigned to you over time"; "general location (not precise geolocation)"; may use data "to train our machine learning or artificial intelligence models"; retention "life of the account + 2 years" | Starlink Global Privacy Policy DOC-1000-41799-67, last updated 15 Jan 2026 | 2026-01-15 | What the operator holds and for how long |
| "Starlink is not active in Russia… If SpaceX obtains knowledge that a Starlink terminal is being used by a sanctioned or unauthorized party, we investigate the claim and take actions to deactivate the terminal if confirmed" | Starlink statement via Ars Technica | 2024-02-08 | Published per-terminal deactivation policy |
| Musk ordered Kherson coverage cut; "We have to do this" (Nicolls); at least 100 terminals deactivated; "The encirclement stalled entirely. It failed." | Reuters investigation | 2025-07-25 | The kill switch used in live combat |
| US authorities "have for years asked Musk to alter Starlink service in Ukraine, Middle East" | Reuters | 2026-10-24 | Sustained government steering of the network |
| Starlink never licensed for Sudan; black-market terminals at ~$2.5/hour; SpaceX moved to disable service | Reuters | 2024-03-13 | Unlicensed use is a liability for both sides |
| 16+ companies in 10 countries routing terminals to Russian-controlled territory via dropshipping and transshipment | Sayari investigation | 2025 | The export-control surface is the supply chain, not the buyer |
| Routers produced in a foreign country added to the Covered List | FCC Public Notice DA 26-278 | 2026-03-23 | Starlink's router became a national-security item |
| "SpaceX Services, Inc.'s Starlink routers — July 27, 2026 – January 17, 2028" listed as a Conditional Approval, tied to an onshoring plan whose failure returns the equipment to the Covered List | FCC DA 26-957, DA 26-996, DA 26-1130, Appendix B | 2026-09-09 / 09-18 / 10-21 | The exemption is conditional and expires |
| 15,000-satellite D2D constellation authorised; MSS/SCS/FSS; direct-to-cell outside the US; 50% of stations by 7 Oct 2032, full constellation by 7 Oct 2035; 15-year term; certification to Space Bureau and OIA before non-US earth-station operations | FCC DA 26-1078 | 2026-10-06 | The regulatory basis of direct-to-cell and its build obligations |
| NPRM to let part 15 unlicensed devices (Wi-Fi, Bluetooth, medical imaging, wireless mics, remotes, IoT) reach satellites; >225 MHz unlicensed spectrum; also proposes unlicensed devices on board and between spacecraft | FCC Chairman Carr, DOC-423107A1 | 2026-07-15 | Where the next authorisation fight is |
| >$40bn in the US space economy for D2D; SpaceX bought 65 MHz of EchoStar D2D spectrum for $19.6bn; AST/Ligado $550m; Amazon and RocketLab ~$20bn for Globalstar and Iridium | same | 2026-07-15 | Consolidation of the D2D spectrum position |
| ~$25 of hardware, voltage fault injection at boot bypasses secure boot on the terminal | Black Hat USA / Wouters, KU Leuven | 2022-08 | Physical compromise of the user terminal |
| "only if you have invasive physical access… does not directly affect Starlink satellites… did not expose other users' information" | Starlink, *Starlink Welcomes Security Researchers (Bring On The Bugs)* | checked 2026-11-19 | Operator's own impact assessment and defence-in-depth principles |
| "A Starlink user terminal knows its own location precisely, but the satellite only needs to know what cell the user is in" | same | checked 2026-11-19 | The location boundary is operator-side, not satellite-side |
| gRPC-over-HTTP admin interface on `192.168.100.1:9201`; most commands unauthenticated; `kill` = `00 00 00 00 03 EA 3E 00`; DoS persists until physical power-cycle; stow+kill disables the dish; worst impact where Starlink is the only access | Smailes et al., *"Dishing out DoS"*, arXiv:2303.00582v2 | 2023-03-08 | The terminal's remote DoS surface and its LAN exposure |

## When to use which

| Situation | Use |
|---|---|
| You need the real internet during a national blackout | Starlink (or another LEO broadband operator), with a subscription already active and a kit already installed |
| You need a chat or a voice call in a blackout, cheaply, with no account | [License-Free Radio](/kb/license-free-radio/) (FRS / GMRS / PMR446) or [Amateur Radio for Resilience](/kb/amateur-radio-resilience/) |
| You need group data over kilometres with no operator | [LoRa Mesh Field Guide](/guides/lora-mesh-field-guide/), [MeshCore](/kb/meshcore/), [Reticulum in Practice](/guides/reticulum-in-practice/) |
| You need to be untraceable and the internet is up | Tor, [Nym](/kb/nym/), I2P — a satellite link does not make you anonymous |
| You need verifiable data with no operator and no return path | [Satellite Datacasting](/kb/satellite-datacasting/) (Blockstream Satellite) |
| You need maps and reference material offline | [Offline Maps and Knowledge Kit](/guides/offline-maps-and-knowledge-kit/) |
| You need the dish's power budget solved | [Off-Grid Power and Antennas](/guides/off-grid-power-and-antennas/) |
| You need a fallback link while a primary link is up | Starlink as backup behind a VPN, with the subscription and kit pre-positioned |

## Primary sources

- Starlink technology — https://www.starlink.com/technology
- Starlink specifications — https://www.starlink.com/specifications
- Starlink Terms of Service (DOC-1020-91087-64) — https://www.starlink.com/legal/documents/DOC-1020-91087-64
- Starlink Global Privacy Policy (DOC-1000-41799-67, last updated 15 Jan 2026) — https://www.starlink.com/legal/documents/DOC-1000-41799-67
- Starlink, *Starlink Welcomes Security Researchers (Bring On The Bugs)* — https://starlink.com/public-files/StarlinkWelcomesSecurityResearchersBringOnTheBugs.pdf
- FCC DA 26-1078, SpaceX D2D Constellation authorisation — https://docs.fcc.gov/public/attachments/DA-26-1078A1.pdf
- FCC DA 26-1130, Covered List conditional approvals (Appendix B) — https://docs.fcc.gov/public/attachments/DA-26-1130A1.pdf
- FCC DA 26-957, DA 26-996 and DA 26-1130, Covered List conditional-approval notices — https://docs.fcc.gov/public/attachments/DA-26-996A1.pdf
- FCC Chairman Carr NPRM on unlicensed devices and D2D (DOC-423107A1) — https://docs.fcc.gov/public/attachments/DOC-423107A1.pdf
- Reuters, *Musk ordered shutdown of Starlink satellite service as Ukraine retook territory from Russia* — https://www.reuters.com/investigations/musk-ordered-shutdown-starlink-satellite-service-ukraine-retook-territory-russia-2025-07-25
- Reuters, *US has for years asked Musk to alter Starlink service in Ukraine, Middle East* — https://www.reuters.com/business/autos-transportation/us-has-years-asked-musk-alter-starlink-service-ukraine-middle-east-sources-say-2026-10-24
- Reuters, *Sudanese seek connections through Starlink after weeks of blackouts* — https://www.reuters.com/world/africa/sudanese-seek-connections-through-starlink-after-weeks-blackouts-2024-03-13
- Ars Technica, *Russia's Starlink use sparks probe into SpaceX compliance with US sanctions* — https://arstechnica.com/tech-policy/2024/03/spacex-pressed-by-lawmakers-over-russias-use-of-starlink-in-ukraine
- Smailes, Salkield, Köhler, Birnbach, Martinovic, *Dishing out DoS: How to Disable and Secure the Starlink User Terminal*, arXiv:2303.00582v2 — https://www.cs.ox.ac.uk/files/14215/2303.00582.pdf
- Sayari, *Starlink Terminal Diversion to Sanctioned Jurisdictions* — https://sayari.com/starlink-diversion
