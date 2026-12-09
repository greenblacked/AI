# Inventory commands

## Contents

- Projects in scope, including nested folders
- Grants, per resource
- Addresses and forwarding rules
- Databases and Cloud Run ingress
- Security Command Center cross-check

Read when the Cloud Asset search is unavailable, returns too little, or you need the address and database half of the inventory. Every command here is read-only. Confirm flags against your gcloud version with `gcloud COMMAND --help`, because output fields differ between releases. Replace `PROJECT_ID` with each project in scope; the next section shows how to list them, including projects under nested folders.

## Projects in scope, including nested folders

A `parent.id` filter on `gcloud projects list` returns only projects whose direct parent is that folder or organisation, so it omits every project under a subfolder. Walk the folder tree instead.

```bash
# Ancestry-aware: every active project under the scope, at any depth.
# `project` prints projects/NNN; basename() leaves the number, which --project accepts.
gcloud asset search-all-resources --scope=folders/FOLDER_ID \
  --asset-types=cloudresourcemanager.googleapis.com/Project \
  --query='state:ACTIVE' --format="value(project.basename())"

# Fallback: recurse folders, then list the projects directly under each.
# A failed call returns non-zero so the caller sees the scope is incomplete.
walk() {
  local subs
  gcloud projects list --filter="parent.type=folder AND parent.id=$1" \
    --format="value(projectId)" || return 1
  subs=$(gcloud resource-manager folders list --folder="$1" \
    --format="value(name.basename())") || return 1
  for f in $subs; do
    walk "$f" || return 1
  done
}
walk FOLDER_ID

# Organisation entry: projects directly under the organisation, then each top-level folder
gcloud projects list --filter="parent.type=organization AND parent.id=ORG_ID" \
  --format="value(projectId)"
for f in $(gcloud resource-manager folders list --organization=ORG_ID \
    --format="value(name.basename())"); do
  walk "$f"
done
```

For an organisation, the Cloud Asset form takes `--scope=organizations/ORG_ID`. Any error during a walk, such as a failed `folders list`, makes the scope incomplete: report it as incomplete rather than using the partial list. The flags above were checked against gcloud 570.0.0 help; confirm them with `--help` on your version, and compare the project count with the resource hierarchy shown in the console. Needs `cloudasset.assets.searchAllResources` on the scope, or `resourcemanager.folders.list` on each folder and `resourcemanager.projects.get` on each project for the fallback. A project the caller cannot see is silently absent, so record the scope as incomplete when access is partial.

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

For 2nd gen functions, unauthenticated invocation is a `run.invoker` grant on the backing Cloud Run service, so the function-level policy alone can read clean for a public function. Replace the uppercase names with the real bucket, project, service, function and region; list the resources first with the matching `list` command. Buckets using legacy object ACLs can expose objects with no public IAM member, so a bucket with clean IAM still needs an ACL check; do not limit it to buckets the IAM search flagged. A bucket with uniform bucket-level access enabled ignores ACLs, so only the other buckets need it.

```bash
# Every bucket in the project and its access mode
gcloud storage buckets list --project=PROJECT_ID --format=json \
  | jq -r '.[] | [.name, (.uniform_bucket_level_access // .iamConfiguration.uniformBucketLevelAccess.enabled // "unknown" | tostring)] | @tsv'

# For each bucket where the mode is false or unknown: list objects with their ACLs
gcloud storage objects list "gs://BUCKET/**" --project=PROJECT_ID --format=json \
  | jq -r '.[] | select(any(.acl[]?; .entity | test("^(allUsers|allAuthenticatedUsers)$"))) | .name'
```

The bucket JSON field names and whether `objects list` returns the `acl` array vary by gcloud version and output format, so read one full bucket and one full object listing first and adjust the `jq` paths; an object with no `acl` key is unread, not clean, because the caller may lack `storage.objects.getIamPolicy`; use `gcloud storage objects describe gs://BUCKET/OBJECT --format=json` per object. Listing every object is slow and costs operations on a large bucket. If you sample instead, state in the report that object-ACL coverage is incomplete for that bucket, name how many objects were checked of the total, and do not call it clean: one object's ACL says nothing about the others. Enforced public access prevention stops a bucket serving public ACLs, so a bucket with it enforced needs no ACL check. Also check the bucket default object ACL (`gcloud storage buckets describe gs://BUCKET --format=json`, read the default object ACL field), which decides who can read objects written later.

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
