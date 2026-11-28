---
title: "GlobaLeaks"
slug: globaleaks
type: deep-dive
pillars: ["anonymity", "endpoint"]
readiness: usable
description: "GlobaLeaks is open-source whistleblowing software with Tor onion access: what it protects, where its trust boundaries sit and what operators must do."
dek: "Free and open-source whistleblowing software that lets anyone run a secure, anonymous reporting platform. It is the most widely deployed whistleblowing tool outside large newsrooms — over 10,000 public entities in Italy alone, and more than 30,000 organisations worldwide by the project's own count. Not legal advice."
updated: 2026-11-14
created: 2026-11-14
origin: vault
source: "08-Mix-Networks/GlobaLeaks.md"
aliases: ["globaleaks", "whistleblowing platform", "anonymous reporting", "secure whistleblowing"]
tags: ["mix-networks", "tor", "anonymity", "censorship-resistance", "deep-dive"]
related: ["securedrop", "onionshare", "tor", "documenting-abuses"]
---

This library already names SecureDrop in [Tor](/kb/tor/), [Metadata Resistance](/kb/metadata-resistance/) and [Briar](/kb/briar/), and OnionShare in one mixnet weekly; GlobaLeaks had no entry anywhere, despite being the platform Italy's anti-corruption authority and thousands of municipalities actually run.

Two framings need separating before anything else, because they are frequently conflated. **Anonymity** is the claim that the platform cannot identify who submitted a report; that depends on Tor and on operational discipline by the whistleblower. **Confidentiality** is the claim that the platform's operator cannot read the report content; that depends on the encryption protocol and on the key-management configuration. GlobaLeaks supports both, but they are configured independently, and the project's own threat-model documentation is organised around exactly this distinction.

## What it is

GlobaLeaks is a server-side application — a Python backend exposing a REST API plus a TypeScript client — that any organisation can install on its own hardware or in its own cloud account. The current stable release is **5.0.101**, published 2026-10-28, with a matching `v5.0.101-docker` tag the same day. The project follows a declared biannual major-release cycle targeting June and December, with security patches shipped outside that cycle.

The feature set is deliberately wider than "submit a file":

- Anonymous submission with a **16-digit receipt** (a phone-number-shaped random secret) as the whistleblower's only credential.
- **Bidirectional anonymous messaging** between whistleblower and recipient, with comments on closed reports until expiry.
- A **questionnaire builder** — recipients define the questions asked, with typed questions, mandatory-answer enforcement, scoring and screening rules computed on the backend.
- **Attachment upload** with extension blocking, antivirus and per-report encryption.
- **Roles**: administrator, recipient, and (from 5.0.96) step-up confirmations for destructive operations; plus analyst and custodian roles for delegated triage and identity-access approval.
- **Multi-tenancy**: one installation can host many isolated reporting sites ("contexts" and "tenants") with their own domains, sign-up modules, branding and languages.
- **Case management**: statuses and sub-statuses, labels, reminders, and a workflow that distinguishes a *tip-off* (may be anonymous, no follow-up required) from a *formal report* (must be followed up, cannot be anonymous).
- **Optional voice messages**, anonymised client-side before upload.
- **Audit log**, and GDPR-oriented retention controls.
- Localisation into more than 70 languages including right-to-left scripts.

Licensing is AGPLv3 with additional terms permitted under section 7, which the project describes as being designed to make whistleblowers aware of the technology they are using and to push administrators to keep installations updated. The project is recognised by the Digital Public Goods Alliance registry, and its sponsor is Whistleblowing Solutions Impresa Sociale.

**What it is not.** It is not a messaging system, not a file-sharing tool, and not an anonymous network. It is a single-server application that *uses* Tor. Its anonymity properties are inherited from Tor; its confidentiality properties are its own. It also does not try to be a SecureDrop: there is no air gap, no dedicated viewing station, and no requirement for separate hardware.

## The trust model, stated by the project

GlobaLeaks' own threat-model documentation is unusually honest, and it is worth reading as the primary source rather than as marketing.

**Three user roles.** The **whistleblower** submits a report; the **recipient** receives and analyses it and is trusted in good faith for confidentiality; the **administrator** configures and secures the platform but, per the documentation, "do not have direct access to reports". In multi-tenant deployments a tenant administrator is further scoped.

