---
title: "OpenMANET and Wi-Fi HaLow"
slug: openmanet
type: deep-dive
pillars: ["mesh"]
readiness: experimental
description: "OpenMANET builds IP mesh networks over Wi-Fi HaLow and BATMAN-adv for voice, video and ATAK, filling the gap between Meshtastic and Wi-Fi."
dek: "IP-capable long-range mesh on Wi-Fi HaLow (IEEE 802.11ah) plus BATMAN-adv, for voice, video, and ATAK, in the gap between Meshtastic text and ordinary 2.4/5 GHz community Wi-Fi. Not legal advice. Sub-GHz ISM use is regulated. A channel and power setting copied from a US test can be illegal where you are."
updated: 2026-11-07
created: 2026-11-07
origin: vault
source: "05-Off-Grid-Networks/OpenMANET.md"
aliases: ["OpenMANET and Wi-Fi HaLow", "Wi-Fi HaLow MANET", "802.11ah mesh"]
tags: ["openmanet", "halow", "batman-adv", "off-grid", "deep-dive", "threat-model"]
related: ["batman-adv-and-cjdns", "meshtastic", "lora-mesh-field-guide", "compare-off-grid"]
---

[Meshtastic](/kb/meshtastic/) and [MeshCore](/kb/meshcore/) move short text on a coin-cell-class radio. [BATMAN-adv and cjdns](/kb/batman-adv-and-cjdns/) moves ordinary IP on 2.4/5 GHz community Wi-Fi, usually across a town block. OpenMANET is the attempt to put that IP mesh on a sub-GHz HaLow radio so voice, a camera, and a TAK map can cross more than a Wi-Fi hop without a tower. It is a young OpenWrt image, not a finished private network.

