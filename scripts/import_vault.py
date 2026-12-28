#!/usr/bin/env python3
"""Import the research vault into content/ (entries, changelog, glossary, sources).

Reads scripts/vault_map.yml (the editorial map), transforms the Obsidian
markdown into site markdown (wikilinks resolved to site URLs, vault-internal
sections dropped, callouts and highlights converted), and writes:

  content/entries/<slug>.md            one file per mapped entry (origin: vault)
  content/whats-new_vault.yml          one changelog line per ISO week of weekly notes
                                       (the weekly notes are not published as pages)
  content/glossary.yml                 terms from 00 - Meta/Glossary.md
  content/sources.md                   Sources/Sources.md with links resolved
  scripts/vault_state.json             the vault HEAD commit used
  scripts/IMPORT_REPORT.md             counts and content problems found

Hand-written pages (origin: original) are never overwritten or deleted.
Running twice produces no diff.

Usage: python3 scripts/import_vault.py --vault /path/to/vault [--dry-run]
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_PATH = os.path.join(ROOT, 'scripts', 'vault_map.yml')
FIXES_PATH = os.path.join(ROOT, 'content', 'vault_fixes.yml')
AUX_FIXES_PATH = os.path.join(ROOT, 'content', 'vault_aux_fixes.yml')

# ---------------------------------------------------------------- constants

# vault folder number -> pillar key (for [[NN-Folder]] and [[NN-Folder/_Index]])
FOLDER_PILLAR = {
    '01': 'confidential', '02': 'cryptography', '03': 'naming', '04': 'compute',
    '05': 'mesh', '06': 'money', '07': 'messaging', '08': 'anonymity', '09': 'zk',
    '10': 'pqc', '11': 'identity', '12': 'storage', '13': 'cryptography',
}

# H2 sections that are vault navigation, not article content
DROP_HEAD = re.compile(
    r'^(related files|cross-references|vault section status|'
    r'next steps for ungovernable\.tech|status|see also)\b', re.I)
DROP_HEAD_BRIEF = re.compile(r'^(open questions|watches|standing-watch)\b', re.I)

# vault-internal language -> library language (ordered; lowercase "vault" only)
VAULT_LANG = [
    ('For the vault:', 'Why it matters:'),
    ('in the vault', 'in this library'),
    ('this vault', 'this library'),
    ('This vault', 'This library'),
    ('the vault', 'this library'),
    ("vault's", "library's"),
]

# Raw vault phrases where "the vault" means something else (Tella's vault, the
# Keep vault, a password vault) or where the sentence is authoring voice. Applied
# BEFORE VAULT_LANG so the blind substitution cannot garble them.
PRE_SCRUB = [
    ('Integration Points in the Vault', 'How it connects to other topics'),
    ('This is the vault guide for capturing', 'This guide covers capturing'),
    ('worth naming in a vault that prizes sovereign infrastructure', 'worth naming for a site that prizes sovereign infrastructure'),
    ('the vault is app-level, not OS-level', "Tella's vault is app-level, not OS-level"),
    ('sidecars/manifests in the vault;', 'sidecars/manifests in your own offline backup;'),
    ('the file, the vault, and the timer', 'the file, the key, and the timer'),
    ('Measured field rate in this vault', 'Measured field rate (this note)'),
    ('is the vault note for what a taken phone exposes', 'covers what a taken phone exposes'),
    ('still recovers the vault', 'still recovers the Keep vault'),
    ('Once an SSH key exists in the vault,', 'Once an SSH key exists in the Keep vault,'),
    ('the gateway holds the vault as its own', 'the gateway holds the Keep vault as its own'),
]

# Vault process language that must not reach the site (gap IDs, backlog and
# authoring notes). Regex, applied after VAULT_LANG, to body text only.
_LEGAL_LINK = '[Legal Exposure of the Parallel Economy](/kb/legal-exposure-parallel-economy/)'
INTERNAL_PROSE = [
    (r'\bW(\d{2})\b(?!\s+contract)', r'week \1'),
    (r"\b(in|Predates|release) this window(?:'s)?(?!\w)", lambda m: m.group(0).replace('this window', 'this period')),
    (r'\bin-window\b', 'in the period'),
    (r'This note is (?:the|this) (?:vault|library) guide for gap G\d+\. ', ''),
    (r'The gap this note closes is G\d+\. ', ''),
    (r'The gap this note closes is G\d+, and the reason it exists is', 'This note exists because of'),
    (r'\bThe vault already\b', 'This library already'),
    (r'This (?:vault|library) treats legal exposure in its own right \u2014 G26 of the gap backlog \u2014 and this note takes',
     'Legal exposure has its own note, ' + _LEGAL_LINK + '; this note takes'),
    (r'That is a different note \(backlog G26\)\.', 'That is a different note: ' + _LEGAL_LINK + '.'),
    (r"\(gap G26's future explainer covers it in detail\)", '(' + _LEGAL_LINK + ' covers it in detail)'),
    (r"- Gap G26's future explainer `legal-exposure-parallel-economy` \u2014", '- ' + _LEGAL_LINK + ' \u2014'),
    (r' Earlier vault notes recorded it as merged; that was wrong\.', ''),
    (r' ?No backlog row is discharged\.', ''),
    (r'\(last vault figure remains', '(the last figure remains'),
    (r'earns a vault note', 'earns an entry'),
    (r"The gap this note fills is the one the site's `stablecoins-and-sovereignty` entry kept thin:",
     'This note goes deeper than [Stablecoins and Sovereignty](/kb/stablecoins-and-sovereignty/) on one point:'),
    (r'The gap row this note discharges flagged ', 'The concern is '),
    (r'The gap this note fills explicitly asked for a ', 'This section covers a '),
    (r'The gap this note closes is not just ', 'The point of this note is not just '),
    (r'The medical reference the gap asked about is', 'The medical reference is'),
    (r'The September vault reading of this paper', 'An earlier reading of this paper'),
    (r'The older vault line that MeshCore', 'The claim that MeshCore'),
    (r'(?:the|an) (?:older|earlier) vault claim', 'an earlier claim'),
    (r'not a vault conclusion', 'not our conclusion'),
    (r'(September 30|Sep 23) vault (read|reading)', r'\1 \2'),
    (r'\b([Pp]rior|[Ee]arlier) vault (entries|notes)', r'\1 \2'),
    (r'corrects prior vault claim', 'corrects prior claim'),
    (r'worth a vault page', 'worth its own page'),
    (r'\*Vault note: this update', '*Note: this update'),
    (r'and a Vault Correction', 'and a Correction'),
    (r'and this library should record it carefully', 'and worth reading in full'),
    (r"in the vault's 19 October read", 'in the 19 October read'),
    # weekly-briefing authoring vocabulary ("contract", "discharge", "run", "sweep")
    (r'\*\*W\d{2} contract \u2014 ', '**'),
    (r'(?m)^## Contract discharge$', '## Open items resolved'),
    (r'(?m)^(## Watch-List) Discharge \((\w+ \d+) Contract \+ Standing Items\)$', r'\1 Follow-up (\2 Items + Standing Items)'),
    (r'Contract items that did not happen', 'Expected items that did not happen'),
    (r'The contract said not to re-read', 'The plan was not to re-read'),
    (r'\bDischarges the ', 'Follows up on the '),
    (r'watchlist is discharged item by item below', 'watchlist is closed out item by item below'),
    (r'\b(\d{1,2} [A-Z][a-z]+|[A-Z][a-z]+ \d{1,2}|[A-Z][a-z]+) run (was not skipped|did not land|landed)', r'\1 weekly \2'),
    (r'\bthis sweep\b', 'this update'),
    (r'(?m)(?<=\.) (?:Facts|Versions) below were read [^\n]*$', ''),
    (r'(?m)^(## (?:\d+\. )?)Contract scorecard$', r'\1Scorecard'),
    (r'(?m)^Contract item: ', 'Open item: '),
    (r'Contract items that did not move', 'Expected items that did not move'),
    (r'Vault corrected from', 'Corrected from'),
]

# "this run" is authoring voice in the research notes; the site calls it an update.
_RUN_TRAILING = (r'fetched|extracted|verified|measured|re-measured|checked|re-checked|rechecked|parsed|counted|'
                 r'observed|returned|searched|read|state|State|result|Result|metadata|searches|file|saw|seen|404')
_RUN_MODAL = r"(?:can|could|will|would|to|may|might|should|must|let's)"


def scrub_run(text):
    # "<participle/noun> this run" -> drop the phrase ("fetched this run" -> "fetched")
    text = re.sub(r'\b(%s) this run\b' % _RUN_TRAILING, r'\1', text)

    def sub(m):
        # a verb phrase ("can this run locally?") is ordinary English, not authoring voice
        return m.group(0) if m.group(1) else m.group(2).replace('his run', 'his update')
    return re.sub(r"\b(%s\s+)?([Tt]his run)\b" % _RUN_MODAL, sub, text)


# Anything matching this after scrubbing is an import failure, not a style nit.
LEAK_GUARD = re.compile(
    r'\bgap G\d+|\bbacklog G\d+|\bW\d{2} contract\b|\bContract discharge\b|\bthis sweep\b|\bbacklog row\b|\bgap row\b|\bthe gap this note\b|\bthis run\b(?! locally)|\bThis run\b|'
    r'\b(?:older|earlier|prior|Prior|Earlier|September|Sep \d+) vault (?:line|claim|read|reading|entries|notes?|conclusion|figure)\b|'
    r"\bvault's\b|\bVault note:|"
    # capitalised internal wording; HashiCorp/Key/OCI Vault, password vaults and
    # Bitcoin vaults never read "in the Vault" or "Vault <internal noun>"
    r"\b(?:in|from|into|of) the Vault\b(?! (?:plugin|server|API))|\bVault (?:notes?|links?|entr(?:y|ies)|gap|backlog)\b|"
    r"\bvault (?:user|state|topics)\b|\bUngovernableTech\b|\b[Ww]eekly [Uu]pdate\b|\bthe [A-Z][a-z]{2} \d{1,2} weekly\b|\bW\d{2}\b|\bin-window\b")

WIKILINK = re.compile(r'\[\[([^\]]+?)\]\]')

# Wikilink targets that have no mapped vault note but a good real-world home:
# existing site pages, retired briefings (links are stripped later), or authoritative external URLs (all verified
# to return 200 at authoring time). Keyed by the wikilink's final name segment.
WIKILINK_OVERRIDES = {
    # existing site entries / pillars / briefings
    'FROST': '/kb/threshold-signatures/',
    'Hardware Signers': '/kb/hardware-wallets/',
    'World ID': '/kb/proof-of-personhood/',
    'Worldcoin': '/kb/proof-of-personhood/',
    'Nostr-WoT': '/kb/nostr-web-of-trust/',
    'Nostr-WoT extension': '/kb/nostr-web-of-trust/',
    'nostr-wot-extension': '/kb/nostr-web-of-trust/',
    'bunker 1.0.0': '/kb/remote-signing/',
    'ENS Foundation': '/kb/ens/',
    'Cryptographic Agility': '/guides/hybrid-kem-migration/',
    'nym.com/blog/nymvpn-network-upgrade': 'https://nym.com/blog/nymvpn-network-upgrade',
    'Identity': '/pillars/identity/',
    'Post-Quantum Saturday': '/briefings/post-quantum/',
    'Post-Quantum Saturday — August 29 2026 Weekly Update': '/briefings/post-quantum/',
    'Identity Sunday — September 13 2026 Weekly Update': '/briefings/identity/2026-09-13/',
    'WoT Thursday — September 03 2026 Weekly Update': '/briefings/web-of-trust/2026-09-03/',
    'Migration Plan — PQ Encryption for Existing Nostr-Clients': '/pillars/pqc/',
    # authoritative external URLs
    'NIPs': 'https://github.com/nostr-protocol/nips',
    'NIP-17 key-decoupling proposal (fiatjaf)': 'https://github.com/nostr-protocol/nips/blob/master/17.md',
    'NIP-42': 'https://github.com/nostr-protocol/nips/blob/master/42.md',
    'NIP-45': 'https://github.com/nostr-protocol/nips/blob/master/45.md',
    'NIP-78': 'https://github.com/nostr-protocol/nips/blob/master/78.md',
    'NIP-89': 'https://github.com/nostr-protocol/nips/blob/master/89.md',
    'NIP-90': 'https://github.com/nostr-protocol/nips/blob/master/90.md',
    'NIP-A3': 'https://github.com/nostr-protocol/nips/blob/master/A3.md',
    'NIP-AC': 'https://github.com/nostr-protocol/nips',
    'NIP-F4 podcasts': 'https://github.com/nostr-protocol/nips/blob/master/F4.md',
    'Amethyst': 'https://github.com/vitorpamplona/amethyst',
    'Amber': 'https://github.com/greenart7c3/Amber',
    'Citrine': 'https://github.com/greenart7c3/Citrine',
    'Damus': 'https://damus.io',
    'Coracle': 'https://coracle.social',
    'Ditto': 'https://github.com/soapbox-pub/ditto',
    'Mostro': 'https://mostro.network',
    'Iris Stack': 'https://iris.to',
    'Arti': 'https://tpo.pages.torproject.net/core/arti/',
    'liboqs': 'https://github.com/open-quantum-safe/liboqs',
    'mldsa-native': 'https://github.com/pq-code-package/mldsa-native',
    'ENSIP-28 Name Owned Accounts': 'https://docs.ens.domains/ensip/28',
    'ENSIP-31 Payment Preferences': 'https://docs.ens.domains/ensip/31',
    'W3C': 'https://www.w3.org',
    'uWebSockets': 'https://github.com/uNetworking/uWebSockets',
    'strfry': 'https://github.com/hoytech/strfry',
    'Farcaster': 'https://www.farcaster.xyz',
    'Nous Research': 'https://nousresearch.com',
    'BobWallet': 'https://github.com/kyokan/bob-wallet',
    'ngit-cli': 'https://github.com/DanConwayDev/ngit-cli',
}

# Wikilink targets deliberately rendered as plain prose (no accurate link
# target exists): ambiguous code symbols, draft notes, numeric fragments.
WIKILINK_PLAIN = {
    'MOCHA', 'Outfox', 'Lewes Protocol', 'DNS-AID', 'KSK', 'DCP', 'MDK',
    'Disclosure', 'relayer', 'FiltersCounter', 'Chama', 'Clave', 'CHANGELOG',
    'Nomentum Labs Grails SPP3 Marketplace RFP',
    'Endowment permissions to KPK Update', 'open', '42',
    '300,60,14', '540,108,18', '975, 195, ≤24', '975,195,≤24',
}

_WL_OVR_CI = {k.lower(): v for k, v in WIKILINK_OVERRIDES.items()}

# Persistent editorial cross-links appended to generated vault entries, so
# they survive importer re-runs without hand-editing the generated files.
# Keyed by entry slug; value is markdown appended as a final paragraph.
ENTRY_APPEND = {
    'tor': 'For bridge distribution, transport choices and connection steps, '
        'see [Pluggable transports and bridges](/kb/pluggable-transports/). '
        'To contribute a bridge or Snowflake proxy, follow '
        '[Run a private circumvention server for people you know]'
        '(/guides/self-hosted-circumvention-server/).',
    'map-censorship-resistance': 'For the access layer, compare '
        '[WireGuard](/kb/wireguard/), [Outline](/kb/outline/), '
        '[Psiphon](/kb/psiphon/) and [Tor bridges and pluggable transports]'
        '(/kb/pluggable-transports/). [OONI](/kb/ooni/) explains how to read '
        'network measurements and assess the risks of collecting them. '
        'For deployment, see [the private-server guide]'
        '(/guides/self-hosted-circumvention-server/).',
    'nostr-vpn': 'For a VPN protocol and its operator trust model, read '
        '[WireGuard](/kb/wireguard/). Compare '
        '[Outline](/kb/outline/) and [Psiphon](/kb/psiphon/) for other '
        'circumvention approaches, or follow [the private-server guide]'
        '(/guides/self-hosted-circumvention-server/) for setup and verification.',
    'metadata-resistance': 'For the specific technique of hiding *when* and '
        '*how much* you send, see [Cover Traffic and Constant-Rate Padding]'
        '(/kb/cover-traffic/).\n\n'
        'Compare identifiers, delivery services and exposed metadata in '
        '[Choosing a private messenger](/kb/compare-messengers/), including '
        '[Delta Chat](/kb/delta-chat/), [XMPP with OMEMO](/kb/xmpp-omemo/) '
        'and [Jami](/kb/jami/). For submission workflows, see '
        '[OnionShare](/kb/onionshare/) and [SecureDrop](/kb/securedrop/).' + (
        '\n\n'
        'Continue with [Mobile location privacy](/kb/mobile-location-privacy/).'
    ),
    'off-grid-networks': 'For internet access built and owned by its users '
        'rather than a telco, see [Community Networks](/kb/community-networks/).' '\n\n' + (
        'MeshCore is covered in depth at [MeshCore](/kb/meshcore/), beside '
        '[Meshtastic](/kb/meshtastic/). Correction to the table above: MeshCore '
        'encrypts by default in firmware (AES-128 in ECB mode with a 2-byte MAC), '
        'not only at app level. Bitchat launched in July 2025; see '
        '[Bitchat](/kb/bitchat/).') + (
        '\n\n'
        'Continue with [LibreMesh](/kb/libremesh/), [APRS](/kb/aprs/) and [Secure '
        'Scuttlebutt](/kb/secure-scuttlebutt/).'
    ),
    'marmot-protocol': '**Update, October 2026.** The numbered MIP documents '
        'described above are now deprecated: the Marmot repository holds a '
        'reorganised specification (foundation, protocol-core, transports, app '
        'components, features) marked *adopted*, with weekly normative changes '
        'listed in its changelog. The event kinds above are unchanged. For the '
        'main client built on it, see [White Noise](/kb/white-noise/); for an '
        'MLS-over-Nostr design that keeps a self-hostable coordinator instead of '
        'publishing to public relays, see [Cordn](/kb/cordn/).',
    'mls-wire': 'MLS is also being deployed without any central Delivery '
        'Service: [White Noise](/kb/white-noise/) runs it over public Nostr '
        'relays via the [Marmot](/kb/marmot-protocol/) protocol, and '
        '[Cordn](/kb/cordn/) keeps a single ordering coordinator per group that '
        'anyone can self-host behind a firewall.',
    'encrypted-messaging': 'Two newer MLS-based projects on Nostr identities: '
        '[White Noise](/kb/white-noise/), a relay-native messenger built on '
        'Marmot, and [Cordn](/kb/cordn/), group messaging through a coordinator '
        'you can run yourself.\n\n'
        'For a current comparison of identifiers, metadata, encryption defaults '
        'and readiness, see [Choosing a private messenger](/kb/compare-messengers/). '
        'Additional entries cover [Delta Chat](/kb/delta-chat/), '
        '[XMPP with OMEMO](/kb/xmpp-omemo/), [Jami](/kb/jami/), '
        '[Tox](/kb/tox/), [Quiet](/kb/quiet/) and [Veilid](/kb/veilid/).',
    'nostr-protocol': 'For end-to-end encrypted group chat built on Nostr keys '
        'and relays, see [White Noise](/kb/white-noise/) (the Marmot protocol) '
        'and [Cordn](/kb/cordn/).' + (
        '\n\n'
        'Continue with [Secure Scuttlebutt](/kb/secure-scuttlebutt/).'
        '\n\n'
        'Applications can be published on Nostr too: [nsites](/kb/nsite/) are static websites addressed by a pubkey, [napplets](/kb/napplet/) are sandboxed applets that never touch your key, and [Zapstore](/kb/zapstore/) distributes Android apps as signed Nostr releases.'
        '\n\n'
        'For pseudonymous public chat, [Nymchat](/kb/nymchat/) runs geohash and topic channels over ephemeral Nostr events, with NIP-17 private and group chats.'
    ),
    'meshtastic': '**Sibling project: MeshCore.** [MeshCore](/kb/meshcore/) runs '
        'on the same LoRa boards but relays only through dedicated repeaters and '
        'learns direct routes instead of flooding. It is lighter on airtime, but '
        'its cryptography is thinner (AES-128-ECB with a 2-byte MAC, no audit) and '
        'its main phone apps are closed source. The MeshCore entry has a '
        'side-by-side comparison, and [Building a Mesh](/guides/building-a-mesh/) '
        'helps you choose between them. For phone-only mesh chat with no radio '
        'hardware, see [Bitchat](/kb/bitchat/).',
    'off-grid-messaging': 'LoRa mesh has two main firmware families: '
        '[Meshtastic](/kb/meshtastic/) and its sibling [MeshCore](/kb/meshcore/), '
        'which relays only through dedicated repeaters and learns routes. For a '
        'Bluetooth mesh on phones alone, with a Nostr fallback, see '
        '[Bitchat](/kb/bitchat/).',
    'reticulum': 'The comparison above uses Meshtastic. Its sibling '
        '[MeshCore](/kb/meshcore/) sits in the same place relative to '
        'Reticulum: LoRa-only firmware with fixed repeaters, compared directly '
        'with [Meshtastic](/kb/meshtastic/) in the MeshCore entry.' + (
        '\n\n'
        'Continue with [Delay-tolerant networking](/kb/delay-tolerant-networking/).'
    ),
    'fips-mesh': 'Beside [Meshtastic](/kb/meshtastic/) in the table above '
        'belongs its sibling [MeshCore](/kb/meshcore/): Ed25519 node keys, '
        'flood-then-learned-path routing through dedicated repeaters, AES-128 '
        'with a 2-byte MAC, no forward secrecy, active development.',
    'briar': 'For a phone-only Bluetooth mesh with multi-hop relaying, '
        'store-and-forward couriers and a Nostr fallback, compare '
        '[Bitchat](/kb/bitchat/). '
        'For the wider field, see [Choosing a private messenger]'
        '(/kb/compare-messengers/).' + (
        '\n\n'
        'Continue with [Delay-tolerant networking](/kb/delay-tolerant-networking/).'
    ),
    'decentralized-storage': 'For a practical selection table, see '
        '[Choosing Decentralized Storage](/kb/compare-storage/). Continue with '
        '[Syncthing](/kb/syncthing/), [Tahoe-LAFS](/kb/tahoe-lafs/), '
        '[Local-first Software and CRDTs](/kb/local-first-crdts/), '
        '[BitTorrent for Archive Distribution](/kb/bittorrent-archives/), '
        '[IPNS and DNSLink](/kb/ipns-dnslink/), [Hypercore and Hyperdrive]'
        '(/kb/hypercore/) and [Kiwix](/kb/kiwix/). For a worked setup, follow '
        '[Private File Sync and Backup](/guides/private-file-sync-and-backup/).' ' '
        'For replicated code and collaboration records, '
        'see [Radicle](/kb/radicle/).' + (
        '\n\n'
        'Continue with [CryptPad](/kb/cryptpad/).'
    ),
    'ipfs-and-filecoin': 'Continue with [IPNS and DNSLink](/kb/ipns-dnslink/) '
        'for naming, [BitTorrent for Archive Distribution]'
        '(/kb/bittorrent-archives/) for another distribution model, and '
        '[Choosing Decentralized Storage](/kb/compare-storage/) for the '
        'retention and privacy comparison.',
    'arweave': 'For alternatives and their operating obligations, see '
        '[Choosing Decentralized Storage](/kb/compare-storage/) and '
        '[BitTorrent for Archive Distribution](/kb/bittorrent-archives/).',
    'blossom': 'Compare the storage and replication choices in '
        '[Choosing Decentralized Storage](/kb/compare-storage/) and '
        '[Hypercore and Hyperdrive](/kb/hypercore/).\n\n'
        'Blossom also hosts the files behind [nsites](/kb/nsite/) and [napplets](/kb/napplet/), which list their blobs by hash in signed Nostr manifests.',
    'pubky': 'For other ways to build and ship applications without a provider account, see [Sovereign Applications](/kb/sovereign-applications/).',
    'hyphanet-and-freenet': 'For other ways to distribute applications without a central host, see [Sovereign Applications](/kb/sovereign-applications/) and [Pear](/kb/pear-runtime/).',
    'sia-and-storj': 'For another encrypted storage design, see '
        '[Tahoe-LAFS](/kb/tahoe-lafs/). For a device-based setup, follow '
        '[Private File Sync and Backup](/guides/private-file-sync-and-backup/).',
    'signal-protocol': 'For the distinction between the Signal app and other '
        'messenger architectures, see [Choosing a private messenger]'
        '(/kb/compare-messengers/). Compare [XMPP with OMEMO](/kb/xmpp-omemo/) '
        'and [Delta Chat](/kb/delta-chat/).',
    'simplex': 'Compare this approach with [Delta Chat](/kb/delta-chat/), '
        '[XMPP with OMEMO](/kb/xmpp-omemo/) and [Jami](/kb/jami/) in '
        '[Choosing a private messenger](/kb/compare-messengers/).',
    'session-messenger': 'For a current comparison of identifiers, encryption '
        'defaults and network dependencies, see [Choosing a private messenger]'
        '(/kb/compare-messengers/).',
    'cwtch': 'Compare [Quiet](/kb/quiet/), [Jami](/kb/jami/) and the other '
        'architectures in [Choosing a private messenger](/kb/compare-messengers/). '
        'For document submissions, see [OnionShare](/kb/onionshare/) and '
        '[SecureDrop](/kb/securedrop/).',
    'matrix': 'Compare [XMPP with OMEMO](/kb/xmpp-omemo/) and '
        '[Delta Chat](/kb/delta-chat/) in [Choosing a private messenger]'
        '(/kb/compare-messengers/).',
    'lightning-network': 'For applications of Lightning, see '
        '[Fedimint](/kb/fedimint/) for federated ecash and gateway contracts, '
        '[RoboSats](/kb/robosats/) for peer-to-peer acquisition using hold '
        'invoices, and [BTCPay Server](/kb/btcpay-server/) for accepting '
        'payments. Their entries distinguish guardian, coordinator and '
        'wallet custody.',
    'cashu-ecash': 'For a dedicated account of guardian custody, threshold '
        'blind signatures and Lightning gateway contracts, see '
        '[Fedimint](/kb/fedimint/). Compare it with '
        '[Bitcoin self-custody](/guides/bitcoin-self-custody/), '
        '[BTCPay Server](/kb/btcpay-server/) and '
        '[Zcash](/kb/zcash/) when deciding which custody and privacy '
        'assumptions fit a payment.',
    'coinjoin': 'For related payment-privacy choices, see '
        '[Silent Payments](/kb/silent-payments/) for reusable Bitcoin '
        'addresses, [Zcash](/kb/zcash/) for shielded pools, and '
        '[BTCPay Server](/kb/btcpay-server/) for running a payment '
        'processor. The [P2P acquisition comparison]'
        '(/kb/compare-p2p-bitcoin-acquisition/) covers custody and identity '
        'disclosure when obtaining bitcoin.',
    'decentralized-identity': 'For server-based social federation and its migration boundaries, see [ActivityPub](/kb/activitypub/).\n\nContinue with [Biscuit authorization tokens](/kb/biscuit/).',
    'zero-knowledge-proofs': 'For program identity, proof modes and outsourced proving, see [general-purpose zkVMs](/kb/zkvms/).',
    'zkemail': 'For evidence from web sessions, compare [TLSNotary](/kb/tlsnotary/).',
    'private-information-retrieval': 'For privacy across storage reads and writes, see [oblivious RAM](/kb/oblivious-ram/).',
    'confidential-computing': 'For an SGX application environment, see [Gramine](/kb/gramine/). For alternatives and their trust boundaries, see [private computation compared](/kb/compare-private-computation/).',
    'pir-use-cases': 'For separating a request from its network origin, compare [Oblivious HTTP and DNS](/kb/oblivious-http/).',
    'akash': 'For a deployment walkthrough with an exit plan, see [deploying on decentralized compute](/guides/deploying-on-decentralized-compute/).\n\nContinue with [Compare decentralized compute platforms](/kb/compare-decentralized-compute/).',
    'remote-attestation': 'For a concrete SGX verification workflow, see [verifying a confidential workload](/guides/verifying-a-confidential-workload/).\n\nContinue with [TEE state, recovery and revocation](/kb/tee-state-and-revocation/).',
    'semaphore': 'For an executable v4 example and application-level checks, see [building a ZK membership proof](/guides/building-a-zk-membership-proof/).',
    'decentralized-dns': 'For renewal, resolution and key-recovery decisions, see [naming systems compared](/kb/compare-naming-systems/).',
    'identity-and-pseudonymity': 'The glossary distinguishes [pseudonymity](/glossary/#pseudonymity), [Sybil attacks](/glossary/#sybil-attack) and [Sybil resistance](/glossary/#sybil-resistance).',
    'opaque-and-pake': 'Continue with [Magic Wormhole](/kb/magic-wormhole/).',
    'batman-adv-and-cjdns': 'Continue with [LibreMesh](/kb/libremesh/) and [Build a community Wi-Fi network](/guides/community-wifi-network/).',
    'hf-data-modes': 'Continue with [APRS](/kb/aprs/).',
    'verifiable-credentials': 'Continue with [Biscuit authorization tokens](/kb/biscuit/).',
    'threshold-signatures': 'Continue with [drand and tlock](/kb/drand-tlock/).',
    'verifiable-delay-functions': 'Continue with [drand and tlock](/kb/drand-tlock/).',
    'satellite-iot': 'Continue with [Satellite broadband and direct-to-cell](/kb/satellite-broadband/).',
    'financial-sovereignty': 'Continue with [Stablecoins and sovereignty](/kb/stablecoins-and-sovereignty/).',
    'ens': 'Continue with [Sovereign name lifecycle](/kb/sovereign-name-lifecycle/).',
    'handshake': 'Continue with [Sovereign name lifecycle](/kb/sovereign-name-lifecycle/).',
    'pkarr': 'Continue with [Sovereign name lifecycle](/kb/sovereign-name-lifecycle/).',
    'tee-technologies': 'Continue with [TEE state, recovery and revocation](/kb/tee-state-and-revocation/).',
    'tee-side-channel-attacks': 'Continue with [TEE state, recovery and revocation](/kb/tee-state-and-revocation/).',
    'post-quantum-cryptography': 'Continue with [Build a post-quantum cryptographic inventory](/kb/pqc-cryptographic-inventory/).',
    'pqc-deployment-tracker': 'Continue with [Build a post-quantum cryptographic inventory](/kb/pqc-cryptographic-inventory/).',
    'hybrid-kem-migration': 'Continue with [Build a post-quantum cryptographic inventory](/kb/pqc-cryptographic-inventory/).',
    'fully-homomorphic-encryption': 'Continue with [Compare fully homomorphic encryption libraries](/kb/compare-fhe-libraries/).',
    'fhe-bootstrapping-and-verification': 'Continue with [Compare fully homomorphic encryption libraries](/kb/compare-fhe-libraries/).',
    'decentralized-compute': 'Continue with [Compare decentralized compute platforms](/kb/compare-decentralized-compute/).',
    'bacalhau': 'Continue with [Compare decentralized compute platforms](/kb/compare-decentralized-compute/).',
    'swarm-robotics': 'Project-by-project maintenance is in [Open-Source Swarm Projects Compared](/kb/compare-open-source-swarm-projects/). A simulation-first learning path is [Getting Started with Swarm Robotics](/guides/getting-started-with-swarm-robotics/).',
}
ENTRY_APPEND['off-grid-networks'] += (
    '\n\nFor reach, hardware, encryption and readiness across the options, see '
    '[off-grid communication compared](/kb/compare-off-grid/).')
# vault slug -> related slugs written into the emitted front matter (shown first)
ENTRY_RELATED = {
    'tor': ['pluggable-transports', 'ooni', 'self-hosted-circumvention-server',
            'using-tor-safely'],
    'map-censorship-resistance': ['pluggable-transports', 'outline', 'psiphon',
                                 'wireguard', 'ooni',
                                 'self-hosted-circumvention-server'],
    'nostr-vpn': ['wireguard', 'outline', 'psiphon',
                  'self-hosted-circumvention-server'],
    'meshtastic': ['meshcore', 'building-a-mesh', 'bitchat', 'reticulum',
                   'off-grid-networks', 'off-grid-messaging'],
    'off-grid-messaging': ['meshtastic', 'meshcore', 'bitchat', 'briar', 'reticulum'],
    'off-grid-networks': ['meshtastic', 'meshcore', 'bitchat', 'reticulum',
                          'building-a-mesh'],
    'lightning-network': ['fedimint', 'robosats', 'btcpay-server', 'cashu-ecash'],
    'cashu-ecash': ['fedimint', 'bitcoin-self-custody', 'btcpay-server', 'zcash'],
    'coinjoin': ['silent-payments', 'zcash', 'btcpay-server',
                'compare-p2p-bitcoin-acquisition'],
}

# Cross-links for the November 2026 gap-backlog notes: new entry -> related,
# plus back-links from the vault-origin hubs that should point at them.
_NOV2026_RELATED = {
    'local-ai-inference': ['confidential-ai-inference', 'private-llm-inference-patterns', 'decentralized-compute'],
    'amateur-radio-resilience': ['hf-data-modes', 'aprs', 'license-free-radio', 'meshtastic', 'compare-off-grid'],
    'license-free-radio': ['amateur-radio-resilience', 'hf-data-modes', 'meshtastic', 'compare-off-grid'],
    'lora-mesh-field-guide': ['meshtastic', 'meshcore', 'off-grid-power-and-antennas', 'openmanet', 'compare-off-grid'],
    'off-grid-power-and-antennas': ['lora-mesh-field-guide', 'meshtastic', 'openmanet', 'reticulum-in-practice'],
    'offline-maps-and-knowledge-kit': ['kiwix', 'internet-shutdown-preparedness', 'off-grid-networks'],
    'openmanet': ['batman-adv-and-cjdns', 'meshtastic', 'lora-mesh-field-guide', 'compare-off-grid'],
    'reticulum-in-practice': ['reticulum', 'off-grid-power-and-antennas', 'lora-mesh-field-guide'],
    'starlink-risk': ['satellite-broadband', 'satellite-datacasting', 'blockstream-satellite', 'internet-shutdown-preparedness'],
    'satellite-datacasting': ['blockstream-satellite', 'satellite-broadband', 'starlink-risk'],
    'accepting-bitcoin-in-person': ['lnbits', 'btcpay-server', 'legal-exposure-parallel-economy', 'lightning-network'],
    'bitcoin-contracts-and-escrow': ['p2p-markets-nostr-lightning', 'bitvm', 'threshold-signatures', 'lightning-network'],
    'inheritance-and-dead-mans-switches': ['bitcoin-self-custody', 'hardware-wallets', 'nostr-key-custody', 'threshold-signatures'],
    'lnbits': ['accepting-bitcoin-in-person', 'btcpay-server', 'lightning-network', 'value-for-value'],
    'legal-exposure-parallel-economy': ['parallel-polis-and-agorism', 'stablecoin-issuer-risk', 'compare-p2p-bitcoin-acquisition', 'bitcoin-self-custody'],
    'p2p-markets-nostr-lightning': ['bisq', 'robosats', 'bitcoin-contracts-and-escrow', 'compare-p2p-bitcoin-acquisition', 'value-for-value'],
    'parallel-polis-and-agorism': ['legal-exposure-parallel-economy', 'financial-sovereignty', 'p2p-markets-nostr-lightning'],
    'payjoin-and-ark': ['coinjoin', 'lightning-network', 'silent-payments', 'cashu-ecash'],
    'stablecoin-issuer-risk': ['stablecoins-and-sovereignty', 'legal-exposure-parallel-economy', 'bitcoin-self-custody'],
    'value-for-value': ['lightning-network', 'cashu-ecash', 'p2p-markets-nostr-lightning', 'lnbits'],
    'running-a-nostr-relay': ['nostr-protocol', 'nostr-groups-and-git', 'metadata-resistance', 'nostr-identity'],
    'globaleaks': ['securedrop', 'onionshare', 'tor', 'documenting-abuses'],
    'modern-anti-dpi-protocols': ['censorship-circumvention', 'pluggable-transports', 'self-hosted-circumvention-server', 'ooni'],
    'nostr-groups-and-git': ['nostr-protocol', 'running-a-nostr-relay', 'radicle', 'compare-social-protocols'],
    'running-a-pubky-homeserver': ['pubky', 'pkarr', 'compare-social-protocols'],
    'compare-social-protocols': ['nostr-identity', 'at-protocol', 'activitypub', 'pubky', 'secure-scuttlebutt'],
    'escape-pir': ['pir-research-frontier', 'simplepir-doublepir', 'private-information-retrieval'],
    'device-seizure-and-borders': ['phone-hardening', 'duress-and-plausible-deniability', 'grapheneos', 'suspected-device-compromise'],
    'documenting-abuses': ['device-seizure-and-borders', 'street-and-protest-surveillance', 'sanitizing-documents', 'globaleaks'],
    'duress-and-plausible-deniability': ['device-seizure-and-borders', 'phone-hardening', 'grapheneos', 'encrypting-files-and-backups'],
    'phone-hardening': ['device-seizure-and-borders', 'grapheneos', 'mobile-location-privacy', 'street-and-protest-surveillance'],
    'street-and-protest-surveillance': ['device-seizure-and-borders', 'phone-hardening', 'mobile-location-privacy', 'documenting-abuses'],
    # existing vault-origin hubs pointing at the new notes
    'meshtastic': ['lora-mesh-field-guide', 'off-grid-power-and-antennas'],
    'reticulum': ['reticulum-in-practice'],
    'lightning-network': ['lnbits', 'payjoin-and-ark'],
    'coinjoin': ['payjoin-and-ark'],
    'hardware-wallets': ['inheritance-and-dead-mans-switches'],
    'nostr-protocol': ['running-a-nostr-relay', 'nostr-groups-and-git', 'value-for-value'],
    'pubky': ['running-a-pubky-homeserver'],
    'financial-sovereignty': ['parallel-polis-and-agorism', 'legal-exposure-parallel-economy', 'accepting-bitcoin-in-person'],
    'off-grid-networks': ['lora-mesh-field-guide', 'amateur-radio-resilience', 'license-free-radio', 'swarm-robotics'],
    'swarm-robotics': ['compare-open-source-swarm-projects', 'getting-started-with-swarm-robotics', 'off-grid-networks', 'lora-mesh-field-guide', 'meshtastic', 'reticulum'],
    'decentralized-compute': ['local-ai-inference'],
}
for _k, _v in _NOV2026_RELATED.items():
    ENTRY_RELATED[_k] = list(dict.fromkeys(ENTRY_RELATED.get(_k, []) + _v))

# Back-links from vault-origin entries to the December 2026 original entries.
_DEC2026_RELATED = {
    'off-grid-power-and-antennas': ['energy-independence'],
    'street-and-protest-surveillance': ['alpr-counter-surveillance'],
    'modern-anti-dpi-protocols': ['client-side-dpi-bypass'],
    'yggdrasil': ['iroh'],
    'reticulum': ['reticulum-ble-and-bridges'],
    'reticulum-in-practice': ['reticulum-ble-and-bridges'],
    'cashu-ecash': ['http-402-agent-payments'],
    'verifiable-credentials': ['zk-passport-credentials'],
    'coinjoin': ['coinswap-openswap'],
}
for _k, _v in _DEC2026_RELATED.items():
    ENTRY_RELATED[_k] = list(dict.fromkeys(ENTRY_RELATED.get(_k, []) + _v))

# glossary slug -> replacement definition_md / extra see-slugs
GLOSSARY_DEF = {
    'lora': 'Low-power long-range radio modulation (sub-GHz ISM bands) used by '
            '[Meshtastic](/kb/meshtastic/), [MeshCore](/kb/meshcore/) and other '
            'off-grid networks.',
}
GLOSSARY_SEE = {'lora': ['meshtastic', 'meshcore']}

# Site terms absent from the read-only vault. These replace a matching slug
# if the vault later adds it, so editorial definitions remain reproducible.
GLOSSARY_ADD = [
    {
        'term': 'Deep packet inspection (DPI)',
        'slug': 'deep-packet-inspection-dpi',
        'definition_md': 'Inspection of network traffic to recognise protocols '
            'from packet contents or patterns, including when the carried data '
            'is encrypted. Censors can use it to identify and block tunnels. '
            'See [WireGuard](/kb/wireguard/) and '
            '[Psiphon\'s protocol explanation](https://psiphon.ca/en/faq.html).',
        'see': ['wireguard', 'psiphon', 'pluggable-transports'],
    },
    {
        'term': 'Bridge',
        'slug': 'bridge',
        'definition_md': 'A Tor relay omitted from the public relay directory, '
            'providing an alternative entry when known relays are blocked. '
            'See [pluggable transports and bridges](/kb/pluggable-transports/) '
            'and [Tor\'s relay guide]'
            '(https://community.torproject.org/relay/types-of-relays/).',
        'see': ['tor', 'pluggable-transports'],
    },
    {
        'term': 'Pluggable transport',
        'slug': 'pluggable-transport',
        'definition_md': 'A transport layer that changes how a connection '
            'looks on the network to make blocking harder. Tor documents '
            'obfs4, Snowflake, meek and WebTunnel in its '
            '[circumvention guide]'
            '(https://support.torproject.org/tor-browser/circumvention/unblocking-tor/). '
            'Compare them in [pluggable transports and bridges]'
            '(/kb/pluggable-transports/).',
        'see': ['pluggable-transports', 'tor'],
    },
    {
        'term': 'Erasure coding',
        'slug': 'erasure-coding',
        'definition_md': 'Encoding data into N shares so that any k valid '
            'shares can reconstruct it. [Tahoe-LAFS](/kb/tahoe-lafs/) uses '
            'this to tolerate missing shares; availability still depends on '
            'share placement and retention. '
            '[Architecture](https://tahoe-lafs.readthedocs.io/en/latest/architecture.html).',
        'see': ['tahoe-lafs', 'compare-storage'],
    },
    {
        'term': 'Pinning',
        'slug': 'pinning',
        'definition_md': 'Protecting IPFS data from garbage collection on a '
            'node. A pin is a local retention choice, not a guarantee that '
            'another node will keep the data or stay online. '
            '[IPFS persistence documentation](https://docs.ipfs.tech/concepts/persistence/).',
        'see': ['ipfs-and-filecoin', 'ipns-dnslink', 'compare-storage'],
    },
    {
        'term': 'Content addressing',
        'slug': 'content-addressing',
        'definition_md': 'Identifying data by an identifier derived from its '
            'contents rather than its server location. In IPFS, changing '
            'content changes its CID; the identifier does not itself keep '
            'a copy available. '
            '[IPFS content addressing](https://docs.ipfs.tech/concepts/content-addressing/).',
        'see': ['ipfs-and-filecoin', 'bittorrent-archives', 'blossom'],
    },
    {
        'term': 'Post-compromise security',
        'slug': 'post-compromise-security',
        'definition_md': 'Recovery of confidentiality for future messages after '
            'an attacker loses access and honest participants introduce fresh '
            'secret key material. It does not repair an ongoing endpoint compromise '
            'or erase previously exposed messages. See '
            '[RFC 9420](https://www.rfc-editor.org/rfc/rfc9420.html).',
        'see': ['signal-protocol', 'mls-wire', 'xmpp-omemo'],
    },
    {
        'term': 'Anonymity set',
        'slug': 'anonymity-set',
        'definition_md': 'The possible subjects an observer cannot distinguish '
            'as responsible for an action, such as sending a message. The set '
            'depends on the observer\'s information and can change over time; '
            'it is not automatically every user of a network. See '
            '[Pfitzmann and Hansen\'s terminology paper]'
            '(https://dud.inf.tu-dresden.de/literatur/Anon_Terminology_v0.34.pdf).',
        'see': ['metadata-resistance', 'tor', 'mix-networks'],
    },
    {
        'term': 'Sybil attack',
        'slug': 'sybil-attack',
        'definition_md': 'One participant presents multiple identities to gain '
            'influence that a system intended to distribute among independent '
            'participants. See [Douceur\'s original paper]'
            '(https://www.microsoft.com/en-us/research/publication/the-sybil-attack/) '
            'and [proof of personhood](/kb/proof-of-personhood/).',
        'see': ['proof-of-personhood', 'web-of-trust'],
    },
    {
        'term': 'Sybil resistance',
        'slug': 'sybil-resistance',
        'definition_md': 'Measures that limit the influence one participant can '
            'gain through multiple identities. The assumption matters: '
            '[Douceur\'s analysis]'
            '(https://www.microsoft.com/en-us/research/publication/the-sybil-attack/) '
            'examines identity certification and the limits of resource-based '
            'tests. A [membership proof]'
            '(/guides/building-a-zk-membership-proof/) alone does not establish '
            'one identity per person.',
        'see': ['proof-of-personhood', 'semaphore'],
    },
    {
        'term': 'Pseudonymity',
        'slug': 'pseudonymity',
        'definition_md': 'Being identified by a pseudonym. Reusing it can link '
            'activities even when a personal name is unknown; separate '
            'pseudonyms can reduce linkage across contexts. See '
            '[RFC 6973]'
            '(https://www.rfc-editor.org/rfc/rfc6973.html) and '
            '[identity and pseudonymity](/kb/identity-and-pseudonymity/).',
        'see': ['identity-and-pseudonymity', 'metadata-resistance'],
    },
    {
        'term': 'Offline attenuation',
        'slug': 'offline-attenuation',
        'definition_md': (
            'Adding restrictions to an authorization token without contacting its '
            'issuer. Biscuit uses signed blocks and scoped policy checks so an appended '
            'block can reduce authority. See [Biscuit](/kb/biscuit/) and its '
            '[introduction](https://biscuitsec.org/docs/getting-started/introduction/).'
        ),
        'see': ['biscuit', 'verifiable-credentials'],
    },
    {
        'term': 'Bundle Protocol',
        'slug': 'bundle-protocol',
        'definition_md': (
            'A protocol for carrying application data across networks with intermittent '
            'connectivity. Version 7 is specified in [RFC '
            '9171](https://www.rfc-editor.org/rfc/rfc9171.html); custody transfer is '
            'outside its base protocol. See [delay-tolerant '
            'networking](/kb/delay-tolerant-networking/).'
        ),
        'see': ['delay-tolerant-networking', 'off-grid-networks'],
    },
    {
        'term': 'Cryptographic inventory',
        'slug': 'cryptographic-inventory',
        'definition_md': (
            'A maintained record of where systems depend on cryptography and which '
            'implementations, owners and suppliers must participate in a migration. See '
            'the [inventory workflow](/kb/pqc-cryptographic-inventory/) and [CISA, NSA '
            'and NIST '
            'guidance](https://www.cisa.gov/resources-tools/resources/quantum-readiness-migration-post-quantum-cryptography).'
        ),
        'see': ['pqc-cryptographic-inventory', 'post-quantum-cryptography'],
    },
]


_WL_PLAIN_CI = {k.lower() for k in WIKILINK_PLAIN}


def wikilink_override(name):
    """-> ('url', url) | ('plain', None) | None for a wikilink name segment."""
    n = (name or '').strip()
    if n in WIKILINK_OVERRIDES:
        return 'url', WIKILINK_OVERRIDES[n]
    if n in WIKILINK_PLAIN:
        return 'plain', None
    nl = n.lower()
    if nl in _WL_OVR_CI:
        return 'url', _WL_OVR_CI[nl]
    if nl in _WL_PLAIN_CI:
        return 'plain', None
    return None

HEADING_DATE = re.compile(r'([A-Z][a-z]+) (\d{1,2}) (\d{4})')
MONTHS = {m: i for i, m in enumerate(
    ['January', 'February', 'March', 'April', 'May', 'June', 'July',
     'August', 'September', 'October', 'November', 'December'], 1)}


def slugify(t):
    s = re.sub(r'[^a-z0-9]+', '-', str(t).lower()).strip('-')
    return re.sub(r'-+', '-', s)[:60]


def norm_date(d):
    """Vault frontmatter dates arrive as date objects or strings; normalise."""
    if d is None:
        return None
    if isinstance(d, (datetime.date, datetime.datetime)):
        return d.strftime('%Y-%m-%d')
    s = str(d).strip()
    m = re.match(r'^(\d{4})-(\d{2})-(\d{2})', s)
    if m:
        return m.group(0)
    return s


def yq(s):
    """Quote a string for hand-written YAML frontmatter (JSON quoting is valid YAML)."""
    return json.dumps(str(s), ensure_ascii=False)


def ylist(items):
    return '[' + ', '.join(yq(i) for i in items) + ']'


# ---------------------------------------------------------------- vault model

class Vault:
    def __init__(self, path):
        self.path = os.path.abspath(path)
        self.notes = {}          # rel path (posix) -> raw text
        for root, dirs, files in os.walk(self.path):
            if '.git' in root.split(os.sep):
                continue
            for f in files:
                if f.endswith('.md'):
                    p = os.path.join(root, f)
                    rel = os.path.relpath(p, self.path).replace(os.sep, '/')
                    self.notes[rel] = open(p, encoding='utf-8').read()
        self.head = self._git_head()

    def _git_head(self):
        try:
            r = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=self.path,
                               capture_output=True, text=True)
            return r.stdout.strip() or None
        except OSError:
            return None


def parse_note(text):
    m = re.match(r'^---\n(.*?)\n---\n', text, re.S)
    if not m:
        return {}, text
    try:
        fm = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        fm = {}
    return fm, text[m.end():]


# ---------------------------------------------------------------- link index

class LinkIndex:
    """Resolves [[wikilink]] targets to site URLs."""

    def __init__(self, vmap, vault):
        self.entries = {}      # vault path -> entry spec
        self.brief_specs = vmap.get('briefings') or []
        self.vault = vault
        for path, spec in (vmap.get('entries') or {}).items():
            self.entries[path] = dict(spec, path=path)
        # stem -> paths (two basenames are duplicated across folders)
        self.stem_paths = defaultdict(list)
        for path in self.entries:
            stem = os.path.basename(path)[:-3]
            self.stem_paths[stem].append(path)
        # duplicated basenames: prefer the 13-/11- folder versions by default
        self.stem_prefer = {}
        for stem, paths in self.stem_paths.items():
            if len(paths) > 1:
                for p in paths:
                    if p.split('/')[0].split('-')[0] in ('13', '11'):
                        self.stem_prefer[stem] = p
        # briefing notes: stem -> (series, date, title, path)
        self.briefings = {}
        for rel, text in vault.notes.items():
            stem = os.path.basename(rel)[:-3]
            spec = self._brief_match(stem)
            if spec:
                fm, _ = parse_note(text)
                date = norm_date(fm.get('created')) or self._date_from_title(stem)
                self.briefings[stem] = {'series': spec['series'], 'date': date,
                                        'title': fm.get('title') or stem, 'path': rel}
        # aliases / titles of mapped entries -> path (lowercase key)
        self.aliases = {}
        for path, spec in self.entries.items():
            fm, _ = parse_note(vault.notes.get(path, ''))
            names = []
            if fm.get('title'):
                names.append(str(fm['title']))
            for a in (fm.get('aliases') or []):
                names.append(str(a))
            for n in names:
                self.aliases.setdefault(n.strip().lower(), path)

    def _brief_match(self, stem):
        for spec in self.brief_specs:
            if re.match(spec['pattern'], stem):
                return spec
        return None

    @staticmethod
    def _date_from_title(stem):
        m = HEADING_DATE.search(stem)
        if m and m.group(1) in MONTHS:
            return '%04d-%02d-%02d' % (int(m.group(3)), MONTHS[m.group(1)], int(m.group(2)))
        return None

    # -- resolution ------------------------------------------------------

    def entry_url(self, spec):
        if spec['type'] == 'guide':
            return '/guides/%s/' % spec['slug']
        return '/kb/%s/' % spec['slug']

    @staticmethod
    def folder_key(folder):
        """'08-Mix-Networks' / '08 - Mix Networks' -> '08'."""
        m = re.match(r'\s*(\d+)', folder)
        return m.group(1).zfill(2) if m else None

    def resolve(self, target):
        """-> ('url', url) | ('text',) unresolved; plus display text decided by caller."""
        t = target.split('#')[0].strip()
        if t.endswith('.md'):
            t = t[:-3]
        folder, name = (t.split('/', 1) + [''])[:2] if '/' in t else ('', t)
        name = name.strip()
        if not name and not folder:
            return None
        # vault meta notes
        if name in ('Glossary',) and not folder:
            return 'url', '/glossary/'
        if name in ('Sources',) and not folder:
            return 'url', '/sources/'
        if name == 'Research Methodology' and not folder:
            return 'url', '/method/'
        if name == 'README' and not folder:
            return 'url', '/about/'
        if name == 'CHANGELOG' and not folder:
            return 'plain', None
        fkey = self.folder_key(folder) if folder else None
        if not fkey and re.match(r'^\d+\s*-\s*\S', name):
            # [[08-Mix-Networks]] / [[08 - Mix Networks]]: a section folder link
            fkey = self.folder_key(name)
        if fkey:
            pillar = FOLDER_PILLAR.get(fkey)
            if pillar and name in ('', '_Index', '_index', 'Index'):
                return 'url', '/pillars/%s/' % pillar
            if pillar and fkey and not folder and self.folder_key(name) == fkey:
                return 'url', '/pillars/%s/' % pillar
        # mapped entries: exact stem, honouring folder hints
        if name in self.stem_paths:
            paths = self.stem_paths[name]
            path = None
            if fkey:
                path = next((p for p in paths if self.folder_key(p.split('/')[0]) == fkey), None)
            if path is None and len(paths) > 1:
                path = self.stem_prefer.get(name, sorted(paths)[0])
            elif path is None:
                path = paths[0]
            return 'url', self.entry_url(self.entries[path])
        # briefing notes
        if name in self.briefings:
            b = self.briefings[name]
            return 'url', '/briefings/%s/%s/' % (b['series'], b['date'])
        # briefing notes referenced by a shortened series name ("Identity Sunday — …")
        if len(name) > 12:
            hits = {(b['series'], b['date']) for s, b in self.briefings.items()
                    if (s.endswith(name) or name.endswith(s))
                    and (not fkey or self.folder_key(b['path'].split('/')[0]) == fkey)}
            if len(hits) == 1:
                s, d = next(iter(hits))
                return 'url', '/briefings/%s/%s/' % (s, d)
        # aliases and vault titles of mapped entries
        if not folder:
            p = self.aliases.get(name.lower())
            if p:
                return 'url', self.entry_url(self.entries[p])
        ov = wikilink_override(name) or wikilink_override(t)
        if ov:
            return ov
        return 'text', None


# ---------------------------------------------------------------- transforms

def strip_wikilinks_text(s):
    """[[Note|Alias]] -> Alias for display text."""
    def sub(m):
        t = m.group(1).split('#')[0]
        if '|' in t:
            t = t.split('|', 1)[1]
        else:
            t = t.rsplit('/', 1)[-1]
            if t.endswith('.md'):
                t = t[:-3]
        return t.strip()
    return WIKILINK.sub(sub, s)


def vault_lang(s):
    for a, b in VAULT_LANG:
        s = s.replace(a, b)
    return s


DEK_PROCESS = re.compile(
    r'^Written \d{4}|Facts below were read|Versions below were read|was read on \d|'
    r'This note is this library|from primary sources:|This is (?:the|this) (?:vault|library) guide|'
    r'\bwas \d[\d,]* on \d{4}-|^Status pointer|Weekly Update|^Deep-dive companion to')


def tidy_dek(dek, first_para):
    """Subtitles are one or two sentences. Drop authoring notes ('Facts below were
    read on ...') and cap the length; fall back to the first paragraph."""
    if not (DEK_PROCESS.search(dek) or len(dek) > 420):
        return dek
    for source in (dek, plain_md(first_para or '')):
        keep = [x for x in split_sentences(source) if not DEK_PROCESS.search(x)]
        out = ''
        for x in keep:
            if out and len(out) + len(x) > 320:
                break
            out = (out + ' ' + x).strip()
        if out:
            return out
    return dek


def plain_md(s):
    """Markdown-ish text -> plain text (links, marks, emphasis)."""
    s = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'\1', s)
    s = re.sub(r'\*([^*]+)\*', r'\1', s)
    s = re.sub(r'`([^`]+)`', r'\1', s)
    s = strip_wikilinks_text(s)
    return ' '.join(s.split())