**Two anonymity levels.** *Anonymous* means the user reached the platform through Tor Browser and followed best practice; *Confidential* means they used an ordinary browser, so a third party may have logged their IP address, while the platform still protects the content of the communication. The platform always displays the user's current anonymity status, and administrators may *enforce* Tor Browser usage for submissions.

**Two communication-security levels.** *High* means Tor with end-to-end encryption to the platform. *Medium* means HTTPS with end-to-end encryption — where a third party capable of re-issuing TLS certificates could eavesdrop. The documentation recommends Tor over HTTPS specifically because it resists selective interception and censorship aimed at a particular whistleblower or department.

**Three identity-disclosure levels.** *Undisclosed*, *optionally disclosed* (an anonymous tip-off may get no follow-up; a formal report must), and *disclosed*. A whistleblower who started undisclosed may disclose later; this cannot be undone.

**Data at rest.** Questionnaire answers are encrypted in the database with per-user and per-report keys; attachments are encrypted on the filesystem with the same scheme; email notifications are PGP-encrypted when recipient keys are available, and are otherwise sanitised and rate-limited against flooding. The project states plainly that it does not log IP addresses.

**The one honest admission about metadata.** GlobaLeaks does **not** strip metadata from uploaded files by default, because metadata is treated as part of the original evidence that should be preserved. The documentation recommends recipients print documents and hand over hard copies when redaction matters, and points to the `mat2` Metadata Anonymization Toolkit.

## The encryption protocol

GlobaLeaks implements its own protocol rather than relying on a standard encrypted-article scheme, and it documents the design rationale: it was developed with the Open Technology Fund as a deliberate trade-off between security and usability, intended to be reasonable against backend compromise and brute-force decryption.

**Primitives.** Asymmetric encryption uses **libsodium SealedBox** (Curve25519, XSalsa20, Poly1305). Symmetric encryption uses **libsodium SecretBox** (XSalsa20, Poly1305). Files use **libsodium SecretStream**, with about 5% random padding to obscure exact file size.

**Key hierarchy.** Each user gets a Curve25519 keypair generated server-side at first login; the private key is stored on the backend encrypted under a secret derived from the user's password with **Argon2id**, with parameters requiring 128 MB of memory and 1 second of computation per login. Each report gets a fresh 256-bit data key; a copy of it is wrapped to each involved user's public key. The whistleblower is authenticated by a 16-digit receipt rather than a password, and their report key is wrapped to that receipt-derived secret.

**Key recovery and key escrow.** Every user gets an *account recovery key*, and the private key is additionally wrapped under a randomly generated recovery key that is itself stored encrypted on the backend and printable by the logged-in user. This is a usability trade with a security cost, stated in the documentation: if a user loses both password and recovery key, access is unrecoverable unless the operator has enabled **key escrow**, in which case an administrator holding the escrow key can decrypt that user's data. The project recommends enabling escrow to protect whistleblowers against recipient death or internal conflict — and explicitly advises *against* it where only recipients should be able to read submissions.

**Passwords.** Argon2 with 16 iterations and 128 MB of RAM, per-user salts for staff and a per-system salt for whistleblowers, with SHA-256 over the derived key. Passwords are scored Strong / Acceptable / Insecure and weak ones are refused; failed logins impose a slowdown of up to 60 seconds; 2FA is TOTP per RFC 6238 with 160-bit secrets and can be enforced by administrators.

## Application-level hardening

The 5.0.x documentation and code show a platform that treats the browser as hostile:

