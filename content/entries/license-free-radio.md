---
title: "License-Free Radio: FRS, GMRS, PMR446 and CB"
slug: license-free-radio
type: explainer
pillars: ["mesh"]
readiness: battle-tested
description: "FRS, GMRS, PMR446 and CB compared as cheap, licence-light voice links for groups, and why none of them can carry private speech."
dek: "Four radio services that need no operator licence, cost almost nothing, work when the cell network does not, and cannot say anything in private."
updated: 2026-11-18
created: 2026-11-18
origin: vault
source: "05-Off-Grid-Networks/License-Free Radio.md"
aliases: ["GMRS", "FRS", "PMR446", "Citizens Band", "CB Radio", "License-Free Radio", "Licence-Free Radio"]
tags: ["gmrs", "frs", "pmr446", "cb-radio", "cb", "murs", "uhf", "vhf", "off-grid", "censorship-resistance", "explainer"]
related: ["amateur-radio-resilience", "hf-data-modes", "meshtastic", "compare-off-grid"]
---

[Amateur Radio for Resilience](/kb/amateur-radio-resilience/) is the sibling note for the licensed end of the spectrum: it covers what a Part 97 exam buys you, why AREDN® exists, and the same encryption ceiling expressed in the language of 47 CFR 97.113(a)(4). This one is about the tier below it — the radios you can legally own, use and hand to a stranger without a paperwork trail.

## Summary

| | FRS (US) | GMRS (US) | PMR446 (EU/UK) | CB (US / EU) |
|---|---|---|---|---|
| Licence needed | No — licensed by rule | **Yes**, individual FCC licence | No (equipment must conform) | No (equipment must conform) |
| Who can hold it | Anyone, any age, personal or business, not a foreign-government representative | Individuals 18+, not a foreign-government representative; immediate family may operate | Anyone | Anyone |
| Cost | $0 licence | $35 application fee, 10-year term, no exam | $0 | $0 |
| Band | 22 channels, 462–467 MHz, 12.5 kHz | 30 channels, 462–467 MHz (16 main + 14 interstitial) | 446.0–446.2 MHz, 16 analogue × 12.5 kHz / 32 digital × 6.25 kHz | US 26.965–27.405 MHz, 40 channels; UK adds 27.60125–27.99125 |
| Power | 2 W ERP (ch. 1–7, 15–22); 0.5 W ERP (ch. 8–14) | 50 W main (mobile/repeater/base), 15 W fixed, 5 W ERP on 462 interstitial, 0.5 W ERP on 467 interstitial | 0.5 W ERP, mobile only, integral antenna | 4 W carrier AM/FM, 12 W PEP SSB |
| Range (guidance) | "Less than one-half mile" on ch. 8–14; longer on 1–7 and 15–22 | "One to twenty-five miles" depending on class, terrain, repeater | A few hundred metres in a city to a few kilometres open country | 27 MHz — long skip, unlike the UHF services |
| Identity | None | **Call sign every 15 min** | None | None |
| Encryption | Prohibited at certification | Prohibited at certification | Optional DMR schemes exist; exemption is unprotected | Prohibited at certification |
| Repeaters | Not permitted | Permitted, **may not be internet-linked** | Not permitted (mobile-only rule) | Not permitted |
| Data | Location request / brief text, ≤1 s, ≤ once per 30 s | Same, handheld only | Digital DMR: voice + data | No |

## Part 1 — FRS: the licence-free baseline in the United States

### What it is

The Family Radio Service is defined at 47 CFR 95.503 as "a short-distance two-way voice communication service, with limited data applications, between low power hand-held radios, for facilitating individual, family, group, recreational and business activities." That single sentence already contains the two facts that matter: it is a *group* service, and it is *hand-held* and *low power*.

The FCC's own service page states the licensing position precisely: FRS "is licensed by rule so the general public can use the devices without having to obtain a license", an individual may operate "regardless of your age", and may do so "for personal or for business use if you are not a representative of a foreign government". Business use is in the rule. A neighbourhood watch, a search-and-rescue team, a mutual-aid group and a scaffolding company all sit inside the same permission.

### Channels and power

47 CFR 95.563 allots 22 channels, each 12.5 kHz wide, and states that "All of the FRS channels are also allotted to the General Mobile Radio Service (GMRS) on a shared basis". Channels 1–7 are 462.5625–462.7125 MHz, channels 8–14 are 467.5625–467.7125 MHz, and channels 15–22 are the eight 25 kHz-spaced GMRS main-channel frequencies from 462.5500 to 462.7250 MHz.

Power is set at 47 CFR 95.567: ERP on channels 8–14 must not exceed 0.5 W, and ERP on channels 1–7 and 15–22 must not exceed 2.0 W. The practical consequence, spelled out on the FCC's FRS page, is that the higher-power channels travel and the low-power ones do not: "The usual range of an FRS device on channels 8-14 is less than one-half mile, but longer range communications can be achieve on channels 1-7 and 15-22 depending on conditions."

