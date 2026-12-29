"""Sovereign comms and mesh threat-model selector.

Scores six real stacks against a reader's connectivity, threat model,
range and hardware budget. Specs below are taken from the library entries
and from the cited primary sources; this module does not invent radio
ranges or protocol features.

The site build precomputes every scenario so the page can rank stacks
with a static JSON file and no backend.
"""
from __future__ import annotations

CONNECTIVITY = {
    'full': {
        'label': 'Full internet',
        'dek': 'Ordinary internet works. The risk is who can watch, log or cut it later.',
    },
    'censored': {
        'label': 'Censored internet',
        'dek': 'The internet exists, but apps, relays or protocols are blocked or throttled.',
    },
    'offgrid': {
        'label': 'Zero internet, off-grid',
        'dek': 'No usable internet path. Only local radio, local mesh and physical exchange remain.',
    },
}

THREATS = {
    'metadata': {
        'label': 'ISP or state metadata surveillance',
        'dek': 'The adversary watches who talks to whom, when, and from which network.',
    },
    'deplatform': {
        'label': 'Platform deplatforming',
        'dek': 'An account, app store, relay or hosted service can suspend you.',
    },
    'griddown': {
        'label': 'Grid-down emergency',
        'dek': 'Power, towers or backhaul fail. Coordination has to survive without them.',
    },
    'tactical': {
        'label': 'Tactical field team',
        'dek': 'A small team needs shared position, short messages and a map that still works nearby.',
    },
}

RANGES = {
    'local': {
        'label': 'Local, under 5 km',
        'dek': 'People, a building, a march or a valley. Bluetooth, Wi-Fi or a short LoRa hop.',
    },
    'regional': {
        'label': 'Regional LoRa, 5–50 km',
        'dek': 'Town or corridor scale. LoRa can reach this with height and a decent antenna; it is not a guarantee.',
    },
    'global': {
        'label': 'Global',
        'dek': 'Contacts are far apart. Without some long-haul path, no local radio closes that gap.',
    },
}

BUDGETS = {
    'phone': {
        'label': 'Phone only',
        'dek': 'No extra radio and no spare computer. The phone is the whole kit.',
    },
    'lora': {
        'label': 'Under $100 LoRa nodes',
        'dek': 'A phone plus inexpensive LoRa boards. The library lists common Meshtastic boards around €20–€60.',
    },
    'pi': {
        'label': 'Raspberry Pi plus radio',
        'dek': 'A small computer that can run a node, plus a radio interface where the stack needs one.',
    },
}

