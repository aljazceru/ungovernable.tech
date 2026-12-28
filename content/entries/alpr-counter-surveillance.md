---
title: "ALPR Counter-Surveillance: DeFlock and Flock-You"
slug: alpr-counter-surveillance
type: explainer
pillars: [endpoint]
readiness: usable
description: "How Automated License Plate Reader networks track movement without a phone, and how DeFlock and Flock-You map and passively detect them."
dek: "Roadside ALPR cameras turn every drive into a searchable movement log even if you leave your phone at home. DeFlock maps them in OpenStreetMap; Flock-You listens passively for their Wi-Fi and Bluetooth signatures."
updated: 2026-12-28
created: 2026-12-28
origin: original
related: [street-and-protest-surveillance, device-seizure-and-borders, phone-hardening, mobile-location-privacy]
aliases: ["DeFlock", "Flock-You", "ALPR mapping", "Flock Safety camera detection"]
tags: ["surveillance", "alpr", "counter-surveillance", "opsec", "openstreetmap", "esp32", "explainer"]
---

Phone-level operational security — leaving your handset at home, using a Faraday bag or running [GrapheneOS](/guides/grapheneos/) — does not stop physical movement tracking. Automated License Plate Reader (ALPR) networks operated by private vendors (most notably Flock Safety), homeowners associations, retail chains and police departments photograph passing vehicles, extract plates and vehicle characteristics (make, model, color, bumper stickers, roof racks), and feed them into searchable cloud databases shared across jurisdictions.

Two open-source community projects — **[DeFlock](https://deflock.org/)** and **[Flock-You](https://github.com/colonelpanichacks/flock-you)** — give individuals visibility into where these cameras sit and when they are nearby.

## DeFlock: crowdsourced ALPR mapping

[DeFlock](https://deflock.org/) ([FoggedLens/deflock](https://github.com/FoggedLens/deflock), MIT license) is an open-source web application and mapping effort built on top of **OpenStreetMap (OSM)** data.

- **How it works:** Contributors tag roadside ALPR cameras in OpenStreetMap with standardized surveillance tags, including camera operator/brand and facing direction. DeFlock queries and renders those nodes on an interactive map so anyone can inspect camera density along a route or neighborhood.
- **Why OSM matters:** Storing the underlying dataset in OpenStreetMap avoids locking the map into a single proprietary database and makes the data reusable in offline map viewers (see [Offline Maps and Knowledge Kit](/guides/offline-maps-and-knowledge-kit/)).
- **Strengths:** Gives a macro view of chokepoints (highway ramps, arterial intersections, retail entrances) before you travel, and creates a public, verifiable record of surveillance infrastructure growth.

## Flock-You: passive Wi-Fi and BLE detection

Not every camera is mapped yet, and mobile or trailer-mounted units move. [Flock-You](https://github.com/colonelpanichacks/flock-you) (MIT license) is an open-source passive detector that runs on commodity ESP32 hardware (standalone or paired over USB with a Flask web dashboard for GPS-tagged wardriving).

According to the project's documentation, the `main` branch uses a union signature set combining community field observations and signatures extracted from a Flock Safety camera firmware dump:

- **Passive 2.4 GHz Wi-Fi detection:** Monitors promiscuously for a 34-OUI prefix list (combining community-collected prefixes with firmware-extracted prefixes including Flock Safety's IEEE OUI and Qualcomm Atheros QCA9377 radio MACs), periodic channel-hopping probe requests, and SoftAP SSID patterns such as `Flock-XXXXXX`.
- **Passive BLE scanning:** Uses NimBLE in-firmware scanning to flag accessory advertisements associated with Flock battery packs and accessory GATT service UUIDs.
- **Strict passivity:** The detector listens to radio frames already broadcast in the open; it does not transmit, jam or interact with the camera.

## Limitations and honest caveats

Counter-surveillance tools inform threat modeling; they do not make a vehicle invisible.

- **Detection is not evasion:** Knowing a camera is at an intersection does not stop its optics from photographing your plate if you drive past it. Routing around mapped cameras can reduce exposure on routine trips, but dense urban deployments often leave few unmonitored arterials.
- **Regional scope:** Flock-You's documented signatures target Flock Safety deployments primarily in the United States and Canada; ALPR vendors in other regions use different hardware and radio profiles.
- **False positives and signature drift:** Generic chipset OUIs (such as Qualcomm Atheros Wi-Fi radios) appear in non-surveillance consumer devices, so passive radio alerts require visual or contextual confirmation. Conversely, vendor firmware updates or hardware revisions can change SSIDs, probe behavior or BLE UUIDs without notice.
- **Incomplete map coverage:** DeFlock only reflects what volunteers have surveyed and tagged in OpenStreetMap. An empty area on the map means "unmapped," not "no cameras."
- **Passive observation only:** Both projects are research and transparency tools. Tampering with cameras, jamming RF or obscuring license plates carries serious legal risk depending on jurisdiction.

For broader physical-world threat modeling, see [Street and Protest Surveillance](/guides/street-and-protest-surveillance/) and [Mobile Location Privacy](/kb/mobile-location-privacy/).

## Primary sources

- [DeFlock live map](https://deflock.org/) and [FoggedLens/deflock repository](https://github.com/FoggedLens/deflock)
- [colonelpanichacks/flock-you repository and signature documentation](https://github.com/colonelpanichacks/flock-you)
