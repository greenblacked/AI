# Triage and baseline

## Contents

- Triage table
- Fields to record
- Large backlogs
- What a baseline matches

## Triage table

| Question | Answer | Outcome |
| --- | --- | --- |
| Does the provider still accept it? | Yes or cannot tell | Live: rotate first (`secret-rotation`) |
| Was it revoked or deleted? | Yes, with a date | Baseline, record the date |
| Is it in a test, example or documentation path and clearly fake? | Yes | Narrow allowlist with reason |
| Is the match something that is not a credential? | Yes | Tune the rule or add a stopword |
| Was the repository ever public or mirrored? | Yes | Treat the value as public regardless of the answers above |

Check the provider with its own tooling, such as its last-used or key-status view, rather than trying the value yourself. Testing a credential you found by authenticating with it is itself an access event and may be outside your authorisation.

## Fields to record

Keep a table beside the baseline, outside the scanner's own files, with one row per accepted finding or per class:

| Field | Why |
| --- | --- |
| Fingerprint or rule plus path | What is covered |
| Outcome (revoked, fixture, not a secret) | Why it is accepted |
| Evidence | Ticket or provider status that shows it |
| Owner | Who answers when it is questioned |
| Expiry | When it is re-judged; revoked findings can have a long one, fixtures a year at most |

## Large backlogs

Do not triage four hundred findings in one sitting. Group by rule and by path first; one noisy rule or one vendored directory often accounts for most of the count. Fix those at the rule level, rescan, and the remaining list is small enough to read. Assign the live-or-unknown group to the owning teams, with a deadline, because only they can say what a key is for.

## What a baseline matches

The project describes a baseline as any gitleaks report, and later scans ignore findings that match entries in it. Two consequences follow. A finding that moves, for example because the file is renamed or the line changes, may no longer match and will reappear as new; that is a nuisance, and the cure is to regenerate the baseline in a reviewed pull request, not to widen the config. And the baseline is only as private as the report it came from: it holds locations, so keep it in the repository only if the repository is private, and consider storing a fully redacted one.
