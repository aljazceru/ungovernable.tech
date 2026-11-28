---
title: "Inheritance and Dead Man's Switches"
slug: inheritance-and-dead-mans-switches
type: guide
pillars: ["money", "endpoint"]
description: "How to hand over bitcoin keys and data to heirs without a probate court or a trusted custodian: timelocks, miniscript, Liana and dead man's switches."
dek: "How you hand over keys and data to someone who will still be alive after you are not — and how each layer (Bitcoin, Lightning, encrypted files, password vaults, exchanges) can be made to release on a timer instead of on a probate court. Not legal advice. Not tax advice."
level: advanced
updated: 2026-11-21
created: 2026-11-21
origin: vault
source: "06-Financial-Sovereignty/Inheritance and Dead Man's Switches.md"
aliases: ["Inheritance", "Bitcoin Inheritance", "Dead Man's Switch", "Dead Mans Switch", "Liana", "Recovery Key"]
tags: ["bitcoin", "inheritance", "dead-man-switch", "self-custody", "miniscript", "timelock", "financial", "privacy", "guide"]
related: ["bitcoin-self-custody", "hardware-wallets", "nostr-key-custody", "threshold-signatures"]
---

[Hardware Wallet Guide](/kb/hardware-wallets/) covers the devices. This note covers the moment after the devices are set up: the arrangement that decides who can reach the coins, the files and the passwords if you stop being the person who holds them. The same three questions apply to every layer — *who holds the key*, *what wakes it up*, and *what stops the wrong person from getting there first*.

## Summary

| Pattern | Where the trigger lives | Who can override it | Works without you alive? | Example |
|---|---|---|---|---|
| **On-chain relative timelock** | Bitcoin consensus (`OP_CHECKSEQUENCEVERIFY`) | Nobody, once committed | Yes | Liana recovery paths; Nunchuk autonomous protocol |
| **Platform-key timelock** | A company's server | Yes, until the company dies | Partly — and only if the heir can still get in | Nunchuk off-chain protocol; Casa |
| **Design-exploration multisig** | Your own process and a lawyer | Whoever holds the keys | Yes, if the family cooperates | bitcoin.design family inheritance wallet |
| **Vault / covenant** | Bitcoin consensus, two transactions in two blocks | You, if you are alive to cancel | Yes | Bitcoin Optech vault designs |
| **Inactivity-timed channel expiry** | Lightning's own commitment script | The *peer*, not your heir | No — it pays the peer | LND `to_self_delay` |
| **Encrypted data + released key** | Wherever you put the key | Whoever holds that key | Yes | `age` + a dead-man's-switch service |
| **Provider account handover** | The provider's compliance team | The provider | Only if probate succeeds | Google IAM, Apple Legacy Contact, Bitwarden, Proton |
| **Custodial claim** | The exchange's legal process | The exchange | Only if the estate cooperates | Kraken, Coinbase, Binance |

The pattern that most readers expect — a will, a lawyer, a notarised letter — is the one every project below is trying to remove from the critical path. Bitcoin's contribution is that the *timer* can live in the consensus rules; everything else is a provider's promise.

## Part 1 — What "inheritance" actually has to solve

Three different problems get bundled under one word, and they have different right answers.

**Death.** The classic case. The key exists, the person who can use it does not. Everything else in this note is a way of arranging *when* the key becomes usable without a human being in the loop.

**Incapacity.** Harder and more common than death, and the one most designs are quietly built for. An accident, a stroke, a depressive episode, a detention cell. Here the timelock must be short enough to matter — twelve months is a common choice in Liana's own guide — and the trigger cannot be your death certificate, because you are alive and can be asked to sign.

**Loss.** You still hold the key but you have lost the device, the seed, or the ability to read your own backup. Here the timer should be short or absent, and the whole point is that a second copy of the key exists somewhere you were not currently thinking about.

The fourth case is the one that makes inheritance planning different from backup planning, and it is the one that gets skipped: **coercion**. A plan that unlocks on a timer also unlocks on a kidnapper's demand, and a plan that hands a key to a relative hands a weapon to a relative. Every design below trades against this differently.

A fifth, subtler requirement: **the heir must be able to act**. The Liana project framed this as its recurring user question — *"Will my family manage to recover my coins, by themselves? Are the coins lost if they don't figure it out?"* — and answered it partly with a product (Safety Net, a paid third party that holds a recovery key) and partly with a guide. A scheme that only works for someone who already understands Miniscript is a scheme that will fail at the worst possible moment.

## Part 2 — The on-chain pattern: relative timelocks (Liana)

### The idea, stated precisely

A Liana wallet has a **primary path** you can spend from at any moment, and one or more **recovery paths** that become spendable only after a set period of wallet *inactivity*. The lock is not on your coins; it is on your recovery options. The Liana explainer puts it as: *"we do not lock your coins. We only lock their recovery conditions."*

The mechanism is Bitcoin's relative locktime:

- **BIP 68** (`Status: Deployed`) repurposes the transaction's `nSequence` field to prevent mining until an input has reached a specified age, measured in block height or in time span.
- **BIP 112** (`Status: Deployed`) adds `CHECKSEQUENCEVERIFY`, which "redefines the existing NOP3 opcode" and compares the script's argument against the input's `nSequence` "when masked according to the BIP68". Any spend path that fails the check "will fail to validate, causing the transaction not to be selected for inclusion in a block."
- The older absolute counterpart, **BIP 65** (`OP_CHECKLOCKTIMEVERIFY`), operates on `nLockTime` and points at a fixed date.