### Permissible and prohibited uses

47 CFR 95.531 lists what FRS may be used for. Voice is the core. On top of it, three narrow additions survive from the 2017 rule reform: **digital data** carrying location information, a request for location information from another FRS or GMRS unit, or "a brief text message to another specific GMRS or FRS unit"; **one-way communications** limited to emergency messages, traveler assistance communications, voice pages or brief equipment tests; and **communication with GMRS stations**, since FRS and GMRS share every channel.

47 CFR 95.533 then closes the door on everything else: "FRS units must not be used for one-way communications other than those listed in § 95.531(b)". A beacon transmitter, a location beacon, a telemetry feed — all prohibited.

The data rules in 95.587 are tightly bounded and worth reading literally, because they are the difference between "a GPS radio" and "a tracking device": digital transmissions must not exceed one second; must not be sent more often than once within a thirty-second period (unless the unit is automatically answering an interrogation request it just received); the antenna must be a non-removable integral part; and FRS transmitter types "must not be capable of transmitting data in the store-and-forward packet operation mode". Store-and-forward is the capability that turns a walkie-talkie into a mesh node, and the FCC closed that door at certification level.

### The dual-service radio ban

From 30 September 2019, 47 CFR 95.591 prohibits manufacturing, importing, selling or offering for sale hand-held portable equipment capable of operating under FRS and under any other licensed or licensed-by-rule service in Part 95; 95.1791 does the same for GMRS/FRS combinations. The FCC explains the history on its FRS page: manufacturers had been selling radios certified under both, and a user could unknowingly transmit on GMRS channels without knowing a licence was required. The 2017 reform reclassified existing stock — a dual-service radio limited to the FRS channel and power limits may still be operated as an FRS device, but if it exceeds those limits or includes any of 467.5500, 467.5750, 467.6000, 467.6250, 467.6500, 467.6750, 467.7000 or 467.7250 MHz, it is a GMRS device and needs an individual licence.

This is the single most common way people end up in enforcement: buy a used "FRS/GMRS" radio, transmit on a repeater input, and discover the distinction.

## Part 2 — GMRS: the same airwaves, a licence, and a call sign

### The licence

47 CFR 95.1705 requires "A valid individual license ... to operate a GMRS station". Eligibility is narrow in a useful way: only an individual at least 18 years old who meets 95.305, and no representative of a foreign government. There is no examination. The FCC's fee schedule lists a $35 application fee for General Mobile Radio Service (fee code ZA) with no regulatory fee, and the licence term is ten years (95.1705(e)), renewable between 90 days before expiry and the expiry date itself.

Who may operate under one licence is broader than the licensee. 95.1705(c)(2) permits the licensee to allow immediate family members to operate the stations — and the definition of immediate family is expansive, covering spouse, children, grandchildren, stepchildren, parents, grandparents, stepparents, siblings, aunts, uncles, nieces, nephews and in-laws. 95.1705(c)(3) permits anyone to operate for an emergency message. 95.1705(d) requires the licensee to decide specifically which individuals may operate, and 95.1705(f) permits cooperative use under a written agreement kept with the station records.

### Channels, and who may transmit where

47 CFR 95.1763 allots 30 channels — 16 main and 14 interstitial — and the restrictions are not cosmetic:

- **462 MHz main (8):** 462.5500, .5750, .6000, .6250, .6500, .6750, .7000, .7250. Mobile, hand-held portable, repeater, base and fixed may transmit.
- **462 MHz interstitial (7):** 462.5625, .5875, .6125, .6375, .6625, .6875, .7125. Mobile, hand-held portable and base only.
- **467 MHz main (8):** 467.5500, .5750, .6000, .6250, .6500, .6750, .7000, .7250. Mobile, hand-held portable, control and fixed only — and "Mobile, hand-held portable and control stations may transmit on these channels only when communicating through a repeater station or making brief test transmissions". These are repeater output channels; a handheld cannot speak on them directly.
- **467 MHz interstitial (7):** 467.5625, .5875, .6125, .6375, .6625, .6875, .7125. Hand-held portable units only.

Power under 95.1767: on the 462/467 main channels, mobile, repeater and base stations may not exceed 50 W and fixed stations 15 W; on the 462 interstitial channels, ERP of mobile, hand-held and base stations must not exceed 5 W; on the 467 interstitial channels, hand-held portable ERP must not exceed 0.5 W.

### Station identification — the part that creates a record

47 CFR 95.1751: "Each GMRS station must be identified by transmission of its FCC-assigned call sign at the end of transmissions and at periodic intervals during transmissions". The call sign is transmitted "Following a single transmission or a series of transmissions; and After 15 minutes and at least once every 15 minutes thereafter during a series of transmissions lasting more than 15 minutes", in English voice or international Morse code with an audible tone. A repeater is exempt if it retransmits only communications from stations operating under the same individual licence and those stations identify themselves.

