---
title: "Offline Maps and Knowledge Kit"
slug: offline-maps-and-knowledge-kit
type: guide
pillars: ["mesh", "endpoint"]
description: "What to install and test while the network works so maps, navigation and reference material survive an outage: OsmAnd, Organic Maps and Kiwix."
dek: "What you install, download and test while the network still works so that navigation and reference survive the day it stops. Not legal advice. Sizes are the publisher's own listings on 2026-11-15, not measurements of your download."
level: beginner
updated: 2026-11-15
created: 2026-11-15
origin: vault
source: "05-Off-Grid-Networks/Offline Maps and Knowledge Kit.md"
aliases: ["offline-maps-and-knowledge-kit", "Offline maps and knowledge", "Field kit for offline navigation and reference"]
tags: ["off-grid", "networking", "offline", "guide", "threat-model"]
related: ["kiwix", "internet-shutdown-preparedness", "off-grid-networks"]
---

[LoRa Mesh Field Guide](/guides/lora-mesh-field-guide/) is the note for a mesh that leaks your position. [Off-Grid Power and Antennas](/guides/off-grid-power-and-antennas/) is the note for the battery and the mast. This one is for the two things that decide whether you can find a building, a road, or a fact when everything is dark: a map on the device and a reference library on the device. Both are downloads you have to make before the outage. Neither survives being described instead of installed.

This is not a routing-engine note, not a PQC migration note, and not a satellite-bandwidth note. [Satellite IoT](/kb/satellite-iot/) and [HF Data Modes](/kb/hf-data-modes/) are the paths that carry traffic instead of storing context.

## Summary

| Layer | What you get | What it costs you | What it does not do |
|-------|---------------|-------------------|---------------------|
| Vector maps on a phone (OsmAnd, Organic Maps) | Turn-by-turn routing, offline POI and address search, GPX track recording, contour lines and hillshade, offline Wikipedia articles in some builds | Storage (roughly 100 MB to a few GB per region), a download from the vendor's map server, and your attention once, while there is still bandwidth | It does not know that the road ahead was blocked last night, and it cannot tell a real GNSS fix from a spoofed one |
| ZIM archives (Kiwix) | Wikipedia and other reference material as a single searchable file, readable offline on any device, and shareable over a local HTTP server | Disk (13 GB for English Wikipedia mini, 119 GB for the full images version), and the discipline of choosing one variant | It does not update. A snapshot from 2026-10 cannot tell you about 2026-11 |
| A shared kit host | One machine on the local network serving maps, archives and a browser to everyone nearby | Power, a wired or Wi-Fi link that stays up, and the attention of whoever maintains it | It is a single point of failure, and it is visible to everyone on that link |
| The map data itself | OpenStreetMap, which is community-edited, so corrections are possible while the network is still up | Time to edit, and the ODbL obligations if you redistribute the result | It is a snapshot of what mappers knew, on a date, with the coverage gaps that date implies |

## The two apps

### Organic Maps — the simpler one

Open source under Apache 2.0, built by the people behind Maps.me, powered by OpenStreetMap, and explicit about what it does not do: no ads, no tracking, no data collection, no registration, no push notifications. The project reports **12M+ installs on 3 November 2026**, doubling its total in under a year. Its privacy claims are checked by two outside auditors rather than asserted: the app is listed as verified by the Exodus Privacy Project, and the iOS build is verified by TrackerControl.

The November 2026 build (`2026.11.11-39-android`, released 11 November) added the features that used to force you into a paid tier elsewhere: **3D terrain and ocean depths, contour lines in meters or feet, and elevation at any map point**. It also added import and display of KML/KMZ/GeoJSON areas, public transport route details, a redesigned speed display, a track-recording widget, GPS elevation above mean sea level, separate driving, cycling and walking options, and reversed routes with stops. The release notes state **OSM data as of November 10** for that build. The September build carried OSM data as of 28 September and Wikipedia data as of 21 September; the August build carried Wikipedia articles in 19 languages.

