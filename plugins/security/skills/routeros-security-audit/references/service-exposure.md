# Service exposure

Every service, protocol and listener the audit reads, with how to read its state, what good looks like, the fix and the revert. Fix and revert commands are text for the report; nothing here is run during the audit. Apply them through `routeros-config`, which owns safe mode and the second way in.

## Contents

- [Reading state: export against live](#reading-state-export-against-live)
- [The /ip service table](#the-ip-service-table)
- [Layer 2 reachability and discovery](#layer-2-reachability-and-discovery)
- [Other listeners and helpers](#other-listeners-and-helpers)
- [Users, groups and keys](#users-groups-and-keys)
- [SSH](#ssh)
- [Logging and time](#logging-and-time)
- [Certificates](#certificates)
- [Version 6 against version 7](#version-6-against-version-7)

## Reading state: export against live

In an export a menu is a path line such as `/ip service` followed by `set` or `add` lines. A compact export lists only values that differ from the default, so:

- A service line such as `set telnet disabled=yes` is confirmed.
- A service with no line is at its default for that version. The default can be enabled, and it differs between versions and between a reset device and one upgraded over years. Mark the finding inferred, or ask for a verbose export, or read the live `print`.
- Wrapped lines end in a backslash. A line-oriented Grep can match half a rule and miss the other half, so use Grep to find the section and `Read` the section whole.
- Dynamic entries (UPnP port maps, DHCP-created rules and the like), counters, active sessions and uptime are runtime state and are not in the export.

In a live `print`, a leading flag letter marks an entry: `X` is disabled and `D` is dynamic. Use `print detail` when the table form truncates a field. Confirm flag meanings with the legend the device prints under the table.

## The /ip service table

Read live with `/ip service print detail`. Version 7 default ports are listed; confirm against the device because a port can be moved, and moving one is obscurity rather than a control.

| Service | Default port | Cleartext | Good looks like | Fix | Revert |
| --- | --- | --- | --- | --- | --- |
| telnet | 23 | Yes | Disabled | `/ip service set telnet disabled=yes` | `/ip service set telnet disabled=no` |
| ftp | 21 | Yes | Disabled; use SFTP or SCP over SSH for files | `/ip service set ftp disabled=yes` | `/ip service set ftp disabled=no` |
| www | 80 | Yes | Disabled | `/ip service set www disabled=yes` | `/ip service set www disabled=no` |
| www-ssl | 443 | No | Disabled unless WebFig is needed; if enabled, a valid certificate and an address list | `/ip service set www-ssl disabled=yes` | `/ip service set www-ssl disabled=no` |
| api | 8728 | Yes | Disabled | `/ip service set api disabled=yes` | `/ip service set api disabled=no` |
| api-ssl | 8729 | No | Disabled unless an integration uses it; if enabled, a certificate and an address list | `/ip service set api-ssl disabled=yes` | `/ip service set api-ssl disabled=no` |
| ssh | 22 | No | Enabled, address list of the management prefixes | `/ip service set ssh address=192.0.2.0/24` | `/ip service set ssh address=""` |
| winbox | 8291 | Own protocol | Address list of the management prefixes | `/ip service set winbox address=192.0.2.0/24` | `/ip service set winbox address=""` |

Replace `192.0.2.0/24` with the real management prefix. It is a documentation range and will lock out every real address if applied as written. Take the prefix from the owner, and check what the connecting address looks like after any NAT between the administrator and the device, which is the usual way an address list ends up wrong by one subnet.

What to read in each entry:

- `disabled`: the `X` flag live, `disabled=yes` in the export.
- `address`: empty means any source. This list is applied in addition to the firewall, so it is a second layer that holds if a firewall rule is wrong. A service with both layers missing is the Critical case when its port is reachable.
- `certificate` on `www-ssl` and `api-ssl`: confirm the name matches a certificate that exists and has not expired (see Certificates). Where the manual lists other properties for a service in your version, such as a TLS version limit or an `available-from` property, confirm on the device before reporting them, because they were added in different releases.
- Entries you do not recognise: a version can add services. Treat an unknown enabled entry as a reason to read that version's manual page for it, not as a finding on its own.

Severity cue: a cleartext service with an empty address list is Critical when the input chain lets its port in from an untrusted interface, Medium when only the LAN reaches it, and High when a guest or customer segment can. An api-ssl or www-ssl entry with no address list follows the same reachability rule one level lower.

## Layer 2 reachability and discovery

The IP firewall never sees these, so a firewall that looks perfect says nothing about them.

| Item | Read | Good looks like | Fix | Revert |
| --- | --- | --- | --- | --- |
| MAC server | `/tool mac-server print` | `allowed-interface-list` is a management list or `none` | `/tool mac-server set allowed-interface-list=none` | `/tool mac-server set allowed-interface-list=all` |
| MAC Winbox | `/tool mac-server mac-winbox print` | The same | `/tool mac-server mac-winbox set allowed-interface-list=none` | `/tool mac-server mac-winbox set allowed-interface-list=all` |
| MAC ping | `/tool mac-server ping print` | Disabled | `/tool mac-server ping set enabled=no` | `/tool mac-server ping set enabled=yes` |
| Neighbor discovery | `/ip neighbor discovery-settings print` | `discover-interface-list` names only trusted interfaces | `/ip neighbor discovery-settings set discover-interface-list=LAN` | `/ip neighbor discovery-settings set discover-interface-list=all` |
| RoMON | `/tool romon print` | Disabled unless used | `/tool romon set enabled=no` | `/tool romon set enabled=yes` |

Notes:

- `all` in a MAC server list means every interface, including one facing a guest network or a customer. Any host on that segment can reach the login prompt without an IP address. That is Medium, and High when the segment is untrusted and the device has a weak or default credential.
- Before reporting `none` as the fix, say that MAC access is a recovery path used when IP configuration is broken, so removing it also removes that path. The risk cell should say so, and point to the lockout ladder in `routeros-config`. A management list limited to one trusted port keeps both.
- The list named in the fix must exist. Read `/interface list print` and `/interface list member print`; a bridge or a bond in a list brings all its members in with it.
- Neighbor discovery advertises the identity, the MAC address and the version to the segment. `/ip neighbor print` shows what this device hears from others and is a cheap way to see what it would leak in the other direction. A version 7 `protocol` setting in discovery settings narrows which discovery protocols run; confirm it on the device.
- On any interface that faces an untrusted network, the control is the interface list the MAC server uses; do not rely on MAC Winbox behaving a particular way there.

## Other listeners and helpers

| Item | Read | Good looks like | Fix | Revert |
| --- | --- | --- | --- | --- |
| Web proxy | `/ip proxy print` | `enabled=no` | `/ip proxy set enabled=no` | `/ip proxy set enabled=yes` |
| SOCKS | `/ip socks print` | `enabled=no` | `/ip socks set enabled=no` | `/ip socks set enabled=yes` |
| UPnP | `/ip upnp print` | `enabled=no` | `/ip upnp set enabled=no` | `/ip upnp set enabled=yes` |
| Cloud | `/ip cloud print` | Disabled unless used | `/ip cloud set ddns-enabled=no update-time=no` (confirm on the device) | `/ip cloud set ddns-enabled=yes` |
| Bandwidth test server | `/tool bandwidth-server print` | `enabled=no` | `/tool bandwidth-server set enabled=no` | `/tool bandwidth-server set enabled=yes` |
| Remote DNS | `/ip dns print` | `allow-remote-requests=no` unless LAN clients use the router | `/ip dns set allow-remote-requests=no` | `/ip dns set allow-remote-requests=yes` |
| SNMP | `/snmp print`, `/snmp community print` | Disabled, or version 3 with authentication and privacy, address-restricted, no write access | `/snmp set enabled=no` | `/snmp set enabled=yes` |
| SMB | `/ip smb print` | `enabled=no` unless needed. Confirm on the device | `/ip smb set enabled=no` | `/ip smb set enabled=yes` |
| ALG helpers | `/ip firewall service-port print` | Unused helpers disabled | `/ip firewall service-port set sip disabled=yes` | `/ip firewall service-port set sip disabled=no` |
| Traffic flow export | `/ip traffic-flow print`, `/ip traffic-flow target print` | Disabled, or the target is a known collector | Disable via `/ip traffic-flow set enabled=no` | `/ip traffic-flow set enabled=yes` |

Notes per item:

- UPnP: dynamic NAT rules created by it show in `/ip firewall nat print` flagged dynamic and are absent from an export. Disabling it breaks applications that open their own ports, which is the point and also the risk.
- Cloud: the right value depends on the documentation version and on whether the Back To Home feature is in use. The `no` form is older. Confirm what the device accepts with `/ip cloud print` and its menu help before putting a value in the report, and mark it confirm on the device. `update-time=no` stops the cloud service from setting the clock, which makes the NTP client in the Logging section the only time source.
- Remote DNS: a device that answers DNS for anyone is an open resolver, which gets abused for amplification. The default differs between documentation versions, so read the live value. If LAN clients need the router as their resolver, leave it on and confirm the input chain drops port 53 from untrusted interfaces; that is a firewall finding, not a service finding.
- SNMP: the example community name `public` open to all sources is the common finding. Read community properties such as `addresses`, `read-access`, `write-access` and the security setting from `/snmp community print detail`; the property names differ across versions, so confirm on the device. Never quote a community string.
- SMB: older builds expose a file share. Confirm the menu exists on this version before reporting.
- ALG helpers: low severity; disabling one breaks the protocol it assists when NAT is in the path. Report only helpers the device has no use for.
- Traffic flow: a target that points at an address nobody can name is an indicator for `routeros-compromise-check`, not a hygiene finding.
- Packet sniffer or streaming targets (`/tool sniffer print`) left running, scheduler entries and scripts are compromise indicators. Record them and hand off; do not fix them from here.

## Users, groups and keys

Read `/user print detail`, `/user group print detail`, `/user active print`, `/user ssh-keys print`, `/user aaa print` and, where the version has it, `/user settings print`.

| Check | Evidence | Why | Severity cue |
| --- | --- | --- | --- |
| Default `admin` still enabled | A `/user` line with `name=admin` | The name is half the credential; attackers do not have to guess it | Medium; High when also reachable from an untrusted network |
| Accounts in the `full` group that are not people | `group=full` on a service or integration account | An integration should hold a group with only what it uses | Medium |
| No `address` restriction on an account | `/user print detail` shows an empty address | The account can log in from anywhere the service allows | Medium; High on a WAN-reachable service |
| Broad group policies | A custom group carrying `write`, `policy`, `sensitive`, `ftp`, `sniff` or `password` that its role does not need | `policy` allows changing other users, `sensitive` reads secrets, `ftp` reads and writes files | Medium |
| Unowned SSH keys | `/user ssh-keys print` lists a key for a person who has left | A key is standing access | High |
| Only one administrator | One account in `full` | Every change then risks the only way in | Low, and it raises the risk rating of every fix |
| Minimum password length | `/user settings print`, if present on the version | Confirm on the device; the property was added in version 7 | Low |
| External authentication | `/user aaa print` shows RADIUS in use | Check that the RADIUS server address and the shared secret handling are intended; never quote the secret | Info |

An export cannot show whether a password is blank or weak, and a live audit does not test logins. Ask the owner. Group names and policy flags are not secrets and can be quoted.

Fix text for an account is written as a step list rather than one command, because setting a password on a command line leaves it in history and in the export. For an account that must go: first prove a replacement administrator by logging in with it, then `/user disable admin`. Revert is `/user enable admin`. Set the replacement's password in WinBox, or with the `/password` command, which prompts rather than taking the value as an argument. Rotating an exposed credential is `secret-rotation`.

## SSH

Read `/ip ssh print` and `/user ssh-keys print`.

| Check | Read | Good looks like | Fix | Revert |
| --- | --- | --- | --- | --- |
| Strong crypto | `strong-crypto` | `yes` | `/ip ssh set strong-crypto=yes` | `/ip ssh set strong-crypto=no` |
| Host key type | `host-key-type` | An Ed25519 key where the running version offers it; confirm on the device | Regenerate the host key, a planned change | Restore from the export |
| Password login alongside keys | `always-allow-password-login` or similar. Confirm on the device | Keys for administrators, and the property off | Confirm the property name on the device | Same |
| Forwarding | `forwarding-enabled` | Off unless the device is a jump host. Value set differs by version; confirm on the device | `/ip ssh set forwarding-enabled=no` (confirm on the device) | Previous value from the export |

`strong-crypto=yes` removes weaker ciphers and MACs, and older clients such as small embedded SSH implementations fail the key exchange. The risk cell says to test from the oldest client in use, with the second session open. Importing a key (`/user ssh-keys import`) and the PEM format requirement for private keys are details to confirm on the device and are not part of an audit.

SSH reachable from the internet is the single finding that most often decides the severity of the whole report. Combine this section with step 3 and step 7.

## Logging and time

Read `/system logging print`, `/system logging action print`, `/system ntp client print`, `/system ntp server print` and `/system clock print`.

| Check | Good looks like | Fix | Revert |
| --- | --- | --- | --- |
| Remote log target | An action with `target=remote` pointing at a syslog host the owner runs, attached to the topics that matter | `/system logging action add name=syslog target=remote remote=192.0.2.50` then one rule per topic, `/system logging add action=syslog topics=critical`, and the same for `error`, `warning` and `info` (confirm the exact syntax on the device). A rule matches only entries that carry all of its topics, so a single rule listing several of them selects almost nothing. Test receipt on the collector by provoking a known entry, such as a failed login | `/system logging remove` the added rules, then the action |
| Local only | Memory logging only is a finding: a reboot or a compromise leaves nothing | As above | As above |
| NTP client | Enabled, two or more servers, a sane clock | Version 7: `/system ntp client set enabled=yes servers=0.pool.ntp.org,1.pool.ntp.org`. Version 6 takes `primary-ntp` and `secondary-ntp` instead. Confirm on the device | `/system ntp client set enabled=no` |
| NTP server | Disabled, or reachable only from the LAN | `/system ntp server set enabled=no` (confirm on the device) | `/system ntp server set enabled=yes` |

Replace `192.0.2.50` with the owner's syslog host. Logs sent in the clear carry rule and account names, so say where they travel. A wrong clock breaks log correlation and certificate validity, and the cloud time source in the previous section can be the thing setting it. Alerting on the logs is an observability concern outside this audit.

## Certificates

Read `/certificate print detail` and the `certificate` field of `www-ssl` and `api-ssl`.

- A service bound to a certificate that does not exist, or has expired (`invalid-after` in the past), fails or is replaced by something less safe. Severity Medium; High when a user bypasses the warning by habit.
- A private key present for a certificate authority on an internet-facing router is a concentration of risk. Info or Medium; ask whether it is needed there.
- Key size and signature algorithm below current norms are Low. Check the current norm rather than citing a number from here.
- Re-read the `certificate` field of each service after every renewal; confirm on the device that it points at the new certificate.
- Self-signed certificates with a trusted import on the administrator's workstation are fine; an unmanaged self-signed certificate the user must click through trains users to ignore warnings.

Estate-wide certificate automation is the concern of `certificate-automation`.

## Version 6 against version 7

Version 6 is the older major version. A procedure written for one major version may not match the other, so confirm each command on the device with tab completion or `?`.

| Area | Version 6 | Version 7 |
| --- | --- | --- |
| Export secrets | Use `/export hide-sensitive`; plain `/export` may print them | Hidden by default, plain `/export`; confirm on the device |
| Export form | Compact on later builds; confirm the flags on the device | Compact by default; `verbose` prints defaults |
| Neighbor discovery | Per-interface discover setting on older builds; later builds have `discovery-settings` | `/ip neighbor discovery-settings` with an interface list |
| NTP client | `primary-ntp`, `secondary-ntp` | `servers` |
| IPv6 | A separate package that must be installed | Part of the main package |
| WireGuard | Not native | Native interface (see `routeros-vpn-review`) |
| Firewall defaults | `established,related` in the default chain | `established,related,untracked` |

Where a row says confirm, the table comes from documented behaviour and was not tested against a device in preparing this skill.