That clause is the privacy hinge of the whole family. **GMRS is the only licence-free-adjacent service here that requires you to broadcast a government-assigned identifier on a schedule.** FRS, PMR446 and CB require no identifier at all. A GMRS call sign is a public record: the FCC's Universal Licensing System publishes licence data including licensee name and call sign, and third parties mirror it — one such mirror advertised over 550,000 GMRS licences with weekly refresh as of late September 2026, and the FCC's own enforcement materials describe GMRS as shared by "more than 300,000 active GMRS licensees and millions of Family Radio Service users". For an organiser running a protest, a clinic or a shelter, the difference between a licence-free FRS net and a GMRS net is the difference between an anonymous channel and a timestamped one.

### Permissible and prohibited uses

47 CFR 95.1731 permits "two-way plain language voice communications with other GMRS stations and with FRS units concerning personal or business activities", gives emergency communications absolute priority on every channel, permits limited one-way traffic (help calls, hazardous road warnings, brief test transmissions, traveler assistance), and permits hand-held portable units to send location data, location requests or a brief text message to another specific FRS or GMRS unit.

47 CFR 95.1733 prohibits, among eleven items:

- **Coded messages or messages with hidden meanings** — with the parenthetical "'10 codes' are permissible". Plain language is the rule; secrecy-by-jargon is not.
- **Messages which are both conveyed by a wireline control link and transmitted by a GMRS station** (paragraph (a)(8)), and the network-connection rule at 95.1749 that implements it.
- **Continuous or uninterrupted transmissions** (a)(10) and **messages for public address systems** (a)(11).
- Communications with any Amateur Radio Service station, any unauthorized station, or any foreign station (a)(9).
- Advertisements for goods or services, and advertisements for a political candidate (a)(5), (a)(6).

### Repeaters may not be internet-linked

The FCC's GMRS page states the position in plain terms: "GMRS stations cannot be interconnected with the public switched telephone network or any other network for the purpose of carrying GMRS communications ... Linking multiple repeaters to enable a repeater outside the communications range of the handheld or mobile device to retransmit messages violates sections 95.1733(a)(8) and 95.1749 of the Commission's rules". The FCC's reasoning is not merely enforcement: linking repeaters "increases the potential for interference" and "uses up a limited spectrum resource over much larger areas than intended".

This is a design constraint, not a bug. A GMRS repeater is a local, cooperative commons. The moment it becomes a network node, the service stops working for the people it was allocated to serve.

### Data capabilities, and their ceilings

47 CFR 95.1787 covers GMRS hand-held portable units that can transmit digital data: one second maximum per transmission; no more than one such transmission per thirty-second period (except an automatic response to an interrogation just received); a non-removable integral antenna; and "GMRS units must not be capable of transmitting digital data on the 467 MHz main channels".

## Part 3 — PMR446: the European equivalent, and its quirks

### The band and the licence exemption

PMR446 occupies 446.0–446.2 MHz and is licence-exempt across the EU and in the UK. Ofcom's licence-exempt devices page describes it as "a mobile, short-range, simplex, peer-to-peer voice and/or data communication system" providing "a basic but effective radio service for both business and non-business users", and points to its IR 2009 information sheet for the detail.

The licence exemption attaches to the *equipment*, not to the operator. Ofcom's IR 2009 is explicit: the 446.0–446.2 MHz bands "are not 'licence exempt bands', but bands in which equipment that meets certain technical requirements, e.g. UK IR2030, may be operated on a licence-exempt basis". UK IR2030 is built on ERC Decisions (98)25, (98)26 and (98)27 and ECC Decision (05)12. All equipment must meet the Radio Equipment Directive (Directive 2014/53/EU) minimum requirements, shown by a CE mark.

### Channels and modes

Ofcom's sheet gives the arithmetic precisely: analogue PMR446 equipment has **sixteen 12.5 kHz channels spaced equally between 446.0 and 446.2 MHz**; digital PMR446 equipment has **sixteen 12.5 kHz channels and/or thirty-two 6.25 kHz channels**. Because the 6.25 kHz channels overlay the 12.5 kHz ones, "operation nearby within one channel could cause harmful interference to another, e.g. transmissions within 6.25 kHz channels 1 & 2 could affect 12.5 kHz channel 1, and vice versa".

The history explains the layout. ERC Decision (98)25 (November 1998) allocated 446.000–446.100 MHz for analogue PMR446. ECC Decision (05)02 (October 2005) added 446.1–446.2 MHz for digital DMR and dPMR446 equipment. ECC Decision (15)05 (July 2015) extended analogue operation onto 446.1–446.2 MHz, doubling the analogue channel count from 8 to 16 with effect from January 2016; from January 2018 the digital count doubled onto 446.0–446.1 MHz.