Absolute versus relative is the whole design decision. The Liana tutorial states it as calendar versus hourglass: an absolute timelock "points to a fixed instant, the same for everyone"; a relative timelock "doesn't measure a specific date but a duration elapsed since an event (the moment the coin was received) … If the coin moves again, the first hourglass is forgotten, you grab a new one and the countdown restarts from zero." Liana uses only relative timelocks.

The reason a *transaction-level* timelock would not work is worth repeating because it is the reason Bitcoin has these opcodes at all: an unmined transaction imposes no constraint. If you are handed a timelocked transaction, "I could simply craft a new transaction using those same coins but without a timelock. If I broadcast the second version and it gets mined first, the timelocked version becomes useless." Moving the check into the coin's own spending conditions is what makes it binding.

### What the wallet actually looks like

Liana generates an **output script descriptor** (BIP 380, `Status: Deployed`) that encodes the entire spending policy. The example in Liana's own recovery guide is the clearest possible illustration of a *decaying multisig*:

```
wsh(or_d(pk([a5c6b76e/48'/1'/0'/2']tpubDF5861…/<0;1>/*),
         and_v(v:pkh([c477fd13/48'/1'/0'/2']tpubDFn7iP…/<0;1>/*),
               older(3))))#8ldsjayd
```

Read it as: *either* the primary key signs immediately, *or* the second key signs but only after a relative timelock. The `<0;1>` is a BIP 389 **multipath** descriptor, compressing the receive and change derivation paths into one expression so only one descriptor needs backing up.

The design has a corollary that matters for family plans: **the heir only ever needs to give you an xpub.** The Liana inheritance guide is explicit — "Your heir generates a key on their own hardware wallet and shares their extended public key (xpub) with you. They do not need to be present for your wallet setup, and they do not need Liana installed yet." The xpub lets you add their key to the policy "without giving them any current access to your funds." The alternative offered is to initialise a dedicated signing device on the heir's behalf and store it "in a tamper-evident bag along with its mnemonic backup."

### Keeping the clock alive, and the descriptor as the real backup

A recovery path matures only if the wallet is completely inactive for the configured period. Liana's answer is a **refresh sweep**: make at least one transaction — send, receive, or a sweep to yourself — before the timelock expires, and the countdown restarts. The wallet warns as the path approaches activation, and Liana Business users "are notified by email whenever a recovery path is either approaching activation or activates."

What actually needs backing up is the **descriptor**, not only the seeds. Liana's own FAQ says it plainly: "Without it, your funds may be unrecoverable even with the seeds." Seeds alone do not tell a recovering wallet which script, which thresholds and which timelocks applied. The guide therefore recommends **encrypted descriptors** — "sharing copies widely is safe: the descriptor alone cannot be used to spend your funds, and encryption protects your address and balance history from anyone who shouldn't see it" — and lists where to put copies: the heir, a notary, solicitor or lawyer, "a digital dead man's switch", or all three.

### Multiple paths, and the Safety Net

Recovery paths can be stacked. The Liana blog's worked example is a wallet whose primary path is a 2-of-2 that becomes a 1-of-2 after roughly six months, with a second recovery path after one year requiring a single backup key. Liana added a **paid third-party variant** in v10.0: during installation, "the xpub of a key provider can be fetch from a Wizardsardine service by entering a token. This Xpub can be used as a 'Safety Net', a paid product where a third party keeps a recovery key for you in case you lose your access to your funds." The same release changed "the default value of the 'standard' recovery paths to ~1y, so the safety net can be quickly set with the maximum timelock without conflicting with an other recovery path."

This is the honest trade-off surface: a third-party key holder is a custodian of a key, not of your coins — but it is a company whose continued existence your plan depends on.

### Where the software actually is

Liana is **BSD-3-Clause** licensed, created 2022-07-20, with 472 stars, 130 forks and 345 open issues as read on 2026-11-21. The latest release is **v16.0, published 2026-11-03** (with `business-v2.0` the same day). Note that the marketing pages still advertised "Latest version: 13.1" when crawled on 2026-11-21 — the GitHub release feed is the authoritative source, and the two disagreed.

v16.0's own changelog is worth knowing because it is a database migration: "Running Liana v16 on an existing installation will migrate its database. Once migrated the database won't be compatible with previous versions of Liana. This means you won't be able to open with Liana v15 (or below) any wallet opened or created with Liana v16." The headline features: **taproot by default** in the installer (the address-type menu now offers "Taproot (recommended)" and "Segwit"), the encrypted descriptor backup **moved from a `.bed` file to a BIP 138 v1 `.bip138` file** (Liana v15 and below cannot read it; reading `.bed` files still works), internationalisation (French, Italian, Brazilian Portuguese, European Portuguese), and the managed Bitcoin Core bumped to **31.1**. A warning also appears "when the recovery transaction sends to an address of the same wallet."

## Part 3 — The platform-key pattern (Nunchuk)

Nunchuk sells the same outcome with a different trust assumption, and its own pages are unusually explicit about which is which.

**Autonomous (on-chain).** "After the timelock expires, the wallet's rules automatically change on-chain: our Platform Key is removed, and the signing requirement drops. This empowers your Beneficiary's key, giving them sole control to claim the funds." The mechanism is Miniscript plus native Segwit; the claimed benefit is data minimisation — "keeping public keys hidden until spending. This provides practical resistance against long-term threats—including long-range quantum attacks." Execution is network-guaranteed, and the plan's parameters "once committed to the blockchain … are immutable."

