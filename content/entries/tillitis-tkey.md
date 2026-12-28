---
title: "Tillitis TKey: Open-Hardware Ephemeral Security Token"
slug: tillitis-tkey
type: explainer
pillars: [endpoint]
readiness: usable
description: "How the Tillitis TKey open-hardware RISC-V FPGA USB token eliminates persistent application firmware by measuring each loaded app into a derived key."
dek: "Most mainstream security keys run closed firmware you cannot inspect. The Tillitis TKey is an open-hardware FPGA USB-C token with no persistent app storage: it loads an app on every plug-in, hashes it with a hardware secret, and derives a unique per-app key."
updated: 2026-12-28
created: 2026-12-28
origin: original
related: [hardware-supply-chain-trust, passkeys-and-security-keys, hardware-wallets, phone-hardening, device-seizure-and-borders]
aliases: ["TKey", "Tillitis TK1", "Open-hardware USB security token"]
tags: ["hardware", "fpga", "risc-v", "security-key", "open-hardware", "endpoint", "explainer"]
---

Mainstream USB security tokens (such as YubiKeys) are practical and battle-tested, but their firmware and secure-element silicon are proprietary and closed-source. You must trust the vendor's build process, update policy and supply chain with no way to audit the code running on the device.

The **[Tillitis TKey](https://www.tillitis.se/)** ([tillitis/tillitis-key1](https://github.com/tillitis/tillitis-key1), multi-licensed under BSD-2-Clause, MIT, ISC and CC0-1.0) uses an open-hardware architecture built around a Lattice iCE40 FPGA running a minimal RISC-V softcore.

## How ephemeral measured apps work

Unlike a traditional smart card or security key, the TKey stores **no persistent application firmware** in flash:

1. **Built-in Unique Device Secret (UDS):** Each TKey contains a hardware-bound Unique Device Secret provisioned at manufacture (and inaccessible directly to loaded apps).
2. **Load on plug-in:** Every time you insert the TKey into a USB-C port, a host-side client uploads a small device application — for example, an SSH agent, a FIDO2 authenticator, a TOTP generator or a file-signing tool — into volatile RAM.
3. **DICE-like measured key derivation:** Before running the app, the TKey's minimal ROM firmware hashes the **exact app binary** together with the hardware **UDS** and an optional **User Supplied Secret (USS)** (a passphrase entered by the user) to compute a **Compound Device Identifier (CDI)**.
4. **Strict cryptographic isolation:** The app only receives its own derived CDI and derives its private keys from it. If the app binary changes by a single bit — whether from a legitimate update or a malicious backdoor — the derived CDI changes completely, so a tampered app cannot access the original app's keys. Unplugging the TKey wipes RAM cleanly.

## Practical advantages

- **Inspectable hardware and HDL:** The FPGA Verilog, RISC-V CPU core, boot firmware and PCB design are published openly in [tillitis/tillitis-key1](https://github.com/tillitis/tillitis-key1), reducing blind trust in opaque firmware blobs (see [Hardware Supply Chain Trust](/kb/hardware-supply-chain-trust/)).
- **One token, unlimited roles:** Because apps are loaded on demand from the host rather than permanently flashed, a single TKey can act as an SSH key, an age/file signer and a FIDO2 token without running out of onboard slots.
- **Physical touch confirmation:** Like mainstream tokens, the TKey includes a capacitive touch sensor so host malware cannot silently sign requests without physical presence.

## Caveats and trade-offs

- **Host loader required:** Because the TKey has no persistent FIDO2 or SSH applet on board, you cannot simply plug it into a fresh phone or locked-down workstation and expect plug-and-play WebAuthn. The host machine must run a Tillitis client loader to upload the device app first.
- **Version-pinned keys:** Because the derived key depends on the hash of the app binary, upgrading a device app changes its derived keys unless the app's version/identity scheme is intentionally preserved — so you must understand how your chosen app handles upgrades and backups.
- **No seed-phrase recovery of the UDS:** The hardware UDS cannot be exported. If you lose or break a TKey, you cannot clone it onto a replacement; you must enroll a backup key (another TKey or secondary credential) in advance.
- **FPGA threat model vs. hardened secure elements:** A Lattice iCE40 FPGA is transparent and auditable, but it lacks the dedicated physical tamper-resistance and side-channel shielding of specialized commercial secure-element chips against a lab-equipped physical attacker.

For broader token comparisons, see [Passkeys and Security Keys](/kb/passkeys-and-security-keys/) and [Hardware Wallets](/kb/hardware-wallets/).

## Primary sources

- [Tillitis project site](https://www.tillitis.se/)
- [tillitis/tillitis-key1 hardware, Verilog and firmware repository](https://github.com/tillitis/tillitis-key1)
- [Tillitis TKey developer handbook](https://dev.tillitis.se/)