- **No cookies and no persistent local storage** for authentication, which removes CSRF as a class.
- Session identifiers are 256-bit random values passed in a custom `X-Session` header, with a 30-minute inactivity timeout. Session keys live encrypted client-side; the server retains only a SHA-256 hash.
- **Session binding (added in 5.0.96).** The session ID is bound to a client-held key pair, and every request carries a per-request proof-of-possession adapted from OAuth 2.0 DPoP (RFC 9449), turning the session into a sender-constrained credential so a captured session ID is useless without the private key that never leaves the browser. The documentation names the threat it defends against: a malicious extension or injected script reading the in-page session ID, a TLS-terminating proxy logging request headers, and forensic traces left on a client device.
- **Strict CSP** with Trusted Types and DOMPurify registered as a Trusted Types policy, plus a strict input-validation regex layer on the backend and a 1 MB request payload cap.
- **SQLite hardening**: `secure_delete=ON`, `auto_vacuum=FULL`, `trusted_schema=OFF`, `SQLITE_DBCONFIG_DEFENSIVE=ON`, double-quoted string literals disabled, triggers and views disabled, and a custom authoriser permitting only a small instruction set.
- **Sandboxing**: iptables rules restricting inbound traffic to 80/443, outgoing connections optionally routed through Tor, an AppArmor profile, and a dedicated unprivileged `globaleaks` user and group.
- **Proof of work** (hashcash) on every user session, using Argon2id with one iteration and 1 MB of RAM, plus rate limits of 5 requests per second per session and per-hour thresholds on logins, reports and attachments.
- **Secure file deletion**: three overwrite passes (zeros, ones, random) executed by a periodic scheduler.
- **Voice anonymisation**: a channel vocoder running entirely in the browser via the Web Audio API. It discards pitch and glottal excitation rather than warping them, and applies a per-recording non-affine frequency warp. The documentation is explicit that this is best-effort signal processing, effective against human recognition and naive speaker verification but only moderate against a strong, informed adversary.
- **Crawler policy**: `robots.txt` allows crawling of the home page only, `X-Robots-Tag: noarchive` is injected, and projects that must stay hidden can be configured for `noindex`.

Two operational warnings in the documentation are worth repeating because they contradict common deployment habits: **reverse proxies in front of the application are discouraged** (they interfere with the anonymity and confidentiality measures), and **advanced traffic analysis is not mitigated** — an observer can classify user roles from traffic patterns even without decrypting anything, which is why pluggable transports are recommended.

## Audit history

Six independent audits since 2013, all published in full, plus a seventh in 2024 and an eighth in 2026 — the last of which is the most interesting document in this area.

| Year | Auditor | Scope |
|------|---------|-------|
| 2013 | iSecPartners | Architecture audit |
| 2013 | Cure53 | Web security audit |
| 2014 | LeastAuthority | Source code audit |
| 2018 | SubGraph | Overall audit |
| 2019 | Radically Open Security | Crypto audit, multi-tenancy audit, overall audit |
| 2022 | Radically Open Security | Server source code, client pentest, OpSec for whistleblowers and administrators |
| 2024 | ISGroup | Surface analysis and network penetration test |
| 2026 | ISGroup | Source code audit under an LLM-equipped adversary model |

**The 2019 audit** found 2 High, 4 Elevated, 8 Moderate and 10 Low issues. The two High ones were a multi-tenancy failure — a tenant administrator could issue requests as the root administrator and other tenant administrators, giving full control of the application and access to highly sensitive information — and the fact that SSL/TLS connections did not verify remote certificates. Elevated findings included the `shorttitle` field being stored unencrypted even when encryption was enabled, and an installation script reporting information to a server controlled by the project. The auditors found no vulnerabilities in the protocol design itself and specifically praised the Curve25519 / Argon2id / XSalsa20-Poly1305 stack. Most issues were fixed in 3.11.50.

**The 2022 audit** found 0 Critical, 0 High, 10 Elevated, 8 Moderate and 8 Low issues, and the auditors recorded that all findings were addressed in release 4.10.0. Two Elevated findings are worth remembering as *design* issues rather than bugs: the frontend updated the page title from user activity, which left the last activity in browsing history, and administrators could download TLS private keys without SSH root access, which would allow network interception of more powerful sessions.

## The 2026 audit: LLMs as the adversary

The 30 July 2026 ISGroup report, "What Can an Attacker Find With an LLM?", is the most methodologically interesting document in the whistleblowing-software space, and worth reading in full.

**The premise.** Classical source-code auditing models a particular opponent: an expert, working by hand, bounded by time. ISGroup's engagement measured a second figure — an adversary whose capacity to read and reason about code is rented through commercial LLMs, who can hold an entire repository in view at once and iterate across dozens of vulnerability classes for the cost of a modest cloud bill. The assumed attacker has nothing an ordinary member of the public lacks: full read access to a public repository, an account with a frontier-model provider, time measured in hours to days, and a budget measured in API usage.

**The method.** Discovery and validation were kept strictly apart. Models acted as independent vulnerability-research workers constrained by a written threat model and an issue template, and no candidate counted without concrete repository evidence; human reviewers owned verification, deduplication, exploitability analysis, severity and inclusion. Coverage was driven by the MITRE CWE Software Development view (CWE-699) as a fixed scaffold: 40 weakness categories spanning 445 enumerated child entries, mapped to 399 distinct CWEs, each category an independent run against the full repository. The harness was OpenAI Codex via CLIProxyAPI and OpenRouter, with versions and reasoning profiles pinned so runs stayed comparable.