def split_sentences(text):
    """Sentence split that does not break on '1. Word' list numbering."""
    frags = [s for s in re.split(r'(?<=[.!?])\s+', text.strip()) if s]
    out = []
    for f in frags:
        if out and re.search(r'(?<!\S)\d{1,2}\.$', out[-1]) and f[:1].isupper():
            out[-1] = out[-1] + ' ' + f
        else:
            out.append(f)
    return out


def make_description(pool, log, slug):
    """Meta description: 70-160 chars, ends with a full stop, cut at a boundary."""
    sents = []
    for p in pool:
        sents.extend(split_sentences(p))
    # whole sentences first: stop as soon as we are >= 70 chars
    acc = ''
    for s in sents:
        cand = (acc + ' ' + s).strip() if acc else s
        if len(cand) > 160:
            break
        acc = cand
        if len(acc) >= 70:
            return acc.replace('"', '')
    # first sentence too long (or all too short): accumulate clause atoms
    atoms = []
    for s in sents:
        atoms.extend(re.split(r'(?<=[,;:])\s+|(?<=\s)[—–]\s+', s))
    acc = ''
    for a in atoms:
        cand = (acc + ' ' + a).strip() if acc else a
        if len(cand) > 160:
            break
        acc = cand
        if len(acc) >= 70:
            break
    acc = acc.rstrip(' ,;:—–')
    if not (70 <= len(acc) <= 160):
        # last resort: hard word cut of the full text
        text = ' '.join(sents)
        acc = text[:157].rsplit(' ', 1)[0].rstrip(' ,;:—–')
        for _ in range(3):
            if acc.rsplit(' ', 1)[-1].lower() in ('and', 'or', 'with', 'for', 'that', 'of', 'to', 'a', 'an', 'the', 'in', 'on'):
                acc = acc.rsplit(' ', 1)[0]
            else:
                break
    if not acc.endswith('.'):
        acc += '.'
    log.append(slug)
    return acc.replace('"', '')


