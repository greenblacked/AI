# Response order

## Contents

- [The order and why](#the-order-and-why)
- [Isolate without destroying](#isolate-without-destroying)
- [Capture and escalate](#capture-and-escalate)
- [Rotate every credential and key](#rotate-every-credential-and-key)
- [Clean and upgrade](#clean-and-upgrade)
- [Re-audit](#re-audit)
- [What to record](#what-to-record)

## The order and why

1. Isolate the management path from outside the device. It stops the intruder using the device or returning while you work, and it changes nothing you are about to read.
2. Capture, as step 4 of the skill sets out. Everything after this alters the evidence, and the log and history are in memory.
3. Rotate every credential and key. Stolen secrets are the part a rebuild cannot fix, and their clock is running from the moment of compromise.
4. Clean and upgrade. A rebuild with an upgraded system removes the persistence and the vulnerability, and it comes after rotation so that new secrets are never installed on a device that still carries the old foothold.
5. Re-audit. A cleaned device is verified by repeating the capture and reading the same indicators, not by assuming the rebuild worked.

Two orders that look reasonable and are not: upgrading first, which feels like closing the door and leaves the persistence and the evidence-altering reboot; and rotating the admin password first, which tells a live intruder, who may have a second user or key, to act.

The device does not stay in service in the middle. If the network cannot spare it, stage a replacement before step 1 and swap it in with a configuration written from a known-good source. Do not move the old device's configuration across.

## Isolate without destroying

The aim is to stop inbound control and abuse of the device while keeping it powered, with its memory and files as they are.

| Option | What it does | Cost and caveat |
| --- | --- | --- |
| Block management at an upstream firewall or access list | Removes the internet path to Winbox, SSH, the web interface and the API | Does not stop what the device already does outbound |
| Shut the upstream switch port or unplug the uplink | Cuts all traffic through the device | The networks behind it lose service; established connections drop and show in the log |
| Move your own access to a serial console or a directly attached laptop | Gives you a path the intruder does not share | Layer-2 MAC access is reachable from the same segment as any other host; use it only on a directly attached link |
| Change the device's own firewall or services | Fast | Rewrites the state you are about to read and can strand you; do it only after capture, and make it the way `routeros-config` sets out, in safe mode, with every change written down |

Avoid, until capture is finished: reboot, shutdown, power cycling, `/system reset-configuration`, netinstall, a package or RouterBOOT upgrade, removing files, scheduler entries, scripts or users, and clearing the log. If a service is being damaged right now and you must act on the device, do the smallest reversible thing and note the time and the exact command.

Whether to contain at once or watch the intruder first is a decision `compromise-evidence-preservation` owns. On a router that carries other people's traffic, containing is the default, because a redirected resolver or an open proxy harms everyone behind it for as long as it runs.

## Capture and escalate

Run the capture loop that step 4 of the skill points to, then hash, copy offline and record the clock offset.

Escalate when any of these hold:

- Legal, regulatory or customer obligations might apply, or the device belongs to someone else. Hand the custody sheet, hashing and legal-hold questions to `compromise-evidence-preservation`. Notification duties differ by jurisdiction and by contract, so involve counsel rather than deciding from this skill.
- The router is one of several affected systems, or the question is how far the intruder got. Gather the router's captured logs with the upstream firewall, flow, DNS and authentication logs, and hand them to `intrusion-timeline` to anchor the first action and bound the blast radius.
- A leaked credential for another system is involved. `secret-rotation` owns revoking and replacing a specific secret; the list below tells you which ones to hand it.
- A wider incident is in progress. `incident-response` runs it.

## Rotate every credential and key

Assume the intruder read everything the device holds, and everything that passed through it in cleartext if a sniffer, proxy or DNS redirect was active. Generate new values on a clean workstation and store them in a secrets manager, not in a ticket.

| Class | Where it lives | Rotate by |
| --- | --- | --- |
| Local users | `/user` | New unique passwords; remove accounts nobody owns; restrict `address` |
| SSH keys | `/user ssh-keys` and your clients | Remove every installed key, generate new pairs, install only the new public keys |
| API users and API-SSL clients | users with the API policy; integrations | New credentials per integration; update each integration |
| RADIUS and TACACS shared secrets | `/radius`, and the server | New shared secret on both ends |
| WireGuard | interface private key, peer preshared keys | New interface key pair and new preshared keys; give every peer the new public key and update the peer side too, since a peer still trusting the old key is a gap |
| IPsec, L2TP, OpenVPN, SSTP, PPTP | secrets, pre-shared keys, certificates and client credentials | New secrets on both ends; reissue certificates and revoke the old ones |
| PPP secrets for remote users | `/ppp secret` | New passwords, communicated out of band |
| SNMP | communities and SNMPv3 users | New community names or v3 credentials on the device and the manager |
| Wi-Fi keys | wireless or Wi-Fi security profiles | New passphrases; every client rejoins |
| TLS certificates | web, API-SSL, SSTP, OpenVPN | New key pair and certificate, not a re-export of the old key |
| ISP and tunnel credentials | PPPoE client, tunnel brokers, DDNS | New values, through the provider |
| Credentials on the device for other systems | script text, e-mail tool, backup targets, fetch users | New values on the remote systems; remove them from scripts |
| Credentials that passed through | cleartext protocols over a router with a sniffer, proxy or DNS redirect | Rotate on the services that received them |

Install new values on the device only on the rebuilt one, or on an isolated device that cannot send anything out, because a script still running on the old configuration can read them. Credentials that live elsewhere (the RADIUS server, the peers, the ISP account, the SNMP manager) can and should be rotated now, in step 3, from a clean workstation.

Check the export for anything you have not listed. This prints line numbers and the matched word only, not the rest of the line, so a value embedded in a script does not reach your screen. It uses the same secret pattern as the capture screen; read the SNMP community names and script sources by location in the captured files instead, because the names themselves are the secret:

```bash
grep -n -o -i -E 'password|passphrase|private-key|pre-?shared-key|authentication-key|encryption-key|secret|tcp-md5-key' export.rsc
```

## Clean and upgrade

Prefer a rebuild to a repair. A repair removes what you found; a rebuild removes what you did not.

1. Reinstall RouterOS on the device with the reinstall route in the recovery ladder of `routeros-config`. Do not use a binary backup or the captured export as the source of the new configuration.
2. Upgrade RouterOS and RouterBOOT to a release that your check against MikroTik's current advisories says is fixed, in the order `routeros-config` gives, and confirm the version afterwards rather than assuming it.
3. Write the configuration from a known-good source: your infrastructure repository, or an earlier export that predates the exposure and that you read line by line. Apply it with safe mode and a second path, as `routeros-config` requires.
4. Install the new credentials and keys from the rotation step, and only the services and source addresses that the role needs.
5. Record in the hardening notes what the intruder used, so the same hole stays closed.

If a rebuild is not possible yet, targeted removal is a fallback, not a cure: remove the unaccounted scheduler entries, scripts, users, keys, NAT rules, proxy settings and files that the capture identified, rotate everything, upgrade, and keep the device marked suspect with a date to rebuild. Remove only after capture, with the changes made as `routeros-config` describes. The risk is what you did not find.

Firmware tampering below the operating system is not what published incidents describe as typical, and nothing here lets you rule it out. If the device is high value and the verdict is Compromised, ask the vendor about reinstalling at the bootloader level, or replace the board.

## Re-audit

Repeat the capture on the rebuilt device and read it with the same indicator tables. Then:

- Diff the new export against the configuration you meant to apply with `diff -u`. Anything extra is a finding. The export header carries a date and version, so read past it.
- Confirm the version is the one you intended, and re-check it against advisories on the day.
- Confirm from outside that only the intended services answer, and from the device that no scheduler entry, script, user, NAT rule, proxy or tunnel exists that you did not write.
- Ship the device's logs off-device so the next investigation is not limited by a small in-memory buffer. Setting that up is a change, so follow `routeros-config`.
- Watch the upstream firewall, DNS and flow logs for the old indicators for a few weeks, and repeat the capture after the first reboot and after the first week.

## What to record

- The verdict, its confidence, and the exposure window with the version and upgrade date.
- Each finding with who accounted for it, and each left unexplained.
- What was captured, with hashes and where the copies are, and what could not be captured.
- Every action taken on the device, with the time, including the isolation steps.
- The credentials rotated, by class, with the date, and the ones not yet done.
- What was learned and which change prevents a repeat, written for the next person.