**The cost.** Roughly 12,000 model requests and 1.24 billion tokens across four models, for about USD 3,140 of model spend: about USD 38 per reportable record and about USD 77 per vulnerability or DoS finding, before human validation effort. The high-reasoning model was a minority of token volume but the majority of spend (GPT-5.5 Pro at high reasoning: 90 M tokens, roughly USD 2,000, 61.9% of spend; GPT-5.5: 1,080 M tokens, USD 904, 30.2%; Claude Sonnet 4.6: 60 M tokens, USD 184, 6.2%; Claude Opus 4.8 for targeted supporting analysis).

**The result.** From 110 triaged candidate records, 41 vulnerability or denial-of-service findings, 42 hardening observations and 27 non-finding candidates — a non-finding rate of 24.5%. Severity across the full dataset: 2 High, 15 Medium, 25 Low, 42 Info, 26 None.

Two High findings, both about turning a foothold into ownership:

- **F-009 — session holder changes account password.** The password-change endpoint accepted a new password for the authenticated session without verifying the current password. The Angular client collects and sends the current password, and the backend accepts operation arguments as a generic dictionary and ignores the supplied current value entirely. Any actor with a live session could rotate the account password without knowing it, and on encrypted deployments re-key the victim's private material to a password the attacker chose.
- **F-010 — disabled user resets into account.** A user an administrator had disabled could walk back in through the reset flow.

The Medium findings cluster in the same place: a confirmation code could be brute-forced to strip 2FA or reveal the recovery key (F-029), one valid TOTP code could be replayed into two sessions (F-027), and outbound mail could be intercepted because the SMTP certificate was never checked against the mail host (F-025).

**The findings that matter most for this library** are the internal-adversary ones, because they break the platform's core promise from the inside:

- **F-001 (Medium)** — a recipient could recover a masked whistleblower attachment through the report-export path.
- **F-065, F-103, F-105 (Medium)** — every screen on which people choose or approve one another (a recipient granting access, a whistleblower picking a recipient, a custodian approving an identity request) identified people only by a *display name that any recipient can change*. In the worst case a custodian can be induced to disclose a source's identity to the wrong person.
- **F-050 (Medium)** — a recipient's session bound to a network-restricted tenant could be redeemed through a more permissive one and shed those controls.
- **F-109 (Medium)** — a tenant administrator could push attacker-controlled questionnaire content into another tenant's intake.
- **F-044, F-047, F-053** — report export, redaction creation, and recipient file operations completed with no attributable audit record. For software whose output may become evidence, the log is part of the product.

**The report's own recommendations to adopters** are the operational core of this note: configure for the threat model you actually face, because many properties depend on deployment choices and the strongest confidentiality posture is not always the default one; stay current, because coordinated disclosure only protects operators who upgrade; and treat source availability as attacker capability — the economics in the report apply to running systems as much as to source code.

## Remediation cadence

The project's changelog shows the audit findings being absorbed into releases rather than sitting in an advisory list, which is the observable form of a mature disclosure process:

- **5.0.94** (reviewed snapshot of the 2026 audit, 2026-05-31): hashed password-reset, email-change and sign-up activation tokens at rest; minimised the in-memory lifetime of the cleartext whistleblower receipt; avoided local session storage; enforced tenant isolation; fixed a directory-traversal sibling-prefix bypass; hardened the systemd sandbox; pinned dependencies and GitHub Actions to commit SHAs; backported CVE-2024-41671.
- **5.0.96** (2026-06-28): DPoP proof-of-possession session binding (RFC 9449); tenant isolation and ownership enforcement; session revocation on admin update, password change and deletion; step-up confirmation for user, context and tenant deletion; 2FA confirmation on voluntary password change; serialised TOTP one-time-use verification; masked recipient and whistleblower files through redaction and excluded masked files from report exports; restricted recipient files to their author; audit logging extended to file access, exports and redactions; rate limits on sign-up, support, password reset and email change; per-IP rate limiting skipped for Tor traffic; SMTP certificate verified against the hostname; CSV export formula prefixes escaped; Tor-only platforms bind high ports to loopback and fail closed when web reachability is unknown.
- **5.0.99** (2026-07-26): disabled recipients excluded from selection and delivery; whistleblower-identity access authorisation made definitive and tenant-scoped; active maskings applied to the report listing to prevent a redaction bypass; all redactions applied on consumption; answer-tree recursion depth bounded; authtoken usage restricted; the encryption setting can no longer be lowered through the node settings API; secure deletion overwrites the whole file.
- **5.0.101** (2026-10-28): the SMTP password is never returned through the API; recipients' messages can be masked and redacted as well as whistleblowers'; `/run/globaleaks` mounted as a private tmpfs in the Docker examples.