COMMENT = re.compile(r'<!--.*?-->', re.S)
CALLOUT = re.compile(r'^> ?\[!([a-z-]+)\]([^\n]*)$')


def transform_body(body, index, drop_extra=None):
    """Vault markdown -> site markdown. Returns (body, dek, unresolved_counter)."""
    unresolved = Counter()
    lines = body.split('\n')

    # strip HTML comments (may span lines)
    body = COMMENT.sub('', '\n'.join(lines))
    lines = body.split('\n')

    # drop the first H1
    for i, l in enumerate(lines):
        if l.strip():
            if l.startswith('# '):
                lines = lines[i + 1:]
            break

    # italic one-line summary -> dek
    dek = None
    for i, l in enumerate(lines):
        s = l.strip()
        if not s:
            continue
        if re.match(r'^\*[^*\n]+\*$', s):
            dek = strip_wikilinks_text(s[1:-1]).strip()
            lines = lines[:i] + lines[i + 1:]
        break
    # drop vault-internal H2 sections
    drop_re = DROP_HEAD
    if drop_extra:
        drop_re = re.compile(DROP_HEAD.pattern + '|' + drop_extra.pattern, re.I)
    out, dropping = [], False
    for l in lines:
        if l.startswith('## '):
            dropping = bool(drop_re.match(l[3:].strip()))
            if dropping:
                continue
        if not dropping:
            out.append(l)
    lines = out

    # vault-internal language
    text = '\n'.join(lines)
    for a, b in PRE_SCRUB:
        text = text.replace(a, b)
        if dek:
            dek = dek.replace(a, b)
    for a, b in VAULT_LANG:
        text = text.replace(a, b)
    for rx, rep in INTERNAL_PROSE:
        text = re.sub(rx, rep, text)
    lines = text.split('\n')
    if dek:
        dek = vault_lang(dek)

    # authoring provenance ("Facts below were read on ...") is not reader content
    cleaned = []
    for l in lines:
        m = re.match(r'^\*(.*?)\s*(?:Facts|Versions) below were read\b.*\*$', l)
        if m:
            if m.group(1).strip():
                cleaned.append('*' + m.group(1).strip() + '*')
            continue
        if re.match(r'^(?:Facts|Versions) below were read\b[^\n]{0,400}$', l):
            continue
        cleaned.append(l)
    lines = cleaned

    # drop decorative '---' separators (they would render as setext headings)
    lines = [l for i, l in enumerate(lines)
             if not (re.match(r'^(-{3,}|\*{3,}|_{3,})$', l.strip()) )]

    # wikilinks, callouts, highlights outside code fences
    out = []
    fence = False
    callout = None  # (kind, title, buf_lines)
    for l in lines:
        if l.lstrip().startswith('```'):
            fence = not fence
            out.append(l)
            continue
        if fence:
            out.append(l)
            continue
        if re.match(r'^#\d', l):
            l = '\\' + l  # '#338 ...' is an issue reference, not an ATX heading
        m = CALLOUT.match(l)
        if m and callout is None:
            callout = (m.group(1).lower(), m.group(2).strip(), [])
            continue
        if callout is not None:
            if l.startswith('>'):
                callout[2].append(re.sub(r'^> ? ?', '', l))
                continue
            out.extend(render_callout(callout, index, unresolved))
            callout = None
        l = re.sub(r'==([^=\n]+)==', r'<mark>\1</mark>', l)
        out.append(resolve_line(l, index, unresolved))
    if callout is not None:
        out.extend(render_callout(callout, index, unresolved))

    # collapse >2 consecutive blank lines
    body = re.sub(r'\n{3,}', '\n\n', '\n'.join(out)).strip() + '\n'
    return body, dek, unresolved


