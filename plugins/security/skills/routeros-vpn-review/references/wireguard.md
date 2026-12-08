# WireGuard on RouterOS

How to read a MikroTik WireGuard configuration for what it lets in and what it lets through. WireGuard is native in RouterOS version 7; version 6 has no native WireGuard, so a version 6 export with a WireGuard section means a different mechanism, and the question becomes what that is. Fix and revert lines are text for the report. Nothing here is run during the review; apply changes through `routeros-config`, which owns safe mode and the second way in. Where a field or command could not be confirmed it says so: confirm on the device.

## Contents

- [Reading the state](#reading-the-state)
- [Allowed-address scope and overlap](#allowed-address-scope-and-overlap)
- [Private keys, preshared keys and exports](#private-keys-preshared-keys-and-exports)
- [Key rotation](#key-rotation)
- [Listen port and the firewall rule that admits it](#listen-port-and-the-firewall-rule-that-admits-it)
- [Keepalive and endpoints](#keepalive-and-endpoints)
- [Peer inventory and stale peers](#peer-inventory-and-stale-peers)
- [Interface lists, routing and reach](#interface-lists-routing-and-reach)
- [Findings table](#findings-table)

## Reading the state

Live, from the owner:

```text
/interface wireguard print detail proplist=name,listen-port,mtu,public-key,disabled
/interface wireguard peers print detail proplist=interface,name,comment,public-key,allowed-address,endpoint-address,endpoint-port,persistent-keepalive,last-handshake,rx,tx,disabled
/interface list member print
/ip address print
/ip route print
```

Two cautions. An unqualified `/interface wireguard print detail` shows the interface's private key, and a peer print can show a stored client private key or a preshared key, so the `proplist=` forms above leave those fields out and a plain print is never run: confirm on the device that each field name exists on the build, and fall back to the export if one is rejected. A preshared key's presence is read from the export's field name, never from a live print. And in an export the private key appears only when sensitive values were included; its absence from the file is the expected, safe state.

Fields to record per interface: `name`, `listen-port`, `mtu`, whether it is disabled, and the address assigned to it under `/ip address`. The public key is safe to quote. Per peer: `interface`, `name` or `comment`, `public-key`, `allowed-address`, `endpoint-address` and `endpoint-port` where present, `persistent-keepalive`, whether a preshared key is set (the field name only, never the value), and live, `last-handshake`, `rx` and `tx`. Newer version 7 builds also carry client-oriented fields on a peer, such as a stored private key and client address, DNS and endpoint values used to render a client configuration or QR code on the router; whether your build has them: confirm on the device. Where present, a stored client private key is a secret held on the router and the export rules below apply to it too.

In an export, a section looks like `/interface wireguard` followed by `add` lines and `/interface wireguard peers` followed by `add` lines. Read each section whole with `Read`, because long lines wrap at a backslash.

## Allowed-address scope and overlap

On RouterOS the `allowed-address` of a peer does two jobs at once: it filters which source addresses are accepted from that peer, and it selects which peer a packet to a given destination is sent to. That is why scope matters.

- One `/32` per client for an IPv4 tunnel address, and one `/128` for an IPv6 one. A road-warrior peer on a hub should list only the address that client uses, so a stolen or misconfigured client cannot send packets claiming any other address on the tunnel subnet.
- A peer that fronts a whole remote site legitimately lists the site's subnets. Check that every prefix is one the owner can name, and that none is wider than the site holds.
- A peer listing `0.0.0.0/0` or `::/0` is a full-tunnel or default-route peer. On the client side of a design that is intended. On a server-side peer entry it makes that one peer the best match for every destination not claimed by a longer prefix, which is a finding unless the design says so.
- Overlap. Two peers on one interface whose allowed addresses overlap are resolved by best match, so the peer with the longer prefix wins for the overlapping range and the other peer's traffic for it is sent to the wrong place. Prefixes that are identical are the worst case. List every peer's prefixes for an interface and look for one that contains another.
- Prefixes outside the tunnel subnet describe addresses behind that peer: the source addresses accepted from it and the destinations routed to it. They are not local networks the peer may reach. A peer's access to local networks is decided by routing and by the firewall `forward` and `input` rules, so read those in step 5 of the skill. Ask the owner what sits behind the peer and check each prefix against that answer; do not recommend removing a remote-site prefix merely because it lies outside the tunnel subnet.

The fix text below selects a peer with `[find name="<peer>"]`; whether a peer carries a `name` on your build, or only a `comment`: confirm on the device, and select by `comment` or `public-key` if not.

Fix text for a wide entry: `/interface wireguard peers set [find name="<peer>"] allowed-address=<tunnel-address>/32`. Revert by setting the previous value back. Apply it in a window, because the peer drops traffic for any address the new value no longer covers.

## Private keys, preshared keys and exports

The private key of the router's WireGuard interface is the identity of the router to every peer. Whoever holds it can impersonate the router to any client that has its public key, until the clients are changed.

- Check every file that will leave the owner's hands. Use the Grep pattern in the skill, which matches every secret field name, including `private-key=` and the `preshared-key=` and `pre-shared-key=` forms, and skips values that start with `$` or `[`. A hit means the export was taken with sensitive values shown. Report the line numbers and field names, never the values, and treat the file as a credential.
- Ask the owner for the export command that was used. The safe form is a plain `/export` on version 7, which hides sensitive values by default (confirm on the device), and `/export hide-sensitive` on version 6. It should have been streamed to a local file over `ssh`, not written to the router's storage.
- A preshared key is an optional extra symmetric layer per peer. If peers share one preshared key, one leak affects all of them. The review notes whether any is set and whether the owner can say they are unique per peer; it does not look at the values.
- A backup file, a config repository, a ticket attachment or a chat paste that holds an unredacted export is the usual route by which a key leaks. Ask where past exports went.
- A key exposed to anyone who should not hold it goes to `secret-rotation` for the response and to `routeros-config` for the change.

## Key rotation

RouterOS does not record the age of a key pair, so rotation cannot be read from the configuration. Ask for the date each key pair was created, from the change record, and ask whether a rotation process exists at all. State the finding as a missing process when there is none.

The sequence a rotation plan should describe, for the hand-off to `routeros-config`:

1. Generate the new key pair on the side being rotated, and keep the old interface or peer active until the other side has the new public key.
2. Add the new public key to the peer entry on the other end and confirm a fresh handshake, from a connection opened after the change.
3. Remove the old key only once the new one is proven, and remove any peer entry that is no longer used.
4. For a hub with many clients, rotate the hub key last and plan the window for every client to receive the new public key, since each client has the old one.

A rotation of the router's own key forces every peer to change its configuration. That cost is why keys leak and stay in use, so a plan that names the order and the rollback is the deliverable.

## Listen port and the firewall rule that admits it

The `listen-port` is the UDP port the interface answers on. Read it per interface; two interfaces can listen on different ports.

- Find the input-chain accept for it: `chain=input protocol=udp dst-port=<listen-port>`. If there is no such rule and the input chain ends in a drop, the tunnel cannot be reached from the internet and the owner should explain how it works today, for example through a different path. If the chain has no final drop, the port is open whatever the rules say.
- The rule should sit above the final drop. A rule below it never matches.
- Narrow it where peers have fixed addresses, with `src-address-list=<list of peer addresses>`. For road warriors on changing addresses, a source restriction is not possible and the accept stays open to the internet. WireGuard does not answer packets that fail authentication, which keeps the port quiet, but the listener is still internet-facing code, so the version finding in step 1 matters here.
- Look for a second accept that is wider than the first, for example an accept for the whole UDP range, or for `in-interface-list=WAN` with no port. That makes the specific rule meaningless.
- IPv6: if the router has a global IPv6 address and WireGuard listens on it, read the `/ipv6 firewall filter` rules for the same port.

## Keepalive and endpoints

`persistent-keepalive` sends an empty packet at an interval so a NAT mapping stays open. It matters for the side behind NAT that must be reachable from the other side.

- A peer behind NAT with no keepalive works only while that peer sends traffic, and traffic from the hub to the peer stalls once the mapping expires. That is a reliability finding, not a security one, and it often prompts someone to widen a firewall rule as a workaround. Check for that.
- A very short interval on many mobile peers costs battery and traffic for no gain. An interval commonly used is 25 seconds; confirm what the owner's design needs.
- `endpoint-address` and `endpoint-port` on a peer say where the router initiates connections. An endpoint nobody can name is a tunnel to an address nobody owns, which is an indicator for `routeros-compromise-check`, not a hardening note.
- A hub with a dynamic address on the client side has no endpoint on the client peers, and learns it from the client's handshake. That is expected.

## Peer inventory and stale peers

A peer is standing access. A peer that has not connected for months is a credential nobody is watching.

- Count the peers per interface and read the `name` or `comment` of each. A peer with no name that says whose it is cannot be reviewed; record that as a finding and ask the owner to name it.
- Live, read `last-handshake` for each peer. A peer with no handshake ever, or none for longer than the owner's threshold, is a stale candidate. Choose the threshold with the owner rather than inventing one: a site-to-site link that should always be up has a much shorter threshold than a laptop that travels.
- An export cannot show handshakes, so in export mode say that peer activity is not checked and ask for the live output.
- A peer that exists for someone who has left, or a laptop that was replaced, is a High finding on a hub that gives broad access and a Medium on one that does not.
- The inventory should match an external list: the identity or asset system that says who may have access. For that comparison against people and roles, the owner can use `access-review`.
- A peer nobody can account for at all, especially one added recently, goes to `routeros-compromise-check`.

Fix text for a stale peer: `/interface wireguard peers remove [find name="<peer>"]`, after the owner confirms. Revert needs the peer's public key and allowed address, so record both in the report before removal. Disabling first with `/interface wireguard peers disable [find name="<peer>"]` is the reversible step and a sensible first move.

## Interface lists, routing and reach

This section decides what a connected client can touch. It carries the WireGuard part of step 5 of the skill.

- Read `/interface list member print` for the WireGuard interface name. If it is a member of the LAN list, every rule written `in-interface-list=LAN` now applies to it. In the shipped default firewall that includes an input accept for the LAN, so each peer can reach Winbox, SSH, the API and the web interface wherever the services allow it. A separate list for VPN interfaces, with its own narrower rules, is the review standard.
- Find input rules that name the WireGuard interface or its subnet, such as `in-interface=<wg-name>` with no port, which accepts everything to the router itself.
- Find forward rules in the same way. A rule that accepts from the tunnel to the LAN as a whole gives each client reach into every host there. Compare with what each client needs. A client that needs one server should reach one server.
- A `/ip service` entry whose `address` list includes the WireGuard subnet is a deliberate way to manage the router through the tunnel. It is acceptable and worth a note, because the tunnel then carries the administrator's access and a change to the tunnel is a management-path change for `routeros-config`.
- Client-to-client traffic: with peers on one interface, a forward rule that matches in and out on the same interface lets peers reach each other through the router. Decide if that is intended, and if it is not, a rule that drops from the tunnel interface to itself, ahead of any accept, is the fix.
- Routes. Read `/ip route print` for routes that point at the tunnel interface, and for the tunnel subnet itself. Whether RouterOS installs routes for allowed addresses on its own: confirm on the device. A route for a remote site's subnet that nobody can explain is a finding.
- NAT. Look in `/ip firewall nat` for a masquerade that matches the tunnel subnet or all sources with an out-interface of WAN. If it does, a connected client reaches the internet through the router's address, and every credential holder can use that egress. That is intended for a full-tunnel design and a finding for a design that only needs access to internal hosts.
- DNS. If clients use the router as a resolver, `allow-remote-requests` must be on and the input chain must admit port 53 from the tunnel. If it is open to the WAN too, that is a `routeros-security-audit` finding.

## Findings table

| Finding | Evidence to quote | Default severity | Fix text, not run | Revert |
| --- | --- | --- | --- | --- |
| Private key present in a shared export | `private-key=` line number, value `<redacted>` | Critical | Treat as leaked: hand to `secret-rotation`; re-export with a plain `/export` on version 7 or `/export hide-sensitive` on version 6, streamed over `ssh` to a local file | Not applicable |
| Server-side peer with `0.0.0.0/0` or a broad prefix | Peer `allowed-address` line | High | Set `allowed-address` to the client's `/32` | Set the previous value |
| Overlapping allowed addresses on one interface | Both peers' lines | High | Narrow the shorter or wrong entry; confirm with a test from each client | Set the previous values |
| Interface in the LAN list | `/interface list member` line | High | Add a dedicated list, move the interface to it, write narrow rules for it | Move the interface back to the previous list |
| Input accept for the tunnel with no port | `chain=input in-interface=<wg>` rule | High | Replace with accepts for the services needed from the tunnel | Re-add the removed rule |
| Forward accept from the tunnel to the whole LAN | forward rule line | High | Replace with per-server accepts | Re-add the removed rule |
| Peer with no handshake in the owner's threshold | `last-handshake` from live output | Medium | Disable the peer, then remove after a quiet period | `/interface wireguard peers enable [find name="<peer>"]` |
| Listener port open to any source where peers have fixed addresses | input accept without a source | Medium | Add `src-address-list` for the peers | Remove the source match |
| Preshared key shared across peers | owner statement | Medium | Generate one per peer | Restore the previous key through the recorded change |
| No rotation process | owner statement | Medium | Document a rotation plan with an owner and an interval | Not applicable |
| Peer with no name or comment | peer line | Low | Name each peer after its person or site | Remove the name |
| No keepalive on a peer behind NAT | peer line, owner statement | Low | Set `persistent-keepalive` on the peer behind NAT | Clear the value |
| Masquerade covers the tunnel subnet | NAT rule line | Medium | Scope the masquerade to the sources that need egress | Re-add the removed match |

Every change in the table is a management-path change when the tunnel is how the administrator connects. Send the finding to `routeros-config` with that noted, and verify with a connection opened after the change, over the tunnel, from an address the administrator will actually use.
