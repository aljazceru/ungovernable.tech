---
title: "Documenting Abuses"
slug: documenting-abuses
type: guide
pillars: ["endpoint", "circumvention"]
description: "How to capture, protect and verify evidence of abuses: on-device encryption, provenance and metadata, chain of custody and the limits of each."
dek: "Footage that gets deleted, stripped of metadata, or dismissed as AI does not document anything. This guide covers capturing, protecting, and verifying evidence of abuses: on-device encryption for the capture window, cryptographic provenance for the verification window, and chain of custody for the courtroom window. Not legal advice, and not a guarantee that any court accepts any of it."
level: intermediate
updated: 2026-11-12
created: 2026-11-12
origin: vault
source: "14-Endpoint-Security/Documenting Abuses.md"
aliases: ["documenting-abuses", "evidence preservation", "ProofMode", "Tella", "eyeWitness", "C2PA"]
tags: ["endpoint-security", "privacy", "threat-model", "censorship-resistance", "guide"]
related: ["device-seizure-and-borders", "street-and-protest-surveillance", "sanitizing-documents", "globaleaks"]
---

A photo of an abuse has three separate enemies, and they need three separate controls. The first enemy is deletion: the device is seized or raided, and the footage dies with it. The second is the tampering claim: "that video is fake, edited, or AI-generated," and the person who shot it has no way to prove otherwise. The third is the custodial gap: between the phone that captured the footage and the investigator who receives it, nobody can say who touched it. Tools in this note address these one at a time — Tella for the first, ProofMode and C2PA Content Credentials for the second, eyeWitness's custody model for the third. None of them addresses all three, which is why "use the right app" is not a complete answer.

What happens when the device itself is taken is [Device Seizure and Border Crossings](/guides/device-seizure-and-borders/); what identifies the person filming on the street is [Street and Protest Surveillance](/guides/street-and-protest-surveillance/). This note starts at the moment of capture.

## Summary

| Threat to the footage | What actually defends it | What does not |
|-----------------------|--------------------------|----------------|
| Seizure or raid deletes the files | Capture inside an encrypted vault that hides files from the gallery and wipes on demand — Tella's model | Cloud auto-backup of the *native* camera roll; the encrypted copy and the exposed copy both exist |
| "It's fake / edited / AI" | Cryptographic signatures bound to the bytes at capture time — ProofMode's PGP+hash pipeline or a C2PA Content Credential | Testimony alone; a screenshot of metadata; an unedited file with stripped EXIF |
| Metadata stripped by the platform | Hard bindings stored inside the file (C2PA manifests) or sidecar proof files shared together (ProofMode) | Uploading through WhatsApp/Telegram/social platforms, which strip or mangle EXIF and most embedded manifests |
| Chain-of-custody challenge in court | A custodial record kept by a third party from receipt onward — the eyeWitness/LexisNexis model | A file emailed to a journalist with no record of who handled it |
| The signer later disowns or loses the key | Long-held, generated-on-device keys, plus CAWG creator assertions binding a verified identity | Regenerating keys per capture — every file becomes unverifiable |

## Threat model

**Who attacks footage, and when.** The captor-state or its agents attack it at capture time (device seizure, raids) and again in the narrative phase (deniability via "AI-generated" claims). Platforms attack it incidentally: transcoding and metadata stripping on upload degrade or destroy the very proofs that would authenticate it. Courts attack it procedurally: without a custody record, the strongest cryptographic signature can still be excluded as an unauthenticated exhibit.

**What the cryptography does and does not promise.** A signature proves that these bytes existed, unmodified, under a key held since some point in time. It does not prove the pixels depict reality — a staged scene, signed at capture, is authentic evidence of a staged scene. The C2PA specification states this itself: provenance establishes where content came from and how it changed, and makes "no value judgments about whether the provenance data is good or bad." Every tool in this note inherits that boundary.

**Identity exposure.** Proof data that helps the footage also profiles the videographer. ProofMode's sensor CSV and GPS-bearing proof files tie a device, a location history, and a PGP identity together in one bundle. Handing that bundle to anyone is handing them the who, where, and when of the person behind the camera. Redaction of the filmer's identity is a first-class operation in the C2PA model — the specification's own human-rights scenario has an organization strip identity information about the defender using a Content-Credential-aware editor, and the redaction itself stays cryptographically attested so the audience can see that nothing else was manipulated.

## Capture-time protection: Tella