MDLINK = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')


def resolve_line(l, index, unresolved):
    """Resolve [[wikilinks]] and vault-relative [label](note.md) links."""
    def sub(m):
        target = m.group(1)
        alias = None
        if '|' in target:
            target, alias = target.split('|', 1)
        target = target.strip()
        alias = (alias or '').strip()
        stem_text = strip_wikilinks_text('[[' + target + ']]')
        disp = alias or stem_text
        if not target.split('#')[0].strip():
            frag = target.split('#', 1)[1].strip()
            return frag or disp
        r = index.resolve(target)
        if r and r[0] == 'url':
            return '[%s](%s)' % (disp, r[1])
        if r and r[0] == 'plain':
            return disp or stem_text
        unresolved[re.sub(r'\.md$', '', target.split('#')[0].rsplit('/', 1)[-1])] += 1
        return disp or stem_text

    def sub_md(m):
        label, url = m.group(1), m.group(2)
        if re.match(r'^[a-z][a-z0-9+.-]*:', url, re.I):
            return m.group(0)                     # absolute URL: leave alone
        if url.startswith(('#', '/',)):
            return m.group(0)                     # site/fragment link: build handles
        if url.startswith('./files'):
            return '[%s](/files%s)' % (label, url[7:])
        import urllib.parse
        name = urllib.parse.unquote(url)
        r = index.resolve(name) or index.resolve(name.rsplit('#', 1)[0])
        if r and r[0] == 'url':
            return '[%s](%s)' % (label, r[1])
        if r and r[0] == 'plain':
            return label
        unresolved[re.sub(r'\.md$', '', name.rsplit('/', 1)[-1].split('#')[0])] += 1
        return label                              # unwrap dead vault links

    l = WIKILINK.sub(sub, l)
    l = MDLINK.sub(sub_md, l)
    # remaining '[['/']]' are literal double-bracket tags in source text
    return l.replace('[[', '[').replace(']]', ']')


