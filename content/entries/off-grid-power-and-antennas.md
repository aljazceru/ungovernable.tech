---
title: "Off-Grid Power and Antennas"
slug: off-grid-power-and-antennas
type: guide
pillars: ["mesh"]
description: "Keeping a Meshtastic, OpenMANET, Reticulum or AREDN node powered, and how antenna choice makes the link or makes the radio illegal and findable."
dek: "How a Meshtastic node, an OpenMANET radio, a Reticulum host, or an AREDN dish actually stays up, and how the antenna either makes the link or makes the radio illegal and findable. Not legal advice. Not a tower-grounding design."
level: intermediate
updated: 2026-11-08
created: 2026-11-08
origin: vault
source: "05-Off-Grid-Networks/Off-Grid Power and Antennas.md"
aliases: ["off-grid-power-and-antennas", "Power, antennas and field kit", "Off-grid power budget"]
tags: ["off-grid", "meshtastic", "openmanet", "deep-dive", "threat-model"]
related: ["lora-mesh-field-guide", "meshtastic", "openmanet", "reticulum-in-practice", "energy-independence"]
---

[LoRa Mesh Field Guide](/guides/lora-mesh-field-guide/) is the note for channel keys and position leaks. [OpenMANET](/kb/openmanet/) is the note for HaLow and batman-adv. This note is the one for the battery, the panel, the feedline, and the mast. A radio that is correct and dark is not a network.

This is not an AREDN deep-dive, not a license-free voice-radio guide, and not a lightning-protection design. AREDN is cited here only for power, Fresnel, and antenna practice.

## Summary

| Choice | What you actually get | What you do not get |
|--------|----------------------|---------------------|
| A coin cell or a small LiPo on an nRF52840 LoRa node | A radio whose chip is specified in milliamps, and whose module vendor quotes microamps of sleep. Days are plausible if you measure them. | A number you can copy. Meshtastic's own solar post says one current reading is not a budget. |
| The same node as `ROUTER` or `REPEATER`, screen on, GPS on, Wi-Fi on | Coverage, and a drain that tracks how often it transmits. | The sleep current on the module brochure. |
| A Raspberry Pi plus a HaLow radio on the documented WaveShare UPS HAT (D) | 5 V out of a 21700 Li-ion cell the wiki rates at 3.6 V and 5000 mAh standard. Nameplate energy at that voltage is 18 Wh before boost loss. | A LiFePO4 pack, or a multi-day site. The official Pi 4 supply is 15 W. Eighteen watt-hours is not a runtime. |
| An AREDN dish on passive PoE | One cable for power and data. The worked example in the PoE guide is 6 W, about 500 mA at 12 V or 250 mA at 24 V, if the radio's sheet matches that example. | 802.3af. A standards PoE switch does not power these radios. A wrong passive voltage can. |
| A higher antenna | A clearer Fresnel zone, which is what actually makes a microwave link. | Privacy. The same height that clears the trees clears the horizon for a direction finder. Gain above 6 dBi can push a US Part 15 radio over 47 CFR 15.247 unless conducted power is cut. |

## Four power classes

Do not size a panel for one of these and hang it on another.

| Class | What draws the power | Order of magnitude, from a cited source, not from this library's meter | What to budget |
|-------|----------------------|---------------------------------------------------------------------|----------------|
| LoRa microcontroller | nRF52840 plus SX1262. RAK4630 overview: supply 2.0–3.6 V, sleep 4.23 µA, LoRa PA boost 22 dBm. Semtech's SX1262 page states both 4.2 mA and 4.6 mA of receive current. Those are chip and module claims. | Milliwatts to a few hundred milliwatts once the node is actually meshing. The Meshtastic solar post's worked example is 241.4 mW, about 5.8 Wh/day. That is a method example, not a universal node. | A small Li-ion or LiPo, and a panel only after you measure the role you will deploy. |
| LoRa modem plus a host | [Reticulum](/kb/reticulum/) on a phone or a Pi, with an RNode as the modem. Manual 1.5.5: the stack runs in Python; `pip install rns` is the install path. The host is the load. | The host's battery, not the SX1262's. | Keep the host's radio and screen honest. A solar RNode with a dead phone is a modem. |
| HaLow IP node | Pi plus a Morse Micro radio. OpenMANET's parts list specifies the WaveShare UPS HAT (D), 21700 cells. Venice Wi-Fi cards that do 802.11s are listed at 4–8 W average and 9 W maximum. That is the Wi-Fi card, not the whole board. | Watts. The Pi 4's recommended supply is the official 15 W USB-C supply. | Hours on the documented UPS, unless you measure a lighter image. A camera, a GPS dongle, or an access point is extra. |
| Microwave dish | AREDN-supported outdoor radios. PoE guide example: MikroTik LHG-5nD and Ubiquiti PowerBeam-M5-400, 6 W, 11–30 V and 11–28 V passive PoE. | About 6 W in that example. Real sheets vary. The guide's point is to read the sheet. | 12 V or 24 V inside the sheet's window. Passive injector, correct pins. Not a 5 V Pi supply. |