Note what the sequence shows: the two High 2026 findings map onto the 5.0.96 changes (2FA confirmation on voluntary password change, session revocation, TOTP serialisation) — and the ISGroup report states that the most critical items were addressed ahead of the public release, with verification of those fixes outside the engagement's scope.

## Deployment reality

Adoption is the strongest single argument for the platform, and the numbers come from the project and from EU institutional sources:

- The project states adoption by **more than 30,000 organisations worldwide**, in over 70 languages.
- Its anti-corruption use-case page states that GlobaLeaks powers whistleblowing solutions used by **over 10,000 public entities in Italy** — ministries, municipalities, universities, hospitals, judicial and security institutions — including the National Anti-Corruption Authority (ANAC), the Agency for Digital Italy (AgID) and the National Cybersecurity Agency (ACN), delivered largely through *WhistleblowingPA*, a free public digital service for Italian public administrations.
- The European Commission's Interoperable Europe portal quotes Giovanni Pellerano of the project as saying "We now serve 7,000 public agencies in Italy alone… all under the EU whistleblower directive", and describes it as used by over 30,000 organisations. The two Italian figures the project and the Commission publish — 10,000 and 7,000 — are not reconcilable from the sources, so treat both as claims rather than measurements.
- Beyond Italy: Spain (more than 300 public institutions, including Barcelona City Hall and the Valencian Antifraud Authority), Germany's Federal Office of Justice, Greece's National Transparency Authority, Denmark's Data Protection Authority, and Madagascar's BIANCO.
- Transparency International has recommended GlobaLeaks among available anti-corruption whistleblowing solutions since 2020, and the platform is documented as adhering to ISO 37002:2021, EU Directive 2019/1937, GDPR and ISO/IEC 27001:2022.

The project also describes itself as compliant with EU Directive 2019/882 (the European Accessibility Act) and WCAG 2.2 — the kind of detail that matters for a platform that must be usable by a frightened member of the public on an old phone.

## Comparison with the alternatives this library already covers

| | GlobaLeaks | SecureDrop | OnionShare |
|---|---|---|---|
| Purpose | Full whistleblowing workflow: questionnaires, two-way anonymous messaging, case management, multi-tenancy | Submission and journalist reply for a newsroom | One-shot file, site or chat sharing |
| Hardware | One server (or container); no air gap | Application + monitor server, dedicated 4-NIC firewall, air-gapped Secure Viewing Station, Tails workstations, transfer/export USB sticks | None — runs on the sharer's own machine |
| Anonymity of the source | Tor Browser recommended; anonymity enforced at configuration level | Tor only, by design | Tor only, by design |
| Where the content is decrypted | On the recipient's side, after unwrapping the report key per user | On the air-gapped viewing station, manually, via USB | On the recipient's side |
| Instance management | Single or multi-tenant, web admin, questionnaire builder | Single newsroom, journalist workstation per staffer | None — one-shot |
| Audit record | Built-in audit log, case management, retention controls | Submission timestamps and transfer logging | None |
| Latest release seen | 5.0.101 (2026-10-28) | 2.16.2 (2026-10-29) | 2.7.2 (2026-11-07) |

The honest summary: **SecureDrop buys separation with hardware and operational labour**; GlobaLeaks buys reach, multilingual accessibility, case management and a low-cost installable footprint, at the price of a single trust domain unless you add the optional PGP-and-air-gap workflow; **OnionShare is a tool, not a platform** — it shares once and keeps nothing.

## Trade-offs