# Readiness labels match the site scale. tak-horizon is early software;
# ATAK-CIV is the mature client it speaks to.
STACKS = [
    {
        'id': 'meshtastic',
        'name': 'Meshtastic',
        'readiness': 'usable',
        'summary': 'LoRa mesh firmware for inexpensive boards. Text and telemetry with no cell network, once the radios exist.',
        'needs_internet': False,
        'needs_lora': True,
        'phone_only_ok': False,
        'local': True,
        'regional': True,
        'global_alone': False,
        'strengths': [
            'Works with no internet and no subscription once nodes are flashed and paired.',
            'Self-organising managed flood; nodes rebroadcast unseen packets up to a hop limit.',
            'Library hardware list includes LILYGO T-Beam, Heltec V3, RAK WisBlock 4631 and T-Echo.',
            'Meshtastic firmware 2.8 can bridge position and chat into TAK clients through its TAK module.',
        ],
        'failures': [
            'A phone alone is not a Meshtastic radio. Someone in the group needs a supported LoRa board.',
            'Default primary channel key is the published byte 0x01. That channel is a hailing channel, not a private group.',
            'No forward secrecy. A stolen channel key decrypts recorded channel traffic.',
            'MQTT uplink is off by default. The default broker path can upload decrypted packets; do not enable it on a field node.',
            'One chatty node can saturate shared airtime. All nodes must share preset and frequency.',
        ],
        'metadata': 'Packet headers carry node IDs in plaintext. Position reports use the channel key. Active radios can be direction-found. Encryption of payload is not metadata privacy.',
        'hardware': 'Supported LoRa board for the local ISM band, antenna connected before power-on, and a phone client over Bluetooth. Regional reach depends on antenna, height and terrain, not on a slogan.',
        'links': [
            {'title': 'Meshtastic', 'url': '/kb/meshtastic/'},
            {'title': 'LoRa Mesh Field Guide', 'url': '/guides/lora-mesh-field-guide/'},
            {'title': 'Building a Local Mesh Network', 'url': '/guides/building-a-mesh/'},
            {'title': 'Off-grid communication compared', 'url': '/kb/compare-off-grid/'},
        ],
        'sources': [
            {'title': 'Meshtastic introduction', 'url': 'https://meshtastic.org/docs/introduction/'},
            {'title': 'Meshtastic encryption', 'url': 'https://meshtastic.org/docs/overview/encryption/'},
            {'title': 'Meshtastic TAK integration', 'url': 'https://meshtastic.org/docs/software/android/user/tak/'},
        ],
    },
    {
        'id': 'reticulum',
        'name': 'Reticulum / LXMF',
        'readiness': 'usable',
        'summary': 'Encrypted-by-default networking stack. LXMF is the message format. Transports include LoRa RNode, TCP, serial and local links.',
        'needs_internet': False,
        'needs_lora': False,
        'phone_only_ok': True,
        'local': True,
        'regional': True,
        'global_alone': False,
        'strengths': [
            'Encryption is not optional. Destinations are cryptographic identities, not accounts on a server.',
            'One mesh can mix LoRa, TCP and other byte pipes. LXMF can store-and-forward through a propagation node.',
            'Sideband is the cross-platform LXMF messenger named in the library; rnsd is the headless transport node.',
            'Forward secrecy on links uses an ephemeral X25519 exchange. Packet forward secrecy is a separate optional ratchet, off by default.',
        ],
        'failures': [
            'Smaller user base than Meshtastic. First contact has path-discovery latency.',
            'The 1.5.5 hardware chapter does not state a LoRa range. Spreading factor and terrain dominate.',
            'Phone-only use still needs a reachable peer over IP, Bluetooth or another interface. Regional LoRa needs an RNode or equivalent.',
            'No formal post-quantum migration. Curve25519 throughout.',
            'RNS does not hide source and destination addresses from on-path observers, and it has no cover traffic.',
        ],
        'metadata': 'On-path observers see that a destination is active and which transports carry bytes. LoRa radios remain direction-findable. Content is encrypted; presence is not hidden.',
        'hardware': 'Phone with Sideband for IP or local links. Regional off-grid use needs an RNode on a supported LoRa board. A Pi can run rnsd and, if configured, an LXMF propagation node.',
        'links': [
            {'title': 'Reticulum', 'url': '/kb/reticulum/'},
            {'title': 'Reticulum in Practice', 'url': '/guides/reticulum-in-practice/'},
            {'title': 'Reticulum BLE and Multi-Transport Bridges', 'url': '/kb/reticulum-ble-and-bridges/'},
        ],
        'sources': [
            {'title': 'Reticulum manual', 'url': 'https://reticulum.network/manual/'},
        ],
    },
    {
        'id': 'nostr',
        'name': 'Nostr',
        'readiness': 'usable',
        'summary': 'Signed events published to relays. Identity is a secp256k1 key. No account registry and no central kill switch.',
        'needs_internet': True,
        'needs_lora': False,
        'phone_only_ok': True,
        'local': False,
        'regional': False,
        'global_alone': True,
        'strengths': [
            'A relay ban does not erase the key. Clients can publish the same events to other relays.',
            'NIP-17 gift wrap hides the sender behind an ephemeral key. The recipient public key and timing remain visible to the relay.',
            'Works on a phone with a client and a signer. A Pi can run a relay if the group wants one.',
            'Useful when a platform can delete an account but cannot seize the protocol.',
        ],
        'failures': [
            'Requires a working path to at least one relay. Zero-internet off-grid use fails.',
            'Censors can block known relays, DNS and WebSocket endpoints. Circumvention is a separate layer.',
            'Public notes, profiles and follow lists are public. NIP-04 DMs leak the relationship.',
            'Lose the key, lose the identity. There is no recovery service.',
            'Relays may delete or rate-limit. Durability depends on which relays you use.',
        ],
        'metadata': 'Relays see connecting IPs and subscription filters. Gift-wrapped DMs still expose the recipient key and timing. Public events are public.',
        'hardware': 'Any phone or computer with a Nostr client. Optional self-hosted relay on a Pi. No LoRa radio is required, and none is provided by Nostr itself.',
        'links': [
            {'title': 'Nostr: The Protocol', 'url': '/kb/nostr-protocol/'},
            {'title': 'Getting Started on Nostr Safely', 'url': '/guides/nostr-getting-started/'},
            {'title': 'Nostr Key Custody and Recovery', 'url': '/guides/nostr-key-custody/'},
            {'title': 'Running a Nostr Relay', 'url': '/guides/running-a-nostr-relay/'},
        ],
        'sources': [
            {'title': 'Nostr NIPs', 'url': 'https://github.com/nostr-protocol/nips'},
        ],
    },
    {
        'id': 'briar',
        'name': 'Briar',
        'readiness': 'battle-tested',
        'summary': 'Peer-to-peer messenger for shutdowns. Syncs over Tor when the internet works, and over Bluetooth, Wi-Fi or removable media when it does not.',
        'needs_internet': False,
        'needs_lora': False,
        'phone_only_ok': True,
        'local': True,
        'regional': False,
        'global_alone': False,
        'strengths': [
            'No phone number, no email, no server-stored profile. Contacts are added by QR or mediated introduction.',
            'Bluetooth and Wi-Fi sync keep a local group talking when the internet is gone.',
            'Tor hidden services hide IP addresses from the peer when the internet works.',
            'Forums gossip between members. A spare phone can run Briar Mailbox for asynchronous delivery over Tor.',
        ],
        'failures': [
            'Android-primary. The library records that iOS is unsupported.',
            'Bluetooth and Wi-Fi are local. Briar does not give regional LoRa range.',
            'Both peers must be online together unless a Mailbox is running, and Mailbox needs Tor.',
            'Project status as of 2026-07-09 is maintenance mode: essential security updates and bugfixes only.',
            'Single-device binding. No built-in account backup.',
        ],
        'metadata': 'No metadata server to subpoena. Local radio still has a nearby observer. Tor hides IP addresses from the contact, not from a global observer of Tor itself.',
        'hardware': 'Supported Android phone. Optional spare Android phone left powered for Briar Mailbox. No LoRa board required.',
        'links': [
            {'title': 'Briar', 'url': '/kb/briar/'},
            {'title': 'Off-Grid Messaging', 'url': '/kb/off-grid-messaging/'},
            {'title': 'Internet Shutdown Preparedness', 'url': '/guides/internet-shutdown-preparedness/'},
            {'title': 'Choosing a private messenger', 'url': '/kb/compare-messengers/'},
        ],
        'sources': [
            {'title': 'Briar: how it works', 'url': 'https://briarproject.org/how-it-works/'},
            {'title': 'Briar maintenance-mode notice', 'url': 'https://briarproject.org/news/2026-maintenance-mode/'},
        ],
    },
    {
        'id': 'simplex',
        'name': 'SimpleX',
        'readiness': 'usable',
        'summary': 'Messenger with no global user identifier. Each conversation uses its own one-way queues on relays the user can choose or run.',
        'needs_internet': True,
        'needs_lora': False,
        'phone_only_ok': True,
        'local': False,
        'regional': False,
        'global_alone': True,
        'strengths': [
            'No phone number, no npub, no shared user ID for a relay to pin a social graph to.',
            'Double Ratchet content encryption and forward secrecy. Hybrid post-quantum handshake is enabled for new conversations.',
            'Clients exist for iOS, Android and desktop. Relays are self-hostable.',
            'Built-in SOCKS support can route client traffic through Tor.',
        ],
        'failures': [
            'Requires a path to SMP relays. Zero-internet off-grid use fails.',
            'Invitation-link delivery is outside the protocol threat model. A leaked invite can be accepted by the wrong person.',
            'A network observer between the client and a relay sees the client IP unless Tor or a VPN is used.',
            'Preset relays are operated by SimpleX Chat Ltd. Self-host if that operator is in the threat model.',
            'Censors can block known relay addresses. That is a connectivity problem, not a queue-design problem.',
        ],
        'metadata': 'A relay sees queue traffic, sizes and timing, not a global user ID. It does not see a social graph keyed by identity. IP addresses remain visible without Tor.',
        'hardware': 'Phone or computer with SimpleX Chat. Optional SMP relay on a Pi or VPS. No LoRa radio.',
        'links': [
            {'title': 'SimpleX Chat', 'url': '/kb/simplex/'},
            {'title': 'Choosing a Secure Messenger', 'url': '/guides/choosing-a-secure-messenger/'},
            {'title': 'Choosing a private messenger', 'url': '/kb/compare-messengers/'},
        ],
        'sources': [
            {'title': 'SimpleX protocol', 'url': 'https://simplex.chat/docs/protocol/simplex-chat.html'},
            {'title': 'SimpleX Messaging Protocol', 'url': 'https://simplex.chat/docs/protocol/simplex-messaging.html'},
        ],
    },
    {
        'id': 'atak',
        'name': 'ATAK / tak-horizon',
        'readiness': 'experimental',
        'summary': 'ATAK is the Android Team Awareness Kit: maps, positions and Cursor on Target. tak-horizon is a self-hosted TAK-compatible node with offline maps and optional Reticulum and Nostr bearers.',
        'needs_internet': False,
        'needs_lora': False,
        'phone_only_ok': True,
        'local': True,
        'regional': True,
        'global_alone': False,
        'strengths': [
            'ATAK-CIV shares position, chat and map objects as Cursor on Target, over local mesh multicast or a TAK server.',
            'tak-horizon accepts ATAK, WinTAK and iTAK on its TAK edge, and can keep working from offline maps and a local queue.',
            'Documented tak-horizon bearers include nearby Wi-Fi and Bluetooth, LoRa through Reticulum, and Nostr relays.',
            'Meshtastic firmware 2.8 can put mesh positions onto a TAK map through its TAK module.',
        ],
        'failures': [
            'A tak-horizon node is server-trusted: the operator can read and change positions, chat, files and stored tracks.',
            'Sealed groups that would hide content from the operator are not shipped yet.',
            'tak-horizon is early software. Treat it as something to rehearse, not as a finished private messenger.',
            'Regional LoRa still needs a radio bearer. A phone alone does not create a 5–50 km TAK mesh.',
            'Position sharing is the point of TAK. That is useful for a team and hostile to metadata privacy.',
        ],
        'metadata': 'TAK exists to share who is where. A node operator sees member traffic. Local multicast and radio beacons are observable. Do not use this stack when the goal is to hide the social graph.',
        'hardware': 'Android device with ATAK-CIV for the map client. A computer or Pi to run a tak-horizon node. Regional off-grid use needs a Reticulum LoRa interface such as an RNode. Phone-only ATAK mesh SA stays local to the IP network the phones share.',
        'links': [
            {'title': 'OpenMANET and Wi-Fi HaLow', 'url': '/kb/openmanet/'},
            {'title': 'Meshtastic', 'url': '/kb/meshtastic/'},
            {'title': 'Reticulum in Practice', 'url': '/guides/reticulum-in-practice/'},
            {'title': 'Off-grid communication compared', 'url': '/kb/compare-off-grid/'},
        ],
        'sources': [
            {'title': 'TAK Product Center products', 'url': 'https://tak.gov/products'},
            {'title': 'ATAK-CIV', 'url': 'https://github.com/TAK-Product-Center/atak-civ'},
            {'title': 'OpenTAKServer', 'url': 'https://github.com/brian7704/OpenTAKServer'},
        ],
    },
]