[HF Data Modes](/kb/hf-data-modes/) is a fifth class this note does not size. A HF transmitter is watts to much more, and in many places encryption on that band is restricted. [Satellite IoT](/kb/satellite-iot/) is the path when neither the hill nor the battery is available, and it has its own exposure.

## Measure, then buy the panel

The Meshtastic post of 21 September 2026 is the right method, and it is not LoRa-specific.

Power is watts. Their example: 5 V × 50 mA = 250 mW. Energy is watt-hours. 250 mW for 24 hours is 6 Wh. A handheld multimeter's instantaneous milliamp reading is not that number. Some meters round a small current to zero. Use a meter or supply that totals watt-hours or amp-hours. Run at least an hour. Two to six hours is what they call a more useful average if the traffic looks like the deployment.

Match the test to the role, region, modem preset, and power settings the node will use. A solar router has to be measured while it relays. Their bench is three nodes: a sender, the router under test, and a receiver that can hear only the router. Do not run that test on a populated mesh. Other nodes can rebroadcast even on a different channel name or key. Put the test on a frequency slot locals are not using. If Frequency Slot is 0, the primary channel name helps pick the slot. Their suggested test name is `TEST`.

Their arithmetic, reproduced here and checked: 5.1 V × 142 mAh = 724.2 mWh over three hours, 724.2 / 3 = 241.4 mW, times 24 hours is 5.79 Wh, which they round to about 5.8 Wh/day. Size the panel and the battery from your own total, plus weather and conversion loss. They do not publish a peak-sun-hour table. Do not invent one.

Firmware levers that change the number, from the 2.8 device and power pages:

| Setting | What it does to energy | The catch |
|---------|------------------------|-----------|
| `power.is_power_saving` | Disables Bluetooth, serial, Wi-Fi, and the screen. The power page calls this out for solar. Default is false. | On ESP32, `ROUTER` turns this on and you cannot turn it off. Waking for a BLE update means changing the role first. |
| Role `CLIENT_MUTE` or `CLIENT_HIDDEN` | The role table marks both Lowest. Hidden broadcasts only as needed. | Mute does not forward. Hidden is absent from the nodes list. |
| Role `ROUTER` or `REPEATER` | The role table marks both High. They always rebroadcast once. | More airtime, more energy, more of a beacon. Repeater is not in the nodes list. The repeater role is deprecated as of firmware 2.7.11. |
| `TRACKER` or `SENSOR` with power saving | Sleeps between position or telemetry intervals. Screen off on those roles by default. | The LoRa radio does not stay in standby. It will not wake for other people's packets. |
| ESP32 light sleep | CPU suspended, LoRa on, BLE off, GPS on. Default light-sleep interval is five minutes. Minimum wake default is 10 seconds. | ESP32 only. No effect on nRF52 or RP2040. GPS left on is not free. |
| `lora.sx126x_rx_boosted_gain` | SX126x spends "a small amount of additional power" for more receive sensitivity. Default false. | The docs do not quantify the milliamps. |
| `lora.tx_power` | 0 to 30, default 0. Region must be set or the node does not transmit. | 0 is not "off". Transmit Enabled defaults to true. The legal cap is the region, then the antenna, not the slider's maximum. |
| Screen, Wi-Fi, GPS | ESP32 is the chipset the glossary calls higher power than nRF52, and it is the one with Wi-Fi. | A solar site does not need a screen. A position broadcast is a location leak. See [LoRa Mesh Field Guide](/guides/lora-mesh-field-guide/). |