def render_callout(callout, index, unresolved):
    import markdown
    kind, title, buf = callout
    inner = markdown.markdown('\n'.join(buf), extensions=['tables', 'fenced_code', 'sane_lists'])
    inner = resolve_line(inner, index, unresolved)
    h = ['<aside class="callout callout-%s">' % kind]
    if title:
        h.append('<p class="callout-title">%s</p>' % title)
    h.append(inner)
    h.append('</aside>')
    return h


def first_paragraph(body_md):
    """First non-heading, non-fence paragraph as markdown text."""
    paras = []
    cur = []
    fence = False
    for l in body_md.split('\n'):
        if l.lstrip().startswith('```'):
            fence = not fence
            cur.append(l)
            continue
        if fence:
            cur.append(l)
            continue
        if not l.strip():
            if cur:
                paras.append('\n'.join(cur))
                cur = []
            continue
        if l.startswith('#') or l.startswith('<aside') or l.startswith('|'):
            if cur:
                paras.append('\n'.join(cur))
                cur = []
            continue
        cur.append(l)
    if cur:
        paras.append('\n'.join(cur))
    for p in paras:
        t = plain_md(p)
        if len(t) > 40:
            return t
    return ''


# ---------------------------------------------------------------- briefing links
# Weekly briefings are no longer published pages: they feed /whats-new/ instead.
# Pointers to them ("See [PIR Wednesday ...](/briefings/...)") are removed from
# entry text. Run after vault fixes, whose strict `old` strings still see the links.
_BLINK = r'\[[^\]]*\]\(/briefings/[^)\s]*\)'
_BPOINTER = re.compile(r'^(?:See|Detail|Details|Full detail|Full details|Full table|Full report|'
                       r'Documented in depth|Re-export)\b')


