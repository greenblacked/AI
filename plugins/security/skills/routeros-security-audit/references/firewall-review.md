# Firewall review

How to read RouterOS filter, NAT and raw rules for what they let through, rather than for what they were meant to do. Everything here is a reading aid. The rule blocks show what a sound chain looks like for comparison; they are not rules to paste, and any change goes through `routeros-config`.

## Contents

- [How to read a chain](#how-to-read-a-chain)
- [The input chain baseline](#the-input-chain-baseline)
- [The forward chain baseline](#the-forward-chain-baseline)
- [Fasttrack interplay](#fasttrack-interplay)
- [Interface lists decide what a rule matches](#interface-lists-decide-what-a-rule-matches)
- [Counters](#counters)
- [NAT](#nat)
- [Raw and mangle](#raw-and-mangle)
- [IPv6](#ipv6)
- [Common mistakes and how they show](#common-mistakes-and-how-they-show)

## How to read a chain

- Rules are evaluated top to bottom, per chain, and the first terminating match wins. A chain with no matching rule accepts the packet, so the chain needs a final drop; an empty chain is open.
- In an export the rules of a table appear in effective order, with the chains interleaved. Pull out the lines for one chain, in order, before reasoning about it. Read `/ip firewall filter` whole with `Read`, because long rules wrap at a backslash and a line-oriented Grep splits them.
- `disabled=yes` on a rule means it does nothing. A security rule that is disabled is a finding, and a disabled broad accept is a note. Live, the `X` flag marks it.
- `action=passthrough`, `log` and `add-src-to-address-list` do not terminate. `jump` hands the packet to a user-defined chain and returns if that chain does not decide. Follow each `jump` to its chain before concluding anything.
- A `!` before a value negates it, as in `in-interface-list=!LAN`. Negations are where scope errors hide, so read them twice.
- Dynamic rules, those created by services such as UPnP, are absent from an export and present in a live `print`. Say which you read.

Live reads, all read-only:

```text
/ip firewall filter print
/ip firewall filter print stats
/ip firewall filter print stats where chain=input
/ip firewall nat print
/ip firewall raw print
/ip firewall mangle print
/ip firewall address-list print
/interface list print
/interface list member print
/ip firewall connection tracking print
```

## The input chain baseline

The input chain covers traffic addressed to the router itself, which is where management services live. In order, a sound chain does the following. The sequence is what an auditor compares against; the factory default of recent versions follows the same shape.

1. Accept `established,related` traffic (version 7 defaults add `untracked`), so replies to the router's own connections and existing management sessions pass.
2. Drop `invalid`.
3. Accept ICMP, optionally rate-limited.
4. Accept the management services from the trusted address list or interface list, and nothing else.
5. Drop everything else.

```text
/ip firewall filter
add chain=input action=accept connection-state=established,related,untracked comment="accept established, related, untracked"
add chain=input action=drop connection-state=invalid comment="drop invalid"
add chain=input action=accept protocol=icmp comment="accept ICMP"
add chain=input action=accept protocol=tcp dst-port=22,8291 src-address-list=mgmt-allowed comment="management from trusted sources"
add chain=input action=drop in-interface-list=!LAN comment="drop all not coming from LAN"
```

The `mgmt-allowed` list name and the ports are an example for comparison. Read the real names from the device.

The last rule is scoped to `!LAN`, which fails closed: an interface in neither list is dropped. A final drop scoped to `in-interface-list=WAN` fails open for any interface that is not in `WAN`, such as a new tunnel or a VLAN. Both are acceptable when the lists are complete, and the second needs the list membership checked with more care. A final rule that drops everything including the LAN is correct only if an accept for management sits above it.

What to conclude when the baseline is not present:

| Observation | Meaning |
| --- | --- |
| No final drop and no drop for the untrusted interfaces | Every service in step 4 of the skill is reachable from everywhere that routes to the router |
| Accept for established above the drop, nothing for invalid | Acceptable but loose; Low |
| An accept for a management port with no source restriction above the drop | The port is open to any source at the firewall; the service `address` list is then the only restriction left |
| The only drop is a rule for a single port or a bogon list | The chain is open by default |

## The forward chain baseline

The forward chain covers traffic through the router, and the audit question is what an untrusted interface can start toward the inside, and what the inside can start toward other segments.

1. Fasttrack established and related connections, where the device supports it.
2. Accept `established,related` (and `untracked` on version 7).
3. Drop `invalid`.
4. Drop new connections from the untrusted interface list that were not destination-NATed.
5. Rules between internal segments, with a documented reason for each accept.

```text
/ip firewall filter
add chain=forward action=fasttrack-connection connection-state=established,related hw-offload=yes comment="fasttrack"
add chain=forward action=accept connection-state=established,related,untracked comment="accept established, related, untracked"
add chain=forward action=drop connection-state=invalid comment="drop invalid"
add chain=forward action=drop connection-state=new connection-nat-state=!dstnat in-interface-list=WAN comment="drop all from WAN not DSTNATed"
```

Hardware offload for fasttrack depends on the board, so `hw-offload=yes` is something to confirm on the device. Segment rules are site specific; read for `accept` with no source or destination, which usually means "any to any".

## Fasttrack interplay

A fasttracked connection skips the rest of the forward chain, and the mangle and queue stages. Consequences for the audit:

- Fasttrack applies only to established and related connections. New connections still pass the whole chain, so filtering of new connections is unaffected.
- A rule placed after the fasttrack rule that is meant to drop, mark or shape an existing connection never sees that connection's packets. A drop added later for a host that already has a long-lived session does not interrupt that session.
- Connection marks, packet marks and queue rules that depend on traffic in an established connection stop seeing it. A finding of the kind "rate limit does not work" often comes from here.
- A fasttrack rule above `drop invalid` or above the per-segment drops is normal. A fasttrack rule scoped with no connection-state, or one that accepts a wider set than `established,related`, is a finding.
- Whether a connection is actually fasttracked is a live fact; the packet counter on the fasttrack rule shows how many packets took it.

## Interface lists decide what a rule matches

A rule that names `in-interface-list=WAN` or `!LAN` matches by list membership, so the list is part of the rule. Read `/interface list member print` and compare it with the interfaces that face an untrusted network:

- A PPPoE client, LTE interface, VLAN sub-interface, tunnel or bridge port that is not in `WAN` is not covered by a rule written for `WAN`.
- A bridge or bond in a list pulls in all its members. A bridge that also holds a guest port makes the guest port part of `LAN`.
- Interfaces added later do not join a list on their own. A device that was correct at install can be wrong now.
- `in-interface` names one interface; `in-interface-list` names a set. A change of interface name or a new uplink breaks the first and not the second.

Record the lists and their members in the evidence, and tie each untrusted-facing interface to the list that covers it.

## Counters

Counters exist only live. `print stats` shows packets and bytes per rule since the last reboot or counter reset, so read the uptime from `/system resource print` before interpreting them.

- A drop rule on the input chain with zero packets on a device that has been up for weeks and faces the internet may never match: wrong list, wrong order, or a prior accept catching everything.
- An accept for a management port with a large byte count and a WAN-facing interface is evidence that the service is in use from outside, which raises the severity.
- A final drop with a large count is normal on an internet-facing router and says the baseline is working.
- A rule above the drop that matches nothing may be dead; a rule that matches everything is the one to read.
- A counter reset, a reboot or a recent change makes small counts meaningless. State the uptime beside any counter you cite.

## NAT

Read `/ip firewall nat print`, or the `/ip firewall nat` section of the export.

- `srcnat` with `action=masquerade` should name `out-interface-list=WAN` or an equivalent. Masquerade with no outgoing interface applies to every interface, including internal ones.
- Each `dstnat` rule is a published service. List them: external port, internal host and port. A forward of a management port, a remote desktop port or a database port to the inside is a finding that needs an owner's reason.
- A `dstnat` with no `in-interface-list` and no `dst-address` can also catch traffic from internal hosts, which causes hairpin surprises and can expose an internal service to a segment that should not have it.
- A `dstnat` or `redirect` rule that sends traffic to an address outside the network, or to the router itself for a port nobody uses, is an indicator to hand to `routeros-compromise-check`. Record it with the rule text minus anything secret and do not remove it.
- Dynamic NAT rules from UPnP appear only live.

A published service is reachable only if the forward chain permits it. Pair each `dstnat` rule with its forward rule, since the NAT table is not a firewall and a dropped forward blocks the published port.

## Raw and mangle

`/ip firewall raw` rules run before connection tracking and are used for cheap drops. A raw drop above everything is effective and does not appear in the filter chain, so an audit that reads only filter misses it. In the raw table `action=accept` only ends raw-chain evaluation: the packet still goes through connection tracking, so trace accepted packets through connection tracking and the filter rules as usual. Only `action=notrack` takes traffic out of connection tracking, and then the established and related rules no longer apply to it, so it needs its own matching accept in the filter chain. Read raw whenever it is not empty.

Mangle marks and routing marks do not filter traffic. Note them only when a mark feeds a filter rule or a route.

## IPv6

The IPv6 filter is a separate table at `/ipv6 firewall filter`, with its own chains that start empty and open. A router with a global IPv6 address and no IPv6 input rules is reachable over IPv6 on every enabled service, however carefully the IPv4 chain is built.

- Establish whether IPv6 is in use: on version 6 the package must be installed (`/system package print`); then read `/ipv6 address print`, `/ipv6 settings print` and `/ipv6 dhcp-client print`.
- If IPv6 is in use, require an input chain of the same shape as the IPv4 one, plus the accepts IPv6 needs to work: ICMPv6 (neighbor discovery and path MTU depend on it), and DHCPv6 replies when the uplink delegates a prefix.
- If IPv6 is not in use, the finding is that it is enabled with no filtering. The fix is either to disable IPv6 where the version has a setting for it (confirm on the device) or to add the filter.
- The same interface-list caveats apply to the IPv6 rules.

A reading aid for the IPv6 input chain:

```text
/ipv6 firewall filter
add chain=input action=accept connection-state=established,related,untracked comment="accept established, related, untracked"
add chain=input action=drop connection-state=invalid comment="drop invalid"
add chain=input action=accept protocol=icmpv6 comment="accept ICMPv6"
add chain=input action=drop in-interface-list=!LAN comment="drop all not coming from LAN"
```

If the uplink uses DHCPv6, the device also needs an accept for the replies before the final drop; the exact match is version dependent, so confirm on the device. A drop that removes ICMPv6 breaks IPv6 connectivity in ways that look like intermittent failures, so state that risk in the fix.

## Common mistakes and how they show

| Mistake | How it shows in an export | Severity cue |
| --- | --- | --- |
| Accept-all above the drop | An `add chain=input action=accept` with few or no match fields above the final drop | Critical if the chain faces the WAN, since the drop is dead |
| No final drop | Last input rule is an accept, or no drop exists | Critical on the input chain, High on forward |
| Drop scoped to the wrong list | `in-interface-list=WAN` with a tunnel or VLAN outside `WAN` | High; the rule exists and does not cover the path |
| Management accept without a source | `dst-port=22,8291` or similar with no `src-address` or `src-address-list` | High if reachable from untrusted interfaces |
| Source address list too broad | The list contains `0.0.0.0/0` or a very wide prefix | High |
| Established accept missing above the drop | First rule is not the established accept | Medium; sessions and replies break, which people then fix by adding a broad accept |
| Missing IPv6 filter | `/ipv6 firewall filter` empty or absent with IPv6 in use | High to Critical, by reachability |
| Disabled security rule | `disabled=yes` on a drop or a scoped accept | Medium |
| Temporary rule left in | A rule with a comment like test or temp, or an accept with no match fields | High |
| Rule that never matches | Zero counters over long uptime on a rule that should match | Info; ask the owner |
| Masquerade on every interface | `srcnat masquerade` with no `out-interface` or list | Low |
| Fasttrack before a rule that needed to see the packets | A drop or mark below fasttrack that targets established traffic | Medium |
| Port-scan or flood-detection rules scored as security | Address-list rules fed by `tcp-flags` or connection limits | Not scored; judge order and scope instead |

Review any imported rule set, including a sample firewall recipe, rule by rule for order and scope and do not credit it for its length.