**Flexible (off-chain).** "Nunchuk's platform key co-signs a claim only on or after the date you choose, and you can change the date, heirs and schedule without moving funds." The trade-off is explicit and generous: "Nunchuk's servers never receive your seed phrase," but a claim needs three things — the Magic Phrase, control of the inheritance key, and a date past the timelock.

Since September 2026 the off-chain inheritance key need not be a Nunchuk product: "Ledger, Trezor, BitBox, Blockstream Jade, Keystone, Foundation Passport, Krux and other air-gapped signers join Tapsigner and Coldcard as inheritance keys," because "a Beneficiary can now prove control by signing, rather than only by decrypting a backup."

A June 2026 addition, **Phased Rollout**, splits an inheritance across beneficiaries and releases each share in stages — "One beneficiary might receive everything in Year 5. Another might receive 2% per year for ten years, then 4% per year after that." Unclaimed shares need a fallback rule chosen in advance: "none, inactivity-based, or date-based." Phased Rollout is off-chain only, on the Honey Badger and Byzantine tiers, app version 2.6+.

Published prices, read 2026-11-21: **Iron Hand $120/year** (2-of-3 assisted multisig, key health checks, cloud backups), **Honey Badger $480/year** (the inheritance package: two 2-of-4 assisted multisig wallets, dedicated inheritance key, choice of protocol), **Honey Badger Premier $2100/year** (three 3-of-5 wallets, two dedicated inheritance keys, multi-person roles). No KYC on the inheritance plan. Liana Business, by comparison, prices at "0.016% of bitcoin secured /month".

## Part 4 — The family-design pattern (bitcoin.design)

The most thorough treatment of inheritance as a *family process* rather than a protocol is the bitcoin.design guide for a "family inheritance wallet", written as an explicit design exploration for "families who are familiar with bitcoin and hold the majority of their net worth in bitcoin."

Its user requirements are worth quoting because they name the privacy property most inheritance guides omit. The couple want:

- **Privacy** — "While they are alive and well, they don't want Christina and David to be able to access the funds. The children should not even know how much they have or see their transactions."
- **Flexibility** — the configuration "needs to be relatively easy to change, in case their life circumstances change."
- **Interoperability** — "the wallet itself should be interoperable with other applications, so that it can be easily imported into another wallet application, in case there is a critical bug or the project is no longer supported by the developers."
- **Legal support** — a lawyer "will also be able to work with the legal inheritance processes in their jurisdiction."

The wallet has two key sets: a primary set for normal operation, and an inheritance set that "unlocks after a certain time," with one key each held by the children and by the lawyer. The guide has separate pages for succession, cosigner onboarding and personal finance. It is a design document, not a product — which is exactly its value: it is the clearest statement of what a good inheritance arrangement owes the people on the receiving end.

## Part 5 — Vaults: the "you get a chance to cancel" family

Vaults are a different answer to a different question. Bitcoin Optech defines them as "a type of covenant that require two separate transactions to appear in two different blocks in order for a user to spend money from their wallet. The first transaction signals that someone is attempting to spend the money and gives the user a chance to block the second transaction that completes the spend."

The value is not in unlocking after death — it is in **detecting a theft while you are alive**. "A vault protocol specifies a minimum amount of time or number of blocks that must pass between the two transactions, giving the user that amount of time to notice if someone stole their private key." Most designs also let the owner either move the money to a safer address or destroy it.

The split that matters for planning is consensus versus no-consensus. "Some vault designs rely on covenants that require consensus changes to Bitcoin. Other vault designs use existing protocol features plus techniques such as signing transactions long in advance of needing them and then destroying the means to sign alternative transactions (either by securely deleting the signing key or by using multisig to ensure multiple independent keys would need to be compromised)."

Bitcoin Optech's vault page carries the live index: the Möser-Eyal-Sirer vault proposal, vaults using `OP_CHECKSIGFROMSTACK` and `OP_CAT`, "Vaults without changing Bitcoin consensus rules", "Custody Protocols Using Bitcoin Vaults", and a 2026 "Report comparing vault constructions using presigned transactions, CTV, APO, TXHASH, CCV, and CAT" plus a "CTV-only vault proof of concept". In 2024, "BIPs #1421 adds BIP345 for the `OP_VAULT` opcode and related consensus changes."

**Revault**, from the same team as Liana, is the organisational variant of the same idea: "A complete custody solution using Bitcoin smart contracts," with "manual 'veto' on outgoing transactions" and "physical threat mitigation," implemented with pre-signed transactions "broadcast manually by any single participant or automatically by watchtowers," self-hostable with no third party required. For a collective treasury the relevant question is not "who inherits" but "who can veto a spend, and can they veto it fast enough."

## Part 6 — Coldcard: an inheritance key that failed at the entropy layer

On 2026-08-01 the Liana team published a post-mortem of a Coldcard flaw, and it is the most useful cautionary tale in this note because it is precisely an *inheritance-key* failure.

The facts as the Liana team states them: "Coldcard devices had an entropy bug since 2021, MK2, MK3, MK4, MK5 and Q wallets are being drained right now." "1000s of bitcoins have already been drained, and this is only the beginning." Coinkite shipped emergency hotfixes on 31 July — **version 4.2.0 for the Mk3, 5.6.0 for the Mk4 and Mk5, and 1.5.0Q for the Q** — with the Edge channel fixed as well. "These correct entropy generation for seeds created from now on. They do not repair a seed that was already generated by affected firmware. A firmware update on its own changes nothing for the coins you hold today." Wallets generated with 50+ fair dice rolls are safe from the seed weakness, but "advanced features of the device are still broken."