| Choice | Gain | Cost |
|--------|------|------|
| Tor Browser instead of HTTPS | Source unlinkability and resistance to targeted blocking | Whistleblower must install and use Tor correctly; the platform then carries Tor's own exposure |
| Enable key escrow | Whistleblower data survives recipient death or internal conflict | An administrator holding the escrow key can decrypt user data — the exact capability the platform exists to prevent |
| Rely on per-report encryption and recipient-side unwrapping | Server compromise does not directly yield plaintext | Requires recipients to decrypt on their own machines; an operator reading the database sees ciphertext |
| Keep default 90-day retention | A compromise exposes little | Long-running investigations lose their material; extending retention raises both risk and exposure |
| Run the platform yourself | Full control of infrastructure, logs, retention, keys | You own patching, TLS, backups, and the burden of a compromised host |
| Delegate to a hosted provider (e.g. via WhistleblowingPA) | No operations burden; compliance templates included | The provider becomes a party in the trust model |
| Use the integrated file viewer | Safer opening of a limited set of file types in the browser | Still not an air gap; recipients are told to use dedicated machines and offline analysis for real risk |
| Voice messages with client-side anonymisation | Whistleblowers can speak without exposing their voice | Best-effort against a strong adversary; prosody still carries identity |

## Attack surface

- **Session theft.** A stolen session was the pivot for the highest-severity 2026 finding; 5.0.96's DPoP binding is the mitigation, and it is a recent one — check the running version.
- **The display-name problem.** Approval and selection interfaces keyed on mutable names (F-065, F-103, F-105) can be steered by an adversary who controls a name. Stable identifiers are the fix the auditors asked for; verify they exist in the running version.
- **Operator-side authority.** Tenant administrators, custodians and administrators are internal adversaries. Key escrow, tenant isolation and identity-access authorisation are the controls; each has been broken and re-fixed within the last two years.
- **Traffic analysis.** Role classification from traffic shape is explicitly out of scope; use pluggable transports where the adversary is a censor.
- **File metadata.** Not stripped by default, by design. Treat every attachment as identifying until a recipient checks.
- **Malware in attachments.** The platform cannot stop a recipient being targeted by a malicious file; the documented mitigation is dedicated laptops, offline analysis, QubesOS or Tails, and current antivirus.
- **DoS.** A platform that is deliberately public-facing and identity-free is a spam target; hashcash proof-of-work and per-hour thresholds are the mitigations, and the 2026 report lists a dozen DoS findings in the same class — public uploads, tokens, sessions, mail spool, proof-of-work validation, identity-request floods.
- **Supply chain and configuration drift.** Multi-tenancy means one bad tenant setting can affect another tenant; the platform recommends dedicated hardware per sensitive instance and warns against reverse proxies.
- **Backup and restore.** Backups of a whistleblowing platform contain the material; the 2022 audit recorded local-backup archive exposure and clobbering of symlink targets among its hardening items.

## Evidence at a glance

