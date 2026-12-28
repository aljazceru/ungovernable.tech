---
title: "Reticulum BLE and Multi-Transport Bridges"
slug: reticulum-ble-and-bridges
type: explainer
pillars: [mesh, messaging]
readiness: experimental
description: "Extending Reticulum with ad-hoc Bluetooth LE mesh bridging (BLE-Reticulum), native Android messaging (Columba), and multi-radio gateways (MeshSat)."
dek: "Reticulum routes packets across almost any physical link, but upstream ships without a peer-to-peer Bluetooth mesh interface or a multi-radio gateway. Three active open-source projects — BLE-Reticulum, Columba and MeshSat — fill those gaps."
updated: 2026-12-28
created: 2026-12-28
origin: original
related: [reticulum, reticulum-in-practice, compare-off-grid, meshtastic, lora-mesh-field-guide, off-grid-messaging]
aliases: ["BLE-Reticulum", "Columba Reticulum", "MeshSat"]
tags: ["reticulum", "ble", "bluetooth", "meshtastic", "satellite", "lxmf", "mesh", "explainer"]
---

[Reticulum](/kb/reticulum/) is transport-agnostic by design: a single `rnsd` transport node can bridge LoRa RNodes, Wi-Fi, serial links, packet radio and I2P without caring what lies underneath. In practice, however, two gaps have slowed everyday adoption: getting nearby phones onto a Reticulum mesh without extra radio dongles, and bridging Reticulum cleanly to existing [Meshtastic](/kb/meshtastic/), satellite, APRS and cellular fallback links.

Three active community projects address those exact edges: **[BLE-Reticulum](https://github.com/torlando-tech/ble-reticulum)**, **[Columba](https://columba.network/)** and **[MeshSat](https://meshsat.net/)**.

## BLE-Reticulum: ad-hoc Bluetooth LE mesh on Linux

Upstream Reticulum supports Bluetooth as a host-to-radio link for RNodes (`RNodeInterface` over `ble://`), or via OS-level Bluetooth PAN/RFCOMM, but does not ship a built-in peer-to-peer BLE mesh interface.

**[BLE-Reticulum](https://github.com/torlando-tech/ble-reticulum)** (MIT license, v0.2.3) adds a community `BLEInterface` plugin for Linux devices running BlueZ 5.x (tested on Raspberry Pi Zero W and designed to work with built-in BLE radios on Linux laptops):

- **Zero extra hardware:** Uses built-in Bluetooth LE radios to auto-discover and connect to nearby Reticulum BLE peers.
- **Dual central/peripheral mode:** Simultaneously scans for peers and advertises itself, supporting multi-peer connections (documented up to 7 concurrent peers) with RSSI-based peer prioritization.
- **Packet fragmentation:** Handles BLE's small MTU limits (20–512 bytes) transparently so Reticulum packets traverse BLE cleanly.
- **Transport bridging:** When run inside an `rnsd` instance with `enable_transport = yes`, nearby BLE phones and nodes automatically bridge onto whatever else that host connects to (LoRa RNode, Wi-Fi, TCP or I2P).

## Columba: native Android LXMF and LXST client

**[Columba](https://columba.network/)** ([torlando-tech/columba](https://github.com/torlando-tech/columba), MPL-2.0 license, v2.3.5) is a native Android messaging and voice client for Reticulum built with Material Design 3.

- **Multi-transport out of the box:** Speaks the same BLE mesh protocol as `ble-reticulum` alongside TCP/Wi-Fi and LoRa RNodes, letting an unrooted Android phone message peers over Bluetooth when no internet or LoRa hardware is present, or bridge through a nearby Pi/laptop node.
- **LXMF messaging and LXST voice:** Supports store-and-forward encrypted messaging via LXMF and voice calls via LXST without servers, SIM cards or phone numbers.

## MeshSat: multi-transport off-grid gateway

**[MeshSat](https://meshsat.net/)** ([meshsat/meshsat](https://github.com/meshsat/meshsat), GPL-3.0 license, written in Go for Raspberry Pi) is an open-source multi-transport gateway built to keep messages moving across incompatible off-grid and fallback networks, with no cloud service or vendor subscription.

- **Bridged transports:** Connects **Meshtastic LoRa**, **Iridium satellite** (SBD/IMT), **cellular SMS**, **APRS** (amateur packet radio) and **TAK** (Team Awareness Kit) over a **Reticulum routing layer**.
- **Why it matters:** Real-world field deployments rarely standardize on one radio. MeshSat lets a local LoRa team hand high-priority messages to an Iridium transceiver or SMS fallback when out of range, without building custom glue for every pair of transports.

## Practical caveats and trade-offs

- **BLE physics and stack quirks:** Bluetooth LE has short range (typically tens of meters indoors) and modest throughput. BlueZ on Linux and Android's Bluetooth stack both suffer from MAC-address rotation, background-scanning limits and driver-specific stability bugs; for a fixed two-node link, Bluetooth PAN or RFCOMM serial is often more predictable than raw BLE GATT.
- **Early maturity:** Both `ble-reticulum` (v0.2.3) and `meshsat` (actively developed, early releases) are young projects. Expect breaking changes and test your exact hardware combination before relying on it in the field.
- **Transport metadata leaks across bridges:** Reticulum encrypts payloads end to end, but bridging traffic onto **cellular SMS, Iridium satellite or amateur APRS** inherits those networks' metadata, billing identities and regulatory constraints (amateur-radio rules in most jurisdictions forbid encryption on amateur bands). Treat bridges as availability enhancers, not anonymity upgrades.

For foundational setup, see [Reticulum](/kb/reticulum/), [Reticulum in Practice](/guides/reticulum-in-practice/) and [Off-Grid Networks Compared](/kb/compare-off-grid/).

## Primary sources

- [Reticulum interfaces manual](https://reticulum.network/manual/interfaces.html)
- [torlando-tech/ble-reticulum repository](https://github.com/torlando-tech/ble-reticulum)
- [Columba project site](https://columba.network/) and [torlando-tech/columba repository](https://github.com/torlando-tech/columba)
- [MeshSat project site](https://meshsat.net/) and [meshsat/meshsat repository](https://github.com/meshsat/meshsat)