nRF52840 boards are the solar class. The SenseCAP Solar Node page: nRF52840, SX1262, integrated 5 W panel, 2 dBi rod for 868–915 MHz, four 18650 slots. P1 Pro includes four 3350 mAh 18650s. That is 13.4 Ah of cells. The page does not state the cell voltage, so this note does not convert it to watt-hours. The same page claims up to 8–9 km in open areas. That is the device page's claim, not a path profile.

The WisMesh Repeater page: nRF52840, SX1262, IP67, custom solar, input 5 to 16 V DC, optional solar panel, optional 5.2 Ah battery. A 4-cell LiFePO4 pack near 12.8 V nominal, about 14.6 V at 4 × 3.65 V, sits inside that 5–16 V window as a supply voltage. The page does not say the internal charger is a LiFePO4 profile. Read the RAK sheet before you connect a pack.

## Chemistry

Texas Instruments SLUAAR1 (2023) is the comparison used here. It is a charger-design note, not a warranty.

| | Li-ion, TI table | LiFePO4, TI table |
|--|------------------|-------------------|
| Nominal voltage | 3.6 V/cell | 3.2 V/cell |
| Charge voltage | 3.9–4.2 V | 3.5–3.65 V |
| Energy density | 150–180 Wh/kg | 90–120 Wh/kg |
| Cycle life, their "typical" | 500 cycles | 2000 cycles |
| Charge temperature | 0 °C to 45 °C | 0 °C to 45 °C |
| Discharge temperature | −20 °C to 60 °C | −20 °C to 60 °C |
| Why people pick it | Density, one cell can be enough | Thermal stability, lower thermal-runaway risk, higher discharge current, full-charge tolerance |
| Why it fails in the field | Needs a protection circuit. Over-voltage and temperature matter. | Lower voltage. Flat voltage across most of the state of charge, so a voltmeter is a bad fuel gauge from about 10% to about 85%. |

The Meshtastic ADC calibration text assumes a full Li-ion cell at 4.2 V ±1%. That procedure is for that chemistry. Do not point it at a LiFePO4 cell and expect 4.2 V to mean full.

TI's own warning on the flat curve: charging LiFePO4 only to 80% state of charge, to save cycles, can throw away a large fraction of capacity if the charger voltage is even slightly off. Their summary is to charge LiFePO4 to 100% and still expect a longer cycle life than Li-ion. A pack datasheet can be tighter than TI's 3.65 V top. The datasheet wins.

The OpenMANET battery is not that chemistry. The Raspberry Pi parts page lists the WaveShare UPS HAT (D), 21700 version. The WaveShare wiki: 5 V output, 21700 rechargeable Li battery at 3.6 V, 5 V Type-C charger, 5000 mAh standard. At 3.6 V that nameplate is 18.0 Wh, before the boost converter. The wiki says output current is about 4 A when full and on charge, and that current falls as the cell voltage falls. A heavy load on a sagging cell causes unstable boost and repeated Pi restarts. The same page: Li-ion and LiPo can cause fire, injury, or property damage if misused. Switch the board off while assembling, or a short can damage it. A battery connected first may need a charge or the BOOT button before it outputs.

Do not put a 4.2 V Li-ion charger on a LiFePO4 cell. Do not put a "12 V LiFePO4" charger, which is a 4-cell pack charger, onto a 1S 21700 HAT. Do not feed 24 V passive PoE into a 5 V Pi. The failure is smoke or a dead radio, not a shorter runtime.

Cold: TI's charge window for both Li-ion and LiFePO4 starts at 0 °C. Discharge is allowed colder. A panel that still makes voltage on a frozen morning can be asking the charger to charge below that window. If the pack's sheet forbids it, the sheet is the rule.

## Worked budgets

These are arithmetic on cited figures. They are not measurements from a mast.

| Case | Cited inputs | Result |
|------|----------------|--------|
| Meshtastic solar-post example | 241.4 mW average | 5.79 Wh/day |
| SenseCAP panel, before weather and conversion loss | 5 W panel. Daily watt-hours equal 5 times local peak-sun hours times system efficiency. Peak-sun hours are a climate number this note does not supply. | A 5 W panel is in the right class for a measured few-watt-hour LoRa node. It is not in the right class for a Pi. |
| WaveShare UPS HAT (D) | 5000 mAh at 3.6 V | 18.0 Wh nameplate, before boost loss |
| Pi 4 supply rating | Official recommended supply, 15 W USB-C | 18 Wh / 15 W = 1.2 hours if the board actually drew the supply's rating. It may draw less. Measure. Do not plan a weekend on this HAT. |
| AREDN PoE example | 6 W | 500 mA at 12 V, 250 mA at 24 V. Matches the guide. |
| Gateworks HaLow cards, conducted, not EIRP | Up to +26 dBm (GW16167) and +28.5 dBm (GW16170, North America option) | 0.40 W and 0.71 W at the connector. Antenna gain is on top of that. |