### The five constraints that define the service

1. **0.5 W ERP maximum.** Low power is what makes the exemption workable.
2. **Integral antenna.** No connector, no external gain.
3. **Mobile only.** Ofcom: "Both Analogue and Digital PMR446 equipment must be used on a mobile basis only for it to meet the licence-exempt operation requirements within the UK. Please note that PMR446 equipment that is designed for base station use, or mobile equipment that is configured as a base station, e.g. as an Internet Gateway, is unlikely to meet the licence-exempt operation requirements." There is no PMR446 repeater and no base station.
4. **Unprotected.** The service is operated "on a non-interference and non-protected basis", and it is "a condition of licence-exempt operation that users of PMR446 equipment select a channel that does not cause interference problems for other users".
5. **Digital use is not harmonised.** Unlike analogue, "Digital PMR446 use is not harmonised throughout Europe", so digital equipment carries a bracketed exclamation mark next to the CE mark listing the countries where it may be used licence-free.

Two further UK specifics: digital PMR446 has "an automatic transmission timeout of 180 seconds", and Ofcom closed the 446.1–446.2 MHz band to new licence applications in August 2004, so existing licensed users still share that band with digital PMR446 users.

**FRS equipment is not a substitute.** Ofcom's sheet is unambiguous: "American Family Radio Service (FRS) equipment cannot be used within the UK on a licence-exempt basis", and its use there "is likely to cause harmful interference to frequencies used by the Home Office". Importing American FRS handhelds for European field work is a common and avoidable mistake.

Range is the practical limit. Ofcom and the ecosystem describe a few hundred metres in a city to a few kilometres in open country, with the best reported long-distance PMR446 reception — 333 miles / 536 km, from Blyth in the UK to Almere in the Netherlands — attributed to enhanced propagation rather than line-of-sight signal. That figure is community-reported rather than a regulatory measurement, and should be treated as an anecdote about ionospheric conditions, not a planning figure.

## Part 4 — Citizens Band: the long-distance service nobody encrypts

### The US rules

47 CFR 95.903 defines the CB Radio Service as "a mobile and fixed two-way voice communication service for facilitating personal, business or voluntary public service activities, including communications to provide assistance to highway travelers", and a CBRS station as "Any transmitter, with or without an incorporated antenna or receiver, which is certified by the FCC to be operated in the CBRS".

47 CFR 95.963 allots 40 channels, 26.965 to 27.405 MHz, on a shared basis. 47 CFR 95.967 sets the power: "the mean carrier power must not exceed 4 Watts" for AM or FM voice, and "the peak envelope power must not exceed 12 Watts" for SSB.

The operational rules are unusually specific and worth planning around. 95.931 permits two-way plain language voice; reserves **channel 9 exclusively** for emergency communications and traveler assistance ("It must not be used for any other purpose"); and permits one-way transmissions only for calls for help, hazardous road-condition warnings, brief radio checks, and voice paging. 95.933 prohibits one-way communications beyond those, advertising or soliciting the sale of goods or services, advertising a political candidate, communicating with stations in other countries "except General Radio Service stations in Canada", transmitting material for broadcast, and transmitting music, whistling or sound effects.

Two more rules that shape real deployments. 95.927 "quiet hours": if a CBRS station causes harmful interference to broadcast or communications services received by the public and it cannot be eliminated by technical means, the FCC may impose limits on the hours of operation by written notice. And 95.941 caps the antenna: "not higher than 18.3 meters (60 feet) above the ground, or 6.1 meters (20 feet) higher than the highest point of the building or tree on which it is mounted, whichever is higher", while also having to satisfy the Part 17 antenna-registration rules.

Equipment is constrained as well. 95.939 prohibits external radio frequency power amplifiers in the CBRS and creates a presumption: the FCC "will presume that the operator of a CBRS station has used an external radio frequency power amplifier in violation of this section if it is in the operator's possession or on the operator's premises and there is other evidence that the CBRS station has been operated with more transmitting power than allowed by § 95.967". 95.991 makes it a marketing offence to sell an amplifier or an external frequency-determining device that extends a CBRS transmitter beyond its permitted frequencies. And 95.905 is the quiet trap: a person's authority to operate a CBRS station without an individual licence "is voided if that person violates any of the operating rules in this subpart".

### The UK and the EU

CB has been exempt from a Wireless Telegraphy Act licence in the UK since 8 December 2006, provided the equipment is operated within the technical parameters in the regulations. The UK operates two 40-channel sets: UK-only channels 27.60125–27.99125 MHz (FM) and the CEPT channels 26.965–27.405 MHz, with AM/DSB/SSB on the CEPT set. Power limits are 4 W for FM and AM and 12 W PEP for SSB, per Ofcom's IR 2027 and ETSI EN 300 433 V2.1.0, which specifies "the band 26,960 MHz to 27,410 MHz with a channel spacing of 10 kHz" and operation "in accordance with ECC Decision (11)03 on the harmonised use of frequencies for Citizens' Band (CB) radio equipment". The historic design reason for the separate UK band was to stop US-specification sets from being usable unmodified across the Channel; SSB and AM in the UK followed later, and type-approved UK/EU sets now cover both channel sets.