| Item | Source | Date | What it supports |
|------|--------|------|------------------|
| Stable release 5.0.101; Docker tag v5.0.101-docker | GitHub releases feed, globaleaks/globaleaks-whistleblowing-software | 2026-10-28 | Current release and its date |
| Biannual major release cycle targeting June and December | docs.globaleaks.org/en/stable/technical/roadmap.html | Current | Release-policy claim |
| AGPLv3 with section 7 additional terms; Digital Public Good | GitHub README; Digital Public Goods registry | Current | Licence and governance |
| "More than 30 000 organizations" adopted worldwide; 70+ languages | globaleaks.org home page | Current | Project's own adoption claim |
| Over 10 000 public entities in Italy; ANAC, AgID, ACN; WhistleblowingPA | globaleaks.org/usecases/anti-corruption | Current | Institutional deployment claim |
| "We now serve 7 000 public agencies in Italy alone… over 30.000 organisations worldwide" | European Commission, Interoperable Europe portal | 2026 | Independent corroboration of scale |
| Spain 300+ public institutions; Germany Federal Office of Justice; Greece NTA; Denmark DPA; Madagascar BIANCO | globaleaks.org/usecases/anti-corruption | Current | International footprint |
| Users matrix, anonymity matrix, communication-security matrix, identity-disclosure matrix, data-security matrix | docs.globaleaks.org/en/stable/technical/security/threat-model.html | Current | The project's own trust model |
| No metadata stripping by default; mat2 recommended; print-and-hand advice | same | Current | Metadata stance |
| Reverse proxies discouraged; advanced traffic analysis not mitigated | same | Current | Documented limits |
| SealedBox / SecretBox / SecretStream; Argon2id 128 MB, 1 s; per-user and per-report keys; 16-digit receipt | docs.globaleaks.org/en/stable/technical/security/encryption-protocol.html | Current | Encryption design |
| Key recovery key; optional key escrow, with the project advising against it for recipient-only access | same | Current | Key-management trade-off |
| No cookies; 256-bit session ID in X-Session header; 30-minute timeout; DPoP binding per RFC 9449 | docs.globaleaks.org/en/stable/technical/security/application-security.html | Current | Session design and hardening |
| Argon2 passwords 16 iterations / 128 MB; TOTP RFC 6238; 60-second failed-login slowdown; hashcash PoW Argon2id 1 iteration / 1 MB; 5 req/s | same | Current | Authentication and DoS controls |
| SQLite hardening: secure_delete, auto_vacuum FULL, trusted_schema OFF, DEFENSIVE ON, triggers/views off | same | Current | Storage hardening |
| Client-side voice vocoder; best-effort against strong adversaries | same | Current | Voice anonymisation limits |
| 2019 audit: 2 High, 4 Elevated, 8 Moderate, 10 Low; tenant-isolation break; no certificate verification; protocol design sound | Radically Open Security / Open Technology Fund report, 2019 | 2019-12-13 | First deep audit and its findings |
| 2022 audit: 0 Critical, 0 High, 10 Elevated, 8 Moderate, 8 Low; all findings addressed in 4.10.0 | Radically Open Security report, 2022 | 2022-08-18 | Second deep audit |
| 2026 LLM-assisted audit: 12 000 requests, 1.24 B tokens, ~USD 3 140; 110 candidates → 41 vuln/DoS, 42 hardening, 27 non-findings; 2 High, 15 Medium, 25 Low, 42 Info, 26 None | ISGroup, "What Can an Attacker Find With an LLM?", public release | 2026-07-30 | Method and shape of the LLM-adversary audit |
| F-009 session holder changes account password; F-010 disabled user resets into account | same, Ch. 7 | 2026-07-30 | The two High findings |
| F-001 masked attachment recoverable via export; mutable-name selection F-065/F-103/F-105; tenant escape F-050; no audit trail for export/redaction/file ops | same, Ch. 8 and 10 | 2026-07-30 | Internal-adversary attack surface |
| 5.0.94–5.0.101 security enhancements following auditors' suggestions | Project CHANGELOG | 2026-05-31 → 2026-10-28 | Remediation cadence |
| SecureDrop 2.16.2; dedicated hardware, air-gapped Secure Viewing Station, 4-NIC firewall, Tails workstations | securedrop.org docs, hardware page; GitHub releases | 2026-10-29 | Contrast in isolation model |
| OnionShare 2.7.2; one-shot sharing, chat, hidden service | onionshare.org; GitHub releases | 2026-11-07 | Contrast in scope |

## Primary sources

- GlobaLeaks project documentation — [docs.globaleaks.org](https://docs.globaleaks.org/en/stable/) (stable): threat model, application security, encryption protocol, features, roadmap, security audits.
- GlobaLeaks CHANGELOG — [CHANGELOG on GitHub](https://github.com/globaleaks/globaleaks-whistleblowing-software/blob/stable/CHANGELOG).
- ISGroup, "What Can an Attacker Find With an LLM? An LLM-Assisted Source-Code Review of GlobaLeaks Whistleblowing Software", version 1.0, public release, 30 July 2026 — [globaleaks.org/docs/pt/2026-isgroup.pdf](https://www.globaleaks.org/docs/pt/2026-isgroup.pdf).
- Radically Open Security, "Penetration Test Report — GlobaLeaks", for Open Technology Fund, 13 December 2019 — [globaleaks.org/docs/pt/2019-radicallyopensecurity.pdf](https://www.globaleaks.org/docs/pt/2019-radicallyopensecurity.pdf).
- Radically Open Security, "Penetration Test Report — GlobaLeaks", 18 August 2022 — [globaleaks.org/docs/pt/2022-radicallyopensecurity.pdf](https://www.globaleaks.org/docs/pt/2022-radicallyopensecurity.pdf).
- GlobaLeaks home page and anti-corruption use-case page — [globaleaks.org](https://www.globaleaks.org/).
- European Commission, Interoperable Europe portal, "GlobaLeaks empowers whistleblowers".
- Freedom of the Press Foundation, SecureDrop documentation, "Hardware" — [docs.securedrop.org](https://docs.securedrop.org/en/stable/).