A battery sized for one clear day dies on the second cloudy day. The Meshtastic post says to allow for weather and system losses and does not give the factor. Three days of measured load is a conservative field habit, not a number from these sources. State the assumption if you use it.

## Antennas and siting

Height and a clear path beat a bigger radio. Gain is a trade, not a free upgrade.

### Fresnel, from AREDN's spectrum page

Both ends need an unobstructed path, and the Fresnel zone has to be clear too. AREDN: blockage under 20% of the zone is little loss; blockage beyond 40% is significant and can make the path unusable. Their 10-mile examples:

| Band | First Fresnel radius at 10 miles | 60% no-blockage radius |
|------|----------------------------------|------------------------|
| 5 cm, about 5.8 GHz | 46 feet | about 28 feet |
| 9 cm, about 3.4 GHz | 62 feet | about 37 feet |
| 13 cm, about 2.4 GHz | 72 feet | about 43 feet |

The beginner's guide is blunter about trees: at these frequencies, line of sight is really line of sight, and the radios do not do trees well. heywhatsthat.com is the simple coverage tool they name. Omnidirectional antennas are discouraged for a home station. A dish is preferred. Higher gain means a narrower beam, in elevation as well as azimuth. Their short-haul examples are 16 dBi dishes they associate with about 10–12 miles. Long-haul examples run 23 dBi to 27 dBi. Those mile figures are the guide's, not a link budget from this library.

900 MHz is the foliage case. AREDN's 33 cm section: the longer wavelength can penetrate some foliage that blocks 2.4 and 5.8 GHz, the whole band is only 25 MHz and is shared, and the noise floor can be high. HaLow (802.11ah) on that band uses 1, 2, 4, or 8 MHz channels. At 1 MHz they count 23 channels. At 8 MHz they count three. [OpenMANET](/kb/openmanet/) and a US [Meshtastic](/kb/meshtastic/) node can both sit in 902–928 MHz. They interfere. They do not interoperate.

### The antenna has to be for that band

OpenMANET's Raspberry Pi page is explicit. The Pulse W1063 is listed for 902–928 MHz. The WA03 adapter's bundled 2.4/5/6 GHz antennas are not suitable for the 900 MHz MM8108. The Seeed path lists a 2 dBi SMA foldable for 868/915 MHz, and a U.FL to SMA pigtail. A 2.4 GHz whip on a 915 MHz radio is a dummy load with a connector.

Polarization has to match. A vertical node and a horizontal node are leaving most of the link on the table. This note does not have a measured mismatch loss. Do not invent 20 dB.

Coax loss rises with frequency and with length. AREDN dish nodes avoid the problem by putting the radio in the feed. A long thin jumper at 5.8 GHz can erase the gain you paid for. If the radio cannot sit at the antenna, use the shortest feed the connector allows, and treat the loss as part of the budget rather than as zero.

### Gain is power

47 CFR 15.247, read on eCFR on 2026-11-08, is the US Part 15 rule for 902–928 MHz, 2400–2483.5 MHz, and 5725–5850 MHz frequency-hopping and digitally modulated radios. It is not amateur radio. It is not a world rule.

For digital modulation in those bands, maximum peak conducted output is 1 watt (15.247(b)(3)). That 1 watt assumes antenna directional gain of 6 dBi or less (15.247(b)(4)). If the antenna's directional gain exceeds 6 dBi, conducted power must be reduced by the same number of dB, except for the point-to-point cases in paragraph (c). Those point-to-point reliefs are written for 2400–2483.5 MHz (1 dB conducted reduction per 3 dB of gain above 6 dBi) and for 5725–5850 MHz (no conducted reduction for exclusive fixed point-to-point). Paragraph (c)(1) as read here does not extend that relief to 902–928 MHz. A high-gain 915 MHz antenna on a Part 15 radio does not inherit the 5.8 GHz exception.