def strip_briefing_links(text):
    if '/briefings/' not in text:
        return text
    out = []
    for line in text.split('\n'):
        if '/briefings/' not in line:
            out.append(line)
            continue
        if re.match(r'^\s*[-*]\s+' + _BLINK + r'(?:\s+\u2014.*)?\s*$', line):
            continue                                   # bullet that only points at a briefing
        if line.lstrip().startswith('|'):
            line = re.sub(r'\s*(?:See|Detail:)\s+' + _BLINK + r'(?:\s*\u00a7\s*\d+)?', '', line)
        else:
            line = re.sub(r'\s*\((?:[Ss]ee |[Dd]etail: |per |full timeline in |full detail in )?(?:the )?'
                          + _BLINK + r'(?:\s*\u00a7\s*\d+)?\)', '', line)
            parts = re.split(r'(?<=[.!?])\s+', line)
            # a sentence is only a pointer when it opens like one, or when it names a
            # whole weekly note by its title ("... are in [PIR Wednesday ... Weekly Update](...)")
            kept = []
            for x in parts:
                if '/briefings/' in x and (_BPOINTER.match(x)
                                           or re.search(r'Weekly Update\]\(/briefings/', x)):
                    if re.search(r'\]\(/(?:kb|guides|pillars)/', x):
                        # the sentence also points at a real page: drop only the briefing clause
                        x = re.sub(r'(?:,\s*|\s+(?:and|\+)\s+)' + _BLINK + r'(?:\s*\u00a7\s*\d+)?', '', x)
                        x = re.sub(_BLINK, '', x)
                        kept.append(x)
                    continue
                kept.append(x)
            line = ' '.join(kept)
            if not line.strip():
                continue                               # the line was only a pointer
        line = re.sub(r'\[([^\]]*)\]\(/briefings/[^)\s]*\)', r'\1', line)   # leftovers: keep the words
        out.append(line.rstrip())
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(out)).rstrip('\n') + ('\n' if text.endswith('\n') else '')