### Why CB is the odd one out

Every service in this note is line-of-sight UHF or VHF. **CB at 27 MHz is a HF band.** It skips. That single fact makes it the only genuinely long-range licence-free voice option, and it is why CB remains the voice service of the open road, the convoy and the rural valley — and why it appears in every practical resilience kit even when the rest of the plan is LoRa and mesh.

Its privacy profile is the worst of the group. The channel is public, unencrypted, and — for a service with no licence — populated by people who are not required to identify themselves, which is exactly what makes it attractive to people you would rather not hear.

## Part 5 — the ceiling: what these rules say about privacy

### Voice encryption cannot be certified in the US shared-channel services

47 CFR 95.381 is the hinge of the entire family: "A grant of equipment certification will not be issued for any transmitter type that incorporates one or more voice scrambling or other obscuring features for any of the Personal Radio Services that provide for voice (telephony) communications on shared channels (see § 95.359), if the application for such grant is filed on or after December 27, 2017."

FRS, GMRS and CBRS all provide voice on shared channels. So the FCC will not certify a radio for them that scrambles voice. This is a certification-level ban, not a technical impossibility: the hardware exists, the rules keep it out of authorised equipment, and 95.337 makes the corollary stick — "No person shall modify any Personal Radio Service transmitter in a way that changes or affects the technical functioning of that transmitter such that operation of the modified transmitter results in a violation of the rules in this part. This includes any modification to provide for additional transmit frequencies, increased modulation level, a different form of modulation, or increased transmitter output power." Such a modification "voids the certified status of the modified transmitter and renders it unauthorized for use in the Personal Radio Services". 95.335 goes further and bans operating non-certified transmitters outright.

### Tones are not privacy

47 CFR 95.377 permits voice-emission services to transmit "audible or subaudible tones or other signals for the purpose of selective calling and/or receiver squelch activation", with audible tones (above 300 Hz) limited to 15 seconds at a time and subaudible tones (300 Hz or less) permitted continuously during a communication session. A CTCSS "privacy tone" is a squelch control, not a cipher: the carrier is still there, still receivable by anyone with a scanner, and the tone itself is one of a few dozen published codes. The same section adds that FRS transmitter types may transmit brief tones to signal the end of a transmission (95.577).

### The one service with an encryption option, and its catch

DMR as a standard does carry optional over-the-air encryption — the DMR Association manages an interoperable scheme with ARC4 (40-bit), DES (64-bit) and AES (128/256-bit) options — and DMR Tier I is the licence-free tier at 446 MHz with a 0.5 W cap, no repeaters, no telephone interconnection and integrated antennas. Commercial vendors document AES as an optional firmware-activated feature. Whether a given implementation may lawfully be operated licence-free on PMR446 is a separate question from whether the standard supports it, and the exemption itself is granted on an unprotected, non-interference basis: anyone may lawfully jam or interfere with your PMR446 traffic with no remedy. Treat PMR446 confidentiality as "no worse than unencrypted analogue, possibly better with vendor firmware" and never as a guarantee.

### The honest summary

| Service | Can you hide the content of a voice call? | Can you hide that you made it? |
|---|---|---|
| FRS | No | Yes (no identification rule) |
| GMRS | No | **No** (call sign every 15 min, public record) |
| PMR446 (analogue) | No | Yes |
| PMR446 (digital, optional vendor encryption) | Sometimes, implementation-dependent | Yes |
| CB | No | Yes |
| MURS (US comparator) | No — same 95.381 certification rule | Yes |

MURS is worth a line as the fifth US personal service: 47 CFR 95.2763 allots five VHF channels for shared use — 151.820, 151.880, 151.940, 154.570 and 154.600 MHz — 95.2767 caps transmitter output at 2 W, 95.2731 permits voice, data or image signals plus telecommand and telemetry, 95.2733 prohibits operation as repeater stations or signal boosters including store-and-forward packet operation, and 95.2707 forbids airborne use entirely.

## Part 6 — attack surface and risk

### Direction finding and location disclosure

A 2 W hand-held on 462 MHz is a beacon. It is a fixed-frequency, continuously identifiable emission with a known antenna pattern, and any receiver with a directional antenna and a map can locate it. The 27 MHz CB service is worse: HF skip means a transmission can be heard thousands of kilometres away, and direction finding at that scale is imprecise but localisation by the target's own last-known-position is trivial for anyone who knows the geography.