Distribution is wide, which matters when an app store is unreachable: App Store, Google Play, Huawei AppGallery, F-Droid, Accrescent, and Obtainium against the GitHub release assets. The November release publishes a SHA-256 for the web APK, and Obtainium checks published signatures automatically, so a direct-install path can still be verified.

The honest caveat is in the F-Droid listing: Organic Maps carries a **non-free-assets anti-feature** — the compiled binary data files, including the `.mwm` map files, are under a non-FOSS licence. The application code is open; the map payload is not the same kind of thing. Read the licence before you redistribute a build.

### OsmAnd — the deeper one

OsmAnd is where you go when the requirement is offline route planning with vehicle profiles, GPX tracks you can edit and re-import, OpenStreetMap editing from the field, contour and terrain overlays, Mapillary street-level layers, AIS vessel tracking, trip recording, and an astronomy plugin. It is GPL-3.0, and the artwork and design elements are CC-BY-NC-ND.

Its free tier is the part people get wrong. The Android purchases page states that the free app allows **7 map downloads**, where a download is one country or region map and **a map update counts as a download**. The world overview map, world altitude correction, map fonts and voice prompts are not counted. The free tier also gets **monthly map updates with a two-day delay**. Hourly live updates are not free. If your plan is one region plus monthly refreshes, one initial download plus six monthly updates exhausts the allowance in about six months. The escape hatch is documented: **contributors to OpenStreetMap with at least 30 edits over the last two months, who enable the OpenStreetMap editing plugin and log in with their OSM username, get free unlimited map downloads and live updates.**

Paid tiers, as published: OsmAnd+ or Maps+ at €69.99 / $69.99 as a one-time purchase, or €14.99 / $14.99 as a twelve-month subscription; OsmAnd Pro at €5.99 / $39.99 per year or €5.99 monthly. Pro is what carries **live updates**, the weather plugin, 3D relief, offline elevation correction, and the full OsmAnd Cloud. Maps+ adds unlimited downloads, contour lines and terrain, nautical depths, geo-positioned Wikipedia and offline Wikivoyage, and the astronomy plugin.

Two operational details from the documentation that change what you should test:

- **Vector maps are the offline-first format.** The download-maps page recommends starting with vector maps because they are what makes search, navigation and the context menu work without a connection. Raster tiles are for imagery.
- **Live updates are applied on top of the downloaded map, not instead of it.** The date shown for a map in the Local tab does not reflect live updates. The documentation also states the limits plainly: address changes are supported only via monthly updates, updated roads lack elevation detail and so distort gradient graphs, and deleted or altered route references can still appear incorrectly.

One privacy fact worth acting on: the F-Droid listing flags OsmAnd with a **tracking anti-feature** — "an unique installation ID is sent alongside map download requests" — and notes it **can be disabled in Settings**. Downloading a region map therefore tells the map server which region you asked about. If the region is where your group operates, that is an interest signal, and the setting is one toggle away.

### The version gap is itself information

The OpenStreetMap wiki entry for OsmAnd lists **version 5.4.0, dated 2026-07-31**, and still lists an Amazon Appstore install link. The purchases page states Amazon is no longer available, and F-Droid's `net.osmand.plus` listing carries **5.4.10, added 12 October 2026**. The wiki lags the shipping build, and the wiki's install list is stale. When a guide quotes a version, check which document it came from and when it was written.

## The reference library

Kiwix reads **ZIM archives**: compressed, indexed packages of web content that open in a browser-like reader with full-text search. The format is defined by the openZIM project, and **libzim** is the reference implementation — release 9.8.2 on 2026-08-13. The reader ships for Windows, macOS, Linux, Android, iOS and as a Progressive Web App, plus a server build and container images.

Wikipedia comes in three sizes, and the publisher's own definitions are the ones to use:

| Variant | Content | Space saved versus the full version | Listed size, English, from the live index on 2026-11-15 |
|---------|---------|------------------------------------|---------------------------------------------------|
| `mini` | Article introductions plus infoboxes | about 95% | 13 GB (`wikipedia_en_all_mini_2026-09.zim`) |
| `nopic` | Full articles, no images | about 75% | 49 GB (`wikipedia_en_all_nopic_2026-06.zim`) |
| `maxi` | The full default version | — | 119 GB (`wikipedia_en_all_maxi_2026-08.zim`) |