STACK_BY_ID = {s['id']: s for s in STACKS}

FAQ = [
    {
        'q': 'Which stacks still work with zero internet?',
        'a': 'Meshtastic, Reticulum over a local or LoRa interface, Briar over Bluetooth or Wi-Fi, and ATAK on a local network or a LoRa bearer. Nostr and SimpleX need a path to relays.',
    },
    {
        'q': 'Does Meshtastic hide who is transmitting?',
        'a': 'No. Channel payloads can be encrypted, but packet headers carry node IDs in plaintext, and an active radio can be direction-found. The default channel key is published.',
    },
    {
        'q': 'Can SimpleX or Nostr replace a LoRa mesh?',
        'a': 'Only while some internet path to a relay still exists. They are strong against platform bans and, in SimpleX, against relay-side social graphs. They do not create an off-grid radio network.',
    },
    {
        'q': 'What does a phone-only budget rule out?',
        'a': 'Meshtastic needs a LoRa board. Regional Reticulum and regional tak-horizon LoRa bearers also need a radio. Briar, SimpleX, Nostr and local ATAK can start from a phone.',
    },
    {
        'q': 'Is ATAK or tak-horizon a private messenger?',
        'a': 'No. TAK is a situational-awareness system. A tak-horizon operator can read and change everything on that node. Use a messenger when the goal is confidential conversation.',
    },
    {
        'q': 'Does this selector send my answers anywhere?',
        'a': 'No. The page is static. Ranking runs in the browser from a precomputed file on this site. Nothing is submitted to a server.',
    },
]


