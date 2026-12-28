---
title: "Street and Protest Surveillance"
slug: street-and-protest-surveillance
type: guide
pillars: ["endpoint", "anonymity"]
description: "What identifies people at protests: cell-site simulators, face recognition, Bluetooth trackers and phone habits that change exposure. Not legal advice."
dek: "What identifies people at a protest is usually the phone, the camera, the plate reader, and the photo someone else posts. Not a broken cipher. Cell-site simulators, face recognition, Bluetooth trackers, and the phone practice that changes exposure. Not legal advice. Not a script for evading a lawful order, lying to an officer, or destroying evidence."
level: intermediate
updated: 2026-11-03
created: 2026-11-03
origin: vault
source: "14-Endpoint-Security/Street and Protest Surveillance.md"
aliases: ["protest-and-street-surveillance", "imsi-catchers", "Street surveillance"]
tags: ["endpoint-security", "privacy", "threat-model", "anonymity", "deep-dive"]
related: ["device-seizure-and-borders", "phone-hardening", "mobile-location-privacy", "documenting-abuses", "alpr-counter-surveillance"]
---

A locked, encrypted phone does not make its owner invisible on the street. The radio still registers with towers if it is on. Wi-Fi and Bluetooth still announce a device if those radios are on. A camera, a license-plate reader, or a photo with a face and a timestamp does the rest. Encryption of messages does not hide that the handset was there.

Seizure after arrest, Before First Unlock, USB extraction, and cloud backups are [Device Seizure and Border Crossings](/guides/device-seizure-and-borders/). This note stops at the street.

## Summary

| Exposure | What actually identifies you | What does not fix it |
|----------|------------------------------|----------------------|
| Cell registration | A powered-on phone with a SIM registers with the operator. The operator can locate it. A tower dump or a geofence order asks the operator or a platform for who was in the area | Signal, iMessage, or any end-to-end app. Those hide content, not the radio |
| Cell-site simulator | A fake tower can collect IMSIs or IMEIs in its radius, and some units can intercept or downgrade. Detection is a separate device, not a setting on your phone | Turning on a VPN. Rayhunter alerts; it does not stop the catcher |
| Wi-Fi and Bluetooth | Probe requests and Bluetooth advertisements carry a MAC. Modern iOS and Android randomize the probe MAC by default. Joining a network, or a paired accessory, can still use a stable address | Randomization is not a guarantee. SSD says some Android devices implement it badly, and the real MAC can still leak |
| Advertising ID | Apps and their ad SDKs share a mobile advertising ID with data brokers. Location-data brokers are one of the tools EFF names as easier than a stingray for "who was at the protest" | Encrypting the chat. The broker already has the ID from the apps |
| Face recognition | A photo, a CCTV frame, or a handheld scan compared to a database. Identification returns a ranked list, not a proof. False positives are the dangerous error | A hat on one person in a bare-faced crowd. EFF's own advice is clothing that matches the group, plus a mask, and still calls Clearview opt-out incomplete |
| Plate readers | ALPRs record plate, time, and place. EFF SSD, reviewed 2026-06-26, says they have been used on protesters in the United States, including named activists and general protests | Leaving the phone at home, if you drove a car registered to you |
| Planted Bluetooth tracker | Someone else's AirTag or a spec-compatible tag moving with you can alert an iPhone on iOS 17.5+ or Android 6.0+. The alert is for compatible tags | Airplane mode on your phone. The tag has its own radio and the finder network |
| Confiscated phone | See [Device Seizure and Border Crossings](/guides/device-seizure-and-borders/). Biometrics and a weak passcode are the street-side half of that failure | Disappearing messages. They do not remove the radio record, the photos already posted, or a backup |

## Threat model

Three different observers get three different views. Mixing them up produces the wrong control.

**The operator and anyone who can compel the operator.** While the phone is powered on, registered, and transmitting, the carrier can calculate location from tower measurements. EFF's location-tracking module states there is no way to hide from that as long as those three conditions hold. A tower dump asks the carrier for every phone on a tower at a time. A geofence warrant asks a platform for devices in a box. Those are orders, not radio tricks. Airplane mode, which stops the registration, is the control EFF names against tower dumps. Powering off is stricter, because apps can store a GPS fix and upload it later even if the radios were off at the protest.

**A receiver in the street.** A cell-site simulator does not need the carrier. It pretends to be a tower. Wi-Fi and Bluetooth listeners do not need the carrier either. They hear what the phone transmits nearby. A planted tracker does not need your phone to transmit at all.

**A camera and a database.** Face recognition and ALPRs do not need your phone to be on. They need your face, your plate, or a photo someone else published. EFF's September 2025 Rayhunter findings post lists these, plus location-data brokers and forensic extraction of arrested people's phones, as the tools police can use without deploying a stingray. The post's conclusion is the one this note is built on: protesters in the United States, on the evidence EFF had then, should worry less about cell-site simulators at the march and more about these other techniques. The actions overlap. They are not the same threat.

