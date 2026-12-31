# Google Cloud commands for containment and replacement

Run these only after reading the gates in `SKILL.md`. Every command changes the account under investigation. Replace the example values, which are marked EXAMPLE, with the ones you recorded in step 1.

Checked against gcloud 570 help, December 2026; re-check with `--help`. The 30-day undelete limit, the 60-day binding purge and the Deny Admin requirement come from the IAM documentation; confirm current values there. One thing to confirm in the current documentation before relying on it: whether tokens minted before a disable are accepted again after `enable`, which is why `SKILL.md` gates re-enabling on the token lifetime.

## Contain

```bash
gcloud iam service-accounts disable EXAMPLE_SA@EXAMPLE_PROJECT.iam.gserviceaccount.com
gcloud iam service-accounts keys list --iam-account=EXAMPLE_SA@EXAMPLE_PROJECT.iam.gserviceaccount.com --managed-by=user
gcloud iam service-accounts keys disable EXAMPLE_KEY_ID --iam-account=EXAMPLE_SA@EXAMPLE_PROJECT.iam.gserviceaccount.com
```

Record the numeric unique ID before anything is deleted: `gcloud iam service-accounts describe EXAMPLE_SA@EXAMPLE_PROJECT.iam.gserviceaccount.com --format='value(uniqueId)'`.

## Replace

Re-enable only after the token lifetime has passed since the disable. The documented order is create if needed, deploy everywhere the old key ran, confirm it works, then delete the old key. Write the new key straight into the secret manager through a pipe so no key file lands on the responder's disk.

```bash
gcloud iam service-accounts keys create /dev/stdout --iam-account=EXAMPLE_SA@EXAMPLE_PROJECT.iam.gserviceaccount.com | gcloud secrets versions add EXAMPLE_SECRET --project=EXAMPLE_PROJECT --data-file=-
gcloud iam service-accounts enable EXAMPLE_SA@EXAMPLE_PROJECT.iam.gserviceaccount.com
gcloud iam service-accounts keys delete EXAMPLE_KEY_ID --iam-account=EXAMPLE_SA@EXAMPLE_PROJECT.iam.gserviceaccount.com
```

Creating and deleting keys needs a key-admin role on the project holding the account (documented as the service account key admin role). Confirm who holds it before containment, not during.

## Undelete, if the bake period was too short

Recovery works only within 30 days of deletion and takes the numeric unique ID, not the email. After 30 days the account is permanently removed and support cannot restore it.

```bash
gcloud iam service-accounts undelete EXAMPLE_NUMERIC_UNIQUE_ID
```

Role bindings for a deleted account remain for a limited period (documented as up to 60 days) and then are purged, so check they still exist after undeleting.

## Validation

After disabling, confirm from the workload side that authentication as the account fails with the expected error, and from the audit side that no successful token issuance for the account appears after the disable time.