**The privacy asymmetry to plan around:** FRS, PMR446 and CB do not require you to broadcast an identifier. GMRS requires a call sign at the end of transmissions and at least every fifteen minutes during longer ones (95.1751), and that call sign resolves to a named licensee in a public federal database. If the traffic is politically sensitive, GMRS is the wrong tier of the same band.

### Passive listening is the default threat

Analogue FM voice on 462 or 446 MHz is trivially recorded with a cheap SDR receiver, and a recording needs no cooperation from anyone. The FCC's own framing of GMRS — shared by "more than 300,000 active GMRS licensees and millions of Family Radio Service users" on a handful of frequency pairs — is a description of a crowded, unencrypted commons. A group that talks about locations, casualties, patients or organisers on an FRS or CB channel is publishing to an unknown and unbounded audience, and there is no technical control that changes this.

### Jamming and denial of service

The cheapest denial-of-service in radio is a transmitter. On GMRS the FCC treats deliberate jamming as a distinct statutory wrong: 47 U.S.C. § 333 prohibits "willful or malicious interference", and the legislative history quoted in FCC enforcement material lists "intentional jamming, deliberate transmission on top of the transmissions of authorized users already using specific frequencies in order to obstruct their communications, repeated interruptions, and the use and transmission of whistles, tapes, records, or other types of noisemaking devices". A jammer on 462.7000 MHz disables a GMRS repeater's output and every handheld in its coverage simultaneously. Nothing in this family detects or resists it.

### The 467 MHz rule trap

The restriction in 95.1763(c) — handhelds may transmit on the 467 MHz main channels only through a repeater or in a brief test transmission — is the most commonly violated rule in the family, because the eight 467 MHz main frequencies are exactly the channels a "GMRS radio" displays as channel numbers. A handheld that keys up on 467.6750 on the street is transmitting on a repeater input it is not entitled to use, and that transmission is identifiable to the repeater operator, to the club and to the regulator.

### The unlicensed-transmitter problem

Both the supply chain and the second-hand market are full of radios that were never certified for the service the operator intends to use. The FCC's 2026 answer is regulatory: the Third Report and Order FCC 26-50 (ET Docket 21-232), adopted 22 July 2026 and published at 91 FR 57798, takes effect 13 October 2026, closes the "component part loophole" for logic-bearing hardware from Covered List entities, requires certification applicants to identify a US-based liable party, and requires online marketplaces to display the FCC ID of certified devices at the online point of sale — with different obligations depending on whether the marketplace has physical access to or takes title in the device. For a field team buying radios online, the practical consequence is positive and specific: **the FCC ID is now required to be shown at the point of sale, so verify it in the FCC's Equipment Authorization database and confirm the grant lists the service you intend to use** (Part 95 Subpart B for FRS, Subpart E for GMRS, Subpart D for CBRS).

### Enforcement is real, and recent

The most instructive recent document is FCC Enforcement Bureau DA 26-1192, dated 4 November 2026. The Bureau received complaints from a Southern California GMRS repeater club about interference on 462.700 and 462.675 MHz. On 27 July 2026, agents from the Los Angeles office traced it to handheld radios in a stationary vehicle in El Segundo, California, transmitting a roughly six-second siren on 467.675 and 467.7 MHz — the repeaters' input frequencies. The operator held an amateur licence (KG6UMF) and two **expired** GMRS licences (WPQM265, expired 2005; WQHR501, expired 2012), plus trusteeship of an active amateur club licence (KG6OPA); none of which permitted GMRS operation. The letter is a Notice of Unauthorized Operation and Notification of Harmful Interference, citing 47 U.S.C. § 301 and § 333 and 47 CFR 95.1705, and warns of "substantial monetary fines, in rem arrest action against the offending radio equipment, and criminal sanctions including imprisonment".

The lesson is not that sirens are illegal. It is that **an amateur licence is not a GMRS licence, an expired licence is not a licence, and being a trustee of a club licence does not extend to GMRS frequencies** — and that an unencrypted service identifies its users to whoever is listening, because that is how the Bureau found this one. Separately, the Commission's Enforcement Bureau issued a Georgia GMRS licensee a Notice of Violation for improperly linking multiple GMRS repeaters over the internet, the conduct the FCC's own GMRS page describes as violating 95.1733(a)(8) and 95.1749.

### Legal exposure outside the licensing question

In several jurisdictions, possession or use of radio equipment requires a permit, and the rules of the licensing authority are not the only rules that apply. Where a service is legal but the traffic is sensitive, the exposure moves from the spectrum regulator to the local police, and the identification rules become evidence. This note is not legal advice; the regulatory facts above are the US, EU and UK positions read on 2026-11-18, and local rules vary widely.

## Trade-offs