Worked US Part 15 case, 902–928 MHz, digital modulation, not point-to-point relief: a 9 dBi antenna is 3 dB over 6 dBi, so conducted power drops from 30 dBm (1 W) to 27 dBm, which is 0.50 W. The Meshtastic US region row says power limit 30 dBm. That row is the firmware table. It is not a permit to add antenna gain on top.

AREDN is a different law. The spectrum page: you are responsible for frequencies, channels, bandwidths, and power that comply with your country's amateur license. In the US they cite 97.313(a), minimum power to make the link, and 97.313(b), 1.5 kW PEP maximum. Legacy 802.11b spread-spectrum devices are limited to 10 W PEP under 97.313(j). Modern AREDN devices are 802.11n, not that spread-spectrum cap, and the hardware cannot approach 1.5 kW unless you add an amplifier. Do not add an amplifier to "use the headroom."

The beginner's guide: do not stand in front of a powered dish, and never look into the focus. They state 80–100 watts ERP at 5.8 GHz for those small dishes. A MikroTik Basebox 2 at 30 dBm into a 30 dBi dish is what they call 1 kW ERP. Arithmetic: 30 dBm + 30 dBi = 60 dBm = 1000 W relative to an isotropic antenna. ERP is relative to a dipole, not to isotropic, so their label and the isotropic sum are not the same unit. Either way the number is a reason to stay out of the beam, not a target.

Meshtastic region rows that matter for a power budget, from the 2.8 LoRa page. This is the firmware table, not a substitute for the regulation.

| Region code | Range (MHz) | Duty cycle in the table | Power limit in the table |
|-------------|-------------|-------------------------|--------------------------|
| `US` | 902.0–928.0 | 100% | 30 dBm |
| `EU_868` | 869.4–869.65 | 10% | 27 dBm |
| `EU_866` | 865.6–867.6 | 2.5 / 10 | 27 dBm |
| `EU_433` | 433.0–434.0 | 10% | 10 dBm |
| `JP` | 920.5–923.5 | 100% | 13 dBm |
| `ANZ` | 915.0–928.0 | 100% | 30 dBm |

`lora.override_duty_cycle` defaults to false. True makes the device ignore the hourly duty-cycle limit. The LoRa page says you might violate regulations. Leave it false. `lora.override_frequency` is marked for licensed operators and can leave the band. Out-of-band is not a field-kit setting.

OpenMANET radios use board configuration files for calibration and regulatory parameters. A card that can do +28.5 dBm is not a statement that your country allows +28.5 dBm, or that your antenna still fits under 15.247.

## A site you can leave

1. Pick the class before the panel. A 5 W SenseCAP-class panel is a LoRa budget. A Pi-class node needs a measured watt-hour total and usually a larger panel or a vehicle battery.
2. Set the region to the country you are in. An unset Meshtastic region does not transmit. A copied EU duty cycle in the US, or a US 30 dBm preset in Japan, is the wrong direction.
3. Measure watt-hours with the role, the preset, and the traffic the site will carry. Turn the screen off. Leave Wi-Fi off on a solar LoRa node. Leave GPS off unless that node is supposed to be found. Leave RX boosted gain off until a measured path needs it.
4. Match the charger to the cell. Li-ion full is about 4.2 V. LiFePO4 full is 3.5–3.65 V per cell in the TI note, and a pack sheet can be lower. The WaveShare HAT wants a 21700 Li cell and a 5 V Type-C charge, not a 12 V solar charger clamped onto the cell.
5. Put the antenna outside the box, on the right band, with the same polarization as the other end. A metal box, a foil-lined bag, or a 2.4 GHz whip on a 915 MHz radio is how a good site goes deaf.
6. Get the Fresnel clear before you add gain. Then check whether that gain forces a conducted-power cut. For a US Part 15 915 MHz radio, gain over 6 dBi means you turn the radio down, not up.
7. For an AREDN radio, passive PoE only, voltage inside that model's window. Pins in the guide: DC positive on 4–5, DC negative on 7–8, data on 1–2 and 3–6. An 802.3af switch will not send power to these radios. AREDN says that should not damage the device. A passive injector at the wrong voltage is the one that can.
8. Test on the ground, then climb. The Meshtastic tips page, cited from the field guide's sources, says to test before a hard-to-reach install. AREDN firmware has aiming tools. A dish's vertical beam is as narrow as its horizontal beam.
9. Weather. IP67, in the Meshtastic glossary, is IEC 60529: dust-tight, protected against temporary immersion. An open gasket is not IP67. A drip loop on the connector keeps water out of the radio. UV eats cheap coax jackets. The wiki's Li-ion warning is the other weather problem: a hot sealed box is a charger problem, not just a rain problem.
10. Lightning. A mast is a strike path. This note does not specify a ground, a bond, or a suppressor. A permanent tower is an installer problem. A zip tie is not a ground.
11. Carry a spare battery you have already charged, and a way to know it is empty. On LiFePO4 the middle of the curve will not tell you.

