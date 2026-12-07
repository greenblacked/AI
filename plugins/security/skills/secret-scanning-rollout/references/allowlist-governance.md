# Allowlist governance

## Contents

- The three mechanisms
- Config examples
- Review checklist
- Expiry sweep
- Audit run

## The three mechanisms

| Mechanism | Granularity | Review | Expiry | Use for |
| --- | --- | --- | --- | --- |
| Baseline / `.gitleaksignore` | One finding, matched by fingerprint | A file change in a pull request | Record in a side table | Reviewed historical findings. The project marks `.gitleaksignore` experimental; check its current docs before depending on its format. |
| `[[allowlists]]` in `.gitleaks.toml` | A class: rule, path, regex or stopword | A config change | Comment with a date | False-positive classes, fixtures |
| `gitleaks:allow` comment | One line | Only the diff | None | One known fake value |

Config discovery order, as documented: `--config`, then `GITLEAKS_CONFIG` (a path), then `GITLEAKS_CONFIG_TOML` (the content), then `.gitleaks.toml` in the scan target. Check the order when the hook and CI disagree. A config that sets `useDefault = true` under `[extend]` keeps the built-in rules and adds yours.

## Config examples

```toml
[extend]
useDefault = true

[[allowlists]]
# review-by: 2027-06-01  owner: team-payments
description = "Fake keys in payment client test fixtures"
paths = ['''tests/fixtures/payments/.*''']
targetRules = ["generic-api-key"]
```

`targetRules` limits a global allowlist to named rules and the project documents it from v8.25.0; `[[rules.allowlists]]` as the per-rule form arrived in v8.21.0. Check your pinned version supports what you write. Within one allowlist, criteria combine with OR unless `condition = "AND"` is set; use AND when you mean "this path and this pattern", because OR with a path makes the whole path exempt. `stopwords` match the extracted secret, not the full line, and `regexTarget` selects secret, match or line.

## Review checklist

- Is the exception the narrowest one that works: one rule, one path, one pattern?
- Is the value provably not a credential, or provably revoked, with evidence?
- Does it name an owner and an expiry?
- Would a rule fix remove the need? If the same false positive appears twice, fix the rule.
- Does the path contain anything other than fixtures, now or plausibly later?

## Expiry sweep

Weekly, list allowlist and side-table entries past their date and open a ticket for each owner. A short script that reads the `review-by:` comments is enough.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail
today=$(date -u +%F)
found=0
while IFS= read -r line; do
  found=$((found + 1))
  d=$(printf '%s\n' "$line" | sed -E 's/.*review-by: ([0-9-]{10}).*/\1/')
  if [[ "$d" < "$today" ]]; then printf 'EXPIRED %s\n' "$line"; fi
done < <(grep -rn --include='.gitleaks.toml' -E 'review-by: [0-9]{4}-[0-9]{2}-[0-9]{2}' . || true)
printf 'dated entries found: %s\n' "$found"
```

## Audit run

Periodically run a scan with `--ignore-gitleaks-allow` and the baseline, to list every line that relies on an inline comment. Each one is either justified in the side table or removed.
