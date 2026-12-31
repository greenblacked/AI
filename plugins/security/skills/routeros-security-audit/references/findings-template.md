# Findings template

The report skeleton for a RouterOS audit, the rules for what an evidence line may contain, one filled example, and how a finding becomes a change plan. Nothing in the report is applied by the audit.

## Contents

- [Report skeleton](#report-skeleton)
- [Evidence lines](#evidence-lines)
- [One finding, filled in](#one-finding-filled-in)
- [Rollback and handoff](#rollback-and-handoff)
- [Accepted findings](#accepted-findings)
- [Closing checklist](#closing-checklist)

## Report skeleton

```markdown
## Mode and baseline
[Export review or live read-only. The baseline: MikroTik's Securing your router guidance for
RouterOS and the version read, with the date the page was read. Which export form was
supplied: compact, verbose, or live prints.]

## Device
| Field | Value | Source |
| --- | --- | --- |
| RouterOS version | | export header or /system resource print |
| Release channel | | /system package update print, or "not read" |
| Board | | |
| Identity | | |
| IPv6 in use | | |

## Advisory check
[What was compared and against which pages, the date, and the result. If the update check was
not run, say so. Do not list a CVE number or a fixed build as fact; list what the reader is to
confirm. Mark the result provisional until reachability is known.]

## Findings
| # | Severity | Confidence | Finding | Evidence | Fix | Risk of the fix |
| --- | --- | --- | --- | --- | --- | --- |

## Reachability summary
[Which services the input chain lets in from which interface lists. This is what turns a
setting into a severity.]

## Accepted or out of scope
[Items judged acceptable, each with the owner's reason.]

## Not checked
[Counters, dynamic rules, secrets and password strength, live reachability from outside,
anything the export omitted as default.]

## Handoffs
[Changes to routeros-config, in order of severity. Indicators of compromise to
routeros-compromise-check. VPN items to routeros-vpn-review. Rotation to secret-rotation.]
```

Rank the findings table by severity, then by how cheaply the fix is made. Two findings that depend on one another, such as a cleartext service and the missing input drop that exposes it, share a row group or name each other, so the fix order is clear: the firewall change usually comes before the service change because it removes the exposure sooner and is the more likely to strand the operator, which `routeros-config` plans for.

## Evidence lines

An evidence line says where the fact came from and what it was, and carries no secret.

| Source | Format |
| --- | --- |
| Export | `export line 214, /ip service: set telnet address="" disabled=no` |
| Live | `/ip service print detail, entry telnet: address empty, not disabled` |
| Inferred | `export has no /ip service line for ftp; default for this version assumed enabled (inferred)` |
| Counter | `/ip firewall filter print stats, rule 6: 0 packets, uptime 41 days` |

Rules:

- Quote a field name and its non-secret value. For `password`, `passphrase`, `private-key`, `secret`, `preshared-key` or `pre-shared-key` (including the `wpa-` and `wpa2-` forms), `authentication-password`, `encryption-password`, `authentication-key`, `encryption-key`, `tcp-md5-key` or a community string, write the field name, the line number and `<redacted>`.
- Do not quote a software id or serial number from the export header.
- Quote an address only when the finding is about it, and prefer a documentation range in examples. Real internal addresses in a report that is shared widely are information too.
- Cite a line number from the `Read` output, not from memory, and name the file the export came from.
- If the export itself contains secrets, the first finding is that, with line numbers and field names only.

## One finding, filled in

| Field | Content |
| --- | --- |
| Number and severity | 3, Critical |
| Confidence | Confirmed, live read |
| Finding | Telnet is enabled with no address restriction and the input chain has no drop for the WAN list, so the port is reachable from the internet |
| Evidence | `/ip service print detail, entry telnet: not disabled, address empty`. `/ip firewall filter print, chain=input: 2 rules, both accept (rule 0 established,related; rule 1 accept with no match fields)`. `/interface list member print: pppoe-out1 in list WAN` |
| Fix | `/ip service set telnet disabled=yes` and, for the missing drop, `/ip firewall filter add chain=input action=drop in-interface-list=!LAN comment="drop all not coming from LAN"` placed after the accepts for established and for management |
| Risk of the fix | The drop rule is the change that strands people: if it lands above the accept for the management session, or the management interface is not in the LAN list, new connections to the router are refused and may be refused for the operator as well. Disabling telnet has no effect on SSH or Winbox but breaks any monitoring that still uses telnet; find the consumer first |
| Rollback | `/ip service set telnet disabled=no`; `/ip firewall filter remove [find comment="drop all not coming from LAN"]`, selecting the added rule by its comment because rule numbers shift with any other add or move. Apply in safe mode with a proven second way in, as `routeros-config` sets out |

The accept with no match fields in that example is itself a finding of its own (accept-all above the drop); list it separately so it can be fixed on its own.

## Rollback and handoff

Every fix in the table has a revert command or a pointer to the before export. The audit does not own how a change is applied:

- Take a text export and a binary backup before the first change, make the change in safe mode, and verify with a connection opened after it over the path the change governs. All of this is `routeros-config`. Do not restate it in the report; point to it.
- A firewall input change, a change to a management service the operator is connected over, and a user change are the classes that end the session making them. Mark those findings so the change plan treats them as high risk, whatever their security severity.
- Recovery if the operator is locked out is the ladder in `routeros-config`'s lockout recovery reference. Mention it in the risk cell of any finding that touches MAC access, the firewall input chain, services or users.
- A fix that changes behaviour for users, such as disabling UPnP or turning remote DNS off, also needs a note on who will notice, from the evidence.

## Accepted findings

A finding is accepted, not dropped, when the owner has a reason. Record it with the reason, the owner and a review date. Typical acceptances: a cleartext service restricted to a management VLAN until a migration finishes; MAC access left on one trusted port as a recovery path; SNMP version 3 left on for monitoring. An acceptance is judged against the evidence like any other finding: the restriction must be visible in the export or the print.

## Closing checklist

- Mode, baseline and export form stated in the first lines.
- Version recorded, advisory check made or marked not made, and no CVE or fixed build stated as fact.
- Every finding has evidence, confidence, severity, fix, risk and rollback.
- No secret value appears anywhere in the report, including in evidence lines.
- Provisional severities are resolved against the reachability summary.
- Indicators of compromise are listed as handoffs, not fixed.
- The Not checked section lists what the evidence could not show.