## Trade-offs

| You want | You pay |
|----------|---------|
| Days of unattended LoRa | An nRF node, no screen, no Wi-Fi, no GPS, a measured budget, and a role that is not relaying the whole town. Coverage shrinks. |
| A router on a hill | Energy, airtime, and a transmitter a direction finder can sit on. The height that clears 43 feet of Fresnel at 2.4 GHz over 10 miles is also a skyline. |
| IP, voice, or a camera | Watts. The documented OpenMANET battery is an 18 Wh nameplate Li-ion HAT, not a LiFePO4 bank. |
| A microwave link through trees | You mostly do not get it at 5.8 GHz. 900 MHz buys foliage and spends channel count, noise, and coexistence with every other 915 MHz user. |
| More gain | A narrower beam, harder aiming, and, under US Part 15, less conducted power once you pass 6 dBi. At 5.8 GHz fixed point-to-point the conducted cut is not required. The beam is still a hazard. |
| LiFePO4 for cycle life and abuse tolerance | More weight per watt-hour, a different charger, a useless voltmeter in the middle of the curve, and no charging below 0 °C on the TI window. |
| One cable up the mast | Passive PoE, and a voltage you checked. Convenience is how 24 V meets a 12 V-only radio. |

## Attack surface

| What fails or leaks | Why | What actually helps |
|---------------------|-----|---------------------|
| The node is dark by noon | Budget copied from a sleep-current brochure, or from a different role. GPS, screen, Wi-Fi, or relay load was not in the test. | Measure watt-hours on the configuration you will leave. |
| The Pi boot-loops | WaveShare: boost current falls with cell voltage; a heavy load then restarts the Pi. | A supply that still holds 5 V at the load you measured. The 15 W rating is a supply, not a promise that the HAT can deliver it for long. |
| Fire | WaveShare states Li-ion and LiPo can burn if mischarged or misused. A Li-ion charger on LiFePO4, or the reverse, is the field version. | The pack's charger profile. A BMS. Do not mix chemistries to "use the panel you have." |
| Frozen charge | TI charge window starts at 0 °C for both chemistries. | Stop charge below the sheet's minimum. Discharge being allowed at −20 °C is not permission to charge. |
| The link is deaf | Wrong-band antenna, polarization mismatch, radio inside a metal box, feedline loss, trees in the Fresnel zone. | Band, polarization, antenna outside, height, then gain. |
| The radio is illegal | Region preset from another country. Antenna gain added on top of a 30 dBm US Part 15 setting. Duty-cycle override in Europe. | Region of the place you are standing. Conducted power reduced when gain exceeds 6 dBi on a US 915 MHz Part 15 radio. Duty-cycle override left false. |
| You are found | A hilltop transmitter, a solar panel that is visible, a position broadcast, a router that retransmits everything. | Lower power, less airtime, no GPS on a site that does not need to be found. Height is still required for the microwave path. That tension does not resolve. |
| Neighbors are jammed, or you are | 902–928 MHz is shared. Meshtastic, HaLow, and other Part 15 users are one band. AREDN says the noise floor there can already be high. | Separate bands when you can. Do not park a high-duty HaLow channel on top of a LoRa channel you need. |
| The dish is a weapon at arm's length | AREDN: 80–100 W ERP class at 5.8 GHz, and their 1 kW figure for 30 dBm into 30 dBi. | Stay out of the beam while it is powered. Aim with the firmware tools, not by looking into the feed. |
| The site is robbed or wet | A panel and a battery on a fence are unattended. An open gland is not IP67. | Mechanical security you actually have. Close the gasket. Drip loop. This note does not make a lock. |
| Wrong PoE | 802.3af will not power the radio. Passive at the wrong voltage can destroy it. | The model's input window, and the pinout in the PoE guide. |
| Fuel gauge lies | LiFePO4 voltage is flat across most of the capacity. You will read "fine" until it is not. | Count watt-hours, or use a monitor chip. Do not trust a single voltage in the middle of the curve. |

