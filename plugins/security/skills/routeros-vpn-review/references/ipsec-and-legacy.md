# IPsec, L2TP, PPTP, SSTP and OpenVPN on RouterOS

How to read the non-WireGuard VPN stacks on a MikroTik router. Fix and revert lines are text for the report. Nothing here is run during the review; apply changes through `routeros-config`, which owns safe mode and the second way in. Where a menu, field or value could not be confirmed it says so: confirm on the device. Algorithm names below are the ones to look for, not a list of what your build offers.

## Contents

- [Reading order for IPsec](#reading-order-for-ipsec)
- [Profiles and proposals](#profiles-and-proposals)
- [Peers, identities and PSK handling](#peers-identities-and-psk-handling)
- [Policies and mode-config](#policies-and-mode-config)
- [Lifetimes and dead peer detection](#lifetimes-and-dead-peer-detection)
- [NAT, fasttrack and IPsec](#nat-fasttrack-and-ipsec)
- [L2TP](#l2tp)
- [PPTP](#pptp)
- [SSTP](#sstp)
- [OpenVPN](#openvpn)
- [PPP secrets and profiles](#ppp-secrets-and-profiles)
- [Protocols and ports for the firewall rules](#protocols-and-ports-for-the-firewall-rules)
- [Version 6 against version 7](#version-6-against-version-7)
- [Findings table](#findings-table)

## Reading order for IPsec

IPsec on RouterOS is spread over several menus that reference each other by name. Read them in this order so each setting is judged in context. Live, from the owner:

```text
/ip ipsec profile print detail
/ip ipsec proposal print detail
/ip ipsec peer print detail proplist=name,address,port,profile,exchange-mode,passive,disabled
/ip ipsec identity print detail proplist=peer,auth-method,my-id,remote-id,match-by,generate-policy,policy-template-group,mode-config
/ip ipsec policy print detail
/ip ipsec mode-config print detail
/ip ipsec active-peers print
```

The `proplist=` forms on the peer and identity leave out the secret, which an unqualified `print detail` shows. On a device with the older layout described under version 6 against version 7, the peer also carries the secret and phase 1 fields, so read it from the export instead; confirm on the device that each field name exists on the build, and fall back to the export if one is rejected. A plain `print detail` is never run on a menu that holds a secret.

Do not ask for the installed security associations with sensitive values shown. Session keys are secrets, and the review does not need them. Dynamic entries, such as those created by an L2TP server with IPsec enabled, are flagged `D` live and are absent from an export, so an export alone understates the configuration. Say so when L2TP with IPsec is in use.

The profile governs phase 1 (the IKE exchange), the proposal governs phase 2 (the traffic keys), the peer says who to talk to and which profile to use, the identity says how the peer proves itself, and the policy says which traffic is encrypted.

## Profiles and proposals

For each profile, record the hash algorithm, encryption algorithm, DH group, lifetime and NAT traversal setting. For each proposal, record the authentication algorithms, encryption algorithms, PFS group and lifetime. In an export, a profile or proposal with no line for a field is at the default for that version, and the shipped default profile and proposal differ between builds, so read the defaults live and do not assume them.

| Setting | Finding when | Better |
| --- | --- | --- |
| Encryption | `des` or `3des`, or `null` for a proposal | An AES mode at 128 bits or more; confirm on the device which AES modes your build offers, including GCM |
| Authentication or hash | `md5`; `sha1` is a legacy flag to review rather than a break, because HMAC use is not the same as signature use | `sha256` or stronger |
| DH group | `modp768` or `modp1024`; `modp1536` is also below current guidance | `modp2048` or larger, or an elliptic-curve group where the build offers one: confirm on the device |
| PFS group | Empty when the owner expects forward secrecy | A group at least as strong as the profile's |
| Proposal check | `proposal-check=claim` or similar permissive value on a server that accepts road warriors, where the owner expects strict | Confirm on the device the values and what each means for your build |
| Several algorithms in one proposal | A strong algorithm listed beside a broken one | List only what the design needs, because a peer can negotiate the weakest one on offer |

The last row is the one that is missed. A proposal that lists `aes-256` and `3des` is a `3des` proposal as far as an old or hostile peer is concerned. Read the list, not the first entry.

Fix text for a weak proposal, assuming a proposal named `<proposal>` and that every peer using it supports the stronger algorithm: `/ip ipsec proposal set [find name="<proposal>"] enc-algorithms=aes-256-cbc auth-algorithms=sha256`. Revert by setting the previous algorithm lists back. Confirm the field names on the device, because they differ between version 6 and version 7, and test with each peer in a window, because a peer that cannot negotiate the new set loses the tunnel.

## Peers, identities and PSK handling

- **Exchange mode.** Read the peer's `exchange-mode`. IKEv2 is the review standard. `aggressive` mode is a finding, because it exposes the identity and a hash of the pre-shared key to anyone who sends one packet, which allows offline guessing. IKEv1 main mode is legacy: acceptable only where a peer cannot do IKEv2, with a note.
- **Authentication method.** In the identity, `auth-method` of pre-shared key, pre-shared key with XAuth, or a certificate or digital signature. Certificates are the review standard for a road-warrior server and for any peer set larger than a handful. The names of the methods differ between versions: confirm on the device.
- **PSK strength.** The value is not read. Ask: was it generated rather than chosen; how long is it; is it unique per peer or shared by a group; when did it last change; has it ever appeared in a ticket or chat. A group PSK used by many road warriors is one leak away from compromise of all of them, and an XAuth user password behind it is only as strong as the weakest user. Record the owner's answers as the evidence.
- **Passive and address.** A peer with `passive=yes` and an address of `0.0.0.0/0` is a road-warrior responder open to any source. It is correct for that design and needs the input chain to admit UDP 500 and 4500 from the internet, so the version finding in step 1 of the skill matters here. For a site-to-site pair with fixed addresses, a fixed `address` and a source restriction in the firewall are the standard.
- **Identity match.** `match-by`, `my-id` and `remote-id` decide which identity a peer must present. A server that accepts any remote identity under a shared PSK is weaker than one that pins it, so note a missing pin.
- **Generate policy.** An identity with `generate-policy` set creates a policy for whatever the peer asks for within the template. Read the matching policy template. A template with a `0.0.0.0/0` destination, on a server using a shared PSK, lets any authenticated peer ask for broad reach.

## Policies and mode-config

- **Policies.** For each policy record `src-address`, `dst-address`, `action`, `level`, `tunnel` and the peer. Policies decide which traffic is protected. A site-to-site policy should name the two subnets and nothing broader. A policy with `action=none` or `level` set to a permissive value for traffic that should be encrypted is a finding. Policies are matched in order, so a broad policy above a narrow one overrides it.
- **Template policies.** A policy marked as a template belongs to an identity's policy group. Read the group name on both sides and make sure each template is used by the identity the owner expects.
- **Mode-config.** For a road-warrior server, read the mode-config the identity references: the address pool the clients draw from, `split-include`, DNS settings and `responder`. The pool is the VPN subnet, which is what step 5 of the skill follows. `split-include` lists the networks pushed to clients, which is the reach the design grants: a client sent `0.0.0.0/0` sends all traffic through the router, and one sent an internal subnet gets a route to it. A pool that overlaps a LAN prefix is a finding, because it breaks routing and can shadow a real host.
- **Reach.** IPsec policies and clients have no tunnel interface to match in the firewall. Reach is controlled through the `ipsec-policy` match on filter rules, such as `ipsec-policy=in,ipsec` for traffic that arrived decapsulated, and through the address list of the pool. Read how the forward and input rules identify VPN clients, because a rule written for the LAN subnet may or may not match a client in the pool.

## Lifetimes and dead peer detection

- Read the profile lifetime (phase 1) and the proposal lifetime (phase 2). The defaults differ between builds and the values are the owner's policy, so the review compares them with the owner's standard rather than with a number from here. Very long or effectively unlimited lifetimes increase how much traffic one key protects and how long a stolen key is useful; very short ones cause rekey storms on a busy hub.
- Read dead peer detection on the profile or peer. Without it a stale security association can linger after a peer disappears, and a hub can fill with them. This is a reliability finding with a security edge when the stale association still routes traffic.
- A very large number of active peers that the owner cannot account for is read from `/ip ipsec active-peers print`, and goes to the inventory in the skill's step 2.

## NAT, fasttrack and IPsec

These interplay failures change what is protected, so the review notes them.

- **Source NAT.** A masquerade rule above the IPsec traffic rewrites the source address before the policy match, so the traffic no longer matches the policy and either leaves in the clear or is dropped. The usual correct form is an accept in the srcnat chain, matching `ipsec-policy=out,ipsec`, ahead of the masquerade. Read the NAT table in order. A site-to-site tunnel that "works" with a masquerade above it deserves a question about whether it is working because the traffic is being sent unencrypted.
- **Fasttrack.** Fasttracked connections skip parts of the packet path, and a fasttrack rule that covers traffic meant for an IPsec policy can bypass it. Whether this bites on your build and how to exclude IPsec traffic from fasttrack: confirm on the device and against MikroTik's current documentation. Record the fasttrack rule and what it matches as a finding to test, not as proven.
- **NAT traversal.** Peers behind NAT use UDP 4500. Read the profile's NAT traversal setting, and make sure the firewall admits UDP 4500 as well as UDP 500.

## L2TP

L2TP carries PPP. By itself it is not encrypted, so the review of L2TP is mostly a review of the IPsec that protects it and of the PPP authentication.

- Read `/interface l2tp-server server print proplist=enabled,use-ipsec,default-profile,authentication` (confirm the field names on the device; a plain print also shows the IPsec secret): `enabled`, `use-ipsec`, `default-profile`, `authentication` and whether an IPsec secret is set (the field name in the export, never the value). `use-ipsec` of `no` means the tunnel carries PPP in the clear: finding, High or Critical when it is reachable from the internet. `yes` accepts IPsec when offered, and clients can still connect without it; `required` is the review standard. Confirm the accepted values on the device.
- The IPsec secret on an L2TP server is a single group value shared by all clients. Treat it as a group PSK: it is one leak away from every client, and the review asks the same questions as under PSK handling above.
- With IPsec enabled on the server, RouterOS creates dynamic peer, identity and policy entries. Read which profile and proposal those dynamic entries use: confirm on the device. If they use the shipped defaults, the weak-algorithm review applies to the defaults, and a change to the defaults changes every L2TP client.
- Read the PPP `authentication` list. `pap` sends the password in the clear inside the tunnel, `chap` and `mschap1` are weak, and `mschap2` is the strongest of the PPP methods yet is itself weak against an attacker who captures the exchange and still rests on a user password. That is why the tunnel's own protection must carry the weight. Disable the methods the clients do not need.
- A bare UDP 1701 accept from the internet, without the `ipsec-policy=in,ipsec` match, admits unencrypted L2TP. Step 4 of the skill reads for it.
- Unused L2TP client interfaces under `/interface l2tp-client` are tunnels to somewhere. Each needs an owner.

Fix text to retire an unused server: `/interface l2tp-server server set enabled=no`. Revert: `/interface l2tp-server server set enabled=yes`. Fix text to require IPsec: `/interface l2tp-server server set use-ipsec=required`. Revert by setting the previous value. A client that does not do IPsec loses its tunnel, so test with each client type in a window.

## PPTP

PPTP is retire-by-default. Its authentication and encryption are weak, and the replacements, WireGuard, L2TP with IPsec, SSTP and OpenVPN, are available on the same router.

- Read `/interface pptp-server server print`. If `enabled=yes`, it is a finding: Critical when TCP 1723 and GRE are reachable from the internet and users have guessable passwords, High otherwise. Read which PPP authentication methods the server accepts and whether the weaker ones are on: confirm on the device.
- Read the firewall for TCP 1723 and protocol `gre`. With the server disabled, a leftover accept is a stale rule to remove.
- Find which PPP secrets can use it. A secret with `service=any` or `service=pptp` is usable. The owner names the clients that still need it and a date to move them.
- Look for PPTP client interfaces under `/interface pptp-client`. A tunnel to a provider or a branch that still uses PPTP is a risk the owner needs to hear about, even though the router is the client.

Fix text: `/interface pptp-server server set enabled=no`. Revert: `/interface pptp-server server set enabled=yes`. Disable at the end of a notice period, after the clients have moved, because there is no way to keep a legacy client working and also close the protocol.

## SSTP

SSTP runs PPP over TLS, by default on TCP 443.

- Read `/interface sstp-server server print`: `enabled`, `port`, `certificate`, `verify-client-certificate`, `tls-version`, `authentication`, `default-profile` and `pfs`. Confirm the field names and values on the device.
- **Certificate.** A server with no certificate set may fall back to something weaker or fail. Read `/certificate print detail` for the one it references: expiry, key size and signature algorithm. A certificate that has expired, or is a self-signed certificate that clients are told to trust without checking, is a finding. Renewal belongs to `certificate-automation`.
- **Client certificate verification.** With `verify-client-certificate` off, the only credential is the PPP user, which is a password. Turning it on adds a certificate per client, which is the stronger design when the client count allows.
- **TLS version.** Look for a setting that allows old TLS versions. The value set that is allowed depends on the build, and whether TLS 1.3 is supported: confirm on the device.
- **Authentication.** The same PPP method review as L2TP applies.
- **Port.** SSTP on TCP 443 shares the port with WebFig when `www-ssl` is enabled, so check which service answers and whether the HTTPS service is also meant to be public. Exposure of WebFig itself goes to `routeros-security-audit`.

## OpenVPN

- Read `/interface ovpn-server server print`: `enabled`, `port`, `mode`, `protocol`, `certificate`, `require-client-certificate`, `auth`, `cipher` and the default profile. Confirm the field names and values on the device.
- **Version 6 against version 7.** Version 6 supports OpenVPN over TCP only and a limited set of ciphers. Version 7 added UDP and further ciphers. A version 7 server on a version 6 design may have fields the export does not show, and a version 6 device cannot do what a version 7 guide describes: confirm which on the device.
- **Client certificate.** `require-client-certificate` off means the PPP user and password are the only credential. On is the review standard.
- **Cipher and digest.** Look for CBC ciphers and SHA1 digests where the build offers something stronger, and for a `cipher` list that includes `blowfish128` or a null option. Confirm the offered values on the device.
- **Certificate.** Same review as SSTP: expiry, key size, signature algorithm and who holds the CA. A CA key stored on the router is a finding for the owner to weigh, because it can mint client certificates for anyone.
- **Revocation.** Ask how a lost client certificate is revoked. RouterOS can hold a certificate revocation list, and whether yours is in use: confirm on the device.

## PPP secrets and profiles

PPP secrets are the user accounts for L2TP, PPTP, SSTP and OpenVPN.

- Read `/ppp secret` in the export. Record the name, `service`, `profile`, any `caller-id` or address restriction, and the remote address given. Never record the password.
- A secret with `service=any` is valid on every PPP server the router runs. Restrict it to the one service the user needs, so retiring PPTP does not leave a path, and enabling it later does not silently grant one.
- Read the profile used. `local-address` and `remote-address` define the VPN subnet. `use-encryption` of `no` or `default` on a legacy server weakens PPTP further. An `address-list` on the profile adds connected clients to a firewall address list, which is how rules can name them: read the rules that match it. A profile that bridges clients into the LAN bridge puts them on the LAN at layer 2, and the firewall does not see them as VPN traffic at all, which is a High finding for reach.
- Read `only-one`. A shared account used by several people at once is an accountability finding.
- Identities that outlived their owners are the same stale-access problem as WireGuard peers. Compare the user list with an external list: the owner can use `access-review` for the comparison against people and roles.

## Protocols and ports for the firewall rules

Defaults are listed; a port can be moved, and moving one is obscurity rather than a control. Confirm the actual ports on the device.

| Stack | What the input chain must admit | Review note |
| --- | --- | --- |
| WireGuard | UDP, the interface's `listen-port` | Source-restrict when peers have fixed addresses |
| IPsec and IKE | UDP 500, UDP 4500 for NAT traversal, protocol `ipsec-esp`, and `ipsec-ah` only if used | An accept that matches any protocol from the WAN, with no port or protocol, is a finding |
| L2TP over IPsec | The IPsec rows above, then UDP 1701 only from decapsulated traffic with `ipsec-policy=in,ipsec` | An accept for UDP 1701 with no policy match admits cleartext L2TP |
| PPTP | TCP 1723 and protocol `gre` | Should be absent once PPTP is retired |
| SSTP | TCP, the server `port` (default 443) | Shares the port with the HTTPS service if that is enabled |
| OpenVPN | The server `port` and `protocol` (default 1194) | Version 6 is TCP only |

Also check, in the forward chain, that decapsulated traffic is subject to rules. A forward accept that matches `ipsec-policy=in,ipsec` with nothing else is an accept-all for every IPsec client.

## Version 6 against version 7

- IPsec was restructured partway through version 6. Older version 6 builds kept the phase 1 algorithms, DH group, lifetime and secret on the `/ip ipsec peer` entry itself. Later version 6 builds and version 7 split them into `/ip ipsec profile` and `/ip ipsec identity`, and the peer references a profile. The release where the split happened is not stated here: confirm on the device. Identify the layout from the sections present in the export, a `/ip ipsec profile` and `/ip ipsec identity` section meaning the split layout, not from the major version, and read each export with the menu names of the layout it actually has.
- Version 6 has no native WireGuard.
- OpenVPN: UDP and additional ciphers are version 7 features. Confirm on the device.
- Defaults for the shipped profile, proposal and server settings differ by version and by whether the device was reset or upgraded over time, so a default read from a compact export is inferred.
- A device upgraded across the major boundary may carry converted entries whose names and defaults do not match a clean version 7 device. Read the converted entries rather than assuming they are fresh.

## Findings table

| Finding | Evidence to quote | Default severity | Fix text, not run | Revert |
| --- | --- | --- | --- | --- |
| PPTP server enabled | `/interface pptp-server server` line | Critical when reachable from the internet, High otherwise | `/interface pptp-server server set enabled=no` | `/interface pptp-server server set enabled=yes` |
| L2TP with `use-ipsec=no` reachable from the internet | server line, input accept for UDP 1701 | Critical | Set `use-ipsec=required`, or disable the server | Set the previous value |
| Accept for UDP 1701 with no `ipsec-policy` match | filter rule line | High | Add `ipsec-policy=in,ipsec` to the accept | Remove the added match |
| Aggressive mode on an IPsec peer | peer `exchange-mode` line | High | Move the peer to IKEv2 | Set the previous value |
| `3des`, `des`, `md5` or `modp1024` or smaller in a profile or proposal | profile or proposal line | High | Remove the weak entries, after each peer is tested | Restore the previous list |
| Group PSK shared by many clients | owner statement, identity line (secret `<redacted>`) | High | Move to certificates, or a per-peer PSK | Restore the previous value through the recorded change |
| PPP profile bridges clients into the LAN | profile `bridge=` line | High | Use a routed pool and a narrow rule set | Restore the previous profile value |
| `split-include` or policy broader than the design | mode-config or policy line | Medium | Narrow to the networks the client needs | Set the previous value |
| Masquerade above the IPsec policy match | NAT table order | Medium | Add an srcnat accept for `ipsec-policy=out,ipsec` above the masquerade | Remove the added rule |
| SSTP or OpenVPN without client certificate verification | server line | Medium | Turn on certificate requirement and issue client certificates | Set the previous value |
| Server certificate expired or weak | `/certificate print detail` output | Medium | Hand to `certificate-automation` | Not applicable |
| PPP secret with `service=any` | secret line, password `<redacted>` | Medium | Set `service` to the one protocol in use | Set `service=any` |
| Very long or unlimited lifetime | profile or proposal line | Low to Medium | Set to the owner's standard | Set the previous value |
| Configured but disabled legacy server | server line | Low | Remove the unused configuration | Re-add from the export |

Every change in this table is a management-path change when a tunnel is how the administrator connects. Send the finding to `routeros-config` with that noted, and verify with a connection opened after the change, over the tunnel, from an address the administrator will actually use.