This is not a claim that stingrays are unused. EFF's street-level page documents law-enforcement purchase and misuse, including a 2023 report that ICE, DHS, and the Secret Service used cell-site simulators without following their own rules. The September 2025 post says Rayhunter had not, as of that date, produced evidence of cell-site simulators at the U.S. protests where users carried it. Absence of a detection is not absence of the device. EFF says so in the same post.

## The phone as a beacon

### Towers

In a normal network the phone connects to the nearby cell with the strongest signal, or the one the protocol tells it to prefer. The carrier sees that registration. EFF describes triangulation from signal strength and angle of arrival, and a more precise LTE report (`locationInfo-r10`) that can return the phone's GPS coordinates when the feature is supported. Accuracy depends on tower density. The operational fact is simpler than the geometry: if the phone is on and registered, the carrier has a location, and a government can compel the record.

A secondary phone does not break this. EFF SSD says the location of a regular phone and a prepaid phone carried together can be correlated. Turn the prepaid device off before going home or anywhere that identifies you. In the United States, federal regulation does not require an ID to buy a prepaid SIM; a state might. Most other countries require an ID, which ties the SIM to a name before it ever sees a tower.

### Wi-Fi, Bluetooth, and the advertising ID

Wi-Fi and Bluetooth are shorter range than cellular. SSD notes a 2007 long-distance Wi-Fi reception record (382 km) and treats that as an unlikely edge, not the threat model. The ordinary threat is a receiver in the same street or building.

Both radios have historically advertised a stable MAC address. Probe requests go out whenever Wi-Fi is on, even if you do not join a network. Bluetooth does the equivalent. On modern iOS and Android, SSD says the MAC in probe requests is randomized by default, which makes passive retail-style tracking harder. The same page lists the failures: randomization is software, the real MAC can still leak, some Android devices implement it badly, and a network you actually join — or a paired headset — often still sees a stable address.

The advertising ID is a different identifier. It is not a radio address. Apps and the ad SDKs inside them share a mobile advertising ID with brokers. On Android, SSD says every app and every third-party SDK in those apps can read the MAID by default. On recent iOS, the app has to ask. EFF's Rayhunter findings post names Locate X and Fog Data Science as brokers that track phones by this ID, and names turning location services off as the control. That stops the phone from feeding GPS to those apps. It does not stop a tower dump of a phone that is still registered on the cellular network.

### What end-to-end messaging does not hide

Signal limits what the server can be compelled to produce. EFF SSD records the 2016 Eastern District of Virginia subpoena to Open Whisper Systems: the architecture left them able to provide the registration time and the last connectivity date, and later compulsory process had the same shape. That is a server-metadata property. It is not a property of the radio. SSD states the tradeoff directly: a Signal message from the protest can be the right call if someone else needs the photo before the phone is taken, and the same transmission can place the handset at the protest. See [Signal Protocol Technical](/kb/signal-protocol/) and [Metadata Resistance](/kb/metadata-resistance/). [Briar](/kb/briar/) and [Bitchat](/kb/bitchat/) move some of that traffic off the carrier network. They do not hide a face, a plate, or a phone that is still registered on a tower beside them.

## Cell-site simulators

A cell-site simulator (CSS), also called an IMSI catcher or, after one brand, a Stingray, masquerades as a legitimate tower so phones in range connect to it instead of the carrier. EFF's street-level page and the March 2025 Rayhunter announcement agree on the collection: a general search of phones in the radius, IMSI numbers unique to the SIM, and on some equipment the IMEI. Some units can intercept communications. EFF's 2019 whitepaper, *Gotta Catch 'Em All*, is explicit that "CSS" is a family of attacks, not one box, and that the generation (2G, 3G, 4G) changes what the box can do. That whitepaper says it will not be updated as new attacks appear. Treat it as the mechanism primer, not as a 2026 capability list.

### How a fake tower gets the phone

Phones are built to attach to a strong, acceptable cell. An active simulator broadcasts a signal that is stronger than the real cells, or that is made to look stronger, or it uses a protocol flaw to force the detach. EFF distinguishes this from passive interception. The street-level page focuses on active simulators.

The identifier the box wants depends on the generation:

- **IMSI** is the subscription identity on the SIM. Networks usually ask for it at first attach, after a long disconnection, on a SIM swap, or when a temporary identity cannot be mapped. They then assign a temporary identity (TMSI, or GUTI on 4G/5G) so the IMSI is not repeated on every transaction. Rayhunter's IMSI-requested analyzer documents this normal path and treats it as not, by itself, an attack.
- **The commercial law-enforcement pattern Rayhunter names** is a chain: the phone connects to a new tower, the tower asks for IMSI or IMEI, authentication does not happen, the tower tells the phone to disconnect. That chain is what Rayhunter calls the attack used by commercial catchers. A bare "IMSI was requested" is noisier and is not the heuristic.
- **2G downgrade** is the older interception path. GSM authentication does not authenticate the network to the phone the way later generations do. A simulator can push the phone to 2G, then run a man-in-the-middle, including a null cipher. Rayhunter has a connection-release / redirected-carrier analyzer for a release that points the device at 2G, and a separate LTE SIB6/SIB7 analyzer for a 4G cell broadcasting 2G/3G neighbors at higher priority. SIB broadcasts are not encrypted or authenticated, which is why a fake cell can send them. SIB6 (CDMA2000 reselection) is rare on modern phones. Malformed SIB7 (GSM/EDGE) is the one Rayhunter says shows up in practice. A well-behaved tower should advertise 4G neighbors at higher priority than 2G/3G. Older versions of this heuristic false-positived; the current one is marked v2 for that reason.
- **Null cipher** means the cell tells the phone to use EEA0, so radio encryption is off. Rayhunter says this should not appear in a commercial network except in a lab or a narrow regulatory case. A catcher uses it because it does not have the carrier's keys. A NAS-layer null cipher, after authentication, is a different and worse story: Rayhunter says that can mean the attacker obtained key material (SS7 against the home register is the example they give) or that the catcher is operating with the carrier's cooperation. It can also be a misconfiguration. Do not read one null-cipher warning as a named agency.
- **5G concealment is real and not a street-level guarantee.** ETSI TS 133 501 V16.4.0 (3GPP TS 33.501 Release 16, published November 2020) defines the SUCI as a one-time subscription concealed identifier: it contains the scheme output plus the non-concealed fields the home network needs to route and to pick a protection scheme. The home network public key is stored on the USIM. The AMF must be able to authenticate with a SUCI and must assign a 5G-GUTI. This note did not re-read a later release. The mechanism is why a catcher that only harvests a cleartext IMSI on first attach is aiming at 4G and below, or at a downgrade, not at a 5G attach that actually used the concealment. A phone that still falls back to 4G or 2G does not get that property. Disabling 2G closes one fallback. It does not close a 4G identity request.

EFF's street-level page says simulators can disrupt ordinary calls, including emergency calls, and cites a Globe and Mail report of an RCMP tool capable of knocking out 911 calls inside as much as a 500-meter radius. That figure is that report's, relayed by EFF. It is not a specification for every product.

### What is known about use, and what is not

EFF's street-level page says police use simulators either to find a phone whose identifier they already have, or to collect the IMSIs of everyone in a place and identify them later. It records a Miami-Dade purchase in 2003 aimed at protesters at a Free Trade Area of the Americas meeting, and it says use at 2020 protests against police violence is suspected, citing a law-review article. It also says the FBI, DEA, NSA, Secret Service, ICE, and military components have used them, and that U.S. Marshals and the FBI have flown them. The March 2025 Rayhunter announcement is more careful about protests: there is circumstantial evidence of use at protests, and "no strong evidence either way" that CSS are commonly used in the United States against First Amendment activity. Those two EFF pages are not in conflict if you keep the verbs. Suspected and circumstantial are not the same as a packet capture from a march.

The September 10, 2025 findings post is the empirical update. Rayhunter users brought devices to pro-Palestine protests, protests in Washington, D.C. and Los Angeles, and the No Kings and 50501 protests. EFF had not seen CSS evidence at any of them. They had seen likely detections elsewhere: a cruise port in the Turks and Caicos (captures published by the user), and reports from Chicago and New York where the "IMSI sent without authentication" signature fired for a couple of hours and then stopped, not near a protest. EFF calls those fairly confident and says they lack secondary corroboration. Fontana, California, is cited from a procurement document as having used a CSS more than 300 times in two years. ICE contract renewal is cited from a September 2025 Forbes piece. A January 2025 Foreign Intelligence Surveillance Court rejection of an FBI request is cited from ODNI. None of that is a protest capture.

EFF's own explanation for the protest gap is practical, not technical. Some courts require a warrant. DOJ policy has required one. The equipment is expensive (the Massachusetts procurement document they cite puts a figure near one million dollars) and needs trained operators. The other tools are easier. That is why this note treats the stingray as a real device with a real detection project, and not as the main way a crowd gets identified.

### Detection: Rayhunter