def scenario_key(connectivity, threat, range_, budget):
    return '%s|%s|%s|%s' % (connectivity, threat, range_, budget)


def _clamp(n, lo=0, hi=100):
    return max(lo, min(hi, int(round(n))))


def score_stack(stack, connectivity, threat, range_, budget):
    """Return score, fit, blockers and a short why-line for one stack."""
    blockers = []
    notes = []
    score = 40

    if stack['needs_internet'] and connectivity == 'offgrid':
        blockers.append('Needs a path to relays or servers. Zero internet removes that path.')
        score -= 45
    elif stack['needs_internet'] and connectivity == 'censored':
        score += 4
        notes.append('Usable only if a relay or circumvention path still works.')
    elif stack['needs_internet'] and connectivity == 'full':
        score += 12
    elif not stack['needs_internet'] and connectivity == 'offgrid':
        score += 18
    elif not stack['needs_internet'] and connectivity == 'censored':
        score += 10
    else:
        score += 6

    if stack['needs_lora'] and budget == 'phone':
        blockers.append('Needs a LoRa radio. A phone-only budget does not include one.')
        score -= 40

    if range_ == 'regional' and budget == 'phone' and stack['id'] in ('reticulum', 'atak'):
        blockers.append('Regional LoRa needs a radio interface. The phone alone does not provide it.')
        score -= 28

    if range_ == 'global' and connectivity == 'offgrid':
        notes.append('No stack in this selector creates global reach with zero internet.')
        if stack['global_alone'] or stack['needs_internet']:
            score -= 20
        elif stack['regional']:
            score += 4
        else:
            score -= 6
    elif range_ == 'global':
        if stack['global_alone'] or (stack['id'] == 'briar' and connectivity != 'offgrid'):
            score += 14
        elif stack['id'] == 'reticulum' and connectivity != 'offgrid':
            score += 8
        elif stack['id'] == 'atak' and connectivity != 'offgrid':
            score += 6
        elif stack['id'] == 'meshtastic':
            score -= 8
            notes.append('Meshtastic stays a radio mesh. MQTT bridging is an internet uplink with its own leakage.')
        else:
            score -= 4
    elif range_ == 'regional':
        if stack['regional'] and budget != 'phone':
            score += 14
        elif stack['regional'] and budget == 'phone' and stack['id'] == 'meshtastic':
            score -= 10
        elif stack['local'] and not stack['regional']:
            score -= 12
            notes.append('This stack is local radio, not a regional LoRa plan.')
        elif stack['needs_internet'] and connectivity != 'offgrid':
            score += 4
        else:
            score -= 4
    else:  # local
        if stack['local']:
            score += 12
        elif stack['needs_internet'] and connectivity != 'offgrid':
            score += 3
        else:
            score += 1

    if threat == 'metadata':
        score += {
            'simplex': 18, 'briar': 14, 'reticulum': 8, 'nostr': 2,
            'meshtastic': -8, 'atak': -16,
        }[stack['id']]
    elif threat == 'deplatform':
        score += {
            'nostr': 16, 'simplex': 12, 'reticulum': 10, 'briar': 8,
            'meshtastic': 6, 'atak': 3,
        }[stack['id']]
    elif threat == 'griddown':
        score += {
            'meshtastic': 16, 'reticulum': 14, 'briar': 12, 'atak': 7,
            'nostr': -18, 'simplex': -18,
        }[stack['id']]
    elif threat == 'tactical':
        score += {
            'atak': 18, 'meshtastic': 10, 'reticulum': 10, 'briar': 5,
            'nostr': -4, 'simplex': -2,
        }[stack['id']]

    if budget == 'phone':
        score += {
            'briar': 10, 'simplex': 8, 'nostr': 8, 'reticulum': 2,
            'atak': 1, 'meshtastic': -6,
        }[stack['id']]
    elif budget == 'lora':
        score += {
            'meshtastic': 12, 'reticulum': 10, 'atak': 6, 'briar': 1,
            'nostr': 0, 'simplex': 0,
        }[stack['id']]
    elif budget == 'pi':
        score += {
            'atak': 14, 'reticulum': 12, 'meshtastic': 6, 'nostr': 5,
            'simplex': 3, 'briar': 1,
        }[stack['id']]

    if stack['id'] == 'briar' and threat == 'metadata' and connectivity != 'offgrid':
        score += 2
    if stack['id'] == 'simplex' and connectivity == 'censored':
        notes.append('Turn on Tor in the client if the network observer is in the threat model.')
    if stack['id'] == 'nostr' and threat == 'metadata':
        notes.append('Use NIP-17 gift wrap for DMs. Public notes and follow lists stay public.')
    if stack['id'] == 'meshtastic' and threat in ('metadata', 'tactical'):
        notes.append('Replace the default channel key in person. Leave MQTT off.')
    if stack['id'] == 'atak':
        notes.append('Tell the team that the node operator can read positions and chat.')

    score = _clamp(score)
    if blockers:
        fit = 'unfit'
        score = min(score, 28)
    elif score >= 72:
        fit = 'strong'
    elif score >= 50:
        fit = 'partial'
    else:
        fit = 'poor'

    why = blockers[0] if blockers else (notes[0] if notes else stack['summary'])
    return {
        'id': stack['id'],
        'score': score,
        'fit': fit,
        'blockers': blockers,
        'notes': notes,
        'why': why,
    }