Two lessons generalise beyond Coldcard:

**Classify each key by the device that first generated its seed, not the one it signs on today.** The post-mortem calls this out specifically for Liana users: "an Mk3 cannot run miniscript, so it is easy to assume the Mk3 is irrelevant here. It is not. An Mk3-generated seed restored onto a Mk4 or a Q, which do support Liana, signs your Liana transactions while carrying the Mk3's near-total lack of entropy." A seed's entropy is a property of its origin, and a migration does not launder it.

**Primary and recovery paths are not equally urgent, and recovery paths fail on a schedule you chose.** "A broken primary path can be spent immediately, and no amount of security on your recovery keys helps, because the attacker never uses them. A broken recovery path is gated by its timelock: it is only useful once the coins have sat untouched for the full delay, and any movement resets that clock, so an actively used wallet keeps the path shut. The danger there is the dormant wallet, which is exactly what recovery paths are for." With Taproot, "even an expired timelock won't compromise the funds immediately, as long as you do not use that path and the descriptor is not public. With Segwit, an expired timelock means immediate risk."

That last distinction is a general principle of script design and worth stating on its own: **in SegWit, the first spend publishes the whole policy.** "Before you have ever spent, a SegWit Liana output shows only a hash on the blockchain, and an attacker working from the chain alone sees nothing to match. But the first time you spend, the transaction reveals the complete policy: the public keys of every participant at that address, together with every threshold and timelock in the wallet. If all of those keys are affected, an attacker can recover each one's extended public key, rebuild your entire descriptor, and derive every address you will ever use, past and future. One spend, and a chain-only attacker owns the whole wallet for good."

The residual risk when only some keys are affected is transaction replacement: "an attacker can try to replace your transaction and steal its inputs… by 'replacing' the transaction by increasing its fee, before it gets mined." As of 1 August 2026 the team judged that attack not yet common, and recommended out-of-band transaction broadcast for affected wallets.

**The general lesson:** a dead man's switch protects you from your own failure, not from a weak key. If the recovery key is predictable, the timer becomes a countdown on someone else.

## Part 7 — Lightning has no dead man's switch, and that is structural

Lightning channels are the part of a Bitcoin setup where the inheritance problem is genuinely unsolved, and it is worth being blunt about why.

A channel's balance is not on chain. It exists as the latest commitment transaction between two peers, and the only way to close it unilaterally is for a peer to publish that commitment and wait out the timelocks. From the LND Builder's Guide: such force closes "may be the only way to retrieve funds from an 'illiquid' channel if a peer hasn't been online for a while. They could also be requested by the peer in case of data loss."

The mechanism is the **CSV delay**: "a script that defines two conditions under which the locked up funds can be spent. This 'Check Sequence Verify' (CSV) timelock measures the number of blocks that passed between the confirmation of the commitment transaction and the current block. The CSV delay is typically dynamically scaled to the channel size, but can also be manually set. For example, a CSV delay of 144 blocks allows for about 24 hours of time to revoke a channel breach."

Here is the structural problem in one sentence: **the inactivity timer in Lightning pays your peer, not your heir.** The peer who sweeps your side after your node goes dark gets it because *you* are gone; that is the correct protocol behaviour and it is the opposite of what inheritance needs. Your heir's route back to the money is the *recovery* path — and recovery in Lightning requires the peer's cooperation or the expiry of the same timelock.

What LND actually provides:

- **aezeed** — a 24-word seed generated at `lncli create`, from which both the node key and the on-chain Bitcoin keys derive. "Using only this key, you will be able to recover all on-chain funds in the LND wallet as well as all funds from channels your peers force close on you after your node goes offline."
- **Static channel backups (SCB)** — "a piece of data that contains all static information about a channel," encrypted with the node's private key, stored in `channel.backup` under `.lnd/data/chain/bitcoin/mainnet`. Invoking one "will ask your peers to send you their latest commitment transaction and force-close your channel, from which you can calculate your keys and sweep your funds."
- **`channel.db`** — "all information about your channels, including your latest commitment transaction," in `.lnd/data/graph/mainnet`. LND's own documentation warns: "Invoking this file as part of your recovery process can be risky if the channel.db is not up to date. Only use this file if you were able to recover it directly from your crashed node."
- **The recovery window** — "an optional address look-ahead used to scan for used keys (default 2500)". This is how a restored node knows how far back to scan for spent keys.

LND's disaster-recovery guide is blunt about the shape of the operation: "Following this guide will close all your channels. Your funds will become available on-chain with varying speed." And on last-resort cases: "In some rare situations, especially with regard to old channels where both peers have suffered failures, we might be unable to close channels with the above tools. It might be useful to consult third-party tools such as Lightning Network explorers."

For a plan, the practical reading is: **Lightning balances should not be treated as inheritance assets.** They are spendable-now assets that need a live node and a cooperative peer. The LND release line at the time of writing was v0.21.8-beta (2026-11-11), with the v0.20.x line maintained in parallel.

## Part 8 — Data inheritance: the file, this library, and the timer

The gap this note fills explicitly asked for a **data** dead man's switch. The pattern is the same everywhere: encrypt the payload, and give the *key* to something that releases on a trigger.

### The primitive: encrypt now, release later