| Decision | Gain | Cost |
|---|---|---|
| FRS over GMRS in the US | No licence, no fee, no call sign, no identity record; legal for business, minors and groups | 2 W ceiling, no repeaters, no internet linking, no encryption, 22 shared channels |
| GMRS over FRS | 50 W mobile and base, permitted repeaters, 30 channels, licensed data messaging | $35 and a 10-year licence, FCC call sign every 15 minutes, a public licensee record, same no-encryption ceiling |
| PMR446 over FRS/GMRS in Europe | Licence-free with no operator filing at all, harmonised analogue band across the EU, DMR digital option | 0.5 W, mobile only, no repeaters or gateways, unprotected basis, digital use not harmonised EU-wide |
| CB over UHF licence-free | 27 MHz skip — the only long-range licence-free voice; 40 channels; international CB interoperability with Canada | 4 W AM/FM, 12 W SSB, no encryption, a very public channel, quiet-hours and antenna-height constraints |
| Analogue FM over DMR | Any cheap receiver works; no licence or vendor dependency for interop | Wideband audio, trivially recorded, no per-message authentication |
| DMR over analogue FM | Clear audio at the edge of coverage, per-message integrity, optional AES | Vendor dependency for configuration and optional encryption, digital licence exemptions not harmonised across Europe, interop failures with analogue users |
| Licence-free tier over licensed Part 90 or amateur | No exam, no fee, no record, deploy in minutes | No protection, no confidentiality, shared commons, no legal standing as emergency infrastructure, no path to an encrypted channel |
| Using radio for anything sensitive | Works when nothing else does; no ISP, no account, no tower | No confidentiality whatsoever in the US; in Europe only optional vendor encryption; identity exposure depends on tier |

## Evidence at a glance