The published percentages reproduce from the sizes: 13 GB is 89% below 119 GB and 49 GB is 59% below it. The middle of the range is where most groups should sit. Two smaller cuts exist for the same reason: `wikipedia_en_top_maxi_2026-09.zim` at 6.5 GB and `wikipedia_en_100_2026-08.zim` at 318 MB.

**The medical reference the gap asked about is a topical ZIM, not a Wikipedia-wide file.** `wikipedia_en_medicine` is published in the same three variants: mini 166 MB, nopic 1.0 GB, maxi 1.7 GB (2026-10 builds). At 166 MB it is the single most useful thing in this note for a group that expects injuries, and it fits on a phone.

Other archives worth pulling, with the sizes the directory listed on 2026-11-15:

| Archive | Listed size | What it is for |
|---------|-------------|----------------|
| `wikipedia_en_medicine_mini_2026-10.zim` | 166 MB | Emergency medical reference, article intros and infoboxes |
| `wikipedia_en-simple_all_mini_2026-09.zim` | 506 MB | Simple English Wikipedia, short articles |
| `wikipedia_en_top_mini_2026-09.zim` | 283 MB | The most-visited articles, intros and infoboxes |
| `openstreetmap-wiki_en_all_nopic_2026-10.zim` | 509 MB | The OSM wiki: how to read the map data you are about to rely on |
| `zimgit-medicine_en_2024-08.zim` | 67 MB | A field-medicine site, scraped into an archive |
| `zimgit-water_en_2024-08.zim` | 20 MB | Water purification, same source family |
| `zimgit-knots_en_2024-08.zim` | 27 MB | Knots |
| `zimgit-food-preparation_en_2024-08.zim` | 93 MB | Food preparation |
| `zimgit-post-disaster_en_2024-05.zim` | 615 MB | Post-disaster reference |
| `maps_en_afghanistan_2026-06.zim` | 397 MB | An OSM region as a browsable offline map archive (see below) |
| `ifixit_en_all_2025-12.zim` | 3.3 GB | Repair guides for equipment you own |
| `gutenberg_en_all_2025-11.zim` | 206 GB | Public-domain books |

The `zimgit` family is worth understanding because it is a different pattern from Wikipedia: these are ordinary web pages packaged into archives by the openZIM **Zimit** scraper, which runs a Browsertrix crawl, produces WARC files, and converts them to ZIM. Zimit can package **any** site, which means a group's own documentation, checklists and contact lists can be made readable offline the same way. The `zimit` directory on the download server already holds such archives, including `wwwnc.cdc.gov_en_all_2024-11.zim` and `www.ready.gov_en_2024-12.zim`.

Every `.zim` on the server publishes a **`.sha256` sidecar** — verified present for the medicine, Wikipedia mini and Afghanistan map files. Check it before you copy an archive onto a shared drive; the cost is one command.

### Two things the reference library does not cover

**WikEM is not in the catalogue.** The Global Emergency Medicine Wiki describes itself as the world's largest and most popular emergency medicine open-access reference, with 72,035 pages and 571,138 recent edits, run by the OpenEM Foundation, a 501(c)(3) nonprofit, and it offers its own mobile applications. I searched every archive directory published on download.kiwix.org on 2026-11-15 — including `other`, `books`, `libretexts`, `zimit` and `mooc` — and there is no WikEM archive. If you want WikEM offline, that is a job for Zimit or its own app, not for a catalogue download. This is a real gap, not an oversight in the note.

**There are offline map archives too, and they are enormous.** The openZIM `maps2zim` project builds a ZIM from an OpenStreetMap subset, and the server publishes the results by region: `maps_en_afghanistan_2026-06.zim` at 397 MB, `maps_en_europe_2026-08.zim` at 25 GB, `maps_en_asia_2026-08.zim` at 20 GB, and `maps_en_all_2026-06.zim` at 72 GB — the whole planet at 186 times the size of one country. This is a useful fallback when a phone app cannot be installed on the device in your hand, and it is a poor choice for a phone: 397 MB for one country, on a device that already has to hold the map.

