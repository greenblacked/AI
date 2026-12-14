# Mute rules and finding closure

Read this before creating, widening or deleting a mute rule. Limits and intervals change, so confirm them in the current Security Command Center and gcloud references.

## Before creating a rule

1. Write the filter, then run it as a read-only finding query and count the matches. A rule that matches more than the findings you assessed is too broad.
2. Check the matches are all in projects and resources you decided on. Add a project or resource scope to the filter if not.
3. Pick the type. Accept is dynamic with an expiry at the review date. Permanent false positive is static, with the evidence in the description. The type cannot be changed later.
4. Put owner, ticket and reason in the description. The documented description limit is 1,024 characters.
5. Check the organisation is under the documented cap of 1,000 mute rules; a rule per finding does not scale, so group by shared reason.
6. If data residency is enabled, the rule has a location (eu, sa or us rather than global); create it in the location where the findings live.

## Review loop for expiring rules

Two weeks before an expiry, list the findings the rule matches and send each owner the question: fixed, or still accepted. A renewal is a new decision with a new date, written in the ticket, not a silent extension. When a dynamic rule expires, its findings return to the active queue, so expect a spike on that day and tell the owners in advance.

## A finding is still active after the fix

1. Confirm the change reached the resource: read the live configuration, not the code.
2. Confirm a scan has run since. Detectors scan on their own schedules; check the detector's documentation for its interval.
3. Check whether a static rule, a different resource with the same category, or a second detector raises the same condition.
4. If the live configuration is correct and a full scan has passed, open a case with Google support rather than muting.

## Rollback

- Rule too broad, dynamic: delete it. Deletion removes the rule from the findings it matched and returns them to the active queue; confirm by listing one finding afterwards. Recreate a narrower rule from the corrected filter.
- Rule too broad, static (the default type): deleting the rule does not unmute the findings it already muted; they stay `MUTED` until changed explicitly. Delete the rule, then reset the matched findings with `gcloud scc findings bulk-mute --filter=<the old filter> --mute-state=undefined` plus a parent flag (or `set-mute` per finding), and confirm by listing with the old filter and `mute="MUTED"` that nothing remains.
- Wrong type chosen: create the right type, delete the old rule, then check precedence, since a static rule overrides a dynamic one on the same finding.
- Individual finding muted in error: set the mute value back to `UNMUTED` (or `undefined` to clear it) with the same `set-mute` command.
- Record every rollback in the tracker with the reason, so the pattern shows up in the next review.
