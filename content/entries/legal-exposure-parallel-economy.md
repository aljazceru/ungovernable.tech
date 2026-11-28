---
title: "Legal Exposure of the Parallel Economy"
slug: legal-exposure-parallel-economy
type: explainer
pillars: ["money"]
description: "Where the AML and tax rules bind people trading outside regulated finance, what has been enforced and what each observer can see. Not legal advice."
dek: "Anyone trading value outside the regulated financial system is subject to two regimes at once: an AML regime that makes the plumbing a crime scene, and a tax regime that makes the plumbing a reporting source. This note maps who the rules bind, where they bind, what has actually been enforced as of 2026-11-27, and what is visible to which observer. It is not legal advice; jurisdictions differ and enforcement is discretionary."
updated: 2026-11-27
created: 2026-11-27
origin: vault
source: "06-Financial-Sovereignty/Legal Exposure of the Parallel Economy.md"
aliases: ["legal-exposure-parallel-economy", "KYC", "AML", "travel rule", "P2P enforcement", "crypto tax reporting"]
tags: ["financial", "privacy", "kyc", "tax", "self-custody", "overview"]
related: ["parallel-polis-and-agorism", "stablecoin-issuer-risk", "compare-p2p-bitcoin-acquisition", "bitcoin-self-custody"]
---

Companion notes: [P2P Markets over Nostr and Lightning](/kb/p2p-markets-nostr-lightning/) for the trade tools, [Bitcoin Contracts and Escrow](/kb/bitcoin-contracts-and-escrow/) for escrow without courts, [Stablecoin Issuer Risk](/kb/stablecoin-issuer-risk/) for freeze power, [Parallel Polis and Agorism](/kb/parallel-polis-and-agorism/) for the political frame this note gives an enforcement record. Facts below were read from FATF, EUR-Lex, EBA, FinCEN/Federal Register, IRS, OECD, DOJ, OFAC and German BMF primary documents in November 2026.

## Summary

The exposure of a counter-economy participant is not symmetric across the stack. The on-chain leg of a P2P bitcoin trade is public but pseudonymous. The fiat leg — the bank transfer, the payment app, the cash deposit — is where names attach, and it is the leg regulators can actually reach. Everything the state does about crypto AML is aimed at the chokepoints: the exchanges and other VASPs that touch fiat, and, increasingly, at the operators of the privacy plumbing itself.

Checked 2026-11-27:

| Item | State | Date |
|------|-------|------|
| FATF R.15 (VASP standard) | 85 jurisdictions had travel-rule implementing guidance in 2025, up from 65 in 2024 (6th Targeted Update) | 2025 |
| FATF 7th Targeted Update | 83% of surveyed jurisdictions have passed travel-rule legislation, up from 73% | 2026 |
| FATF R.16 revision | Recast as "Payment transparency"; USD/EUR 1,000 standardised info threshold for cross-border payments; effective by end of 2030; VA travel rule stays in INR.15 | revised 2025-06-18 |
| EU travel rule | Regulation (EU) 2023/1113 applies from 2024-12-30; no de minimis for originator/beneficiary info; CASP must assess self-hosted-address ownership above EUR 1,000 | in force |
| FinCEN unhosted-wallet NPRM (Dec 2020) and §311 CVC-mixing NPRM (Oct 2023) | Both withdrawn effective 2026-10-06 (91 FR 63513) | withdrawn 2026-10-06 |
| Tornado Cash SDN designation | Fifth Circuit held immutable smart contracts are not "property" (Van Loon, 2024-11-26); OFAC delisted 2025-03-21; designation set aside by court order 2025-04-28 — Treasury reserved the right to re-designate | delisted 2025-03-21 |
| Alexey Pertsev (Tornado Cash dev, NL) | Convicted money laundering, 64 months (2024-05-14); conditional release under electronic monitoring 2025-02-07; appeal pending, no ruling as of 2026-11-12 | conviction standing |
| Roman Storm (Tornado Cash dev, US) | Convicted 2025-08-06 on the §1960 unlicensed money-transmitting conspiracy count; jury deadlocked on money-laundering and sanctions counts; retrial set 2027-04-26; acquittal motion undecided | pending |
| Samourai Wallet founders | Rodriguez sentenced to 60 months (2025-11-06), Hill to 48 months (2025-11-19); $237.8m forfeiture order, $6.37m fees paid | sentenced |
| Bitcoin Fog (Roman Sterlingov) | D.C. Circuit affirmed convictions and venue 2025-09-25; DOJ now cites it against Storm | affirmed 2026-09-25 |
| US broker reporting | Form 1099-DA: custodial brokers report gross proceeds from 2025-01-01 sales, basis from 2026-01-01; kiosks are brokers; PDAP $600 de minimis; non-custodial DeFi front-ends excluded, relief to 2027 sales (Notice 2025-3) | phased in |
| CARF / DAC8 | 76 jurisdictions committed; first-wave (46) collect from 2026-01-01, first exchanges 2027; EU DAC8 applies from 2026-01-01, first reports 2027; US in the 2029 wave | rolling |
| Germany | §23 EStG one-year Haltefrist and €1,000 Freigrenze (cliff, not allowance) confirmed by BMF circular 2025-03-06; draft bill of 2026-09-30 would end the one-year exemption for assets bought from 2027 | current |