## Sizing a kit

Arithmetic on the publisher's listed sizes, done on 2026-11-15. It is arithmetic, not a measurement of your download.

| Kit | Contents | Per device | Five devices | Ten devices |
|-----|----------|-----------|-------------|-------------|
| A — lean | `wikipedia_en_medicine_mini` (166 MB) + `wikipedia_en-simple_all_mini` (506 MB) + a country map archive (397 MB for Afghanistan) | 1.04 GiB | 5.22 GiB | 10.44 GiB |
| B — leaner | `wikipedia_en_medicine_mini` (166 MB) + `wikipedia_en_top_mini` (283 MB) + a country map archive (397 MB) | 0.83 GiB | 4.13 GiB | 8.26 GiB |
| C — one shared host | `openstreetmap-wiki` nopic (509 MB) + `wikipedia_en_medicine_mini` (166 MB) + `wikipedia_en-simple_all_mini` (506 MB) + a country map archive (397 MB) | 1.54 GiB on one machine | — | — |

Kit C is the shape that scales: one machine serves the group over the local network and each phone carries only what it needs for navigation. It costs the group a machine, a link and an operator, and it inherits all three as failure modes.

The `zimgit` field pack is the cheapest useful addition: medicine 67 MB, water 20 MB, knots 27 MB and food preparation 93 MB total **207 MB**, and 822 MB if you add the 615 MB post-disaster archive. Note the dates on those: the newest `zimgit` builds in the listing are from **2024-05 and 2024-08**. They are old. A two-year-old first-aid page is still better than no page, but it is not current guidance, and the archive timestamp is visible in the filename.

## Serving to the group

**kiwix-serve** is the HTTP server that shares archives over a local network. It ships in the `kiwix-tools` package (release 3.8.2, 2026-03-02), and a version is bundled into Kiwix Reader for Windows, Linux, macOS, iOS and Android. The documented invocation is `kiwix-serve -p 80 /data/*.zim`. It runs on a Raspberry Pi Zero and on NAS appliances, and it is the backbone of Internet in a Box, Kolibri, RACHEL and IdeasCube — the Kiwix catalogue itself is served by `kiwix-serve`.

Three properties to plan around:

1. **It speaks HTTP without TLS.** The Kiwix Server documentation is explicit: `kiwix-serve` only speaks HTTP/1.1 without SSL and recommends a reverse proxy for any serious deployment. On a local network in a crisis, that is usually an acceptable trade; if the same host is also reachable from a wider network, it is not.
2. **The local network becomes observable.** Anyone on that link sees which archives you opened and when. A shared reference service is not a confidential channel, and it should not be treated as one.
3. **The host is a single point of failure.** If the machine dies, the library dies with it. Keep a copy of the archives on the machine and on at least one other medium.

The same logic applies to the maps: a shared kit host serving a local map is one more thing to keep powered.

## Attack surface

