# Persistence checks in Cloud Audit Logs

Read at step 3 of `SKILL.md`. Search the admin activity log across the whole exposure window, starting at the earliest publication time and not at detection time.

Admin Activity audit logs are always written and cannot be disabled. `google.iam.admin.v1.CreateServiceAccountKey` and `SetIamPolicy` are admin-write methods and appear there. Read the method names that actually occur in your logs before relying on a filter.

## Sweep order

1. Key creation: method names containing `CreateServiceAccountKey`, by the compromised principal or on any service account. A key created on a different, more privileged account is the commonest second foothold.
2. Service account creation: `CreateServiceAccount`, followed by policy changes naming the new account.
3. Policy changes: `SetIamPolicy` at project, folder and organisation scope. Diff the bindings against the last known good policy (infrastructure code state in `iac-review`'s terms), looking for external members and broad roles.
4. Impersonation and token minting: bindings that let one identity act as or mint tokens for another, then token-generation calls (`GenerateAccessToken`) from unfamiliar addresses. Those entries are IAM Credentials Data Access logs, which exist only if that logging was enabled.
5. Compute, functions, scheduled jobs and build triggers created in the window and running as a privileged account.
6. Logging edits: sink creation or deletion, exclusion filters and retention changes.

## Judging an entry

Because stolen-token activity is recorded under the real principal, compare `authenticationInfo.serviceAccountKeyName` (which key authenticated), `serviceAccountDelegationInfo` (impersonation), source address, user agent and time of day with the account's normal pattern. Label each entry observed, inferred or assumed, as in `intrusion-timeline`, and hand the confirmed set there.

## Gaps to state

Data access logs are mostly off by default, so absence of read entries is not evidence of no reads. Say this in the write-up and rotate accordingly in step 6.