| Repo | Stars | Pushed | Created | License | What it is |
|------|------:|--------|---------|---------|------------|
| [OpenMANET/firmware](https://github.com/OpenMANET/firmware) | 258 | 2026-11-06 | 2025-12-12 | GPL-3.0 | OpenWrt 24.10 image. Default branch `24.10`. 50 forks. |
| [OpenMANET/openmanetd](https://github.com/OpenMANET/openmanetd) | 61 | 2026-10-28 | 2025-10-29 | GPL-3.0 | Go daemon. Addressing, comms, camera CoT, BLOS. |
| [OpenMANET/docs](https://github.com/OpenMANET/docs) | 501 | 2026-09-18 | 2025-08-07 | none listed | Docs site. |
| [OpenMANET/OpenVLM](https://github.com/OpenMANET/OpenVLM) | 33 | 2026-10-14 | 2026-03-31 | CERN-OHL-W-2.0 | Open PTT dongle. |
| [OpenMANET/packages](https://github.com/OpenMANET/packages) | 13 | 2026-10-30 | 2025-11-09 | GPL-3.0 | OpenWrt package feed. |

Latest firmware release is **1.8.0**, published 2026-08-16, not a prerelease. The firmware repo was pushed again on 2026-11-06, so `24.10` is ahead of that tag. Do not treat a commit after 16 August as part of 1.8.0. Prior stable tags read from the API: 1.7.0 (2026-05-15), 1.6.5 (2026-03-19). The 1.6.x docs page still calls `openmanetd` beta. The 1.8.0 notes do not repeat that word.

1.8.0 ships Linux 6.6.138, backported Wi-Fi drivers 6.12.61, and Morse Micro drivers 2.0.x. That driver bump is what the release notes say restored HaLowLink 2 and Heltec HT-HD01-V2 and added the MM8108-M20. The same notes say mesh11sd path learning is turned off so batman-adv does all routing.

## Summary

| Choice | What you actually get | What you do not get |
|--------|----------------------|---------------------|
| A flashed OpenMANET node | An OpenWrt box with a Morse Micro HaLow radio, 802.11s under batman-adv, a flat `10.41.0.0/16` LAN, and local DHCP even if the gate is down. | A private network. Fresh flash is `root` with a blank password on `http://10.41.254.1`. |
| HaLow link | A sub-GHz 802.11 radio. The standard allows 1, 2, 4, 8, and 16 MHz channels. OpenMANET tells you not to use 8 MHz or auto channel. | The chip's brochure rate at a mile. Their own field page is a phone speed test through Starlink, not an iperf of the radio. |
| Voice | Opus RTP on multicast UDP, half-duplex on the OpenMANET side, talk-group ports 38801, 38803, 38805, 38807, 38809. ATAK Voice plugin v1.7.8+ can join if it is set to RTP. | Encrypted voice. The comms pages do not describe an encryption layer. Codec match with ATAK is tested, not specified. |
| Camera | CSI cameras on Pi images. RTSP at `rtsp://<node-ip>:554/rpicamera`. A GPS fix makes `openmanetd` advertise the sensor to ATAK. | An authenticated stream. The documented URL has no user or password. USB cameras are not auto-configured. |
| BLOS | Optional. WireGuard via Tailscale or Headscale, then VXLAN, then batman-adv, so distant segments become one Layer 2 LAN. Default `blos.enable` is false. | Radio beyond the horizon. "Beyond line of sight" here means an internet backhaul. The coordination server learns which gates are up. |
| Mesh gate | One NAT router to Starlink, LTE, or a hotel cable. The mesh stays on `10.41.0.0/16`. | A shutdown-proof uplink, or more than one gate. Multiple gates are deferred. Bridge mode was removed. |

## Where it sits

[LoRa Mesh Field Guide](/guides/lora-mesh-field-guide/) is the right note when the payload is text and the battery has to last days. OpenMANET is the right note when the payload is an IP packet: a TAK map, a push-to-talk stream, or a camera. The cost is power, size, and a much louder radio.

| | [Meshtastic](/kb/meshtastic/) | OpenMANET | 2.4/5 GHz community Wi-Fi ([BATMAN-adv and cjdns](/kb/batman-adv-and-cjdns/)) |
|--|----------------|-----------|------------------------------------------------|
| Radio | LoRa, sub-GHz ISM | 802.11ah, sub-GHz ISM | 802.11n/ac/ax, 2.4/5 GHz |
| What crosses the hop | Short packets. Position if you leave it on. | Ethernet frames. Anything that speaks IP. | Ethernet frames. |
| Power class | A small node can run for days. | A Raspberry Pi plus a HaLow radio. The documented battery option is a WaveShare UPS HAT D with 21700 cells, not a coin cell. | A mains or vehicle router. |
| Measured field rate in this library | Text. See the field guide. | Phone speed test, 2 MHz, through a Starlink gate: about 0.3–2.8 Mbps inside 1.5 km. See below. | A normal Wi-Fi hop, until the Fresnel zone dies. |
| Encryption of the mesh itself | Channel key, default published. | Optional HaLow password. batman-adv adds none. | None in batman-adv. WPA is a per-link choice. |

Both Meshtastic and a US HaLow radio can sit in 902–928 MHz. They can interfere. They are not interoperable.

## The radio

IEEE 802.11ah is the amendment the Wi-Fi Alliance brands Wi-Fi HaLow. Morse Micro, the chip vendor in every OpenMANET radio listed below, says the 802.11ah task group ratified it in 2016. The Wi-Fi Alliance page says HaLow was introduced in 2017. Wikipedia dates the amendment's publication to 2017. Treat 2016 as the vendor's ratification claim and 2017 as the public introduction.

Keysight's 802.11ah introduction: channels of 1, 2, 4, 8, and 16 MHz, subcarrier spacing 31.25 kHz, MCS 0–9, and MCS 10 only on a 1 MHz PPDU. arXiv:1812.06731: 1 MHz and 2 MHz are mandatory; 4, 8, and 16 MHz are optional; MCS 10 is BPSK with a 1/2 code and 2× repetition, and it exists to buy range. Morse Micro's 2021 comparison, which is a vendor blog, adds: license-free spectrum it places between 750 and 950 MHz, WPA3 and AES on the air, native IP, and up to 8,191 stations on one access point. Those last figures are the chip vendor's description of the standard, not a count OpenMANET has demonstrated.

OpenMANET's own site says 915 MHz. The range-test page used channel 42 at 923 MHz. The hardware page calls the Gateworks GW16170 a high-power North America option. A 923 MHz channel is a US choice. It is not a world preset.

The initial-setup page says, in bold, not to use 8 MHz or auto channel. The same project's range page says a local 8 MHz test hit about 15 Mbps. The warning is operational. It is not "8 MHz cannot pass traffic."

### Hardware the firmware README marks tested

| Radio | Bus | Chip | What the firmware README says |
|-------|-----|------|-------------------------------|
| Seeed Wio-WM6108 + WM1302 | SPI | MM6108 | Best 6108 performance in their table. Onboard Pi Wi-Fi still works, AP mode only. |
| Alfa AHPI6108E | SDIO | MM6108 | "Decent performance." SDIO shares the bus, so onboard Pi Wi-Fi cannot be used. |
| Silex SX-SDMAH | SDIO | MM6108 | "Very low dBm and high amount of noise." |
| Gateworks GW16167 | USB | MM8108 | "Great performance." +26 dBm in the firmware README and on the hardware page. |
| Gateworks GW16170 | USB | MM8108-M20 | "Best performance." +28.5 dBm in the firmware README and on the hardware page. A Gateworks wiki page for the same card says up to 27.5 dBm. |

The docs homepage says a custom board-configuration file raises Seeed-board TX from about 21 dBm to about 27 dBm versus Seeed's image. That is a project claim about a radio file, not a chamber measurement, and not a permit. `boards/common/openmanet_diffconfig` sets `CONFIG_CFG80211_CERTIFICATION_ONUS=y` and `CONFIG_CFG80211_REQUIRE_SIGNED_REGDB=n`. OpenWrt 24.10's mac80211 package Makefile already lists `CFG80211_CERTIFICATION_ONUS` in its default `config-y`, so that symbol alone is not an OpenMANET-only fork. The signed-regdb switch and the custom BCF are the project-specific lines.

Boards the 1.8.0 notes and the docs feature matrix actually distinguish:

| Board | Core mesh | Camera | Comms | BLOS | Constraint the docs state |
|-------|-----------|--------|-------|------|---------------------------|
| Pi 4 | yes | yes | yes | yes | The image they test most. |
| Gateworks Venice | yes | no | yes | yes | No onboard Wi-Fi in the firmware table. |
| Pi Zero 2 W, Pi 3B | yes | yes | not well tested | not well tested | Use the `rpi3` image. |
| HaLowLink 2 | yes | no | no (web comms maybe, poorly) | yes | Storage limited. OpenVLM not supported. |
| Heltec HT-HD01-V2 | yes | no | no | no | Storage limited. One slow core. USB-C power conflicts with OpenVLM. |

Image names encode the SBC, the Morse chip, and the bus (`rpi4-mm6108-spi` for the common Seeed HAT; `rpi4-mm8108-usb` for a Pi 4 with a Gateworks USB radio). A wrong image does not become the other radio. Verify the SHA256 on the GitHub release. `openmanet-1.8.0-rpi4-mm6108-spi-squashfs-sysupgrade.img.gz` was published with sha256 `461aea8cc2805f64e83e68d1f45acdedad7bef5560861926a5de79a3489d8316`.

### What the range page actually measured

The range-testing page does not date the run. Two nodes, 802.11s, 2 MHz, channel 42 at 923 MHz, a Muzi Works whip, Starlink and the mesh gate on Pulpit Rock, Colorado Springs. Speeds are from the Google Speed Test app on an iPhone. The author writes that iperf3 should have been used. These numbers are a path through HaLow and Starlink to the public internet, not an isolated radio capacity. The "within 15 ft" row may not even cross a HaLow hop.

| Place | Distance | Down / up |
|-------|----------|-----------|
| Local, within 15 ft | — | 4.03 / 4.27 Mbps |
| Same setup, third node added | — | 2.00 / 4.06 Mbps |
| Hospital | ~619 m / 0.38 mi | 2.84 / 1.10 Mbps |
| Baseball lot | ~669 m / 0.42 mi | 2.77 / 1.37 Mbps |
| Neighborhood, obstructed | ~1,038 m / 0.65 mi | 0.33 Mbps down, upload not reported |
| Parking garage | ~1,548 m / 0.96 mi | 0.37 / 0.21 Mbps |
| Local, 8 MHz, their note | — | about 15 Mbps |

A few megabits at a few hundred metres is enough for a TAK map, a voice stream, and a low-rate camera. It is not a reason to expect HD video at a mile. Chip-vendor "up to 43 Mbit/s" lines, including Gateworks' MM8108 figure, are PHY ceilings. They are not this test.

## How the LAN is built

The networking page is explicit. Every node shares `10.41.0.0/16`. batman-adv (`bat0`) is bridged with Ethernet and the local 2.4/5 GHz AP as `br-ahwlan`, so clients see one broadcast domain no matter which radio they joined. A fresh flash answers at `10.41.254.1`. After the wizard, `openmanetd` asks other nodes which addresses are taken, reserves one, and reboots. Mesh gates stay in `10.41.0.0/24`. Auto-addressing will not use `10.41.253.0/24` or `10.41.254.0/24`. Each mesh point serves its own DHCP, 16 leases, start 351, so a tablet still gets an address when the gate is gone.

One mesh gate, router mode only, NAT to whatever is on `wan`. Bridge mode and the HaLow AP wizard were removed. Two gates are not supported. HaLow radios must share SSID, password if one is set, channel, and channel width. The client AP on each node should have its own 2.4/5 GHz SSID so a phone does not roam to a distant box while you are debugging. mDNS (`hostname.local`) is reflected across the mesh. The networking page's `batctl dc` example prints `B.A.T.M.A.N. adv 2024.3-openwrt-6`. That is the version string in the doc example, not a separate package pin I verified on a 1.8.0 image.

The 1.8.0 release turns on `nolearn` for mesh11sd and says to rely on batman-adv for all routing. 802.11s is the radio mesh. BATMAN-V is the routing brain. That split matters: batman-adv still has no encryption of its own. See [BATMAN-adv and cjdns](/kb/batman-adv-and-cjdns/). A HaLow password, if you set one, protects the 802.11s hop. It does not hide ARP, mDNS, or multicast from a client who has already joined the LAN.

## Voice, video, ATAK

Comms is a subsystem of `openmanetd`. Mic audio is Opus-encoded and sent as RTP on multicast UDP. The ATAK Voice plugin page states the parameters the comms side uses: Opus, 48 kHz, mono, 20 ms frames, RTP payload type 111. Talk groups 1–5 use RTP ports 38801, 38803, 38805, 38807, and 38809. RTCP is the next port. Multicast TTL is 1, so the Android device must be on the same Layer 2 domain (`br-ahwlan`), not routed in from somewhere else. OpenMANET enforces half-duplex per talk group. The ATAK plugin does not, so two ATAK users can transmit at once and collide. Default control source is the OpenVLM HID dongle. Web PTT works with no sound card: the browser encodes Opus and ships it to the daemon. The new web UI is `http://<node>:8080`, same credentials as OpenWrt.

The Voice plugin page says codec parity is not verified in writing. They tested Vx v1.7.8 and audio worked. A later plugin build can break it. Use the plugin's RTP mode, not its raw UDP mode. Its Mumble path is a different system and is not this mesh.

Camera CoT is separate from voice. On a Pi image, a detected CSI camera starts MediaMTX. The stream is `rtsp://<bridge-ip>:554/rpicamera`. If GNSS is on, CoT output is on, and the fix is valid (`mode` 2 or 3, or an external ATAK position), `openmanetd` sends a sensor event to `239.2.3.1:6969` at most every 30 seconds. That is the ordinary ATAK situational-awareness multicast group. Anyone on the LAN can listen. ADS-B to CoT is optional (`adsbcot` is an `opkg` package, not in the default image) and also multicasts tracks onto the mesh.

1.8.0 also added a MAVLink proxy. That is another cleartext UDP path across the same flat LAN. I did not read a threat model for it in the release notes.

## BLOS is an internet bridge, not a longer radio

The BLOS page defines the feature as joining separated mesh segments into one flat broadcast domain over Starlink, LTE, hotel Wi-Fi, or a cable. The stack is Tailscale or self-hosted Headscale (WireGuard), a VXLAN (`vxlan0`, VID 1, learning on, MTU 1450) as a batman-adv hard interface, and multicast forwarding across that tunnel. Default `blos.enable` is false. It runs only on a batman-adv gateway. First enable reboots the node.

Tailscale preferences the page says are set automatically: RouteAll enabled, "so Tailscale forwards all traffic"; NoSNAT disabled, so original source addresses are preserved; AdvertiseRoutes of `10.41.0.0/16`. Each gate registers with a coordination server using an auth key. A worker polls the Tailscale peer list every 30 seconds and adds or removes VXLAN peers. Headscale is the self-hosted alternative; the login-server flag is required only then. The cloud coordination server is the default path if you paste a Tailscale auth key and leave the login server blank.

Turn BLOS on and the local multicast — voice, ATAK CoT, mDNS, camera advertisements — is designed to cross the tunnel. The page says all multicast traffic forwards across BLOS links. WireGuard encrypts the tunnel. It does not encrypt the LAN traffic inside it, and the coordination server learns which gates exist.

## Trade-offs

| You gain | You pay |
|----------|---------|
| Ordinary IP. ATAK, a browser, SSH, and a camera client work without a custom packet format. | A Pi-class computer. The troubleshooting page says a weak supply looks like a network fault: reboots, radios dropping, SD corruption. |
| Longer radio hop than 2.4 GHz Wi-Fi, in the same sub-GHz neighborhood as LoRa. | Megabits, not tens of megabits, once you leave the bench. Their own distant speed tests are under 3 Mbps, and those include Starlink. |
| Local DHCP on every node, so the mesh still hands out addresses with the gate offline. | One gate only, when you do want an uplink. That box is a NAT choke point and a place to watch the whole LAN leave for the internet. |
| Open images, GPL-3.0 firmware and daemon, CERN-OHL-W-2.0 for the PTT dongle. | No audit named in the firmware README, the 1.8.0 notes, or the docs pages read on 2026-11-07. `openmanetd` was still called beta in the 1.6.x docs section. |
| Optional internet bridge when two groups are out of radio range. | That bridge is a company coordination server unless you run Headscale, and it extends the broadcast domain onto the uplink. |

## Attack surface

1. **Fresh flash is an open router.** Setup: username `root`, password blank, `http://10.41.254.1`. The wizard password is whatever you type next. Until that reboot, anyone on the Ethernet port owns the box. The new UI on port 8080 uses the same credentials and is documented as HTTP.
2. **The HaLow password is optional.** The setup page says radios must share a password "if configured." `wpad-openssl` is in the image, so WPA/SAE can be turned on. The standard can do WPA3. The documented bring-up does not require it. An open 802.11s mesh is a joinable LAN.
3. **batman-adv does not encrypt.** Joining the LAN, or attaching to a client AP, exposes ARP, DHCP, mDNS hostnames, and every multicast the project forwards on purpose. `batctl dc` shows client IPs and, after names propagate, hostnames.
4. **Voice and TAK are cleartext multicast.** Comms pages describe Opus RTP and do not describe SRTP, TLS, or a group key. Camera CoT goes to `239.2.3.1:6969`. RTSP is published without credentials in the documented URL. A node that can hear the mesh, or a client on any AP, can record voice, positions, and video.
5. **The gate is a surveillance point.** One NAT router. DNS forwarding. If the uplink is on, the gate sees every flow that leaves. Disconnecting it does not hide the LAN from other mesh clients.
6. **BLOS exports the LAN.** RouteAll on, mesh prefix advertised, multicast forwarded, peer list polled every 30 seconds. A Tailscale admin, or anyone who later joins that tailnet and is accepted as a VXLAN peer, is on the flat LAN. Headscale moves that trust to a server you run. It does not remove it.
7. **The radio is easy to find.** OFDM at the power the BCF and the Gateworks cards claim, on a fixed channel, is a direction-finding target. It is not a duty-cycled LoRa chirp. GPS in `openmanetd` will also paint the node onto ATAK if CoT output is on.
8. **Regulatory override is a foot-gun, not a feature.** The custom BCF's higher TX, 8 MHz channels the project itself tells you not to use, and a North America high-power card are how this image gets people in trouble. Confirm the band, the channel, and the EIRP where you are standing before the radio leaves the bench.
9. **Small boards drop the features you came for.** Heltec HT-HD01-V2 has no comms and no BLOS in the feature matrix. HaLowLink 2 has no OpenVLM. A storage-limited box that only meshes is still a mesh, but it is not the voice-and-ATAK kit.
10. **No named audit.** Stars and a GPL license are not a review. The daemon, the BCF, and the Tailscale integration are the new trust boundary. Upstream OpenWrt and batman-adv are not.

## Before it leaves the bench

1. Flash the image whose name matches the SBC, the Morse chip, and the bus. Check the release SHA256. Wipe the card if you are starting over. OpenWrt keeps config in the overlay.
2. Set a root password in the wizard before the node is in a place other people can plug into. Do not leave the blank default.
3. Set a HaLow password and the same channel and width on every radio. Leave 8 MHz and auto channel off unless you have a reason the project has not written down.
4. Confirm the channel is legal at your power, with your antenna, in your country. The 923 MHz test and the 27 dBm BCF are not a portable configuration.
5. Give each client AP its own SSID, and do not leave that AP open if the HaLow side is the only password you set. The client AP is a second door into the same bridge.
6. Decide whether voice and ATAK positions are allowed to be cleartext on that LAN. If they are not, this stack does not fix that. Encrypt above it, or do not put those flows on it.
7. Leave BLOS off unless you mean to extend the broadcast domain over the internet. If you turn it on, use Headscale you control, and assume multicast voice and CoT will cross.
8. One gate. Reboot after the wizard. A node that never joined HaLow is only reachable on its Ethernet port.
9. Power it like a Pi, not like a Meshtastic node. The troubleshooting page's first "network" failure is a thin USB cable.

## Evidence at a glance

| Claim | Source | Date read | What it supports |
|-------|--------|-----------|------------------|
| 1.8.0 is the latest release; kernel 6.6.138; Morse Micro 2.0.x; MM8108-M20; mesh11sd nolearn | [firmware releases](https://github.com/OpenMANET/firmware/releases/tag/1.8.0), GitHub API | 2026-11-07 / published 2026-08-16 | Version pin. Routing is batman-adv, not 802.11s path learning. |
| Firmware 258 stars, pushed 2026-11-06, GPL-3.0, branch `24.10` | GitHub API `repos/OpenMANET/firmware` | 2026-11-07 | The tag is behind the branch. |
| Flat `10.41.0.0/16`, one NAT gate, local DHCP of 16 leases, fresh flash `10.41.254.1` | [Networking](https://openmanet.github.io/docs/networking) | 2026-11-07 | LAN design and the single-gate limit. |
| `root` / blank password on first boot | [Raspberry Pi setup](https://openmanet.github.io/docs/initial-setup/raspberry-pi) | 2026-11-07 | Default credential. |
| Do not use 8 MHz or auto channel | [Initial setup](https://openmanet.github.io/docs/initial-setup.html) | 2026-11-07 | Operational warning from the project. |
| Seeed BCF about 21 dBm to about 27 dBm; GW16167 +26 dBm; GW16170 +28.5 dBm | [Docs home](https://openmanet.github.io/docs/), [hardware](https://openmanet.github.io/docs/hardware), firmware README | 2026-11-07 | Power claims. Not a measured EIRP. |
| `CFG80211_CERTIFICATION_ONUS=y`, `CFG80211_REQUIRE_SIGNED_REGDB=n` | `boards/common/openmanet_diffconfig` on branch `24.10` | 2026-11-07 | Image is built with those symbols. Onus is also in upstream OpenWrt's mac80211 `config-y`. |
| Phone speed tests at Pulpit Rock, 2 MHz, 923 MHz | [Range testing](https://openmanet.github.io/docs/range-testing.html) | 2026-11-07 | Only field rates this note uses. Includes Starlink. Undated. |
| 1/2/4/8/16 MHz; MCS 10 only at 1 MHz; 1 and 2 MHz mandatory | [Keysight 802.11ah intro](https://helpfiles.keysight.com/csg/n7617/Content/Main/802.11ah%20Introduction.htm), [arXiv:1812.06731](https://arxiv.org/pdf/1812.06731) | 2026-11-07 | PHY facts, separate from OpenMANET's warnings. |
| HaLow introduced 2017; sub-1 GHz; about 1 km; native IP; latest Wi-Fi security | [Wi-Fi Alliance](https://www.wi-fi.org/discover-wi-fi/wi-fi-halow) | 2026-11-07 | Alliance description. The 1 km line is not this project's measurement. |
| Opus 48 kHz mono, PT 111, ports 38801–38809, TTL 1, no written codec spec for ATAK Vx | [ATAK Voice plugin](https://openmanet.github.io/docs/comms/atak-voice-plugin) | 2026-11-07 | Voice is cleartext multicast RTP. Interop is empirical. |
| RTSP `:554/rpicamera`; CoT to `239.2.3.1:6969` | [Cameras](https://openmanet.github.io/docs/hardware/cameras) | 2026-11-07 | Video and position are LAN-visible. |
| BLOS default off; Tailscale or Headscale; VXLAN VID 1; RouteAll on; multicast forwarded | [BLOS](https://openmanet.github.io/docs/blos) | 2026-11-07 | Internet bridge extends the broadcast domain. |
| No audit named on the pages and release notes read | firmware README, 1.8.0 notes, docs pages above | 2026-11-07 | Absence of a named review, not a proof that none exists. |

## Primary sources

- [openmanet.net](https://openmanet.net/) — project one-pager. 915 MHz, ATAK over multicast, Raspberry Pi, Morse Micro.
- [Docs](https://openmanet.github.io/docs/) — feature matrix, BCF power claim, hardware limits.
- [Networking](https://openmanet.github.io/docs/networking) — `10.41.0.0/16`, one gate, BATMAN-V, DHCP, mDNS.
- [Firmware and releases](https://openmanet.github.io/docs/firmware) — image names, 1.6.x notes, `openmanetd` called beta there.
- [1.8.0 release](https://github.com/OpenMANET/firmware/releases/tag/1.8.0) — kernel, drivers, MM8108-M20, mesh11sd nolearn, camera CoT, RTP work.
- [Firmware README](https://github.com/OpenMANET/firmware) — supported radios and the +26 / +28.5 dBm lines.
- [Raspberry Pi setup](https://openmanet.github.io/docs/initial-setup/raspberry-pi) — blank root password, optional HaLow password.
- [Initial setup](https://openmanet.github.io/docs/initial-setup.html) — do not use 8 MHz or auto channel.
- [Range testing](https://openmanet.github.io/docs/range-testing.html) — the only field rates in this note.
- [Cameras](https://openmanet.github.io/docs/hardware/cameras) — RTSP and ATAK sensor CoT.
- [Comms](https://openmanet.github.io/docs/comms) and [ATAK Voice plugin](https://openmanet.github.io/docs/comms/atak-voice-plugin) — Opus RTP, ports, TTL, interop caveats.
- [BLOS](https://openmanet.github.io/docs/blos) — Tailscale or Headscale, VXLAN, multicast across the tunnel.
- [Wi-Fi Alliance HaLow](https://www.wi-fi.org/discover-wi-fi/wi-fi-halow) — introduced 2017, sub-1 GHz, native IP.
- [Morse Micro, HaLow vs Wi-Fi](https://www.morsemicro.com/news/understanding-the-differences-between-wi-fi-halow-and-traditional-wi-fi) — vendor description of channel widths, WPA3, and station count. July 2021.
- [Keysight 802.11ah introduction](https://helpfiles.keysight.com/csg/n7617/Content/Main/802.11ah%20Introduction.htm) — channel widths and MCS 10.
- [arXiv:1812.06731](https://arxiv.org/pdf/1812.06731) — mandatory 1 and 2 MHz channels; MCS 10 as the range mode.