| What fails or leaks | Why | What actually helps |
|--------------------|-----|---------------------|
| The map says you are somewhere you are not | **GNSS spoofing** is the transmission of a false signal mimicking the authentic one; a receiver accepts it when it is stronger, and the position it computes is wrong. The FAA's guide states that spoofing effects can be instantaneous or delayed and **can persist after the spoofing has ended**. | A map cannot fix this. Treat an implausible position as a sensor fault, cross-check against landmarks, a compass, or the physical map. The FAA notes that receiver autonomous integrity monitoring (RAIM) **does not protect against spoofing** — it was never designed to. |
| The device shows no position at all | **Jamming** blocks acquisition of the authentic signal. The FAA records interference persistent in and near conflict zones, extending hundreds of miles beyond the front lines, and reports that the rate of loss of GNSS per 1,000 flights rose 65% in the first half of 2024 over 2023. | A paper map and a compass, kept in the kit, not just the app. A dead GPS is a survivable condition; an app that only exists on the phone is not. |
| A receiver keeps lying after the spoofing stopped | The FAA documents lingering effects: a receiver can continue to calculate incorrect position and timing after leaving the interference area, may appear to function normally while providing false information for hours, and may need a ground reset or a full factory reset. | Power-cycle or reset the receiver, and treat position data from before the reset as untrusted. On a shared device, reset it before you hand it to someone else. |
| The road ahead is not on the map | The map is a snapshot of OSM at the data date the app shipped — for the November Organic Maps build, 10 November 2026. Closures, blockades, checkpoints and new construction after that date are absent. | Keep a printed or hand-drawn local map, and carry the habit of updating OSM while you still have connectivity. In an emergency, a mapped POI that no longer exists is a minor problem; an unmapped one is how people get lost. |
| The map is right and the reference is wrong | A ZIM archive is a snapshot with a date in its filename. `zimgit-medicine_en_2024-08.zim` is a 2024 document; Wikipedia's medical cut is dated 2026-10. Neither updates. | Read the archive date before you rely on it, and refresh the archives on the same schedule you refresh the maps. |
| The map download itself is the leak | OsmAnd sends a unique installation ID with map download requests unless disabled in Settings. The region you request is also disclosed. | Disable the installation ID in OsmAnd settings, and use a network where the request itself is not logged against a name. |
| The app store is unreachable and the APK is stale | Stores are the usual install path and they fail when the network fails. | Install from F-Droid or Obtainium while you have bandwidth, and keep the installer file on a USB stick. The site's shutdown-preparedness guide makes the same point for messengers: distribute the installer before, not during. |
| A redistributed map breaks a licence | OpenStreetMap data is under the ODbL. Wikimedia content in ZIM archives is CC BY-SA. | Keep the attribution that ships with the archive and with the OSM data, and check the OSMF attribution guidelines before you publish a modified copy. |
| The shared host is compromised | `kiwix-serve` serves plain HTTP; anyone on the link can read what the group reads and can attempt to replace content on a writable share. | Serve read-only, keep the archives on read-only media where you can, and verify the `.sha256` sidecar of every archive you copy. |
| A backup is the only copy | A single USB stick is not a backup. | Two copies, on two media, one of them not in the same bag. This is the same discipline as the private-file-sync guide on the site. |

Endpoint seizure of the device holding all this is [Device Seizure and Border Crossings](/guides/device-seizure-and-borders/) and [Duress and Plausible Deniability](/kb/duress-and-plausible-deniability/), not this note. A kit that lists your group's rally points in a searchable app is a different problem from a kit you cannot unlock.

## Trade-offs

| You want | You pay |
|----------|---------|
| Full English Wikipedia on a phone | 119 GB, or a 13 GB compromise with intros only. The bigger the archive, the less likely it is to be on the device you actually carry. |
| Current medical guidance offline | A 166 MB topical archive dated 2026-10, plus the discipline of knowing it is a snapshot and refreshing it before the next one. |
| Turn-by-turn routing with vehicle profiles, GPX, and field OSM editing | OsmAnd, with its 7-download free limit, its paid tiers for contour lines and live updates, and its installation-ID telemetry unless you turn it off. |
| A map app with no account, no tracking and no paid tier | Organic Maps, which means the OSM data and Wikipedia cuts the project ships, at a monthly cadence, and a non-FOSS licence on the map payload. |
| One shared library for the whole group | A machine that stays powered, a link that stays up, plain HTTP on the wire, and one operator. |
| Coverage where OSM mappers have not looked | The gap is in the data, not the app. No offline map fixes an unmapped region. |
| Maps you can read without a phone | Storage, weight, and the discipline of keeping paper current. |

## A checklist that runs before the outage