# ---------------------------------------------------------------- changelog

def changelog_from_briefings(index, seen):
    """Group briefing notes by ISO week -> [{date, series, cited_total, most_cited, pillars}], newest first."""
    pill = {sp['series']: sp.get('pillars') or [] for sp in index.brief_specs}
    names = {sp['series']: re.sub(r' (?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)$', '', sp['name'])
             for sp in index.brief_specs}
    weeks = {}
    for (series, date), info in seen.items():
        try:
            wk = datetime.date.fromisoformat(str(date)).isocalendar()[:2]
        except ValueError:
            raise SystemExit('weekly note %s/%s has no usable ISO date' % (series, date))
        w = weeks.setdefault(wk, {'date': date, 'series': [], 'links': Counter(),
                                  'pillars': []})
        for k in pill.get(series, []):
            if k not in w['pillars']:
                w['pillars'].append(k)
        w['date'] = max(w['date'], date)
        nm = names.get(series, series)
        if nm not in w['series']:
            w['series'].append(nm)
        w['links'].update(info['links'])
    out = []
    for wk, w in sorted(weeks.items(), reverse=True):
        ranked = sorted(w['links'].items(), key=lambda kv: (-kv[1], kv[0]))
        out.append({'date': w['date'], 'series': sorted(w['series']),
                    'cited_total': len(ranked),
                    'most_cited': [u for u, _ in ranked[:8]],
                    'pillars': sorted(w['pillars'])})
    return out

# ---------------------------------------------------------------- glossary

def parse_glossary(text, index, unresolved):
    fm, body = parse_note(text)
    terms = []
    for l in body.split('\n'):
        s = l.strip()
        m = re.match(r'^\*\*(.+?)\*\*\s*[—–-]\s*(.+)$', s)
        if not m:
            continue
        term = m.group(1).strip()
        definition = m.group(2).strip()
        see = []
        def sub(mm):
            target = mm.group(1)
            alias = None
            if '|' in target:
                target, alias = target.split('|', 1)
            target, alias = target.strip(), (alias or '').strip()
            disp = alias or strip_wikilinks_text('[[' + target + ']]')
            r = index.resolve(target)
            if r and r[0] == 'url':
                for path, spec in index.entries.items():
                    if index.entry_url(spec) == r[1]:
                        see.append(spec['slug'])
                return '[%s](%s)' % (disp, r[1])
            if r and r[0] == 'plain':
                return disp
            unresolved[target] += 1
            return disp
        definition_md = WIKILINK.sub(sub, definition)
        gslug = slugify(term)
        definition_md = GLOSSARY_DEF.get(gslug, definition_md)
        for x in GLOSSARY_SEE.get(gslug, []):
            if x not in see:
                see.append(x)
        terms.append({'term': term, 'slug': gslug,
                      'definition_md': definition_md, 'see': see})
    for extra in GLOSSARY_ADD:
        terms = [term for term in terms if term['slug'] != extra['slug']]
        terms.append(dict(extra, see=list(extra['see'])))
    return terms


# ---------------------------------------------------------------- main

def emit_entry_fm(e):
    fm = ['---',
          'title: %s' % yq(e['title']),
          'slug: %s' % e['slug'],
          'type: %s' % e['type'],
          'pillars: %s' % ylist(e['pillars'])]
    if e.get('readiness'):
        fm.append('readiness: %s' % e['readiness'])
    fm.append('description: %s' % yq(e['description']))
    fm.append('dek: %s' % yq(e['dek']))
    if e.get('level'):
        fm.append('level: %s' % e['level'])
    if e.get('updated'):
        fm.append('updated: %s' % e['updated'])
    if e.get('created'):
        fm.append('created: %s' % e['created'])
    fm.append('origin: vault')
    fm.append('source: %s' % yq(e['source']))
    if e.get('aliases'):
        fm.append('aliases: %s' % ylist(e['aliases']))
    if e.get('tags'):
        fm.append('tags: %s' % ylist(e['tags']))
    if e.get('related'):
        fm.append('related: %s' % ylist(e['related']))
    fm.append('---')
    return '\n'.join(fm) + '\n\n'


def clean_title(t):
    t = str(t).strip()
    return re.sub(r'^Overview\s*[-—–]\s*', '', t)


def load_fixes(path):
    """Read site-owned corrections; reject malformed records before writing."""
    with open(path, encoding='utf-8') as f:
        fixes = yaml.safe_load(f)
    if fixes is None:
        fixes = {}
    if not isinstance(fixes, dict):
        raise ValueError('%s: expected a mapping keyed by entry slug' % path)
    for slug, fix in fixes.items():
        if not isinstance(slug, str) or not isinstance(fix, dict):
            raise ValueError('%s: invalid correction record %r' % (path, slug))
        if set(fix) - {'replace', 'sources', 'updated'}:
            raise ValueError('%s: unknown correction fields for %s' % (path, slug))
        replacements = fix.get('replace', [])
        if not isinstance(replacements, list):
            raise ValueError('%s: %s.replace must be a list' % (path, slug))
        for item in replacements:
            if (not isinstance(item, dict) or set(item) != {'old', 'new'}
                    or not isinstance(item['old'], str) or not item['old']
                    or not isinstance(item['new'], str)):
                raise ValueError('%s: invalid replacement for %s' % (path, slug))
        if 'sources' in fix:
            if not isinstance(fix['sources'], list):
                raise ValueError('%s: %s.sources must be a list' % (path, slug))
            for source in fix['sources']:
                if (not isinstance(source, dict) or set(source) != {'title', 'url'}
                        or not isinstance(source['title'], str) or not source['title']
                        or not isinstance(source['url'], str)
                        or not source['url'].startswith('https://')
                        or '\n' in source['title'] or '\n' in source['url']):
                    raise ValueError('%s: invalid source for %s' % (path, slug))
        if 'updated' in fix:
            try:
                datetime.date.fromisoformat(str(fix['updated']))
            except (TypeError, ValueError):
                raise ValueError('%s: invalid updated date for %s' % (path, slug))
    return fixes