def rank(connectivity, threat, range_, budget):
    if connectivity not in CONNECTIVITY:
        raise ValueError('unknown connectivity %r' % connectivity)
    if threat not in THREATS:
        raise ValueError('unknown threat %r' % threat)
    if range_ not in RANGES:
        raise ValueError('unknown range %r' % range_)
    if budget not in BUDGETS:
        raise ValueError('unknown budget %r' % budget)
    rows = [score_stack(s, connectivity, threat, range_, budget) for s in STACKS]
    rows.sort(key=lambda r: (-r['score'], r['id']))
    return rows


def scenario_notes(connectivity, threat, range_, budget):
    notes = []
    if connectivity == 'offgrid' and range_ == 'global':
        notes.append(
            'Global reach with zero internet is outside this selector. '
            'Local and regional radios can keep a group coordinated; they do not replace a long-haul path.'
        )
    if budget == 'phone' and range_ == 'regional':
        notes.append(
            'Regional LoRa needs radios. With a phone-only budget, local Bluetooth or Wi-Fi is the honest off-grid option.'
        )
    if threat == 'metadata' and threat and range_ != 'local':
        notes.append(
            'Hiding metadata and covering regional or global distance pull in different directions. Read the leakage line on each card.'
        )
    if connectivity == 'censored':
        notes.append(
            'Censorship circumvention is a separate layer. See the library guides before treating a relay as reachable.'
        )
    if budget == 'lora':
        notes.append(
            'Use the legal ISM band for the country you are in. A preset copied from another region can be illegal and will not join the local mesh.'
        )
    return notes