1. **Pick the app per device, not per preference.** Organic Maps where nobody will pay and the group wants zero accounts; OsmAnd where routing profiles, GPX editing or field OSM editing matter.
2. **Download vector maps for every region the group might be in**, not just the one you sit in. The download-maps page warns that a VPN can make the first-run region prompt follow the VPN's virtual location — select the real region manually.
3. **Count the free-tier budget.** Seven region maps, and updates count. One region plus monthly refreshes exhausts it in about six months. Either use the OSM-mapper exemption, or pay, or use Organic Maps, which has no download counter.
4. **Download the archives while there is bandwidth, and verify the SHA-256.** English Wikipedia mini at 13 GB if you have the disk, `wikipedia_en_top_mini` at 283 MB if you do not, and `wikipedia_en_medicine_mini` at 166 MB always.
5. **Package your own material with Zimit** — the group's checklists, phone numbers, site notes — so it is readable in the same reader as Wikipedia.
6. **Test on airplane mode, with the SIM out.** Follow the Organic Maps claim that it supports 100% of features without an active connection, and verify it on your own devices rather than trusting it.
7. **Test the shared host.** Start `kiwix-serve` on the kit machine, reach it from another device over the intended local network, and confirm the archives open. Note that it is plain HTTP.
8. **Carry paper.** A compass, and a printed map of the region. GNSS interference is documented as persistent near conflict zones, and no app survives jamming.
9. **Refresh on a schedule and write the dates down.** The archive filename carries the date; your checklist should too.
10. **Keep two copies on two media**, one of them outside the same bag, and one of them encrypted — the guidance is in [Duress and Plausible Deniability](/kb/duress-and-plausible-deniability/).

## Evidence at a glance