def apply_fixes(body, entry, fix, slug):
    """Apply exact replacements to fresh output, never to a previous import.

    A match in the body or either subtitle field is required for every item.
    Call before ENTRY_APPEND so replacing a final sources section cannot eat
    the existing appended cross-links.
    """
    for item in fix.get('replace', []):
        old, new = item['old'], item['new']
        if not any(old in text for text in
                   (body, entry.get('dek', ''), entry.get('description', ''))):
            raise ValueError('vault fix %s: old string not found: %r' % (slug, old))
        body = body.replace(old, new)
        for field in ('dek', 'description'):
            if field in entry:
                entry[field] = entry[field].replace(old, new)
    if 'sources' in fix:
        bullets = '\n'.join('- [%s](%s)' % (s['title'], s['url'])
                            for s in fix['sources'])
        section = re.compile(r'^##[ \t]+(?:Primary sources|Sources)[ \t]*(?:\n|\Z)'
                             r'.*?(?=^#{1,2}[ \t]+|\Z)', re.M | re.S | re.I)
        replacement = '## Primary sources\n\n' + bullets + '\n\n'
        if section.search(body):
            body = section.sub(lambda m: replacement, body)
        else:
            body = body.rstrip() + '\n\n' + replacement
    if 'updated' in fix:
        entry['updated'] = str(fix['updated'])
    return body.rstrip()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--vault', required=True)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    vmap = yaml.safe_load(open(MAP_PATH, encoding='utf-8'))
    vault = Vault(a.vault)
    index = LinkIndex(vmap, vault)
    try:
        fixes = load_fixes(FIXES_PATH)
        aux_fixes = load_fixes(AUX_FIXES_PATH)
        mapped = {spec['slug']: path for path, spec in index.entries.items()}
        for slug in fixes:
            if slug not in mapped or mapped[slug] not in vault.notes:
                raise ValueError('vault fix %s: no mapped vault source' % slug)
            output = os.path.join(ROOT, 'content', 'entries', slug + '.md')
            if os.path.exists(output):
                with open(output, encoding='utf-8') as f:
                    existing_fm, _ = parse_note(f.read())
                if existing_fm.get('origin') == 'original':
                    raise ValueError('vault fix %s targets origin: original; edit it directly' % slug)
    except (OSError, yaml.YAMLError, ValueError) as error:
        print('WARN: %s' % error, file=sys.stderr)
        return 1

    writes = {}   # rel output path -> content
    stats = {'entries': Counter(), 'types': Counter(), 'readiness': Counter(),
             'briefings': Counter()}
    unresolved_all = Counter()
    synthesized = []
    no_sources = []
    brief_seen = {}  # (series, date) -> {'n': links, 'links': [...]}
    entry_urls = {index.entry_url(sp) for sp in index.entries.values()}

    _dp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'descriptions.yml')
    HAND_DESCRIPTIONS = (yaml.safe_load(open(_dp, encoding='utf-8')) or {}) if os.path.exists(_dp) else {}
    # ---- entries ---------------------------------------------------------
    for path in sorted(index.entries):
        spec = index.entries[path]
        if path not in vault.notes:
            print('WARN: mapped note missing in vault: %s' % path, file=sys.stderr)
            continue
        fm, raw = parse_note(vault.notes[path])
        body, dek, unresolved = transform_body(raw, index)
        body = re.sub(r'\b([Aa])s of this run\b', lambda m: ('A' if m.group(1) == 'A' else 'a') + 't last review', body)
        body = scrub_run(body)
        unresolved_all.update(unresolved)
        title = clean_title(spec.get('title') or fm.get('title') or os.path.basename(path)[:-3])
        first_para = first_paragraph(body)
        if not dek:
            dek = split_sentences(first_para)[0] if first_para else title
        if spec.get('dek'):
            dek = spec['dek']
        elif not any(it['old'] in dek and it['old'] not in body
                     for it in fixes.get(spec['slug'], {}).get('replace', [])):
            # (a fix that only matches inside the subtitle needs the untidied text)
            dek = tidy_dek(dek, first_para)
        pool = [dek] + ([first_para] if plain_md(first_para) != plain_md(dek) else [])
        description = HAND_DESCRIPTIONS.get(spec['slug']) or \
            make_description([plain_md(p) for p in pool if p], synthesized, spec['slug'])
        e = {
            'title': title,
            'slug': spec['slug'],
            'type': spec['type'],
            'pillars': spec['pillars'],
            'readiness': spec.get('readiness'),
            'level': spec.get('level'),
            'description': description,
            'dek': dek,
            'updated': norm_date(fm.get('updated')) or norm_date(fm.get('created')),
            'created': norm_date(fm.get('created')),
            'source': path,
            'aliases': [str(x) for x in (fm.get('aliases') or [])],
            'tags': [str(x) for x in (fm.get('tags') or [])],
            'related': list(ENTRY_RELATED.get(spec['slug'], [])),
        }
        body_out = body.strip()
        try:
            body_out = apply_fixes(body_out, e, fixes.get(spec['slug'], {}), spec['slug'])
        except ValueError as error:
            print('WARN: %s' % error, file=sys.stderr)
            return 1
        body_out = strip_briefing_links(body_out)
        for field in ('dek', 'description'):
            if field in e:
                e[field] = strip_briefing_links(e[field])
        extra = ENTRY_APPEND.get(spec['slug'])
        if extra and extra not in body_out:
            body_out = body_out + '\n\n' + extra
        if 'http' not in body_out:
            no_sources.append(title)
        writes[os.path.join('content', 'entries', spec['slug'] + '.md')] = \
            emit_entry_fm(e) + body_out + '\n'
        for p in spec['pillars']:
            stats['entries'][p] += 1
        stats['types'][spec['type']] += 1
        if spec.get('readiness'):
            stats['readiness'][spec['readiness']] += 1

    # ---- briefings ---------------------------------------------------------
    for stem, b in sorted(index.briefings.items()):
        path = next(p for p in vault.notes if os.path.basename(p)[:-3] == stem)
        fm, raw = parse_note(vault.notes[path])
        body, _, unresolved = transform_body(
            raw, index, drop_extra=DROP_HEAD_BRIEF)
        unresolved_all.update(unresolved)
        # remove the companion preamble and the weekly-contract paragraph; keep everything else
        body = re.sub(r'^\*Companion to.*?\*\s*$', '', body.strip(), flags=re.M)
        body = '\n\n'.join(
            p for p in re.split(r'\n\n+', body)
            if not re.search(r'\bcontract for this run\b', p))
        body = scrub_run(body)
        # Briefings are not published as pages. Each one contributes a line to
        # the "What's new" changelog (grouped by ISO week) naming the entries it
        # touched; durable facts reach the entries through the KB notes themselves.
        title = str(fm.get('title') or stem)
        links = [u for u in re.findall(r'\]\((/(?:kb|guides)/[a-z0-9-]+/)\)', body)
                 if u in entry_urls]
        key = (b['series'], b['date'])
        if key in brief_seen and brief_seen[key]['n'] >= len(links):
            continue
        brief_seen[key] = {'n': len(links), 'links': links}
        stats['briefings'][b['series']] += 1
    brief_lines = changelog_from_briefings(index, brief_seen)
    writes[os.path.join('content', 'whats-new_vault.yml')] = (
        '# Generated by scripts/import_vault.py from the weekly research notes.\n'
        '# One line per ISO week. Do not edit; curated lines live in whats-new.yml.\n'
        + yaml.safe_dump(brief_lines, sort_keys=False, allow_unicode=True,
                         default_flow_style=False))

    # ---- glossary ----------------------------------------------------------
    gloss_unresolved = Counter()
    terms = parse_glossary(vault.notes.get('00 - Meta/Glossary.md', ''), index, gloss_unresolved)
    unresolved_all.update(gloss_unresolved)
    writes[os.path.join('content', 'glossary.yml')] = yaml.safe_dump(
        terms, sort_keys=False, allow_unicode=True, default_flow_style=False)

    # ---- sources -------------------------------------------------------------
    src = vault.notes.get('Sources/Sources.md', '')
    fm, raw = parse_note(src)
    body, _, unresolved = transform_body(raw, index)
    unresolved_all.update(unresolved)
    body = re.sub(r'^#\s+Sources\s*$', '', body, flags=re.M)
    writes[os.path.join('content', 'sources.md')] = (
        '---\ntitle: "Sources"\norigin: vault\nsource: "Sources/Sources.md"\n'
        'description: "Canonical bibliography for this library: papers, RFCs, standards '
        'and notable repositories behind the entries."\nupdated: %s\n---\n\n%s'
        % (norm_date(fm.get('updated')) or '2026-04-28', body.strip() + '\n'))

    # The same strict hook for generated briefings and the shared bibliography.
    # Entry corrections remain keyed by slug in vault_fixes.yml.
    try:
        for rel, fix in aux_fixes.items():
            if rel not in writes or rel != 'content/sources.md':
                raise ValueError('auxiliary vault fix %s: no generated document' % rel)
            header, separator, body = writes[rel].partition('\n---\n')
            metadata, _ = parse_note(writes[rel])
            before_metadata = metadata.copy()
            body = apply_fixes(body, metadata, fix, rel)
            for field in ('dek', 'description', 'updated'):
                if metadata.get(field) == before_metadata.get(field):
                    continue
                value = str(metadata[field]) if field == 'updated' else yq(metadata[field])
                line = field + ': ' + value
                pattern = re.compile(r'^' + field + r':.*$', re.M)
                if pattern.search(header):
                    header = pattern.sub(lambda m: line, header)
                else:
                    header = header.rstrip() + '\n' + line
            writes[rel] = header + separator + '\n' + body.strip() + '\n'
    except ValueError as error:
        print('WARN: %s' % error, file=sys.stderr)
        return 1

    # ---- state + report ----------------------------------------------------
    state = {'vault_head': vault.head, 'entries': len(index.entries),
             'briefings': sum(stats['briefings'].values()),
             'glossary_terms': len(terms)}
    leaks = []
    for rel, content in sorted(writes.items()):
        if rel.startswith('content/entries/'):
            for m in LEAK_GUARD.finditer(content):
                leaks.append('%s: %r' % (rel, content[max(0, m.start() - 40):m.end() + 40]))
        if rel.startswith('content/'):
            for m in re.finditer(r'\]\(/briefings/', content):
                leaks.append('%s: link to a retired /briefings/ page: %r'
                             % (rel, content[max(0, m.start() - 40):m.end() + 40]))
    if leaks:
        print('WARN: internal vault language survived the scrub (extend PRE_SCRUB/INTERNAL_PROSE or add a vault fix):', file=sys.stderr)
        for l in leaks[:40]:
            print('  ' + l, file=sys.stderr)
        return 1
    writes[os.path.join('scripts', 'vault_state.json')] = json.dumps(state, indent=2) + '\n'

    report = build_report(vmap, stats, unresolved_all, synthesized, no_sources,
                          len(index.entries), sum(stats['briefings'].values()), len(terms))
    writes[os.path.join('scripts', 'IMPORT_REPORT.md')] = report.rstrip() + '\n'

    if a.dry_run:
        for p in sorted(writes):
            print('would write %s (%d bytes)' % (p, len(writes[p])))
        return

    # never touch hand-written files
    for rel, content in sorted(writes.items()):
        out = os.path.join(ROOT, rel)
        if rel.startswith('content/') and os.path.exists(out):
            try:
                existing_fm, _ = parse_note(open(out, encoding='utf-8').read())
                if existing_fm.get('origin') == 'original':
                    print('skip (origin: original): %s' % rel)
                    continue
            except Exception:
                pass
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w', encoding='utf-8').write(content)

    # remove stale vault-generated files whose source left the map
    for sub in ('entries',):
        d = os.path.join(ROOT, 'content', sub)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if not f.endswith('.md'):
                continue
            p = os.path.join(d, f)
            fm, _ = parse_note(open(p, encoding='utf-8').read())
            if fm.get('origin') == 'vault' and fm.get('slug') not in \
                    {s['slug'] for s in index.entries.values()}:
                os.remove(p)
                print('removed stale: %s' % f)
    print('entries: %d  briefings: %d  glossary terms: %d  unresolved links: %d'
          % (len(index.entries), sum(stats['briefings'].values()), len(terms),
             sum(unresolved_all.values())))
    if sum(unresolved_all.values()):
        print('ERROR: unresolved wikilinks (no link target and not in '
              'WIKILINK_PLAIN):', file=sys.stderr)
        for name, n in sorted(unresolved_all.items(), key=lambda kv: (-kv[1], kv[0])):
            print('  - %s (%d)' % (name, n), file=sys.stderr)
        sys.exit(1)


def build_report(vmap, stats, unresolved, synthesized, no_sources, n_entries, n_brief, n_terms):
    L = ['# Import report', '',
         'Generated by `scripts/import_vault.py` from the research vault.',
         'Re-running the importer refreshes this file.', '',
         '## Counts', '',
         '- Entries: **%d**' % n_entries,
         '- Weekly notes (changelog lines): **%d**' % n_brief,
         '- Glossary terms: **%d**' % n_terms, '',
         '### By pillar', '']
    for k in [p['key'] for p in (yaml.safe_load(open(os.path.join(ROOT, 'content', 'pillars.yml')).read()))]:
        L.append('- %s: %d' % (k, stats['entries'].get(k, 0)))
    L += ['', '### By type', '']
    for t in ('explainer', 'deep-dive', 'comparison', 'threat-model', 'guide',
              'reference', 'map', 'research-note'):
        if stats['types'].get(t):
            L.append('- %s: %d' % (t, stats['types'][t]))
    L += ['', '### By readiness', '']
    for r in ('battle-tested', 'usable', 'experimental', 'research', 'historical', 'cautionary'):
        if stats['readiness'].get(r):
            L.append('- %s: %d' % (r, stats['readiness'][r]))
    L += ['', '## Unresolved wikilinks', '',
          'Vault links with no site target; rendered as plain text (%d occurrences).'
          % sum(unresolved.values()), '']
    for name, n in sorted(unresolved.items(), key=lambda kv: (-kv[1], kv[0])):
        L.append('- %s — %d' % (name, n))
    L += ['', '## Synthesised descriptions (%d)' % len(synthesized), '',
          'Entries whose meta description could not be taken verbatim from the dek '
          '(first sentence too long or too short; cut at a clause boundary instead):', '']
    for s in sorted(set(synthesized)):
        L.append('- %s' % s)
    L += ['', '## Entries with no external links in the body (%d)' % len(no_sources), '']
    for s in sorted(set(no_sources)):
        L.append('- %s' % s)
    L.append('')
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    sys.exit(main())