[`age`](https://filippo.io/age/) is the smallest thing that does this correctly: "a simple, modern and secure file encryption tool, format, and Go library. It features small explicit keys, post-quantum support, no config options, and UNIX-style composability." Format specification at `age-encryption.org/v1`; the Rust implementation is `rage`; YubiKeys are supported via the `age-plugin-yubikey` plugin. Since **v1.3.0** age has "native post-quantum recipients based on HPKE with a hybrid ML-KEM-768 KEM," with recipients starting `age1pq1…` and identities `AGE-SECRET-KEY-PQ-1…`. Current release v1.3.2.

So the pattern is: `tar cvz ~/archive | age -r age1… > archive.tar.gz.age`, and the age identity file is what you place under a trigger.

### The trigger: two open-source dead man's switches

**`storopoli/dead-man-switch`** (Rust, AGPL-3.0, 63 stars, last push 2026-07-04) runs two timers: "**Warning Timer** … If the user do not check-in before timer reaches 0, it will send a warning email to the users' own specified email address," then "**Dead Man's Timer**: After the warning timer expires, the timer will change to a Dead Man's timer … it will send the final email to the specified email address." Optional file attachments with the final email, and Tor is on by default — "Expose the web interface as a Tor onion service and send the notification emails over Tor, using `arti`."

**`circa10a/dead-mans-switch`** (Go, 57 stars, last push 2026-11-05) is the fuller application: "Notify via push, email, webhook, twilio, discord and more… Powered by Shoutrrr"; check-in by "real-time push notifications on mobile or desktop before a switch expires"; a single binary with no runtime dependencies; automatic TLS via CertMagic with optional Authentik OIDC for multi-user setups; "optional encryption per switch"; Prometheus metrics and structured JSON logging; a location link in the message. It has a public demo.

The gap between the two is instructive. A dead man's switch that **sends a message** is a notification; a dead man's switch that **releases a key** is an inheritance mechanism. Wiring `age` to either is the whole implementation — and it means the switch does not need to understand the data, only the key.

### The providers that already do this for accounts

**Google Inactive Account Manager.** "You can select up to 10 people to receive this data, and choose to share all or only specific data types. You can also share different data with different people." Activity detection is multi-signal: "your last sign-ins, your recent activity in My Activity, usage of Gmail (e.g., the Gmail app on your phone), and Android check-ins." A phone number is required for each trusted contact, "for the sole purpose of ensuring that only the trusted contact can actually download your data." The email a contact receives carries a footer in the sender's own words — "John Doe (john.doe@gmail.com) instructed Google to send you this mail automatically after John stopped using his account" — plus a list of the shared products and a download link. Without a plan, "Google reserves the right to delete an inactive Google Account and its activity and data if you're inactive across Google for at least two years."

**Apple Legacy Contact.** "A Legacy Contact is someone you choose to have access to certain data in your Apple Account after your death," covering "photos, messages, notes, files, device backups, and more." The access key is generated when you add the contact and must be shared out of band; the request also needs "Your death certificate." Documentation requirements vary by country — in Japan, "a family certificate indicating the death of an account holder instead of a death certificate." Two things people get wrong: **iCloud Keychain is not included** ("Inaccessible data includes movies, music, books, or subscriptions you purchased with your Apple Account, and data stored in your iCloud Keychain (payment information, passwords, and passkeys)"), and any one of several Legacy Contacts "can individually make decisions about your account data after your death, including permanently deleting it." Requirements: an Apple device on iOS 15.2 / iPadOS 15.2 / macOS Monterey 12.1 or later, and the Legacy Contact must be over 13 (varies by country).

**Bitwarden Emergency Access.** Two levels: "**View**: … view/read access to all items in your individual vault, including login items' passwords and attachments" and "**Takeover**: … this user must create a master password for permanent read/write access to your vault. This will replace your previous master password and remove any two-step login methods that are previously set up." The flow is grantor → grantee request → grantor approves, "otherwise the request is bound by a grantor-specified wait time." The cryptography is public-key based: the grantor's "User Symmetric Key is encrypted using the grantee's RSA Public Key," and the invitation itself "is valid for only five days." It is a **premium** feature (including Families, Teams and Enterprise), and it is unavailable where an organisation has enabled the "Automatic confirmation policy."

**Proton Emergency Access.** "Up to five emergency contacts," and a wait time chosen from "30 days, 14 days, 7 days, 3 days, 2 days, 1 day." "The waiting period ensures that nobody can access your account without your permission. We notify you whenever a request is made, so you can deny the request if it's not a real emergency." Both parties must have a Proton Mail address, and it is a paid-plan feature. The one-day minimum is the sharpest illustration of the coercion trade-off in the whole note: one day is enough to survive a hospital admission, and one day is also not enough to stop someone who has your phone.

**1Password** has no emergency contact with a wait time; the mechanism is the printable **Emergency Kit** generated at `my.1password.com`, plus a family recovery plan for 1Password Families members. (This one is documented from the vendor's own support pages rather than a primary source fetched in full during this run — treat the details as less firm than the others.)

### Comparing the data-side options

| | Trigger | Delay you can choose | Provider sees the data | Provider can be subpoenaed | Heir needs |
|---|---|---|---|---|---|
| Google IAM | Account inactivity signals | Yes, set by you | Yes (the whole account) | Yes | The email link + phone verification |
| Apple Legacy Contact | Your death, verified | No | Yes | Yes | Access key + death certificate |
| Bitwarden EA | Your inaction or approval | Yes, grantor-specified | No (zero-knowledge) | Only ciphertext | Grantee's RSA private key |
| Proton EA | Your inaction or approval | 1–30 days | Yes (account) | Yes | Proton account + wait expiry |
| `age` + DMS | Timer in *your* process | Yes | Nothing | Nothing | The age identity file |

The last row is the only one where the provider is not in the trust path at all — and the only one where you have to build it.

## Part 9 — Custodial claims: what happens when the coins are not yours

For the part of any portfolio that sits on an exchange, the plan is not cryptographic at all. It is a probate process.

**Kraken** (page last updated 2026-03-17): "Kraken doesn't currently offer the option to add a beneficiary to an account," but has a claims process. Required: a death certificate ("certificates issued by funeral homes are not accepted"), "Legal Documentation: Document confirming your appointment as legal representative to the deceased's estate (such as probate or letters of administration)," a current government photo ID of the representative, and "A signed and dated letter from the person(s) identified in the legal documentation confirming the account holder is deceased and identifying themself as the legal person representative(s)." Additional documents may be required.

**Coinbase**: "Coinbase doesn't currently support naming a beneficiary for individual accounts. Estate planning documents or state intestate laws dictate the ownership transfer of a Coinbase account." The claim runs through an "Executor Services" form and requires the official death certificate, probate documents (the page lists Probate, Letters Testamentary, Letters of Administration, Affidavit for Collection, or Small Estate Affidavit), government photo ID, and a signed instruction letter naming the destination account and its email.

**Binance** runs a distinct product rather than a probate workflow: its support centre lists "Inheritance of assets in decedent's Binance account" and a "Legacy Inheritance" claim flow reachable from the main support menu. *Coverage note: the FAQ page itself timed out on repeated retrieval during this run, so the mechanics of that flow are recorded here from the support-centre listing rather than from the article body — verify directly before relying on it.*

**Casa** takes the opposite approach again: rather than waiting for a claim, it runs one continuously. Recipients complete "health checks" — the page shows "Mobile Key Recipient's last health check 03/09/2026 … Check due" — and a claim triggers a "**6-month verification period** [that] starts when the claim is filed." Vaults are shared (3-Key, 5-Key, 6-Key in the examples) and structured around named recipients and, in one example, a trustee holding a family-trust vault.

## Trade-offs

**On-chain timelocks (Liana, Nunchuk autonomous).** No third party, no probate, no ongoing fee, network-guaranteed once committed, works even if every company involved disappears. Costs: the heir must be able to install a wallet and read a descriptor; you must keep the timelock alive with periodic activity, which means your coins must move — a fee, a privacy footprint and an operational habit; and the design is only as good as the key that will be used, as the Coldcard case showed. Changing the timelock means moving funds.

**Platform-key timelocks (Nunchuk flexible, Casa).** Adjustable without moving funds, guided claims, hardware support, and a real support team for the heir. Costs: a company in the trust path, a subscription, and — for a plan that must survive the company's death — the requirement that the beneficiary can still get in.

**Legal instruments (will, trust, lawyer).** Works in every jurisdiction, resolves disputes, and is the only mechanism that handles assets that are not keys. Costs: time, money, and the fact that a will cannot move a coin — a court order against a self-custodied wallet is unenforceable.

**Social recovery (multisig with friends, family, a service).** No timelock, no waiting period, works today, and survives key loss. Costs: it puts spend authority in other people's hands permanently, which is the opposite of the privacy property the bitcoin.design family asked for ("The children should not even know how much they have").

**Provider account handover (Google, Apple, Bitwarden, Proton).** Zero effort, zero key management, familiar to the heir. Costs: the provider is in the trust path, its definitions of "inactive" and "death" are not yours, and Apple explicitly excludes iCloud Keychain — the passwords themselves — from what a Legacy Contact can reach.

**Custodial exchange claims.** Only works for balances you do not control, and requires documents your heir must obtain, sometimes from a court. It is the least attractive option and the most likely one to be needed by default, because most people hold more on exchanges than they think.

## Attack surface and threat model

| Attack | Description | Mitigation |
|---|---|---|
| **Heir collusion** | Two heirs cooperate to take the funds early, before the timelock | Multisig recovery paths with independent keys; the relative-timelock itself is the check |
| **Coerced early access** | Attacker forces the owner to sign, or forces the heir to claim | Longer timelocks; duress paths; note that a 1-day Proton wait is no protection here — see [Duress and Plausible Deniability](/kb/duress-and-plausible-deniability/) |
| **Weak-key inheritance** | The recovery key was generated with broken entropy (the Coldcard case) | Audit the *origin* of every key, not the device signing today; migrate affected seeds; prefer Taproot so an expired timelock is not immediately exploitable |
| **Descriptor leakage** | The descriptor is public; keys are weak; the policy is fully revealed | SegWit publishes the whole policy on first spend — do not spend from a weak-key wallet; keep the descriptor encrypted; migrate before the first spend |
| **Timelock never matures** | Owner stops transacting but stays alive; heirs wait indefinitely | Periodic refresh sweeps; monitor the countdown; the warning email in Liana Business exists for exactly this |
| **Timelock matures early** | Coins sit untouched for the full period while the owner is alive but absent | Refresh before expiry; lengthen the timelock; use activity-based triggers (a refresh sweep) rather than pure inactivity |
| **Heir cannot act** | Scheme is technically sound but the heir does not understand it | Use a guided claim (Nunchuk, Casa); test recovery; the bitcoin.design "interoperability" requirement exists for this reason |
| **Heir acts too early** | Heir sees funds and spends before the owner returns | Heir holds only an xpub in the Liana design, and the timelock enforces the rest; a relative timelock resets on every movement |
| **Silent provider lockout** | Provider deletes the account before the heir can act | Google reserves the right to delete after two years of inactivity; export data yourself; keep provider-independent copies |
| **Court fights the chain** | Estate, heirs and a platform disagree over what the owner intended | On-chain timelocks need no court; custodial claims need probate; mixing the two creates two failure modes |
| **Payment-replacement theft** | Attacker front-runs a spend from a compromised wallet | Broadcast out-of-band; the Coldcard post-mortem recommends services such as Slipstream for wallets at risk |
| **Custodian disappearance** | The platform holding the "Safety Net" xpub ceases to exist | Any third-party key holder is a single point of failure; distribute across independent holders or use a purely on-chain path |
| **Lightning peer non-cooperation** | Heir cannot close channels; balances are stranded | Keep Lightning balances small relative to on-chain; fund SCB backups; expect force close only after the CSV delay |
| **Metadata about the plan** | An heir's xpub plus a public descriptor reveals thresholds and timelocks | Encrypt descriptors; avoid spending from shared wallets until keys are migrated |

## Evidence at a glance

| Item | Source | Date | What it supports |
|---|---|---|---|
| Liana v16.0 release | `wizardsardine/liana` release feed | 2026-11-03 | Taproot default, `.bip138` descriptor backups, i18n, Bitcoin Core 31.1, database migration |
| Liana BSD-3, 472 stars, 345 open issues | GitHub repo API | 2026-11-21 | Project health; MIT-vs-BSD detail in the repo listing |
| Recovery paths use relative timelocks | Liana blog, "Understanding Bitcoin Timelocks" | 2026-01-19 | Why timelocks lock recovery conditions, not coins |
| Calendar vs hourglass (absolute vs relative) | Liana blog, "Absolute or relative timelock" | 2026-07-04 | Why Liana uses only relative timelocks |
| Heir supplies only an xpub | Liana inheritance guide | read 2026-11-21 | Heir cannot spend before the timelock; no heir setup needed on day one |
| Encrypted descriptors safe to share widely | Liana inheritance guide | read 2026-11-21 | Descriptor-as-backup; copy placement advice including a digital dead man's switch |
| Refresh sweep keeps the timelock alive | Liana inheritance guide | read 2026-11-21 | The operational requirement for every Liana plan |
| Decaying multisig 2-of-2 → 1-of-2, second path at 1 year | Liana blog, "Managing recovery paths" | 2026-03-09 | Stacking multiple recovery paths |
| Safety Net = paid third-party recovery key | Liana CHANGELOG v10.0 | v10.0 | The custodial variant of a recovery path |
| Liana Business 0.016% of bitcoin/month | wizardsardine.com product page | read 2026-11-21 | Price anchor for the commercial option |
| BIP 68 relative locktime, Deployed | `bitcoin/bips` | — | The `nSequence` mechanism |
| BIP 112 `CHECKSEQUENCEVERIFY`, Deployed | `bitcoin/bips` | — | The script opcode that makes the timelock binding |
| BIP 65 `OP_CHECKLOCKTIMEVERIFY` | `bitcoin/bips` | — | The absolute-timelock contrast |
| BIP 380 output script descriptors, Deployed | `bitcoin/bips` | — | How the spending policy is encoded and backed up |
| Coldcard entropy bug since 2021; drained wallets | Liana blog post-mortem | 2026-08-01 | Recovery-key failure; firmware 4.2.0 / 5.6.0 / 1.5.0Q shipped 31 July; existing seeds unrepaired |
| SegWit publishes the whole policy on first spend | Coldcard post-mortem | 2026-08-01 | Why descriptor privacy matters; Taproot vs SegWit urgency |
| Nunchuk on-chain protocol removes the Platform Key on expiry | nunchuk.io/inheritance | read 2026-11-21 | Network-guaranteed inheritance; public keys hidden until spending |
| Nunchuk off-chain protocol, platform key co-signs | nunchuk.io + blog | 2026-09-30 | Adjustable timelock; Magic Phrase; BYO hardware inheritance keys |
| Nunchuk Phased Rollout | nunchuk.io blog | 2026-06-17 | Staged release across heirs and time; unclaimed-share fallback rules |
| Nunchuk prices $120 / $480 / $2100 per year | nunchuk.io/individuals | read 2026-11-21 | Commercial baseline |
| Family inheritance wallet requirements | bitcoin.design guide | read 2026-11-21 | Privacy, flexibility, interoperability, legal support |
| Vaults: two transactions, two blocks, user can cancel | Bitcoin Optech vault topic | read 2026-11-21 | The theft-detection family; 2026 comparison of CTV/CTXHASH/CCV/CAT constructions; BIP345 `OP_VAULT` |
| Revault: pre-signed transactions, watchtowers, veto | wizardsardine.com/revault | read 2026-11-21 | Organisational custody with self-hosted veto |
| LND aezeed, SCB, `channel.db`, recovery window 2500 | LND Builder's Guide + `docs/recovery.md` | read 2026-11-21 | What Lightning actually offers on recovery |
| CSV delay 144 blocks ≈ 24 hours; peer force close | LND Builder's Guide | read 2026-11-21 | Why Lightning inactivity pays the peer, not the heir |
| LND v0.21.8-beta | `lightningnetwork/lnd` release feed | 2026-11-11 | Current Lightning version anchor |
| Google IAM: up to 10 contacts, activity signals | Google Account Help | read 2026-11-21 | Account-level inactivity trigger; phone verification; 2-year deletion reserve |
| Apple Legacy Contact: key + death certificate; iCloud Keychain excluded | Apple Support 102631 | page dated 2026-09-14 | What a Legacy Contact can and cannot reach |
| Bitwarden EA: View vs Takeover, wait time, RSA key exchange | Bitwarden support | read 2026-11-21 | Zero-knowledge emergency access; premium-only |
| Proton EA: up to 5 contacts, 1–30 day waits | Proton support | read 2026-11-21 | Wait-time granularity; the coercion trade-off |
| `age` v1.3.2, ML-KEM-768 PQ recipients since v1.3.0 | `FiloSottile/age` README | read 2026-11-21 | The encrypt-now-release-later primitive |
| `storopoli/dead-man-switch` warning + final timers, Tor via arti | repo README | repo pushed 2026-07-04 | A minimal self-hosted trigger |
| `circa10a/dead-mans-switch` multi-channel push check-in | repo README | repo pushed 2026-11-05 | A fuller self-hosted trigger with per-switch encryption |
| Kraken: no beneficiary option; four document classes | Kraken support | page dated 2026-03-17 | The probate reality for custodial balances |
| Coinbase: no beneficiary; Executor Services form | Coinbase Help | read 2026-11-21 | The probate reality for custodial balances |
| Binance "Legacy Inheritance" claim flow | Binance Support Centre listing | read 2026-11-21 | A named non-probate path; article body not retrieved |

## Primary Sources

- Liana — [wizardsardine.com/liana](https://wizardsardine.com/liana) · [inheritance guide](https://wizardsardine.com/liana/support/howtodoinheritance) · [recovery guide (doc/RECOVER.md)](https://github.com/wizardsardine/liana/blob/master/doc/RECOVER.md) · [CHANGELOG](https://github.com/wizardsardine/liana/blob/master/CHANGELOG.md) · [repo](https://github.com/wizardsardine/liana)
- Liana blog — [Understanding Bitcoin Timelocks](https://wizardsardine.com/blog/timelocks-in-liana) (2026-01-19) · [Absolute or relative timelock](https://wizardsardine.com/blog/absolute-vs-relative-timelock) (2026-07-04) · [Managing recovery paths](https://wizardsardine.com/blog/managing-recovery-paths-in-liana) (2026-03-09) · [What is a Bitcoin recovery key](https://wizardsardine.com/blog/what-is-a-bitcoin-recovery-key) (2025-05-21) · [Coldcard flaw post-mortem](https://wizardsardine.com/blog/coldcard-rng-vulnerability/) (2026-08-01) · [Safety Net](https://wizardsardine.com/blog/safetynet/) (2024-04-16)
- Revault — [wizardsardine.com/revault](https://wizardsardine.com/revault/)
- Bitcoin BIPs — [BIP 68](https://github.com/bitcoin/bips/blob/master/bip-0068.mediawiki) · [BIP 112](https://github.com/bitcoin/bips/blob/master/bip-0112.mediawiki) · [BIP 65](https://github.com/bitcoin/bips/blob/master/bip-0065.mediawiki) · [BIP 380](https://github.com/bitcoin/bips/blob/master/bip-0380.mediawiki)
- Bitcoin Optech — [Vaults](https://bitcoinops.org/en/topics/vaults/) · [Miniscript](https://bitcoinops.org/en/topics/miniscript/)
- bitcoin.design — [Family inheritance wallet](https://bitcoin.design/guide/inheritance-wallet/overview/)
- Nunchuk — [inheritance](https://nunchuk.io/inheritance) · [individuals/pricing](https://nunchuk.io/individuals) · [BYO hardware](https://nunchuk.io/blog/inheritance-bring-your-own-hardware) (2026-09-30) · [Phased Rollout](https://nunchuk.io/blog/phased-rollout) (2026-06-17) · [Nunchuk 2.0 autonomous inheritance](https://nunchuk.io/blog/autonomous-inheritance) (2025-11-12)
- Lightning — [LND Builder's Guide: Recovery planning](https://docs.lightning.engineering/lightning-network-tools/lnd/recovery-planning-for-failure) · [LND disaster recovery](https://docs.lightning.engineering/lightning-network-tools/lnd/disaster-recovery) · [lnd docs/recovery.md](https://github.com/lightningnetwork/lnd/blob/master/docs/recovery.md) · [lightningnetwork/lnd](https://github.com/lightningnetwork/lnd)
- Data-side — [Google Inactive Account Manager](https://support.google.com/accounts/answer/3036546) · [Apple Legacy Contact](https://support.apple.com/en-us/102631) · [Apple: request access to a deceased family member's account](https://support.apple.com/en-us/102431) · [Bitwarden Emergency Access](https://bitwarden.com/help/emergency-access/) · [Proton Emergency Access](https://proton.me/support/emergency-access) · [1Password Emergency Kit](https://support.1password.com/emergency-kit/)
- Dead man's switch software — [storopoli/dead-man-switch](https://github.com/storopoli/dead-man-switch) · [circa10a/dead-mans-switch](https://github.com/circa10a/dead-mans-switch) · [FiloSottile/age](https://github.com/FiloSottile/age) · [age format spec](https://age-encryption.org/v1)
- Custodial — [Kraken deceased client account claims](https://support.kraken.com/articles/deceased-client-account-claims) · [Coinbase: claim a decedent's account](https://help.coinbase.com/en/coinbase/managing-my-account/other/how-do-i-gain-access-to-a-deceased-family-members-coinbase-account) · [Binance inheritance FAQ](https://www.binance.com/en/support/faq/detail/0721ea7321be4efabf19bcc3178f14c9) · [Casa inheritance](https://casa.io/inheritance)