| Item | Source | Date read | What it supports |
|---|---|---|---|
| 47 CFR 95.503 — FRS definition (short-distance, hand-held, group, business) | eCFR Part 95 Subpart B | 2026-11-18 | What FRS is for |
| 47 CFR 95.531 / 95.533 — permissible and prohibited FRS uses | eCFR | 2026-11-18 | One-way traffic limit; data, GMRS interop, emergency, traveler assistance |
| 47 CFR 95.563 — 22 FRS channels, 12.5 kHz, shared with GMRS | eCFR | 2026-11-18 | The channel plan and the sharing fact |
| 47 CFR 95.567 — FRS ERP 0.5 W (ch. 8–14) / 2.0 W (ch. 1–7, 15–22) | eCFR | 2026-11-18 | The range ceiling and why channel choice matters |
| 47 CFR 95.587 — data ≤1 s, ≤ once per 30 s, integral antenna, no store-and-forward | eCFR | 2026-11-18 | Why FRS is not a mesh or tracking platform |
| 47 CFR 95.591 / 95.1791 — FRS/GMRS combination radios banned from 2019-09-30 | eCFR | 2026-11-18 | The dual-service trap in second-hand radios |
| FCC FRS page — licensed by rule, any age, business use allowed, 0.5-mile range on ch. 8–14 | fcc.gov Mobility Division | 2026-11-18 | Licensing position and range guidance (page updated 2022-09-27) |
| 47 CFR 95.1705 — individual licence required, 18+, family and emergency operation, 10-year term, written cooperative-use agreement | eCFR Part 95 Subpart E | 2026-11-18 | Who may operate a GMRS net and on what paper |
| FCC fee schedule — GMRS (ZA) $35 application fee, no regulatory fee | fcc.gov Personal Service and Amateur Application Fees | 2026-11-18 | The cost of a GMRS licence (page updated 2025-05-23) |
| 47 CFR 95.1763 — 30 GMRS channels; 467 MHz main is repeater-output only for handhelds | eCFR | 2026-11-18 | The channel-by-channel transmit rights |
| 47 CFR 95.1767 — 50 W main / 15 W fixed / 5 W ERP 462 interstitial / 0.5 W ERP 467 interstitial | eCFR | 2026-11-18 | Power ceilings per class and channel |
| 47 CFR 95.1751 — call sign at end of transmission and at least every 15 minutes; repeater exception | eCFR | 2026-11-18 | The identity requirement that makes GMRS different |
| 47 CFR 95.1731 / 95.1733 — permissible and prohibited GMRS uses; coded messages, wireline-plus-RF, continuous TX, public address | eCFR | 2026-11-18 | Plain-language rule and the network-connection prohibition |
| FCC GMRS page — repeater internet-linking violates 95.1733(a)(8) and 95.1749; range 1–25 miles | fcc.gov | 2026-11-18 | The "no network links" design rule (page updated 2024-08-14) |
| 47 CFR 95.1787 — GMRS handheld data limits; no data on 467 MHz main channels | eCFR | 2026-11-18 | The data boundary for GMRS |
| 47 CFR 95.963 — 40 CBRS channels, 26.965–27.405 MHz | eCFR Part 95 Subpart D | 2026-11-18 | The CB channel plan |
| 47 CFR 95.967 — 4 W carrier AM/FM, 12 W PEP SSB | eCFR | 2026-11-18 | CB power ceilings |
| 47 CFR 95.931 — CBRS permissible uses; channel 9 emergency/traveler assistance only | eCFR | 2026-11-18 | The channel 9 convention as law |
| 47 CFR 95.933 — CBRS prohibited uses, including contact with foreign stations except Canada | eCFR | 2026-11-18 | CB's cross-border limits |
| 47 CFR 95.927 / 95.941 — quiet hours; 60 ft / 20 ft antenna-height limit | eCFR | 2026-11-18 | Siting constraints for CB installations |
| 47 CFR 95.939 / 95.991 — external amplifiers prohibited, possession presumption; marketing ban | eCFR | 2026-11-18 | The amplifier problem and its evidentiary presumption |
| 47 CFR 95.905 — authority to operate CBRS without a licence is void on violation | eCFR | 2026-11-18 | Why a CB mistake can end lawful operation |
| 47 CFR 95.381 — no certification of voice scrambling for shared-channel voice services | eCFR Part 95 Subpart A | 2026-11-18 | The encryption ceiling for FRS, GMRS, CBRS, MURS |
| 47 CFR 95.337 / 95.335 — modification voids certification; non-certified transmitters prohibited | eCFR | 2026-11-18 | Why "adding a scrambler" is not a fix |
| 47 CFR 95.377 / 95.577 — tones and signals; subaudible squelch, end-of-transmission tones | eCFR | 2026-11-18 | Why a privacy tone is not privacy |
| 47 CFR 95.359 — all Personal Radio Service channels are shared, no exclusive assignment | eCFR | 2026-11-18 | The commons model and the scope of 95.381 |
| 47 CFR 95.333 — general prohibited uses (obscenity, false communication, common carrier, interference) | Cornell LII | 2026-11-18 | Baseline conduct rules across Part 95 |
| FCC DA 26-1192 (2026-11-04) — GMRS interference traced to handhelds; expired and amateur licences cited | docs.fcc.gov | 2026-11-18 | Live enforcement risk and the identity exposure that enables it |
| FCC enforcement monitor (Aug 2026) — Georgia GMRS NOV for internet-linked repeaters | Pillsbury/CommLawCenter | 2026-11-18 | Enforcement of the no-linking rule (secondary) |
| FCC Third Report and Order FCC 26-50, 91 FR 57798, effective 2026-10-13 | federalregister.gov | 2026-11-18 | FCC ID display at online point of sale; US liable party; component-part restrictions |
| Ofcom licence-exempt devices page — PMR446 defined; CB exempt since 2006-12-08 | ofcom.org.uk | 2026-11-18 | UK licence positions for PMR446 and CB |
| Ofcom IR 2009 — 16 analogue × 12.5 kHz, 32 digital × 6.25 kHz, 0.5 W ERP, mobile-only, integral antenna, UK IR2030 basis, digital not harmonised, 180 s digital timeout, FRS illegal licence-free in the UK | ofcom.org.uk | 2026-11-18 | Every PMR446 constraint and the FRS-import trap |
| ERC Decisions (98)25–27, ECC Decision (05)12 and (15)05 | CEPT/ECO docdb; Wikipedia band-plan history | 2026-11-18 | The PMR446 band history and the 8→16 analogue doubling (Wikipedia used as secondary) |
| ETSI EN 300 433 V2.1.0 — CB 26.960–27.410 MHz, 10 kHz spacing, 4 W carrier / 12 W PEP, ECC Decision (11)03 | etsi.org | 2026-11-18 | The European CB technical basis |
| Ofcom CB consultation — UK-only channels 27.60125–27.99125 MHz plus CEPT 26.965–27.405; IR 2027 conditions | ofcom.org.uk | 2026-11-18 | The two-band UK CB plan and its type-approval condition |
| DMR Association / vendor docs — Tier I is the licence-free 0.5 W PMR446 tier; optional ARC4 / DES / AES over-the-air encryption | dmrassociation.org; Hytera EU | 2026-11-18 | The one encryption option in the family and its limits (vendor secondary) |
| 47 CFR 95.2763 / 95.2767 / 95.2731 / 95.2733 / 95.2707 — MURS five VHF channels, 2 W, no repeaters or store-and-forward, no airborne use | eCFR Part 95 Subpart J | 2026-11-18 | The fifth US personal service, for completeness |

## Primary sources

- [47 CFR Part 95 (Personal Radio Services), eCFR](https://www.ecfr.gov/current/title-47/chapter-I/subchapter-D/part-95)
- [47 CFR Part 95 Subpart B (FRS), eCFR](https://www.ecfr.gov/current/title-47/chapter-I/subchapter-D/part-95/subpart-B)
- [47 CFR Part 95 Subpart D (CB), eCFR](https://www.ecfr.gov/current/title-47/chapter-I/subchapter-D/part-95/subpart-D)