| Claim | Source | Date read or published | What it supports |
|-------|--------|------------------------|------------------|
| Free tier is 7 map downloads; a map update counts as one; world overview map, altitude correction, fonts and voices are not counted. Monthly updates only, two-day delay. | [OsmAnd purchases, Android](https://osmand.net/docs/user/purchases/android/) | Read 2026-11-15 | The download budget in the checklist |
| OSM mappers with 30 edits over two months get free unlimited downloads and live updates | [OsmAnd maps and resources](https://osmand.net/docs/user/personal/maps-resources) | Read 2026-11-15 | The documented exemption |
| Maps+ €69.99 / $69.99 one-time or €14.99 / $14.99 per year; Pro €5.99/mo or €39.99/yr; live updates and weather are Pro | [OsmAnd purchases, Android](https://osmand.net/docs/user/purchases/android/) | Read 2026-11-15 | Paid-tier facts |
| Vector maps recommended offline; first-run region prompt follows the connection, or the VPN's virtual location | [OsmAnd download maps](https://osmand.net/docs/user/start-with/download-maps) | Read 2026-11-15 | Choose vector; pick the region yourself |
| Live updates apply on top of the map file; Local-tab date does not reflect them; addresses only via monthly updates; updated roads lack elevation; deleted route references may still appear | [OsmAnd maps and resources](https://osmand.net/docs/user/personal/maps-resources) | Read 2026-11-15 | What live updates do not fix |
| Wikipedia, topography, nautical and weather plugins require OsmAnd+ or Pro; Mapillary needs an internet connection | [OsmAnd plugins](https://osmand.net/docs/user/plugins/) | Read 2026-11-15 | Which features are paid, which need the network |
| OsmAnd 5.4.10 (build 541003), added 12 Oct 2026, GPL-3.0-only; tracking anti-feature: a unique installation ID is sent with map download requests and can be disabled in Settings; non-free assets and non-free network anti-features | [F-Droid: net.osmand.plus](https://f-droid.org/en/packages/net.osmand.plus/) | Read 2026-11-15 | Version anchor, licence, and the installation-ID toggle |
| OSM wiki lists OsmAnd 5.4.0 (2026-07-31) and still lists an Amazon Appstore install; the purchases page says Amazon is no longer available | [OSM wiki: OsmAnd](https://wiki.openstreetmap.org/wiki/OsmAnd) and [OsmAnd purchases](https://osmand.net/docs/user/purchases/android/) | Read 2026-11-15 | Version and install-list drift |
| Organic Maps 12M+ installs, doubled in under a year; no ads, tracking, data collection, registration or push notifications; Exodus Privacy and TrackerControl verified | [organicmaps.app](https://organicmaps.app/) and [the 3 Nov 2026 news post](https://organicmaps.app/news/2026-11-03/organic-maps-reaches-12m-installs/) | Published 2026-11-03; read 2026-11-15 | Adoption and the privacy claim |
| November build adds 3D terrain, ocean depths, contour lines, elevation, KML/KMZ/GeoJSON import; OSM data as of 10 Nov 2026; SHA-256 published for the web APK | [Release 2026.11.11-39-android](https://github.com/organicmaps/organicmaps/releases/tag/2026.11.11-39-android) | Released 2026-11-11; read 2026-11-15 | The current feature and data set |
| September build: OSM data as of 28 Sep 2026, Wikipedia data as of 21 Sep 2026; August build: Wikipedia articles in 19 languages | [Organic Maps news](https://organicmaps.app/news/) | Published 2026-09-29 and 2026-08-31; read 2026-11-15 | Data and reference cadence |
| Organic Maps F-Droid build 2026.09.29-32, added 3 Oct 2026; non-free-assets anti-feature covers compiled binary data files including `.mwm` map files | [F-Droid: app.organicmaps](https://f-droid.org/en/packages/app.organicmaps/) | Read 2026-11-15 | Version anchor and the licence caveat |
| `mini` saves about 95% of space, `nopic` about 75%; reader on Windows, macOS, Linux, Android, iOS and PWA; catalogues via the app, the library, or Zimit | [Kiwix Reader](https://get.kiwix.org/applications/kiwix-reader/) | Page dated 2026-06-11 / 2026-03-03; read 2026-11-15 | Variant choice and platform reach |
| `kiwix-serve` speaks HTTP/1.1 without SSL, reverse proxy recommended; runs on Raspberry Pi Zero and NAS; backs Internet in a Box, Kolibri, RACHEL and IdeasCube | [Kiwix Server](https://get.kiwix.org/applications/kiwix-server/) | Page dated 2026-05-23; read 2026-11-15 | The shared-host design and its limits |
| libzim 9.8.2; kiwix-tools 3.8.2; kiwix-desktop 2.5.1; kiwix-android v3.14.1 | [openzim/libzim](https://github.com/openzim/libzim/releases), [kiwix/kiwix-tools](https://github.com/kiwix/kiwix-tools/releases), [kiwix/kiwix-desktop](https://github.com/kiwix/kiwix-desktop/releases), [kiwix/kiwix-android](https://github.com/kiwix/kiwix-android/releases) | Releases dated 2026-08-13, 2026-03-02, 2026-01-04, 2026-05-14; read 2026-11-15 | Reader and tool version anchors |
| English Wikipedia: mini 13 GB, nopic 49 GB, maxi 119 GB, top mini 283 MB, en-simple mini 506 MB, en_100 318 MB, en_medicine mini 166 MB / nopic 1.0 GB / maxi 1.7 GB | [download.kiwix.org directory listings](https://download.kiwix.org/zim/wikipedia/) | Index read 2026-11-15 | Every size in this note |
| `zimgit` field archives: medicine 67 MB, water 20 MB, knots 27 MB, food preparation 93 MB, post-disaster 615 MB; newest builds 2024-05 and 2024-08 | [download.kiwix.org, other](https://download.kiwix.org/zim/other/) | Index read 2026-11-15 | The 207 MB field pack, and its staleness |
| `openstreetmap-wiki` nopic 509 MB; `maps_en_afghanistan` 397 MB, europe 25 GB, asia 20 GB, all 72 GB; `ifixit_en_all` 3.3 GB; `gutenberg_en_all` 206 GB | [download.kiwix.org listings](https://download.kiwix.org/zim/other/) and [/maps/](https://download.kiwix.org/zim/maps/) | Index read 2026-11-15 | Kit C and the map-archive fallback |
| `.sha256` sidecars published next to the archives | [download.kiwix.org](https://download.kiwix.org/zim/other/zimgit-medicine_en_2024-08.zim.sha256) | Read 2026-11-15 | Integrity check for copies |
| `maps2zim` builds a ZIM from an OpenStreetMap subset, GPLv3, Docker-first, with city search | [openzim/maps](https://github.com/openzim/maps) | Read 2026-11-15 | How the map archives are made |
| Zimit crawls any site with Browsertrix, produces WARC, converts to ZIM; Docker-based | [openzim/zimit](https://github.com/openzim/zimit) | Read 2026-11-15 | Packaging your own material |
| WikEM: 72,035 pages, 571,138 recent edits, OpenEM Foundation, mobile apps | [wikem.org](https://wikem.org/) | Read 2026-11-15 | The reference that is **not** in the catalogue |
| OSM data is under the ODbL, with attribution guidelines and a takedown procedure | [OSMF licence](https://osmfoundation.org/wiki/Licence) | Read 2026-11-15 | Redistribution obligations |
| Jamming and spoofing definitions; spoofing can persist after it ends; RAIM does not protect against spoofing; receivers may need a ground or factory reset; interference persistent near conflict zones and extending hundreds of miles beyond the front lines; GNSS loss per 1,000 flights up 65% in H1 2024 over 2023 (IATA, September 2024) | [FAA GNSS Interference Resource Guide v1.1](https://www.faa.gov/about/office_org/headquarters_offices/avs/offices/afx/afs/afs400/afs410/GNSS/GPS_GNSS_Interference_Resource_Guide.pdf) | Version 1.1, 2026-03-12; read 2026-11-15 | The GNSS attack surface, and why paper maps stay in the kit |
| Azerbaijan Airlines Flight 8243 (Embraer 190) crashed near Aktau, Kazakhstan on 25 December 2024 after jamming then spoofing, with 38 fatalities and 29 survivors | [FAA GNSS Interference Resource Guide v1.1](https://www.faa.gov/about/office_org/headquarters_offices/avs/offices/afx/afs/afs400/afs410/GNSS/GPS_GNSS_Interference_Resource_Guide.pdf) | Version 1.1, 2026-03-12 | What a spoofed position costs |

## Primary sources

- OsmAnd documentation: [download maps](https://osmand.net/docs/user/start-with/download-maps), [maps and resources](https://osmand.net/docs/user/personal/maps-resources), [plugins](https://osmand.net/docs/user/plugins/), [purchases on Android](https://osmand.net/docs/user/purchases/android/). [OpenStreetMap wiki: OsmAnd](https://wiki.openstreetmap.org/wiki/OsmAnd).
- Distribution and packaging: [F-Droid net.osmand.plus](https://f-droid.org/en/packages/net.osmand.plus/), [F-Droid app.organicmaps](https://f-droid.org/en/packages/app.organicmaps/).
- Organic Maps: [project site](https://organicmaps.app/), [news](https://organicmaps.app/news/), [release 2026.11.11-39-android](https://github.com/organicmaps/organicmaps/releases/tag/2026.11.11-39-android), [repository](https://github.com/organicmaps/organicmaps).
- Kiwix and openZIM: [Kiwix Reader](https://get.kiwix.org/applications/kiwix-reader/), [Kiwix Server](https://get.kiwix.org/applications/kiwix-server/), [download.kiwix.org](https://download.kiwix.org/zim/), [openzim/libzim](https://github.com/openzim/libzim), [openzim/maps](https://github.com/openzim/maps), [openzim/zimit](https://github.com/openzim/zimit), [kiwix-tools](https://github.com/kiwix/kiwix-tools), [kiwix-desktop](https://github.com/kiwix/kiwix-desktop), [kiwix-android](https://github.com/kiwix/kiwix-android).
- Reference and licence: [WikEM](https://wikem.org/), [OSMF licence](https://osmfoundation.org/wiki/Licence).
- GNSS interference: [FAA GNSS Interference Resource Guide v1.1](https://www.faa.gov/about/office_org/headquarters_offices/avs/offices/afx/afs/afs400/afs410/GNSS/GPS_GNSS_Interference_Resource_Guide.pdf) (2026-03-12).