## Two regimes, two very different failure modes

**The AML regime is criminal law aimed at intermediaries, and increasingly at authors.** FATF Recommendation 15 (2019) obliges countries to license or register VASPs, subject them to KYC, and require suspicious-activity reporting. The travel rule (INR.15.7, cross-referencing R.16) obliges an originating VASP to attach originator and beneficiary identity to VA transfers and pass it to the receiving institution. Breaking these obligations is not a fine at the personal level; it is prosecuted as operating an unlicensed money-transmitting business (18 U.S.C. §1960 in the US) or its national equivalent. In 2025–2026 this charge produced prison terms for mixer and wallet operators (Samourai, Storm) and, in the Netherlands, for a protocol developer.

**The tax regime is administrative law aimed at you, via third parties.** It does not care whether your trading was licensed. It cares that disposals are reported. Its instruments are information returns (1099-DA), automatic cross-border exchange (CARF/DAC8) and domestic rules (Germany's §23). Tax exposure arrives as audits, penalties and, at scale, prosecution for evasion — but its real function is universal visibility: every custodial report creates a permanent, identity-linked record of your entry and exit points.

The practical consequence: **the KYC on-ramp is the single largest privacy event in a sovereign's financial life.** Once an exchange has your ID plus your trade history plus the fiat account you funded from, the link between your identity and your UTXOs is one chain-analysis hop. See [CoinJoin Implementation](/kb/coinjoin/) and [Payjoin and Ark](/kb/payjoin-and-ark/) for what the on-chain leg can and cannot repair.

## The travel rule, and who it binds

FATF lets countries set a de minimis threshold up to USD/EUR 1,000 for VA transfers; below it only names and account references travel, above it the full originator data set (name, address or ID number or date of birth, account) must be obtained, held and transmitted. The threshold is optional and INR.16 tells countries to minimise it — Switzerland, notably, aggregates linked transactions within 30 days against the 1,000 threshold for cash or anonymous payment. The June 2025 R.16 revision standardises information for cross-border payments above USD/EUR 1,000 and takes effect by end of 2030, but the FATF kept VA travel-rule obligations in INR.15 rather than the new text; national crypto travel rules are still built on the pre-2025 requirements.

The EU went past FATF. Regulation (EU) 2023/1113, applying from 2024-12-30, requires originator and beneficiary information on **all** crypto-asset transfers through CASPs regardless of amount, obliges the beneficiary's CASP to evaluate whether a transfer from a self-hosted address can be identified, and requires the originator's CASP above EUR 1,000 to assess whether a self-hosted address belongs to its own customer. EBA guidelines specify how ownership is proved (satoshi test, signed message, documented wallet evidence) and what mitigating measures a CASP must take when it is not. The Commission is required to assess the risks of transfers to and from non-EU self-hosted addresses by 2026-07-01 — the hook for possible later restrictions on self-hosted flows.

For the individual: the travel rule binds VASPs, not peers. A transfer wallet-to-wallet between two self-hosted keys touches no VASP and carries no travel-rule obligation. But the moment either end of a transfer touches a CASP, the CASP's obligations attach to *you* as its customer, including the EUR 1,000 self-hosted verification and, in the EU, the CASP's power to treat an unverifiable counterparty as a reason to pause or refuse.

## Self-hosted wallets and the developer-liability question

The US regulatory layer against self-custody is currently thinner than it was: FinCEN withdrew both the December 2020 NPRM (which would have imposed $3,000 recordkeeping and $10,000 reporting on hosted↔unhosted flows) and the October 2023 proposed §311 special measure on international CVC mixing, effective 2026-10-06, citing the chilling effect of its expansive mixing definition. The withdrawal notice explicitly preserves FinCEN's option "to take appropriate steps in the future." The July 2025 President's Working Group report stated that the administration "supports the ability of lawful users of digital assets to privately transact on a public blockchain."

The criminal layer has moved the other way, and this is the load-bearing fact of 2024–2026 enforcement:

| Case | What was punished | Outcome |
|------|-------------------|---------|
| Tornado Cash (OFAC) | Sanctioning the addresses of immutable smart contracts | Fifth Circuit: contracts are not "property" (2024-11-26); delisted 2025-03-21; designation set aside 2025-04-28. Treasury reserved re-designation. |
| Alexey Pertsev | Writing and maintaining non-custodial mixer code | 64 months, money laundering, 2024-05-14. Appeal pending 2026-11-12; released to electronic monitoring 2025-02-07. Court's theory: the protocol combined "maximum anonymity" with a lack of features allowing identification or control. |
| Roman Storm | Deploying and maintaining the Tornado Cash front end | §1960 conviction 2025-08-06 (max 5 years); hung on 20-year laundering and sanctions counts; retrial 2027-04-26. DOJ cites the Bitcoin Fog venue ruling. |
| Roman Semenov | Tornado Cash co-founder | Designated and indicted; not arrested as of 2026. |
| Samourai Wallet | Operating a mixer wallet service ($237m criminal proceeds) | Guilty pleas to §1960 conspiracy; Rodriguez 60 months, Hill 48 months; $237.8m forfeiture ordered. |
| Bitcoin Fog | Operating a custodial mixer | D.C. Circuit affirmed all counts and venue 2025-09-25. |

Read together: **custodial operators are punished the hardest and most reliably; non-custodial authors are being prosecuted on contested theories whose outcomes differ by jurisdiction** (Dutch guilt-by-authorship vs the US Fifth Circuit's property holding). The policy sea-state can flip in a single plenary or administration — the same Treasury that withdrew the mixer NPRM in October 2026 also reserved the right to re-designate Tornado Cash. A parallel-economy design that depends on current US regulatory mood is fragile; one that depends on no jurisdiction ever prosecuting an operator is nonexistent. The honest planning assumption: mixer-adjacent plumbing carries operator and developer risk that pure key-management does not.

## P2P platforms are the enforcement surface

Every major custodial P2P marketplace is gone, none by insolvency:

| Platform | What happened | When |
|----------|---------------|------|
| LocalBitcoins | Closed trading; FinCEN had named it among the biggest senders to Bitzlato weeks earlier | 2023-02 |
| LocalMonero / AgoraDesk | Wound down (Monero P2P) | trades halted 2024-05-14, site down 2024-11-07 |
| Paxful | Wind-down citing co-founder misconduct and compliance costs; later pleaded guilty, $4m criminal penalty | closed 2025-11-01; sentenced 2026-02-10 |
| NoOnes | Closed its P2P marketplace after the EU's 21st Russia sanctions package listed NoOnecrypto Inc., which NoOnes had said was a separate entity; partners and monitoring providers pulled back | 2026-08-21 |
| HTX | EU transaction ban | from 2026-08-23 |
| MEXC | FinCEN order under section 9714 of the Combating Russian Money Laundering Act (a §311-style authority) finding it of primary money-laundering concern; US financial institutions barred from transmitting funds to or from it | order 2026-11-06; effective 2026-12-10 |
| Hodl Hodl | Briefly screened escrow deposits ("security scoring"), cancelling or holding some contracts; users reported it switched off within days of the backlash | 2026-09-18 |
| UK P2P | FCA's first enforcement action against unregistered P2P trading: raids on eight London locations | 2026-04 |

Three lessons survive these closures. First, **custodial escrow is a single exit door**: when a platform dies or is sanctioned, every user's funds and full KYC'd trade history are at the same door at the same time (the Paxful and LocalBitcoins withdrawals both required re-verification years after the last trade). Second, **sanctions law reaches platforms by listing, not by charging** — NoOnes died by inclusion in an EU sanctions package, and a FinCEN order cuts MEXC off from US financial institutions without any criminal case. Third, the surviving no-KYC tools (Bisq, RoboSats, Hodl Hodl-escrow variants) are precisely the ones where no company holds funds, and even they now trade against a background of compliance creep (Hodl Hodl briefly screened escrow deposits in September 2026 before switching it off after user backlash; Bisq's 2026-05-01 protocol exploit, which cost ten users 11.59 BTC according to its [post-mortem](https://bisq.network/blog/security-incident-post-mortem/) and halted trading until a security release in July, shows the operational risk is not zero either).

## Tax nets closing

**US.** Form 1099-DA reporting is phased in: gross proceeds on sales from 2025-01-01, basis on certain transactions from 2026-01-01. Custodial platforms, hosted wallet providers, digital-asset kiosks and payment processors are brokers; kiosks report sales, with a $600 de minimis for payment-processor sales and optional aggregation for stablecoins. The final regulations deliberately exclude non-custodial DeFi front-ends (planned for a separate rulemaking, with transitional penalty relief to 2027 sales under Notice 2025-3). Separately, every US return carries the digital-asset question under penalty of perjury; "I didn't know" is not a defence, and P2P fiat sales are self-reported taxable events the same as exchange sales.

**Cross-border.** The OECD CARF extends bank-style automatic exchange to crypto: reporting crypto-asset service providers collect customer due diligence from 2026-01-01 in the 46 first-wave jurisdictions and their tax authorities start exchanging in 2027; Switzerland, Canada, Singapore and the UAE follow in the 2028 wave; the US is in the 2029 wave. EU DAC8 applies from 2026-01-01 with first reports in 2027. CARF's reach definition matters for sovereigns: it captures not just exchanges but anyone who as a *business* effectuates exchanges for customers — a large, regular OTC seller can be an RCASP even without an office.

**National examples of how unequal the tax law is.** Germany: crypto held privately for over one year is tax-free without limit; within one year, gains are taxable if total private sale gains reach the €1,000 Freigrenze — a cliff, not an allowance — and every swap and every purchase with crypto is a disposal (BMF circular 2025-03-06). A draft bill published 2026-09-30 would end the one-year exemption for assets bought from 2027, which is a reminder that the most generous rule in a major economy is one parliament away from removal. Most jurisdictions have no holding-period exemption at all.

## Trade-offs

- **KYC on-ramps vs tax compliance.** Reporting under local tax law is the cheapest way to stay out of the criminal-law zone; it also builds the permanent identity-to-chain record that every other privacy measure then has to work around. Under-reporting saves tax and converts every future dispute (civil, criminal, unrelated) into an evasion case.
- **Privacy tooling vs operator risk.** Using a mixer is legal in many places and a sentencing aggravator nowhere-yet-everywhere; the operator and developer cases above happened without the users being charged at all. The people who went to prison in 2024–2026 ran the plumbing, not the wallets.
- **Custodial P2P vs non-custodial P2P.** Custodial desks have liquidity and disputes support, and die by sanctions or wind-down taking your history with them. Non-custodial desks (multisig, hold invoices) survive operator pressure but shift operational risk (Bisq's exploit) and dispute quality onto you.
- **Waiting for the current US posture to hold.** The 2025–2026 deregulatory turn (NPRM withdrawals, Tornado delisting, PWG privacy language) is real but explicitly reversible; planning frameworks that assume it is permanent are building on an election cycle.
- **Not legal advice.** Enforcement is discretionary, jurisdictional, and moves; the dates here are a snapshot of 2026-11-27, and nothing in this note is a defence, a strategy memo, or counsel for any specific decision.

## Attack surface

What an observer can see, per layer:

- **Fiat leg (bank transfer, payment app, ATM deposit):** identity of both parties, amount, timestamp, free-text reference. This is the layer KYC'd exchange withdrawals and bank-reported P2P trades live on, and the layer AML subpoena practice targets. Cash in person is the only fiat leg without a financial institution in it — at the cost of pairing a face with a payment artefact ([Accepting Bitcoin In Person](/guides/accepting-bitcoin-in-person/)).
- **On-chain leg:** fully public, pseudonymous. Cluster analysis links UTXOs across the leg; the counterparty you paid knows an address and an amount.
- **Custodial platform:** everything — identity, trade history, chat logs (Paxful's dispute staff read chat), counterparties, IP. Survives the platform's death in its records.
- **CARF/DAC8 reporters:** identity plus transaction-level detail, exchanged automatically to your residence jurisdiction from 2027 without any request being made.
- **Worst case for an ordinary participant:** the fiat leg subpoena plus chain analysis reconstructs years of counter-economy activity from a single old KYC'd withdrawal. Compartmentalising on-ramps (separate fiat identities are fraud, not privacy; separate chain identities are fine) and keeping the fiat leg small and local is the only structural mitigation.

## Evidence table

```yaml
evidence:
  cryptographic: not applicable (legal/regulatory facts)
  implementation: production (rules in force: EU 2023/1113, 1099-DA, DAC8)
  audits: primary documents (FATF, EUR-Lex, Federal Register, IRS, OECD, DOJ, OFAC, BMF)
  track_record: years
```

Key dated anchors: R.16 revision 2025-06-18 (FATF); 6th/7th Targeted Updates 2025/2026 (85 jurisdictions; 83%); EU TFR application 2024-12-30 (EUR-Lex/EBA); FinCEN withdrawal 2026-10-06, 91 FR 63513; Van Loon 2024-11-26 (5th Cir. 23-50669); Tornado delisting 2025-03-21 (OFAC/Treasury); Pertsev conviction 2024-05-14 (ECLI:NL:RBOBR:2024:2069); Storm conviction 2025-08-06, retrial order 2026-08-25; Samourai sentencings 2025-11-06 and 2025-11-19 (DOJ SDNY); Sterlingov affirmance 2025-09-25 (D.C. Cir.); IRS broker fact sheet FS-2024-23 with 1099-DA phase-in; Notice 2025-3; OECD CARF commitment list updated 2026 (46/27/4 waves); DAC8 from 2026-01-01; BMF circular 2025-03-06 and draft bill 2026-09-30.

## Primary sources

- FATF, Virtual Assets topic page and 6th/7th Targeted Updates on R.15 implementation — https://www.fatf-gafi.org/en/topics/virtual-assets.html
- FATF, update on Recommendation 16 (Payment Transparency), 2025-06-18 — https://www.fatf-gafi.org/en/publications/Fatfrecommendations/update-Recommendation-16-payment-transparency-june-2025.html
- FATF, Best Practices Travel Rule Supervision, June 2025 (INR.15.7, threshold aggregation)
- Regulation (EU) 2023/1113 (TFR), applying 2024-12-30 — https://eur-lex.europa.eu/eli/reg/2023/1113/oj/eng
- EBA Travel Rule Guidelines (self-hosted address verification), applying 2024-12-30 — https://www.eba.europa.eu/
- FinCEN, withdrawal of the CVC-mixing finding and NPRM, 91 FR 63513, 2026-10-06 — https://www.federalregister.gov/d/2026-20429
- Van Loon v. Treasury, 5th Cir. No. 23-50669, 2024-11-26 — https://www.ca5.uscourts.gov/opinions/pub/23/23-50669-CV0.pdf
- Treasury/OFAC, Tornado Cash delisting, 2025-03-21 — https://home.treasury.gov/news/press-releases/sb0057
- DOJ SDNY, Samourai Wallet founders' pleas and sentencings — https://www.justice.gov/usao-sdny/pr/founders-samourai-wallet-cryptocurrency-mixing-service-sentenced-five-and-four-years
- Rechtbank Oost-Brabant, Pertsev judgment ECLI:NL:RBOBR:2024:2069, 2024-05-14
- IRS, broker reporting fact sheet FS-2024-23 and Notice 2025-3 — https://www.irs.gov/newsroom/final-regulations-and-related-irs-guidance-for-reporting-by-brokers-on-sales-and-exchanges-of-digital-assets
- OECD Global Forum, CARF commitment list (2027/2028/2029 waves) — https://www.oecd.org/content/dam/oecd/en/networks/global-forum-tax-transparency/commitments-carf.pdf
- BMF, Einzelfragen zur ertragsteuerrechtlichen Behandlung bestimmter Kryptowerte, 2025-03-06 (English courtesy translation)