Endpoint seizure of the node itself is [Device Seizure and Border Crossings](/guides/device-seizure-and-borders/) and [Street and Protest Surveillance](/guides/street-and-protest-surveillance/), not this note. A solar router you cannot physically hold is still a computer with keys if someone else can.

## Evidence at a glance

| Claim | Source | Date read or published | What it supports |
|-------|--------|------------------------|------------------|
| 5 V × 50 mA = 250 mW; 250 mW × 24 h = 6 Wh; example node 241.4 mW and about 5.8 Wh/day | [Meshtastic, Measure power use for a solar node](https://meshtastic.org/blog/measuring-solar-node-power-consumption/) | Post 2026-09-21; read 2026-11-08 | Measure energy, do not copy a milliamp snapshot. The 5.8 Wh figure is their example. |
| Power saving disables BLE, serial, Wi-Fi, and the screen. Defaults for sleep intervals. | [Power configuration, v2.8](https://meshtastic.org/docs/configuration/radio/power) | Read 2026-11-08 | Solar settings, and which sleeps are ESP32-only. |
| Role table: mute and hidden lowest; router and repeater high. Router forces power saving on ESP32. Tracker and sensor do not keep LoRa in standby. | [Device configuration, v2.8](https://meshtastic.org/docs/configuration/radio/device/) | Read 2026-11-08 | Role is a power setting. |
| US 902–928 MHz, 100% duty, 30 dBm in the firmware table. EU_868 10% and 27 dBm. JP 13 dBm. `tx_power` 0–30, default 0. Duty-cycle override can violate regulations. RX boosted gain costs "a small amount" of power. | [LoRa configuration, v2.8](https://meshtastic.org/docs/configuration/radio/lora/) | Read 2026-11-08 | Region before antenna. The table is not the statute. |
| SenseCAP: 5 W panel, 2 dBi rod, four 18650 slots, P1 Pro four 3350 mAh cells, nRF52840. | [SenseCAP Solar Node](https://meshtastic.org/docs/hardware/devices/seeed-studio/sensecap/solar-node) | Read 2026-11-08 | A real solar LoRa product's parts. Range claim is theirs. |
| WisMesh Repeater: 5–16 V DC, optional 5.2 Ah, IP67, nRF52840. | [WisMesh Repeater](https://meshtastic.org/docs/hardware/devices/rak-wireless/wismesh/repeater) | Read 2026-11-08 | External solar input window. |
| RAK4630: 2.0–3.6 V, 4.23 µA sleep, 22 dBm PA boost. | [RAK4630 overview](https://docs.rakwireless.com/product-categories/wisduo/rak4630-module/overview/) | Read 2026-11-08 | Module claims. Not a mesh-node measurement. |
| SX1262 page states 4.2 mA and 4.6 mA receive current. | [Semtech SX1262](https://www.semtech.com/products/wireless-rf/lora-connect/sx1262) | Read 2026-11-08 | Chip-page inconsistency. Use the datasheet PDF before a design. |
| WaveShare UPS HAT (D): 5 V out, 21700 Li 3.6 V, 5000 mAh, Type-C 5 V, sag causes Pi restarts, Li-ion fire warning. | [WaveShare wiki](https://www.waveshare.com/wiki/UPS_HAT_(D)) | Read 2026-11-08 | The documented OpenMANET battery is Li-ion, 18 Wh nameplate at 3.6 V. |
| OpenMANET parts: that HAT, 21700 cells, 2 dBi 868/915 MHz antenna, W1063 for 902–928, WA03's 2.4/5/6 GHz antennas are not for the MM8108. GW16167 up to +26 dBm. GW16170 up to +28.5 dBm, North America option. | [OpenMANET Raspberry Pi](https://openmanet.github.io/docs/hardware/raspberry-pi) and [hardware](https://openmanet.github.io/docs/hardware) | Read 2026-11-08 | HaLow field kit, and the wrong-antenna failure. |
| Venice 802.11s cards: 9 W max, 4–8 W average. | [OpenMANET Venice](https://openmanet.github.io/docs/hardware/venice) | Read 2026-11-08 | Card power, not whole-node power. |
| Pi 4 recommended supply is 15 W USB-C. | [Raspberry Pi 4 product page](https://www.raspberrypi.com/products/raspberry-pi-4-model-b/specifications/) | Read 2026-11-08 | Supply rating, not measured draw. |
| LiFePO4 3.2 V nominal, charge 3.5–3.65 V, 90–120 Wh/kg, charge 0–45 °C, 2000-cycle typical. | [TI SLUAAR1](https://www.ti.com/lit/pdf/sluaar1) | Note copyright 2023; read 2026-11-08 | Chemistry choice. Datasheet still wins. |
| Passive PoE, 6 W example, 500 mA at 12 V, 250 mA at 24 V, pins 4–5 and 7–8. 802.3af will not power these radios. | [AREDN PoE guide](https://docs.arednmesh.org/en/latest/arednHow-toGuides/poe.html) | Read 2026-11-08 | Do not mix injector types. |
| Fresnel radii at 10 miles. 900 MHz foliage. Part 97 minimum power, 1.5 kW PEP, 10 W PEP for 802.11b SS. | [AREDN spectrum](https://docs.arednmesh.org/en/latest/arednNetworkDesign/frequency_bands.html) | Read 2026-11-08 | Siting and the amateur-power cap. |
| Dishes preferred. 16 dBi short haul, 23–27 dBi long haul. 80–100 W ERP. 30 dBm into 30 dBi called 1 kW ERP. Trees fail the path. | [AREDN beginner's guide](https://docs.arednmesh.org/en/latest/arednHow-toGuides/beginner-guide.html) | Read 2026-11-08 | Aim, beam hazard, no omni-by-default. |
| 1 W conducted, 6 dBi assumption, point-to-point relief not written for 902–928 MHz. | [47 CFR 15.247](https://www.ecfr.gov/current/title-47/section-15.247) | eCFR read 2026-11-08 | Gain is power, in the US, for Part 15. |
| RNode is programmed from a Python install. Backbone can be directional Wi-Fi; area coverage can be LoRa RNodes. | [Reticulum manual 1.5.5, hardware](https://reticulum.network/manual/hardware.html) | Read 2026-11-08 | Host power dominates a Reticulum site. |
| IP67 is IEC 60529, dust-tight, temporary immersion. | [Meshtastic glossary](https://meshtastic.org/docs/terms) | Search hit 2026-11-08; definition used as the glossary states it | A rating is not a closed lid. |

## Primary sources

- Meshtastic docs, version labeled 2.8: [power](https://meshtastic.org/docs/configuration/radio/power), [device role](https://meshtastic.org/docs/configuration/radio/device/), [LoRa](https://meshtastic.org/docs/configuration/radio/lora/), [solar measurement post](https://meshtastic.org/blog/measuring-solar-node-power-consumption/) (2026-09-21), [SenseCAP Solar Node](https://meshtastic.org/docs/hardware/devices/seeed-studio/sensecap/solar-node), [WisMesh Repeater](https://meshtastic.org/docs/hardware/devices/rak-wireless/wismesh/repeater).
- [RAK4630 overview](https://docs.rakwireless.com/product-categories/wisduo/rak4630-module/overview/). [Semtech SX1262](https://www.semtech.com/products/wireless-rf/lora-connect/sx1262).
- [OpenMANET hardware](https://openmanet.github.io/docs/hardware), [Raspberry Pi parts](https://openmanet.github.io/docs/hardware/raspberry-pi), [Venice](https://openmanet.github.io/docs/hardware/venice). [WaveShare UPS HAT (D)](https://www.waveshare.com/wiki/UPS_HAT_(D)). [Raspberry Pi 4](https://www.raspberrypi.com/products/raspberry-pi-4-model-b/specifications/).
- [AREDN PoE](https://docs.arednmesh.org/en/latest/arednHow-toGuides/poe.html), [spectrum](https://docs.arednmesh.org/en/latest/arednNetworkDesign/frequency_bands.html), [beginner's guide](https://docs.arednmesh.org/en/latest/arednHow-toGuides/beginner-guide.html).
- [Reticulum manual 1.5.5, hardware](https://reticulum.network/manual/hardware.html).
- [Texas Instruments SLUAAR1](https://www.ti.com/lit/pdf/sluaar1). [47 CFR 15.247](https://www.ecfr.gov/current/title-47/section-15.247).