Tella (Horizontal, formerly Horizontal's documentation app) is built for the first enemy: the raid, the border stop, the complicit gallery. Its protections are on-device and immediate:

- **Encryption at capture.** Photos, videos, and audio are encrypted as soon as they are captured, inside a vault that the phone's regular gallery and file explorer cannot reach. Access requires the app's own PIN, password, or pattern.
- **Camouflage.** The app icon and name can be changed so that someone searching the phone does not find a documentation app at all.
- **Fast destruction.** Files can be deleted in seconds during a raid. This is destruction of your own copies under threat — the legal limits on that are a [seizure-scenario](/guides/device-seizure-and-borders/) question, not a technical one.
- **Offline transfer.** Nearby Sharing (announced live 24 September 2026) moves files between two Tella devices — phone to phone or phone to desktop — over Wi-Fi with end-to-end encryption and no internet connection, designed for shutdowns and monitored networks.
- **Connections are TLS-only.** Tella will not send data to a server without TLS.

**Audit record.** This is the best-audited app in this note. An Open Technology Fund Security Lab engagement (Convocation Research and Design Labs, assessment September–November 2025) produced 24 findings across Android, Android FOSS, iOS, and Desktop; a fix-verification round in June 2026 against Tella iOS 3.1.0 (149) and Android 3.2.0 (244) confirmed remediation of all but three risk-accepted items (CVE-2025-TELLA3-005 Android+iOS, -007 Android, -013 Android+iOS). The audit caught real problems worth knowing about: encryption keys written to the iOS Documents directory (CVE-2025-TELLA3-008) and self-signed certificates without validation (CVE-2025-TELLA3-018) — both fixed and re-verified. Earlier pen-tests: Subgraph Technologies (May 2023, May 2024) and Radically Open Security (August 2024). The app is free, open-source, and available in 25 languages.

**Boundary.** Tella's vault is application-level. A zero-day or a compelled unlock of the OS itself is governed by the device's own encryption posture — see [Device Seizure and Border Crossings](/guides/device-seizure-and-borders/) for Before First Unlock versus After First Unlock, which is why Tella pairs with (not replaces) device hardening.

## Capture-time provenance: ProofMode

ProofMode (Guardian Project, with WITNESS and Okthanks; lineage back to 2013, app on Google Play since February 2017; GPL-3.0-or-later) is the opposite design point from Tella: not a vault but a lightweight background camera app meant to run all the time, adding cryptographic proof to every photo and video without modifying the original media.

How its proof works, from the project's own documentation:

1. On install, the app generates an OpenPGP keypair — a persistent, pseudonymous "proof" identity with no account and no phone number.
2. Each capture is hashed (SHA256) and signed with that key. Proof metadata — device identifiers, sensor snapshots (GPS, Wi-Fi, cell, magnetometer), timestamps — is written to separate sidecar files (CSV) and signed too. The original media file is never modified.
3. Verification compares the pieces independently: PGP identity against device ID, signature against hash, GPS against surrounding Wi-Fi networks.

The project is explicit about its limits, in a NOTICE that has stayed on the page for years: there has been no full technical, security, or legal audit, and the proof metadata and cryptographic chain-of-custody have not yet been tested in court. Treat ProofMode's output as strong corroboration for an analyst, not as a settled evidentiary standard.

**Where ProofMode is going: C2PA convergence.** The project has moved into the C2PA ecosystem as a first-class participant: C2PA 1.x signing via SimpleC2PA (built on the C2PA Rust library), C2PA 2.x mobile SDKs in beta built with Adobe, on-device generation of private keys and self-signed certificates, and — as of a 16 October 2026 guide — support for CAWG Creator Assertions certificates on Android, so a filmer can sign media under a verified identity rather than an anonymous keypair. On 28 October 2026 ProofMode became a "Trusted Camera" on RealReel, a social platform that only accepts verifiably-real media; a 23 October 2026 whitepaper covers bringing ProofMode and Content Credentials into a secure messenger. The ecosystem is converging on: sign at capture, carry the proof in the file, verify anywhere.

## The open standard layer: C2PA Content Credentials

C2PA (Coalition for Content Provenance and Authenticity, a Linux Foundation project; steering committee includes Adobe, Amazon, BBC, Google, Meta, Microsoft, OpenAI, Publicis, Sony, TikTok, and Truepic) publishes the specification behind "Content Credentials." Release cadence is fast: 2.3 on 2026-01-05, 2.4 on 21 April 2026, 2.5 in October 2026.

What the standard actually provides:

- **A manifest bound to the bytes.** The Content Credential is a signed manifest containing provenance data and *hard bindings* — cryptographic hashes (SHA-256) over the asset, with BMFF-based hash assertions (`c2pa.hash.bmff.v3`) for video. If the bytes change without a new manifest, validation fails.
- **Durable credentials via soft bindings.** The specification acknowledges provenance metadata can be stripped — platforms do it, and the C2PA explainer says so plainly ("Yes it can"). The mitigation is soft bindings (watermarks, fingerprints) that let a credential be rediscovered in cloud-hosted copies even after removal from the file itself.
- **Editable but attestable history.** Redaction is supported: a Content-Credential-aware editor can remove sensitive regions or metadata, and the act of redaction is itself recorded, so a human-rights organization can protect a source without silently altering evidence.
- **Trust via PKI plus conformance.** Signers are X.509 certificate holders; since late 2025 a Conformance Program and an official C2PA Trust List distinguish conforming implementers from the earlier interim arrangements. Google's Credentio library (open-sourced 13 August 2026) validates C2PA 2.2/2.4 credentials entirely on-device — media never leaves the machine doing the verification.
- **AI disclosure.** Version 2.5 adds dedicated AI-disclosure machinery, relevant when the "it's AI" claim cuts both ways.

**Adoption scale, honestly stated.** C2PA's February 2026 announcement counts more than 6,000 members and affiliates with live applications, and OpenAI (May 2026) and Google both added Content Credentials to their generated-media pipelines. The weight is on the *generation and publishing* side. Capture-side adoption — the part this note cares about — is exactly where ProofMode, the Starling Lab framework (C2PA plus ledger registration, first real-world implementation with Reuters), and camera-app integrations are still filling in. A standard stamped by its corporate steering committee is also worth interrogating from this library's perspective: the Trust List is a governance point, and "who is allowed to sign credibly" is decided by a coalition, not by the person filming.

**Comparison at the standard level.** ProofMode's native output is decentralized and pseudonymous (your own PGP key, your own sidecars) but untested in court and dependent on key continuity. C2PA is standardized, increasingly machine-readable everywhere, but its default trust anchors are corporate certificates. eyeWitness's app-side metadata capture is similar in spirit to both, but its differentiator is not the file format — it is the custody record, next.

## Custody: eyeWitness to Atrocities

eyeWitness (a partnership between the International Bar Association and LexisNexis; the app marked ten years in July 2025) attacks the third enemy: the gap between capture and court. Its three pillars, from the project's own materials:

1. **Capture with embedded metadata** — the mobile camera app embeds the metadata needed to demonstrate authenticity (time, date, location, alteration state) at the moment of recording.
2. **Custodial chain on receipt** — when footage is submitted, LexisNexis hosts the repository with an access record: who has touched the information from that point forward.
3. **Dossier submission** — eyeWitness catalogues footage and compiles it into dossiers for international and national investigators, including UN bodies and courts.

The trade-off is structural and worth naming for a site that prizes sovereign infrastructure: the custody guarantee rests on a centralized corporate repository. The evidence is strongest in court exactly because a trusted institution vouches for the chain, which is the opposite of self-custody. A filmer choosing eyeWitness is choosing courtroom admissibility over independence; one choosing ProofMode is choosing the reverse. Tella can bridge toward eyeWitness-style workflows through its server connections, but the custody record quality depends on the receiving organization.

## Trade-offs

| Choice | Gain | Cost |
|--------|------|------|
| Capture in Tella rather than the native camera | Encrypted, hidden, deletable under raid | Native camera features (computational photography, night modes) may be weaker; Tella's vault is app-level, not OS-level |
| ProofMode always-on background capture | Proof exists for *everything*, including the unplanned moment | Continuous sensor logging builds a location profile in the proof files; battery/storage cost is the project's stated goal to minimize but not zero |
| PGP pseudonymous signing | No account, no identity leak at capture | Verification depends on the key being held and continuous; no court precedent |
| CAWG verified-identity signing (2026) | Stronger attribution for the footage | Converts pseudonymous proof into identified authorship — a targeted risk if the device is seized |
| C2PA Content Credentials | Standardized, verifiable anywhere, machine-readable | Trust anchors are corporate PKI; soft-binding recovery is implementation-dependent; platforms still strip manifests in practice |
| eyeWitness submission | Institutional chain of custody, dossier advocacy | Footage leaves your control to a centralized repository; trust in LexisNexis hosting is the guarantee |
| Uploading to platforms for reach | Distribution | EXIF and often embedded manifests stripped or mangled; the verifiable copy and the viral copy diverge |

## Attack surface

- **Device compromise defeats all three layers.** A rooted or malware-infected phone can sign fabricated media with the victim's own ProofMode key, or exfiltrate a Tella vault while unlocked. ProofMode's 2017-era design even leaned on device-integrity attestation (Google SafetyNet) to bind signatures to an uncompromised device; the general point stands — provenance chains terminate at device trust.
- **Sensor spoofing.** GPS and network metadata in proof files are inputs from the OS. A spoofed-location capture produces an internally consistent, signed, false record. Multi-source correlation (Wi-Fi against GPS against cell) raises the cost but does not close it.
- **The upload moment.** Tella-to-server and eyeWitness submission both expose network metadata. TLS hides content, not the fact and destination of the connection; route sensitive submissions through Tor or a trusted VPN.
- **Key custody events.** Seizure of a device with an active ProofMode identity hands the adversary the ability to sign future media as the filmer. Key rotation after any compromise event is part of the workflow, not an optional extra.
- **Audit-confirmed class of bug: key and certificate handling.** Tella's 2025–2026 audit found keys in an accessible directory and certificate validation skipped. Both were fixed, but the class is the right thing to watch in every app in this note.
- **Platform stripping is the silent failure.** Evidence that authenticates on the phone can die at the upload button. Keep the original file plus sidecars/manifests in your own offline backup; treat every platform copy as unproven.

## Evidence at a Glance

| Item | Source | Date | What it supports |
|------|--------|------|------------------|
| Tella encrypts at capture, hides files, camouflage, quick delete, offline Nearby Sharing, TLS-only | tella.app product pages | Sep 2026 (Nearby live 2026-09-24) | Capture-time protection feature set |
| Tella audit: 24 findings, 21 remediated by June 2026 fix-verification (iOS 3.1.0/149, Android 3.2.0/244), 3 risk-accepted CVEs | Convocation Research+Design final report; OTF Security Lab | Assessment Sep–Nov 2025, verification Jun 2026 | Independent audit depth and specific fixed/risk-accepted findings |
| Tella earlier audits: Subgraph May 2023 and May 2024; Radically Open Security Aug 2024 | tella.app security-and-privacy | 2023–2024 | Multi-year audit track record |
| ProofMode: PGP keypair per install, SHA256 + signature of media and sensor CSV sidecars, originals unmodified, no account | guardianproject.info app page; proofmode-android README | Current (page live) | Native provenance mechanism |
| ProofMode NOTICE: no full technical/security/legal audit; custody untested in court | guardianproject.info app page | Current (standing NOTICE) | Evidentiary-status boundary |
| ProofMode released to Google Play February 2017; WITNESS/Guardian collaboration | WITNESS blog | 2017-04 | Track record |
| ProofMode C2PA: SimpleC2PA (1.x), 2.x beta SDKs with Adobe; CAWG certificates guide; Trusted Camera on RealReel; messaging whitepaper | proofmode.org blog; guardianproject.info/code/c2pa | 2026-10-16, 2026-10-23, 2026-10-28 | Convergence with C2PA ecosystem |
| C2PA releases: 2.3 (2026-01-05), 2.4 (2026-04-21), 2.5 (Oct 2026); hard bindings, BMFF v3 assertions, soft bindings, redaction, trust list | spec.c2pa.org; c2pa.org announcements | 2026 | Standard mechanics and cadence |
| C2PA explainer: provenance can be stripped; human-rights redaction scenario; no truth judgment | C2PA Explainer (2.4) | 2026 | Standard's own limits and HR use case |
| C2PA: >6,000 members/affiliates with live applications; conformance program late 2025 | c2pa.org 2.3 announcement | 2026-02-09 | Adoption scale |
| Google Credentio: open-source on-device C2PA 2.2/2.4 validator | Google Developers Blog | 2026-08-13 | Local verification is possible without cloud |
| eyeWitness: IBA + LexisNexis; metadata at capture; custody record at LexisNexis-hosted repository; dossiers to investigators | lexisnexisrolfoundation.org; eyewitness.global; IBA ten-year piece | 2025-07-28 (10 years) | Custody model and institutional backing |

## Primary sources

- [Tella](https://tella-app.org/)
- [ProofMode (Guardian Project)](https://guardianproject.info/apps/org.witness.proofmode/)
- [C2PA Content Credentials](https://www.c2pa.org/)
- [eyeWitness to Atrocities](https://www.eyewitness.global/)
