# Inventory commands

Read when the Cloud Asset search is unavailable, returns too little, or you need the address and database half of the inventory. Every command here is read-only. Confirm flags against your gcloud version with `gcloud COMMAND --help`, because output fields differ between releases. Replace `PROJECT_ID` with each project in scope (`gcloud projects list --filter="parent.id=FOLDER_OR_ORG_ID"`).

## Grants, per resource

```bash
# Bucket
gcloud storage buckets get-iam-policy gs://BUCKET --format=json \
  | jq '.bindings[]? | select(.members[]? | test("^(allUsers|allAuthenticatedUsers)$"))'

# Project-level policy
gcloud projects get-iam-policy PROJECT_ID --format=json \
  | jq '.bindings[]? | select(.members[]? | test("^(allUsers|allAuthenticatedUsers)$"))'

# Cloud Run service
gcloud run services get-iam-policy SERVICE --region=REGION --project=PROJECT_ID --format=json

# Cloud Functions
gcloud functions get-iam-policy FUNCTION --region=REGION --project=PROJECT_ID --format=json
# 2nd gen functions: also check the backing Cloud Run service (same name by default)
gcloud run services get-iam-policy FUNCTION --region=REGION --project=PROJECT_ID --format=json
```

For 2nd gen functions, unauthenticated invocation is a `run.invoker` grant on the backing Cloud Run service, so the function-level policy alone can read clean for a public function. Replace the uppercase names with the real bucket, project, service, function and region; list the resources first with the matching `list` command. Buckets using legacy object ACLs can expose objects without a public IAM member; `gcloud storage objects describe` on a sample object shows its ACL, and a bucket with uniform bucket-level access enabled ignores ACLs. Check which mode each flagged bucket uses.

## Addresses and forwarding rules

```bash
gcloud compute addresses list --project=PROJECT_ID \
  --format="table(name,address,addressType,status,users.list():label=USERS)"
gcloud compute forwarding-rules list --project=PROJECT_ID \
  --format="table(name,IPAddress,loadBalancingScheme,region.basename())"
gcloud compute instances list --project=PROJECT_ID \
  --format="table(name,zone.basename(),networkInterfaces[].accessConfigs[0].natIP,networkInterfaces[].ipv6AccessConfigs[0].externalIpv6:label=EXTERNAL_IPV6)"
```

Both `addresses list` and `forwarding-rules list` cover global and all regions by default. Keep rows whose `addressType` is `EXTERNAL` and whose `loadBalancingScheme` starts with `EXTERNAL`. An instance row with a `natIP` or an external IPv6 address has an ephemeral or reserved external address. Pair every hit with its firewall rules (`gcloud compute firewall-rules list`) before ranking: the address is the door, the rule decides whether it opens.

## Databases and Cloud Run ingress

```bash
gcloud sql instances list --project=PROJECT_ID \
  --format="table(name,region,ipAddresses[].type.list(),settings.ipConfiguration.authorizedNetworks[].value.list())"
gcloud run services describe SERVICE --region=REGION --project=PROJECT_ID \
  --format="value(metadata.annotations)"
```

A Cloud SQL instance with a `PRIMARY` address type has a public IP; an authorized network of `0.0.0.0/0` makes it reachable from anywhere. The Cloud Run ingress and invoker-check settings appear in the service description; field and annotation names vary by API version, so read the full `--format=yaml` output once and pick the fields from that.

## Security Command Center cross-check

`gcloud scc findings list` takes `--organization`, `--filter` and `--source`. Finding categories and class values change between tiers and releases; confirm them in the current finding-classes documentation and list the categories in your own organisation before writing a filter.
