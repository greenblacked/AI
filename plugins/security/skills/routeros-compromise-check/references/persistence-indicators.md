# Persistence indicators on RouterOS

## Contents

- [How to read an indicator](#how-to-read-an-indicator)
- [The capture loop](#the-capture-loop)
- [Scheduler and scripts](#scheduler-and-scripts)
- [Other places a script can run](#other-places-a-script-can-run)
- [Users, keys and remote authentication](#users-keys-and-remote-authentication)
- [Firewall, NAT and mangle](#firewall-nat-and-mangle)
- [Proxy, SOCKS and UPnP](#proxy-socks-and-upnp)
- [DNS and DHCP](#dns-and-dhcp)
- [Services and layer-2 access](#services-and-layer-2-access)
- [Tools, containers and files](#tools-containers-and-files)
- [Tunnels, routes and certificates](#tunnels-routes-and-certificates)
- [Logs, history and sessions](#logs-history-and-sessions)
- [Weak signals](#weak-signals)

## How to read an indicator

Published write-ups of attacks on MikroTik devices describe attackers using the device's own features rather than dropping binaries: a scheduler entry that fetches and runs content, a new administrator, a NAT rule, a proxy or SOCKS service, a changed DNS setting. Treat those write-ups as patterns to look for, and read current ones for the version you are dealing with; this file is not an indicator-of-compromise list and holds no addresses or names to match.

Every row below has the same three questions.

1. Does it exist, and does anyone own it? An entry with a named owner and a change record is accounted for. An entry with no owner is unaccounted for, whatever it does.
2. What does it do? Read the source, the target and the policy, not the name. Names are chosen to blend in.
3. When did it appear? Compare the creation time, first run or first login with the exposure window from the version check and with your change records. Something that predates the window needs a different explanation than something that follows it.

No single row proves compromise. Community scripts, monitoring tools and a colleague's quick fix produce most of the same shapes. Weight a finding by how unusual the function is, whether an owner can account for it, and whether other findings agree with it.

The device's output is the intruder's view too. A modified device can omit entries, so corroborate with upstream firewall logs, flow records and DNS logs where you have them.

## The capture loop

Save as a script on your workstation, not on the device. By default it opens one SSH connection and reuses it for every command through OpenSSH connection sharing, which is meant to keep the number of logins in the device log down to one. That has not been tested against a RouterOS SSH server: confirm on the device that it accepts shared sessions and see how it logs them. If the script reports that the shared connection is gone or refused, re-run with `--no-mux`, which opens a separate connection per command (`ControlMaster=no`, one login each) and accepts the extra log entries. The script writes one file per command, records which commands failed, and hashes the result. It takes the output directory as a required argument and refuses to run inside a git work tree, because the directory holds secret-bearing files. Run it as `bash capture.sh admin@192.0.2.1 /path/outside/any/repo/evidence-01`, replacing the account, the address and the directory with your own. Review the command list first; each line is read-only.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail

usage() {
  cat <<'EOF'
usage: capture.sh [--no-mux] USER@ROUTER OUTDIR
Runs read-only print and export commands over one shared SSH connection (or
one connection per command with --no-mux) and writes each output to OUTDIR,
which must not exist yet and must not be inside a git work tree, with a
SHA-256 manifest. Nothing is written on the router.
EOF
}

mux=1
if [[ ${1:-} == --no-mux ]]; then
  mux=0
  shift
fi

if [[ $# -ne 2 || $1 == -h || $1 == --help ]]; then
  usage
  exit 2
fi

target="$1"
dir="$2"

# A leading dash would be read by ssh as an option (-oProxyCommand runs a local command).
if ! [[ $target =~ ^[A-Za-z0-9_][A-Za-z0-9._-]*@[A-Za-z0-9][A-Za-z0-9.:_-]*$ ]]; then
  echo "target must look like user@host, with no spaces or leading dash" >&2
  usage
  exit 2
fi

parent="$(dirname -- "$dir")"
if [[ ! -d $parent ]]; then
  echo "parent directory of $dir does not exist" >&2
  exit 2
fi
if [[ -e $dir ]]; then
  echo "$dir already exists; pick a new directory so nothing is overwritten" >&2
  exit 2
fi
if command -v git >/dev/null 2>&1 && git -C "$parent" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "$dir is inside a git work tree; the captures hold secrets, pick a directory outside it and outside any synced folder" >&2
  exit 2
fi

umask 077
mkdir -m 700 -- "$dir"
ctl="$(mktemp -d /tmp/rosctl.XXXXXX)"

# No forwarding of any kind: the device is assumed hostile. A changed host key is a finding;
# do not clear it with ssh-keygen -R to get past the warning.
ssh_opts=(-o ForwardAgent=no -o ForwardX11=no -o ClearAllForwardings=yes
  -o StrictHostKeyChecking=ask -o ServerAliveInterval=15)

cleanup() {
  if [[ $mux -eq 1 ]]; then
    ssh -O exit -o "ControlPath=${ctl}/c" -- "$target" >/dev/null 2>&1 || true
  fi
  rm -rf "$ctl"
}
trap cleanup EXIT

if [[ $mux -eq 1 ]]; then
  # Open the one login first and stop if it fails, so a wrong key or password
  # cannot turn into dozens of failed logins in the device log.
  if ! ssh "${ssh_opts[@]}" -o ControlMaster=yes -o "ControlPath=${ctl}/c" -o ControlPersist=10m -N -f -- "$target"; then
    echo "cannot connect; nothing captured" >&2
    exit 1
  fi
  run_opts=("${ssh_opts[@]}" -o ControlMaster=no -o "ControlPath=${ctl}/c")
else
  run_opts=("${ssh_opts[@]}" -o ControlMaster=no -o ControlPath=none)
fi

last_ok=0
first=1

capture() {
  local name="$1" cmd="$2"
  if [[ $mux -eq 1 ]] && ! ssh -O check -o "ControlPath=${ctl}/c" -- "$target" >/dev/null 2>&1; then
    echo "shared connection is gone; stopping so no new login is opened. Re-run with --no-mux if the device refuses shared sessions." >&2
    exit 1
  fi
  if ssh "${run_opts[@]}" -- "$target" "$cmd" >"${dir}/${name}.txt" 2>"${dir}/${name}.err"; then
    printf 'ok      %s\n' "$name"
    last_ok=1
  else
    printf 'FAILED  %s (see %s.err; the command may not exist on this version)\n' "$name" "$name" >&2
    last_ok=0
    if [[ $first -eq 1 ]]; then
      echo "first command failed; stopping before more logins are attempted" >&2
      exit 1
    fi
  fi
  first=0
}

date -u +%Y-%m-%dT%H:%M:%SZ >"${dir}/workstation-start-utc.txt"

# Volatile state first: it changes while you work.
capture active-users    '/user active print detail without-paging'
capture connections     '/ip firewall connection print without-paging'
capture log             '/log print without-paging'
capture history         '/system history print without-paging'
capture script-jobs     '/system script job print detail without-paging'
capture script-env      '/system script environment print without-paging'
capture clock           '/system clock print'

# Identity and version.
capture resource        '/system resource print'
capture routerboard     '/system routerboard print'
capture identity        '/system identity print'
capture packages        '/system package print'

# Configuration, streamed to the workstation. Version 7 hides secrets in a plain /export
# by default and version 6 needs hide-sensitive; confirm both on the device. Anything not
# recognised as version 7 gets hide-sensitive, with plain /export as the fallback.
if grep -q -E '^[[:space:]]*version:[[:space:]]*7\.' "${dir}/resource.txt"; then
  capture export '/export'
  echo '/export' >"${dir}/export-form.txt"
else
  capture export '/export hide-sensitive'
  if [[ $last_ok -eq 1 ]]; then
    echo '/export hide-sensitive' >"${dir}/export-form.txt"
  else
    capture export '/export'
    echo '/export (hide-sensitive was rejected; check the file for secrets)' >"${dir}/export-form.txt"
  fi
fi

# State and times that the export does not carry.
capture scheduler       '/system scheduler print detail without-paging'
capture scripts         '/system script print detail without-paging'
capture users           '/user print detail without-paging'
capture user-groups     '/user group print detail without-paging'
capture user-ssh-keys   '/user ssh-keys print detail without-paging'
capture user-aaa        '/user aaa print'
capture radius          '/radius print detail without-paging'
capture fw-filter       '/ip firewall filter print detail without-paging'
capture fw-nat          '/ip firewall nat print detail without-paging'
capture fw-mangle       '/ip firewall mangle print detail without-paging'
capture fw-raw          '/ip firewall raw print detail without-paging'
capture fw-addr-lists   '/ip firewall address-list print without-paging'
capture fw6-filter      '/ipv6 firewall filter print detail without-paging'
capture socks           '/ip socks print'
capture proxy           '/ip proxy print'
capture upnp            '/ip upnp print'
capture dns             '/ip dns print'
capture dns-static      '/ip dns static print detail without-paging'
capture dns-cache       '/ip dns cache print without-paging'
capture dhcp-servers    '/ip dhcp-server print detail without-paging'
capture dhcp-networks   '/ip dhcp-server network print detail without-paging'
capture dhcp-clients    '/ip dhcp-client print detail without-paging'
capture services        '/ip service print detail without-paging'
capture mac-server      '/tool mac-server print'
capture netwatch        '/tool netwatch print detail without-paging'
capture sniffer         '/tool sniffer print'
capture traffic-monitor '/tool traffic-monitor print detail without-paging'
capture device-mode     '/system device-mode print'
capture containers      '/container print detail without-paging'
capture files           '/file print detail without-paging'
capture logging         '/system logging print detail without-paging'
capture logging-actions '/system logging action print detail without-paging'
capture interfaces      '/interface print detail without-paging'
capture routes          '/ip route print detail without-paging'
capture addresses       '/ip address print detail without-paging'
capture certificates    '/certificate print detail without-paging'
capture snmp            '/snmp print'
capture ppp-profiles    '/ppp profile print detail without-paging'

date -u +%Y-%m-%dT%H:%M:%SZ >"${dir}/workstation-end-utc.txt"

hash_cmd=(sha256sum)
command -v sha256sum >/dev/null 2>&1 || hash_cmd=(shasum -a 256)
(cd "$dir" && "${hash_cmd[@]}" ./*.txt ./*.err >SHA256SUMS)

printf 'Captured to %s. Files that hold a secret-like key with a literal value (names only; an empty list is not a clearance):\n' "$dir"
grep -l -i -E '(password|passphrase|private-key|pre-?shared-key|authentication-key|encryption-key|secret|tcp-md5-key)=("[^"$[]|[^"$[ ])' "$dir"/*.txt || true
```

Notes on using it.

- Not tested against a device. The checks it makes (preflight login, `ssh -O check` before each command, stop on a failed first command) exist so that a refused login or a dropped shared connection ends the run instead of generating many logins in the log you are reading. Confirm on the device how its SSH server treats shared sessions.
- Host key. The first prompt shows the device's host key fingerprint: record it in the evidence and compare it with your records. A changed key is a finding (a reset or reinstall regenerates it, and so can interception). Do not remove the `known_hosts` entry to get past the warning.
- Compare the device clock in `clock.txt` with the workstation times in `workstation-start-utc.txt` and `workstation-end-utc.txt`, and record the offset. Log times are device time. `export-form.txt` records which export form was used.
- A failure with a "bad command name" or "no such item" message means the menu does not exist on that version or package set (for example `container` without the container package, or `device-mode` on an older release). Confirm on the device, record it as not captured, and carry on. The `.err` file keeps what was said.
- `connections` can be very large on a busy router. Let it finish; it is the volatile one.
- Secret screen. The closing list uses one pattern: `password`, `passphrase`, `private-key`, `preshared-key` and `pre-shared-key` (including the `wpa-` and `wpa2-` forms), `authentication-key`, `encryption-key`, `secret`, `tcp-md5-key`, which also catches `authentication-password` and `encryption-password`. A value that starts with `$` or `[` is a variable reference, not a secret. Wrapped lines and SNMP community names can slip past it, so an empty list is not a clearance: read the files on your own screen before anything is shared.
- Everything under the evidence directory is secret-bearing: some outputs name communities, keys or user lists, and the export may carry secrets on a version that ignored the flag. Keep it outside git work trees and cloud-synced folders, encrypt it at rest, restrict who can read it, keep a second copy offline, and share only a checked and redacted copy.
- Captured log lines, script sources and comments are bytes the intruder may control. Read them with `less` or `cat -v`, never raw `cat`, because terminal escape sequences can rewrite what you see.
- Copying a suspicious file off the device is a separate decision, not part of the loop. A file name taken from `/file print` is intruder-chosen text. Copy only names made of letters, digits, dot, dash and underscore (anything else: record it as not copied, since nothing here renames files on the device), one file at a time, never with `-r`, into a new empty directory outside the evidence directory, with the remote path single-quoted and `--` before the operands, for example `scp -- 'admin@192.0.2.1:name.rsc' ./quarantine/`. Then hash it, `chmod 0400` it, and never execute or import it. Confirm on the device that file copy over SSH is permitted on that version.
- A binary backup from `/system backup save` writes a file on the device, which breaks the rule against writing to a suspect device and changes the file list you are reading. It is not part of this procedure; whether to take one is a decision for `compromise-evidence-preservation`.

## Scheduler and scripts

| Where | Command | Read | Benign explanation | Weight |
| --- | --- | --- | --- | --- |
| Scheduler | `/system scheduler print detail` | `on-event` text, `interval`, `start-time`, `run-count`, `policy`, `owner`, `comment` | Backup, DDNS update, a known community script | Strong when it fetches remote content and runs it |
| Scripts | `/system script print detail` | `source`, `owner`, `policy`, `last-started`, `run-count` | The same | Strong when the source fetches, imports, disables logging or enables services |
| Running jobs | `/system script job print detail` | Anything running that you did not start | A long-running monitoring script | Moderate |
| Global variables | `/system script environment print` | Long values holding code, URLs or encoded blobs | Scripts keeping state | Moderate |

Reading a scheduler entry.

- `start-time=startup` means it runs at every boot, which is persistence across reboots. A short `interval` such as seconds or one minute with a fetch in `on-event` is the pattern most often described in public write-ups.
- Read `on-event` for `/tool fetch`, a remote URL, `/import`, `/system script run`, a name that points to a script elsewhere, or text that is encoded. A scheduler entry that only names a script means the real content is in `/system script print`.
- Read `policy`. A broad set such as `ftp`, `reboot`, `read`, `write`, `policy`, `test`, `password`, `sniff`, `sensitive` and `romon` is more than most housekeeping needs. A backup script needs far less.
- Compare `run-count` and `next-run` with the interval. A high count on a new entry shows it has been running a long time.
- Read scripts for what they change: enabling a proxy, SOCKS, a NAT rule, Winbox, FTP or SSH, adding a user, clearing a log, removing their own trace, or disabling a logging rule.
- A name that imitates a system component or a default script proves nothing alone. It is still a reason to ask who created it.

Do not run, import or remove anything found. Copy the text from the capture and read it as data. A fetch target is a host to look up in your DNS and flow logs, not one to visit from the incident workstation.

## Other places a script can run

An intruder who finds the scheduler watched can use another hook. Read these in the same way: owner, source, and when it was added.

| Hook | Where to look | Command |
| --- | --- | --- |
| Netwatch up and down scripts | `up-script`, `down-script` | `/tool netwatch print detail` |
| DHCP server lease script | `lease-script` | `/ip dhcp-server print detail` |
| DHCP client script | `script` | `/ip dhcp-client print detail` |
| PPP profile on-up and on-down | `on-up`, `on-down` | `/ppp profile print detail` |
| Traffic monitor events | `on-event` | `/tool traffic-monitor print detail` |

Field names differ slightly by version; confirm them on the device with a detail print rather than trusting this table.

## Users, keys and remote authentication

| What | Command | Read | Weight |
| --- | --- | --- | --- |
| Accounts | `/user print detail` | Unknown names, group `full`, no `address` restriction, `last-logged-in`, disabled flags | Strong for an unowned account in a powerful group |
| Groups | `/user group print detail` | A custom group whose `policy` is as broad as `full`, or that adds `sensitive`, `sniff` or `policy` | Moderate |
| SSH keys | `/user ssh-keys print detail` | A key assigned to a user that nobody installed | Strong when unowned |
| Remote auth | `/user aaa print`, `/radius print` | A RADIUS server nobody configured, or default group changed | Strong when unowned |
| Active sessions | `/user active print detail` | Source address, the `via` method, when | Strong for a session from an address nobody uses |

An account added with a name that looks like a vendor or system user is as suspect as one with a random name. Read `address`: an administrator reachable from any address is a risk in itself and shows how an intruder could return. The `last-logged-in` column also tells you whether the account was ever used; an account created and never used may be a spare.

Remember that the capture login and its source address will be in the table. Subtract yours.

## Firewall, NAT and mangle

| What | Command | Read | Weight |
| --- | --- | --- | --- |
| Input chain | `/ip firewall filter print detail` | An accept for management ports from an address nobody uses; rules placed above the drops; counters showing hits | Strong when unowned |
| Destination NAT | `/ip firewall nat print detail` | `dst-nat` or `redirect` to an internal host, or to the router's own proxy or DNS; rules on unusual ports | Strong when unowned |
| Source NAT | same | Masquerade for source ranges that should not exist | Moderate |
| Mangle | `/ip firewall mangle print detail` | Routing marks that send traffic through another path; sniff or streaming actions with a target address | Strong for a sniff target nobody set |
| Raw | `/ip firewall raw print detail` | Drops that hide traffic from connection tracking | Moderate |
| Address lists | `/ip firewall address-list print` | Lists referenced by accepts, with entries nobody owns | Moderate |
| IPv6 | `/ipv6 firewall filter print detail` | Gaps that IPv4 rules do not cover | Moderate |

A default-configuration comment does not show that a rule is factory-provided: an intruder can keep the comment on a modified rule, or copy it onto a new rule that admits management access. Compare each rule's actual match, action and position against a known-good configuration for the same model and version, whatever the comments say, and require an owner's explanation for every deviation. A rule on a device that was never customised that has no counterpart in the known-good set needs an owner too. A disabled rule is not safe: it is a rule someone can enable with one command, and it may be there to make the list look quiet. The counters show which rules have actually matched traffic.

## Proxy, SOCKS and UPnP

| What | Command | Read | Weight |
| --- | --- | --- | --- |
| SOCKS | `/ip socks print` | `enabled=yes` when nobody uses it | Strong with a NAT rule or connections from outside |
| Web proxy | `/ip proxy print` | `enabled=yes`, port, and what NAT sends to it | Strong when unowned |
| UPnP | `/ip upnp print` | Enabled on a router that faces the internet | Weak alone; mappings in NAT with a UPnP comment show what hosts opened |

Published reports describe routers used as relays for other people's traffic, which shows up as inbound connections to the SOCKS or proxy port from outside and outbound connections to varied destinations. Check connections whose source is the router itself and whose destinations nobody recognises. A proxy that is enabled but unreachable from outside is a lower finding than one reachable from the internet.

## DNS and DHCP

| What | Command | Read | Weight |
| --- | --- | --- | --- |
| Resolver | `/ip dns print` | `servers` pointing at a resolver nobody chose, DNS over HTTPS settings, `allow-remote-requests=yes` where WAN is reachable | Moderate; strong with a changed server |
| Static entries | `/ip dns static print detail` | Entries for banks, update hosts, popular sites or whole patterns pointing to an address you cannot account for | Strong when unowned |
| Cache | `/ip dns cache print` | Names resolving to addresses that do not match public DNS | Moderate; the cache is volatile |
| DHCP networks | `/ip dhcp-server network print detail` | `dns-server` handed to clients that is not yours | Strong when it differs from the resolver you intend |
| DHCP client | `/ip dhcp-client print detail` | Settings that accept DNS from an untrusted upstream | Weak |

A changed DNS path redirects users without touching them, so confirm from a client what resolver it actually uses, and compare answers for a few known names with a resolver you trust. An open resolver shows as abuse reports for DNS amplification. Compare with the default stance before concluding: many routers do serve their LAN.

## Services and layer-2 access

| What | Command | Read | Weight |
| --- | --- | --- | --- |
| IP services | `/ip service print detail` | Telnet, FTP, API, Winbox, web or SSH enabled and reachable from any address; `address` empty; changed ports | Weak to moderate alone; it measures exposure, not intrusion |
| MAC server | `/tool mac-server print`, `/tool mac-server mac-winbox print` | Allowed on interfaces that face untrusted segments | Weak alone |
| RoMON | `/tool romon print` | Enabled with a secret nobody set | Moderate |
| Bandwidth server | `/tool bandwidth-server print` | Enabled on an exposed router | Weak alone; check current advisories for the running version |
| SSH settings | `/ip ssh print` | Settings changed from the default without a record | Weak |

Services are about how someone could have got in and how they could return. They support a verdict; they rarely make one.

## Tools, containers and files

| What | Command | Read | Weight |
| --- | --- | --- | --- |
| Sniffer | `/tool sniffer print` | Running, with a streaming server address that is not yours | Strong when unowned |
| Containers | `/container print detail`, `/system device-mode print` | A container nobody deployed, or container mode enabled when nobody uses it | Strong when unowned; confirm field names on the device |
| Files | `/file print detail` | Unknown `.rsc`, `.npk` or `.backup` files, odd names, creation times inside the exposure window | Strong for an unowned package file |
| E-mail tool | export | SMTP server and sender nobody set | Moderate |

A package file in the root of the file list is applied at the next reboot, so an unknown one means a reboot would activate something. This is another reason not to reboot before capture. Files uploaded with an `.auto.rsc` name may run automatically on upload on some versions; confirm on the device, and treat an unknown file of that kind as strong.

## Tunnels, routes and certificates

| What | Command | Read | Weight |
| --- | --- | --- | --- |
| Interfaces | `/interface print detail` | A GRE, EoIP, IPIP, WireGuard, OpenVPN, L2TP or SSTP interface nobody built | Strong when unowned |
| WireGuard peers | export | A peer whose public key nobody can match to a person or site | Strong when unowned |
| Routes | `/ip route print detail` | A route through a tunnel or to an unfamiliar next hop | Moderate |
| Certificates | `/certificate print detail` | A root or client certificate nobody imported | Moderate |

A tunnel gives an intruder a way back that survives a password change, which is why peers and keys are in the rotation list.

## Logs, history and sessions

| What | Command | Read | Weight |
| --- | --- | --- | --- |
| Memory log | `/log print` | Logins from addresses nobody uses, config changes by an unfamiliar user, script and fetch entries, repeated failed logins followed by a success | Strong for a successful login from an unowned address |
| Log depth | `/log print` with `/system resource print` | Whether the oldest entry is much newer than the uptime, which suggests the log was cleared | Moderate; sets how much you can say |
| History | `/system history print` | Recent commands and who made them; it is also memory-only | Moderate |
| Logging rules | `/system logging print` | Topics disabled, or a remote action nobody set | Moderate |
| Sessions | `/user active print` | A live session that is not yours | Strong |

Which events are logged to memory depends on the logging rules, and the default buffer is small, so a busy device can push the interesting period out of it. Say how far back the log reaches in the verdict.

## Weak signals

These only matter alongside others: a service port changed from its default, high CPU or memory use without a known cause, an unexpected reboot in the log, a very old RouterOS version, a management service reachable from the internet, and the absence of any off-device logging. None identifies an intruder. Together with an unowned scheduler entry or an unknown user they raise confidence.