def checklist_markdown(connectivity, threat, range_, budget, ranked=None):
    ranked = ranked or rank(connectivity, threat, range_, budget)
    viable = [r for r in ranked if r['fit'] != 'unfit']
    primary = viable[0] if viable else ranked[0]
    runner = viable[1] if len(viable) > 1 else None
    pstack = STACK_BY_ID[primary['id']]
    lines = [
        '# Sovereign comms setup checklist',
        '',
        'Generated by the ungovernable.tech mesh selector. This is a planning aid, not operational advice. Test delivery with the real people, devices and terrain before relying on it.',
        '',
        '## Scenario',
        '',
        '- Connectivity: %s' % CONNECTIVITY[connectivity]['label'],
        '- Threat model: %s' % THREATS[threat]['label'],
        '- Range: %s' % RANGES[range_]['label'],
        '- Hardware budget: %s' % BUDGETS[budget]['label'],
        '',
        '## Ranked fit',
        '',
    ]
    for i, row in enumerate(ranked, 1):
        st = STACK_BY_ID[row['id']]
        lines.append('%d. %s — %s (%d) — %s' % (
            i, st['name'], row['fit'], row['score'], row['why']))
    lines += [
        '',
        '## Start with %s' % pstack['name'],
        '',
        pstack['summary'],
        '',
        '### Hardware',
        '',
        pstack['hardware'],
        '',
        '### Do this',
        '',
    ]
    steps = _steps_for(pstack, connectivity, threat, range_, budget)
    for i, step in enumerate(steps, 1):
        lines.append('%d. %s' % (i, step))
    lines += [
        '',
        '### Accept these failure modes',
        '',
    ]
    for fail in pstack['failures']:
        lines.append('- %s' % fail)
    lines += [
        '',
        '### Metadata',
        '',
        pstack['metadata'],
        '',
    ]
    if runner:
        rstack = STACK_BY_ID[runner['id']]
        lines += [
            '## Keep %s as the second path' % rstack['name'],
            '',
            rstack['summary'],
            '',
            rstack['hardware'],
            '',
        ]
    extra = scenario_notes(connectivity, threat, range_, budget)
    if extra:
        lines += ['## Scenario notes', '']
        for n in extra:
            lines.append('- %s' % n)
        lines.append('')
    lines += [
        '## Library',
        '',
    ]
    for link in pstack['links']:
        lines.append('- [%s](https://ungovernable.tech%s)' % (link['title'], link['url']))
    lines += [
        '- [Mesh selector](https://ungovernable.tech/tools/mesh-selector/)',
        '',
        'Ranges describe transport class, not a guaranteed distance. Radio law is local.',
        '',
    ]
    return '\n'.join(lines)