[Rayhunter](https://github.com/EFForg/rayhunter) is EFF's detector. It is not a jammer and it does not sit in the phone you carry. It runs on a hotspot, reads the modem's diagnostic interface, and analyzes control-plane traffic. It does not record user traffic such as web requests. The March 2025 announcement says it looks for events such as a 2G downgrade or an IMSI request under suspicious circumstances, alerts on the device, and can export logs as PCAP for someone else to read.

Checked against the GitHub API on 2026-11-03: the repository is public, not archived, GPL-3.0, 6,040 stars, default branch `main`, `pushed_at` 2026-11-02T23:22:40Z. The latest tagged release is v0.13.0, published 2026-09-16. This note does not treat the November 2 push as a release. v0.13.0's notes include reading the home PLMN from the SIM for the IMSI-requested heuristic, a no-NAS analyzer, a warning not to buy the TP-Link M7350 v10, M7200 documentation, and re-enabling the RRC connection-release classifier.

The book, as fetched the same day, recommends the Orbic RC400L (also sold as Kajeet RC400L) for the Americas and the TP-Link M7350 for Africa, Europe, and the Middle East. Functional, less-tested devices include the Wingtech CT2MHS01, T-Mobile TMOHS1, TP-Link M7310 and M7200, PinePhone and PinePhone Pro, FY UZ801, and a Moxee hotspot. The porting rule is a Qualcomm modem that exposes `/dev/diag`. Match the device's bands to the country before buying. The FAQ says a SIM is required and that an inactive SIM is enough to see towers and potential catchers. An active plan is only required if you also want the device to be a hotspot or to send notifications. Some hotspots shut their Wi-Fi down after about ten minutes with no client; recording continues, and the UI is unreachable until you power-cycle or set Wi-Fi standby to always on.

Analyzers you can turn on and off, from the heuristics page:

| Analyzer | What it flags | Limit |
|----------|---------------|-------|
| IMSI requested (v3) | Identity request, then no authentication, then disconnect. Also identity after authentication, identity with no attach, or identity with no timely authentication | False positives on landing aircraft. A normal IMSI request at first power-on is notified as diagnostic, not as the attack chain |
| Connection release / 2G redirect | Release that redirects the device onto a 2G cell | The path some catchers use so they can intercept on GSM |
| LTE SIB6/SIB7 downgrade (v2) | 4G cell advertising 2G/3G frequencies at higher priority than its 4G neighbors | SIB6 is rare. SIB7 malformed messages are the practical signal. Older heuristic false-positived |
| Null cipher | RRC suggests EEA0 | Should not appear on a commercial cell. A lab or a regulatory exception is the honest alternative |
| NAS null cipher | NAS security mode command suggests EEA0 after the core is in the path | Can be SS7 key theft, a cooperative catcher, or a carrier misconfiguration. Rare as a benign case, not impossible |
| Incomplete SIB | SIB1 does not schedule a normal further SIB chain | Alone, a misconfigured cell. With an IMSI-requested hit, Rayhunter calls it a strong indicator |
| No NAS | Five minutes of diagnostic traffic and no NAS message | Disabled by default. Experimental. Often means the SIM is missing, dead, or unseated, so the other heuristics are not really running |
| Test | Alerts on every SIB1, that is, every new tower | Disabled by default. For install checks only. Leave it on and every street looks like an attack |

EFF says the analyzer uses timestamps inside the recording, not the wall clock, so a reanalysis is reproducible. They also say they tested Rayhunter against a commercial simulator with Cape and that it detected every attack in that test. That is a lab result against one product, not a proof that every deployed box matches those signatures. The findings post says U.S. equipment might use techniques the signatures miss. The 2G signature false-positives in countries that still run 2G. International data was thin because the first device was U.S.-only.

EFF's legal disclaimer on the book: they believe running it does not currently violate U.S. law, and they are not your lawyer. Outside the United States, ask one. The FAQ says building a catcher at home to test the tool violates FCC rules. This note does not describe how to do that.

Earlier EFF and academic detectors exist. The street-level page names SeaGlass (University of Washington, Seattle measurements) and Crocodile Hunter (an EFF proof of concept). The March 2025 announcement says previous approaches were rooted-Android apps or expensive software-defined radios, and were aimed at 2G, which is almost gone in the United States. Rayhunter is the current project. It is a survey tool. A green display does not mean the street is clean.

### Phone-side mitigations, and their ceiling

SSD's Android settings guide, last reviewed 2025-06-23 and written for Android 16, says a catcher may trick the phone onto a fake 2G tower. The toggle, when the manufacturer and carrier expose it, is Settings, Network & internet, SIMs, the carrier, Allow 2G, off. A "Require encryption" option on the same page, if present, is there to refuse a null cipher. iOS has no equivalent standalone switch in the SSD protest guide. Lockdown Mode disables 2G. Android Advanced Protection does the same, and SSD says you can also toggle 2G off by itself.

SSD's protest guide, last reviewed 2026-06-26, repeats the limit: they have not seen concrete evidence of catchers used to surveil protests, and they still think disabling 2G is cheap enough to do. Disabling 2G does not stop a 4G identity request, a tower dump, a data broker, a camera, or a plate reader. In a place where 2G is the only coverage, it is also a connectivity cut. EFF says the 2G heuristic itself is noisy there.

## Face recognition

EFF's street-level face-recognition page, most recently updated 2023-09-05, splits the technology in two. **Verification** compares an image to one known person. **Identification** compares an unknown image to a collection and returns a match, or a ranked list of probability scores. A template is not the photograph. It is the measured face the database stores.

Two errors matter, and they trade off. A false negative misses a person who is in the database. A false positive names the wrong person. For an unlock, a false negative is the tolerable error. For a mugshot search, a false positive is an arrest. The page says the systems are particularly bad at Black people and other ethnic minorities, women, young people, and transgender and nonbinary people. It does not publish a single error rate. This note will not invent one. Conditions that already degrade a match, on the same page, are poor light, low resolution, and a bad angle.

Law-enforcement use, as that page states it: local, state, and federal queries against private platforms and government databases; social-media stills, CCTV, traffic cameras, and photos taken in the field; real-time comparison to hot lists. A July 2021 GAO report, cited there, found at least 20 of 42 federal agencies with policing powers using their own or another agency's system, across 27 federal databases. Face-recognition systems in 29 states were accessed by federal agencies, and at least 10 of those agencies did not track non-federal use. The FBI's Next Generation Identification database held more than 30 million face records, with "lights out" state and local access, meaning no federal human reviews each search. EFF's Atlas of Surveillance had catalogued nearly 900 municipal, county, and state agencies using face recognition as of September 2023. Federal agencies used it on the 2020 protests after the murder of George Floyd, and three agencies admitted using it on people at the January 6, 2021 Capitol attack. Airport and border use is a separate deployment. Those figures are from a page last updated in 2023. They are a floor for this library, not a 2026 census.

SSD's protest guide, reviewed 2026-06-26, is the practical layer. Reporting it points at says law enforcement uses Clearview AI, among other tools, to identify protesters. A deletion or opt-out request, where a state lets you file one, does not, in EFF's words, completely mitigate identification. It might remove you from one database. Hats, sunglasses, and masks make a clear face image harder to capture. Cover tattoos; tattoo recognition databases exist. Wear the same dark, monochrome clothing as the group. A distinctive jacket is a tracker that does not need a radio.

A mask is not a cryptographic control. EFF's findings post says "wear a mask" as the facial-recognition step, in one line, next to turning location services off and using a strong password. The street-level page says match quality falls when the image is bad. Neither page claims a mask defeats a later, high-quality photograph, a cooperative social-media upload, or an identification made from an uncovered face on the walk to the march. If you are the only masked person, the mask is also a descriptor. Matching the crowd is the control SSD actually argues for.

Other people's cameras are part of the system. SSD says a posted photo with identifiable faces can be used to find protesters and bystanders. Get consent, or obscure faces and identifying marks. Blur can sometimes be reversed; blocking out is better when you have the choice. Signal's built-in blur, a note-to-self, and Image Scrubber are the tools SSD names. Photo metadata can carry camera model, time, and GPS. Some networks strip it. Assume they might stop. Scrub before you post. A digital camera is often unencrypted storage. Treat its card as readable if it is taken.

## Plates, transit, and the walk in

SSD's driving section is short and specific. ALPRs record plate, time, date, and location. Private operators, including Motorola Solutions and MVTrac, share that data with law enforcement. Retention is long and, in EFF's account, lightly limited. A car registered to you is a location history whether or not the phone was in it. The same guide says EFF has seen ALPRs used on specific activists and on general protests in the United States, and links a November 2025 deeplink on Flock Safety's network. This note does not re-investigate that deeplink. The claim it relies on is the one SSD states.

Transit cards and app payments tied to a name do the same job on the way in and the way out. SSD's suggestion is cash where you can, or walking or cycling if that is actually available. Agree a meeting place before you drop radios. Airplane mode means you cannot message the group from the street.

## Bluetooth trackers

This is a different radio from the phone's own Bluetooth MAC.

Apple's newsroom post of 2024-05-13 says Apple and Google shipped cross-platform unwanted-tracking alerts: iOS 17.5, and Android 6.0 and later. If an unknown Bluetooth tracker that implements the industry specification moves with you, the phone can raise an "[Item] Found Moving With You" alert. On iPhone that covers someone else's AirTag, a Find My accessory, or another compatible tag. The phone can show an identifier, play a sound, and show disable instructions. Chipolo, eufy, Jio, Motorola, and Pebblebee had committed that future tags would be compatible. Apple's wording is "industry specification-compatible." A tag that does not speak the specification is outside that sentence.

The specification is not an RFC. On 2026-11-03 the IETF datatracker listed `draft-ietf-dult-accessory-protocol-01` as an active Internet-Draft of the DULT working group, last updated 2026-10-27, WG state "WG Document," IESG state "I-D Exists," intended RFC status none, expires 30 April 2027. Apple's 2024 post said the companies would keep working in that group to make an official standard. As of this fetch, that standard is still a draft.

An alert is not a sweep of the street. It depends on a compatible tag, on a phone new enough to run the detector, and on the tag moving with you long enough to trip the rule. A tracker paired to a network you do not carry a detector for, or a raw BLE beacon that never implemented DULT, is not covered by Apple's sentence. Turning your own Bluetooth off, which SSD tells you to do at the protest, does not silence a tag in a bag. The tag has its own battery and talks to other people's phones.

## Protest phone practice

The following is EFF SSD's guide, last reviewed 2026-06-26, not a new procedure. SSD says there is no single plan, that the two problems are surveillance on the way and data on a confiscated device, and that the page is not legal advice. U.S. arrest wording below is theirs. Other countries differ. [Device Seizure and Border Crossings](/guides/device-seizure-and-borders/) covers what a taken phone exposes.

**Before.** Use a strong passcode. SSD's figure is 8–12 random characters you can type under stress. iOS and most Android devices encrypt with that secret. A weak one is a brute-force problem even when the secure element rate-limits guesses. Turn off face and fingerprint unlock. SSD's reason is physical: an officer can force a biometric, and under U.S. law as EFF describes it — still in flux — a memorized passcode has a stronger Fifth Amendment footing than a face or a finger. That is EFF's legal characterization, not a ruling reproduced here. Install Signal if you will message at all, and read the location tradeoff above. Back up beforehand, and prefer a backup whose keys you hold. See the iCloud and Google backup limits in the seizure note. A second phone should be able to take current OS updates, should not contain the daily accounts, and should not travel home while powered on next to the daily phone.

**Radios at the event.** The simplest SSD option is to leave the phone at home, or to power it off and use it only for an emergency. If you carry it, their toggle list is airplane mode, then Wi-Fi off, Bluetooth off, and location services off, including Significant Locations on iPhone and Google Location History. They then say the limit: apps may still have stored a GPS fix and will transmit it when you reconnect. Only powering the phone off stops that. Airplane mode also means you cannot call or message. Download an offline map first. SSD names CoMaps, and the offline modes of Apple Maps and Google Maps, which it calls less capable.

**Lockdown Mode and Advanced Protection.** Both disable 2G, which is the catcher mitigation above. Lockdown Mode also refuses accessory and computer data connections until unlock. SSD says there is some evidence, in a reporter's case, that this blocked a mobile forensics tool. Advanced Protection on Android adds a 72-hour inactivity reboot, which returns the device to the encrypted locked state, and a USB-charging-only policy while locked. The seizure note has the tighter GrapheneOS and Apple USB timers. Do not treat Lockdown Mode as a substitute for powering off or for a passcode.

**If detained in the United States.** SSD says to state that you want an attorney and that you choose to remain silent, that silence alone may not invoke the right, that lying to an officer can be its own crime, and that you can refuse consent to a phone search and refuse to unlock. It also says refusal can have consequences, including seizure and booking. Remote wipe and password changes after confiscation can, in EFF's words, expose you to an obstruction or evidence-destruction charge. Speak to a lawyer before doing either. This note does not add steps.

**After.** Assume photos you did not scrub still contain time and place. Assume a group chat log on someone else's phone is a list of who was there. Assume a face you did not block is a query.

## Trade-offs

Leaving the phone at home removes the radio, the broker feed, and the confiscation copy. It also removes your ability to call for help, navigate, or get a photo off the device before it is taken. SSD treats that as a real tradeoff, not a slogan.

A second phone fails if it rides home powered on beside the daily phone, if the prepaid SIM was sold against an ID, or if it cannot take security updates. An old phone is a worse extraction target only until someone plugs it in. See the seizure note: older and unencrypted is the easy case.

Disabling 2G and turning on Lockdown Mode or Advanced Protection shrink one catcher path and a slice of remote exploit surface. They do not hide you from the carrier, from a 4G identity request, from a camera, or from a plate reader. Lockdown Mode also breaks ordinary phone features on purpose. That is the cost Apple and EFF both describe.

Matching clothing and a mask degrade a face image. They do not survive a clear photo taken before you covered up, a tattoo you forgot, or a video posted by someone else. Being the only person in a mask is its own identifier.

Rayhunter tells you a nearby cell looked wrong. It does not tell you who is operating it, and a quiet day does not prove the box was absent. Carrying a second radiating device to detect catchers is itself a radio. The hotspot's SIM, even an inactive one, is an identifier if the catcher is collecting every IMSI in range.

A DULT alert can find a compatible tag in a bag. It will not find a tag the specification does not cover, and it does nothing about the phone's own registration.

Posting a photo helps the record and identifies everyone in the frame. Those are the same act.

## Attack surface

| Path | Condition | What the observer gets |
|------|-----------|------------------------|
| Carrier registration | Phone powered on, SIM registered | Location from towers, and a tower-dump list if compelled. No handset setting hides this except stopping the transmission |
| Tower dump / geofence | Phone or platform account present in the time box | Identifiers of devices in the area. Airplane mode is EFF's named control for the tower-dump case. A platform geofence is an account problem, not a radio problem |
| CSS, commercial pattern | Fake cell, identity request, no authentication, disconnect | IMSI or IMEI of phones that attached. Rayhunter's v3 analyzer targets this chain. A miss is possible |
| CSS, 2G downgrade | Phone still allows 2G, catcher redirects | A generation where network authentication and ciphering are weaker. Allow 2G off, or Lockdown Mode / Advanced Protection, closes this fallback only |
| CSS, 4G identity request | Phone on LTE, concealment not in play | IMSI or IMEI without a 2G hop. Disabling 2G does not address it |
| 5G SUCI attach | Phone and network actually complete a concealed 5G identification | SUPI hidden from the visited radio as specified in TS 33.501. Fallback to 4G or 2G drops this. Not re-verified against a release newer than V16.4.0 in this note |
| Null cipher | Cell offers EEA0 | Radio encryption off. "Require encryption" on Android, where the toggle exists, is SSD's control. Not a substitute for powering off |
| Wi-Fi / Bluetooth MAC | Radio on | Probe or advertisement. Randomized by default on modern iOS and Android, fallible, and often stable once you join or pair |
| MAID and location brokers | Apps running, location services on | A device ID tied to places, sold onward. Location services off is the control EFF names. It does not cover the carrier |
| Face identification | A usable image and a database | A ranked candidate list. False positives are the harm. A mask degrades capture; it is not a proof of anonymity |
| ALPR | A car registered to you passes a reader | Plate, time, place, retained. Independent of the phone |
| Planted tracker | Compatible tag moving with you, detector phone present | An alert on iOS 17.5+ or Android 6.0+. Incompatible tags are outside Apple's stated alert |
| Someone else's photo | Posted with a face, a tattoo, or EXIF | Identity and sometimes GPS. Blocking out beats blur. Scrub metadata. You do not control other posters |
| Confiscation | Phone seized while on, unlocked, or AFU | Contacts, messages, photos. [Device Seizure and Border Crossings](/guides/device-seizure-and-borders/) |
| Remote wipe after seizure | You wipe or rotate passwords to lock the officer out | Possible obstruction exposure, per EFF. Lawyer first. Cloud copies remain |

Worst case that needs no novel exploit: the daily phone is on, location services are on, you drove a registered car, someone posts a clear photo, and the phone is unlocked when it is taken. Encryption of the chat is irrelevant to four of those five. Powering the phone off, not driving the registered car, matching the crowd, and not posting identifiable faces remove the easy paths. None of them is a legal defense, and none of them hides a person a witness already knows.

## Evidence at a glance

| Claim | Source | Date | What it supports |
|-------|--------|------|------------------|
| Two problems are surveillance at the event and data on a confiscated device. Not legal advice. No single plan | [EFF SSD, Attending a Protest](https://ssd.eff.org/module/attending-protest) | Last reviewed 2026-06-26 | Scope of the practice section |
| Passcode figure 8–12 random characters; turn off biometrics; Signal server produced registration time and last connectivity in the 2016 subpoena | Same | Last reviewed 2026-06-26 | Phone practice and the metadata limit |
| Airplane mode, Wi-Fi off, Bluetooth off, location off; apps may upload a stored GPS fix later; only power-off stops that | Same | Last reviewed 2026-06-26 | Radio toggle is not sufficient |
| Lockdown Mode and Android Advanced Protection disable 2G. No concrete evidence, in that guide, of CSS used to surveil protests | Same | Last reviewed 2026-06-26 | 2G toggle as cheap insurance, not as proof of a threat at the march |
| ALPRs used on specific activists and general protests in the U.S. | Same, linking an EFF Flock deeplink | Last reviewed 2026-06-26 | Plate readers are in the protest threat model |
| Hats, sunglasses, masks hinder a clear face image. Clearview opt-out does not completely mitigate. Blur can sometimes be reversed | Same | Last reviewed 2026-06-26 | Clothing and posting rules, with the limit stated |
| U.S. federal regulation does not require ID for a prepaid SIM; a state might. Most countries require ID. Two phones carried together correlate | Same | Last reviewed 2026-06-26 | Burner-phone limits |
| Allow 2G off under Settings, Network & internet, SIMs, carrier. Require encryption refuses a null cipher, if the option exists. Written for Android 16 | [EFF SSD, Android privacy settings](https://ssd.eff.org/module/how-to-get-to-know-android-privacy-and-security-settings) | Last reviewed 2025-06-23 | Phone-side 2G control and its availability caveat |
| Carrier can locate a powered-on, registered phone. No hide from that while transmitting. CSS is a portable fake tower. Disable 2G on Android; Lockdown Mode on iPhone | [EFF SSD, mobile phone location tracking](https://ssd.eff.org/module/mobile-phones-location-tracking) | Fetched 2026-11-03 | Tower tracking versus catcher |
| Probe MAC randomized by default on modern iOS and Android; fallible; stable MAC often used once you join or pair | Same | Fetched 2026-11-03 | Wi-Fi and Bluetooth tracking limit |
| CSS masquerades as a tower, logs IMSIs, some units intercept. Miami-Dade 2003 purchase for FTAA protesters. 2020 protest use described as suspected | [EFF Street Level Surveillance, cell-site simulators](https://www.eff.org/pages/cell-site-simulatorsimsi-catchers) | Fetched 2026-11-03 | What a catcher is, and how weak the protest-use evidence is on that page |
| Disruption of calls, including emergency calls, within as much as 500 m, attributed to an RCMP report | Same, citing the Globe and Mail | Fetched 2026-11-03 | A reported disruption radius, not a product spec |
| Rayhunter analyzes control traffic, not user traffic, on a cheap hotspot. Alerts on 2G downgrade and suspicious IMSI requests. Prior tools focused on 2G | [Meet Rayhunter](https://www.eff.org/deeplinks/2025/03/meet-rayhunter-new-open-source-tool-eff-detect-cellular-spying) | 2025-03 | What the detector does |
| No CSS evidence at the listed U.S. protests as of the post. Detections at a Turks and Caicos cruise port, and in Chicago and New York away from protests. Every attack in a Cape commercial-CSS test was detected. Other tools are easier | [Rayhunter: What We Have Found So Far](https://www.eff.org/deeplinks/2025/09/rayhunter-what-we-have-found-so-far) | 2025-09-10 | Empirical scope, and the "worry about the other tools" claim |
| IMSI-requested v3 chain, SIB6/7, null cipher, incomplete SIB, no-NAS disabled by default, aircraft false positive | [Rayhunter heuristics](https://efforg.github.io/rayhunter/heuristics.html) | Fetched 2026-11-03 | Detection logic and false-positive cases |
| Orbic RC400L and TP-Link M7350 recommended. Inactive SIM is enough. Do not build a catcher to test | [Supported devices](https://efforg.github.io/rayhunter/supported-devices.html), [FAQ](https://efforg.github.io/rayhunter/faq.html) | Fetched 2026-11-03 | Hardware and the legal line on testing |
| Public repo, GPL-3.0, 6,040 stars, pushed 2026-11-02, not archived. Release v0.13.0 on 2026-09-16 | [GitHub API, EFForg/rayhunter](https://github.com/EFForg/rayhunter) | API fetch 2026-11-03 | Currency of the project |
| SUCI is a one-time concealed identifier containing scheme output plus non-concealed routing fields. Home network public key on the USIM. AMF authenticates with SUCI and assigns a 5G-GUTI | [ETSI TS 133 501 V16.4.0](https://www.etsi.org/deliver/etsi_ts/133500_133599/133501/16.04.00_60/ts_133501v160400p.pdf) (3GPP TS 33.501 Release 16) | Published 2020-11 | 5G identity concealment. Later releases not re-read here |
| Verification versus identification. False positive is the arrest error. NGI more than 30 million face records. Atlas nearly 900 agencies as of September 2023. Page updated 2023-09-05 | [EFF Street Level Surveillance, face recognition](https://sls.eff.org/technologies/face-recognition) | Updated 2023-09-05 | Face recognition mechanics and the age of the census |
| Cross-platform unwanted-tracking alerts on iOS 17.5 and Android 6.0+. Alert is for a specification-compatible tag. Chipolo, eufy, Jio, Motorola, Pebblebee committed future compatibility | [Apple newsroom](https://www.apple.com/newsroom/2024/05/apple-and-google-deliver-support-for-unwanted-tracking-alerts-in-ios-and-android) | 2024-05-13 | What a tracker alert actually covers |
| DULT accessory protocol is an Internet-Draft, not an RFC. WG Document, last updated 2026-10-27, expires 2027-04-30 | [draft-ietf-dult-accessory-protocol-01](https://datatracker.ietf.org/doc/draft-ietf-dult-accessory-protocol/) | Fetched 2026-11-03 | The tracker spec is unfinished |

## Primary sources

- Electronic Frontier Foundation, Surveillance Self-Defense — [Attending a Protest](https://ssd.eff.org/module/attending-protest), last reviewed 2026-06-26. [Mobile phone location tracking](https://ssd.eff.org/module/mobile-phones-location-tracking). [Android privacy and security settings](https://ssd.eff.org/module/how-to-get-to-know-android-privacy-and-security-settings), last reviewed 2025-06-23, written for Android 16.
- Electronic Frontier Foundation, Street Level Surveillance — [Cell-site simulators / IMSI catchers](https://www.eff.org/pages/cell-site-simulatorsimsi-catchers). [Face recognition](https://sls.eff.org/technologies/face-recognition), most recently updated 2023-09-05.
- Electronic Frontier Foundation — [Meet Rayhunter](https://www.eff.org/deeplinks/2025/03/meet-rayhunter-new-open-source-tool-eff-detect-cellular-spying), March 2025. [Rayhunter: What We Have Found So Far](https://www.eff.org/deeplinks/2025/09/rayhunter-what-we-have-found-so-far), 2025-09-10. [Gotta Catch 'Em All](https://www.eff.org/wp/gotta-catch-em-all-understanding-how-imsi-catchers-exploit-cell-networks), 2019-06-28. Mechanism primer, not a current capability list.
- Rayhunter book — [Introduction](https://efforg.github.io/rayhunter/), [heuristics](https://efforg.github.io/rayhunter/heuristics.html), [supported devices](https://efforg.github.io/rayhunter/supported-devices.html), [FAQ](https://efforg.github.io/rayhunter/faq.html). Fetched 2026-11-03.
- GitHub — [EFForg/rayhunter](https://github.com/EFForg/rayhunter), API metadata fetched 2026-11-03. Release [v0.13.0](https://github.com/EFForg/rayhunter/releases/tag/v0.13.0), published 2026-09-16.
- ETSI — [TS 133 501 V16.4.0](https://www.etsi.org/deliver/etsi_ts/133500_133599/133501/16.04.00_60/ts_133501v160400p.pdf), 5G security architecture (3GPP TS 33.501 Release 16), November 2020. SUCI definition only. Later releases not re-read.
- Apple Newsroom — [Apple and Google deliver support for unwanted tracking alerts](https://www.apple.com/newsroom/2024/05/apple-and-google-deliver-support-for-unwanted-tracking-alerts-in-ios-and-android), 2024-05-13.
- IETF — [draft-ietf-dult-accessory-protocol-01](https://datatracker.ietf.org/doc/draft-ietf-dult-accessory-protocol/), last updated 2026-10-27. Not an RFC as of the 2026-11-03 fetch.
