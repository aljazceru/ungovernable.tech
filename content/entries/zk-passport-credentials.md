---
title: "Zero-Knowledge Passport Proofs: ZKPassport and Self"
slug: zk-passport-credentials
type: explainer
pillars: [zk, identity]
readiness: experimental
description: "How ZKPassport and Self generate on-device zero-knowledge proofs over NFC biometric passports to prove age or uniqueness without handing ID scans to brokers."
dek: "Age gates and anti-bot checks normally demand a photo of your passport sent to a third-party KYC vendor. ZKPassport and Self verify the passport's NFC cryptographic signature locally on your phone and output a zero-knowledge proof of a single claim."
updated: 2026-12-28
created: 2026-12-28
origin: original
related: [verifiable-credentials, zk-privacy-applications, building-a-zk-membership-proof, zkemail, proof-of-personhood]
aliases: ["ZKPassport", "Self protocol", "OpenPassport", "NFC passport ZK proofs"]
tags: ["zk", "identity", "credentials", "passports", "age-verification", "privacy", "explainer"]
---

Every modern biometric passport (ePassport, following the ICAO 9303 standard) contains an NFC chip holding your identity fields and a digital signature issued by your national government's Document Signer certificate, chained to a Country Signing Certificate Authority (CSCA). Normally, online age checks and identity verifiers ignore that cryptography and instead demand a webcam selfie and full photo of your document—creating honeypots of stolen IDs.

**Zero-knowledge passport proof** systems turn that existing government signature into a privacy-preserving credential: your phone reads the NFC chip locally, verifies the signature chain, and generates a zk-SNARK proving a narrow statement—such as "holder is over 18," "not from a restricted country," or "unique human"—without ever sending your name, passport number, date of birth or photo to the verifier.

## Two Active Open-Source Implementations

### ZKPassport

- **[zkpassport.id](https://zkpassport.id/)** ([zkpassport/zkpassport-packages](https://github.com/zkpassport/zkpassport-packages)): Provides mobile SDKs (iOS, Android, React Native), TypeScript verification SDKs, and an on-chain certificate registry (`registry-contracts`, `registry-sdk`, `registry-explorer`) tracking public government CSCA certificates.
- **Design focus:** Local on-device proof generation so raw passport data never leaves the user's phone, paired with selective disclosure of specific attributes (age threshold, nationality, expiry) and scoped nullifiers for Sybil resistance.

### Self (formerly OpenPassport)

- **[self.xyz](https://self.xyz/)** ([selfxyz/self](https://github.com/selfxyz/self)): An open-source identity wallet and developer monorepo that generates zk-SNARK proofs from NFC biometric passports as well as supported national ID cards and Aadhaar documents.
- **Design focus:** Supports both off-chain and smart-contract verification for use cases including anti-bot checks, Sybil-resistant voting/funding, wallet recovery and selective attribute checks without revealing underlying personal data.

## Honest Trade-Offs and Trust Assumptions

Zero-knowledge passport proofs are strictly better than uploading raw passport photos to a data broker, but they are **not** trustless or universally sovereign:

- **Government PKI dependency:** Security rests on the integrity of national CSCAs and the accuracy of the certificate registry mapping countries to public keys. If a registry omits a country's current CSCA, holders of those passports cannot generate valid proofs; if a compromised government mints fraudulent ePassports, proofs reflect that issuer's authority.
- **Exclusion by hardware and document:** Roughly half the world's population does not hold an NFC biometric passport (or a phone with working NFC). Relying on ePassports as a universal "proof of personhood" excludes billions of people.
- **Linkability depends on nullifier design:** If a protocol uses a global, static nullifier derived from the passport signature, different verifiers can collude to link all of a user's proofs together. Properly scoped per-application (domain-separated) nullifiers mitigate cross-site tracking, so inspect the verifier's scope before generating a proof.
- **Does not legitimize mandatory ID gates:** Minimizing data leakage at an age-verification or KYC checkpoint is valuable harm reduction, but normalizing cryptographic identity checks across the open web still shifts defaults toward permissioned access.

For related cryptographic approaches, see [Verifiable Credentials](/kb/verifiable-credentials/), [ZK Privacy Applications](/kb/zk-privacy-applications/) and [ZKEmail](/kb/zkemail/).