def _steps_for(stack, connectivity, threat, range_, budget):
    sid = stack['id']
    steps = []
    if sid == 'meshtastic':
        steps = [
            'Buy supported LoRa boards for the legal band where you will transmit.',
            'Flash official firmware, connect the antenna, then power the board.',
            'Create a private channel key in person. Do not leave the published default key on the working channel.',
            'Set position precision to 0 on any channel that should not locate the radio.',
            'Leave MQTT disabled on field nodes.',
            'Walk the actual path and confirm delivery before the day you need it.',
        ]
    elif sid == 'reticulum':
        steps = [
            'Install Sideband on the phones that will message, or NomadNet on a computer.',
            'Create identities and exchange destination hashes out of band.',
            'If the phones share Wi-Fi or a local link, test LXMF delivery with internet disabled.',
            'For regional LoRa, flash RNode firmware on a supported board and add that interface.',
            'If people will be offline at different times, run an LXMF propagation node on the Pi.',
            'Read Reticulum in Practice before copying radio parameters from another country.',
        ]
    elif sid == 'nostr':
        steps = [
            'Create a key in a client you control. Store the secret key offline.',
            'Use a signer so the raw key is not pasted into a web app.',
            'Pick several relays. Confirm the group can still find each other if one relay disappears.',
            'Use NIP-17 gift wrap for direct messages. Do not treat public notes as private.',
            'If the internet is censored, prepare a circumvention path before you need the relays.',
        ]
    elif sid == 'briar':
        steps = [
            'Install Briar on supported Android phones. Do not plan around iOS.',
            'Exchange QR contacts in person while you can still meet.',
            'Turn on Bluetooth and Wi-Fi sync and test a message with airplane mode and no internet.',
            'If delivery must wait until someone is online, leave a spare phone running Briar Mailbox on power.',
            'Agree a forum for group notes so gossip can carry them when people meet.',
        ]
    elif sid == 'simplex':
        steps = [
            'Install SimpleX Chat. Create a profile with no phone number.',
            'Exchange invitation links in person or over a channel the adversary does not already watch.',
            'Prefer Tor in the client if the network observer is in the threat model.',
            'If preset relays are a trust problem, add a self-hosted SMP relay and confirm clients use it.',
            'Test that the group can still connect if one relay is blocked.',
        ]
    else:
        steps = [
            'Install ATAK-CIV on the Android devices that need the map.',
            'If the team will share a node, run tak-horizon on the Pi or computer and enrol clients against that node.',
            'Tell every member that the node operator can read positions, chat and files.',
            'Load offline maps before leaving coverage.',
            'For regional off-grid use, add a Reticulum LoRa bearer and rehearse with internet disabled.',
            'Keep a separate messenger if any conversation must stay private from the node operator.',
        ]
    if connectivity == 'offgrid':
        steps.append('Disable internet on a test device and confirm the chosen path still delivers.')
    if threat == 'metadata':
        steps.append('Write down what this stack still leaks, and decide whether that leakage is acceptable.')
    if range_ == 'regional' and budget == 'phone':
        steps.append('Do not promise regional LoRa coverage until radios exist.')
    return steps


def all_results():
    out = {}
    for c in CONNECTIVITY:
        for t in THREATS:
            for r in RANGES:
                for b in BUDGETS:
                    ranked = rank(c, t, r, b)
                    out[scenario_key(c, t, r, b)] = {
                        'ranked': ranked,
                        'notes': scenario_notes(c, t, r, b),
                        'checklist': checklist_markdown(c, t, r, b, ranked),
                    }
    return out


def client_payload():
    return {
        'connectivity': CONNECTIVITY,
        'threats': THREATS,
        'ranges': RANGES,
        'budgets': BUDGETS,
        'stacks': [{
            'id': s['id'],
            'name': s['name'],
            'readiness': s['readiness'],
            'summary': s['summary'],
        } for s in STACKS],
        'results': all_results(),
        'default': {
            'connectivity': 'censored',
            'threat': 'metadata',
            'range': 'global',
            'budget': 'phone',
        },
    }


DEFAULT_SCENARIO = ('censored', 'metadata', 'global', 'phone')
