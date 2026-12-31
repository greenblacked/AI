# CI jobs and hooks

## Contents

- Principles
- GitHub Actions job
- GitLab CI job
- Pre-commit configuration
- Exit codes and reports
- Checks

## Principles

Fetch full history, scan the range the change adds, pass the baseline, redact, and make the job required. The project documents `--log-opts` for a commit range, for example `gitleaks git --log-opts="--all commitA..commitB" path`. Pin the tool version and verify its checksum from the release page rather than piping a downloaded script into a shell; this repository's own rule is the same.

## GitHub Actions job

Replace `VERSION` and `SHA256` with the release you have reviewed and its published checksum; they are deliberately not filled in here because the value must come from the release page you checked. The action reference must be pinned to a full commit SHA with its release tag in a comment.

```yaml
name: secret-scan
on:
  pull_request:
permissions:
  contents: read
jobs:
  gitleaks:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    env:
      GITLEAKS_VERSION: VERSION
      GITLEAKS_SHA256: SHA256
    steps:
      - uses: actions/checkout@PINNED_SHA # vX.Y.Z
        with:
          fetch-depth: 0
          persist-credentials: false
      - name: Install gitleaks
        run: |
          set -Eeuo pipefail
          curl -sSfL -o gl.tgz "https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz"
          echo "${GITLEAKS_SHA256}  gl.tgz" | sha256sum -c -
          tar -xzf gl.tgz gitleaks
      - name: Scan the commits this pull request adds
        env:
          BASE_SHA: ${{ github.event.pull_request.base.sha }}
          HEAD_SHA: ${{ github.event.pull_request.head.sha }}
        run: |
          set -Eeuo pipefail
          ./gitleaks git --redact --no-banner --baseline-path .gitleaks/baseline.json \
            --report-format sarif --report-path gitleaks.sarif \
            --log-opts="${BASE_SHA}..${HEAD_SHA}" .
```

Check the asset name against the release page before use; naming has varied between releases. Upload the SARIF only to a private location, since even a redacted report names locations.

## GitLab CI job

```yaml
secret-scan:
  stage: test
  image:
    name: zricethezav/gitleaks:PINNED_TAG@sha256:PINNED_DIGEST
    entrypoint: [""]
  variables:
    GIT_DEPTH: "0"
  script:
    - gitleaks git --redact --no-banner --baseline-path .gitleaks/baseline.json --log-opts="${CI_MERGE_REQUEST_DIFF_BASE_SHA}..${CI_COMMIT_SHA}" .
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
```

The image's entrypoint is `gitleaks`, so the job clears it; otherwise the runner passes its shell to gitleaks and the job fails before the script runs. Confirm the image name and the available tags in the project's own documentation before pinning; replace the tag and digest with the ones you verified. Make the job required through the project's merge request approval and pipeline-success settings.

## Pre-commit configuration

```yaml
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: vX.Y.Z   # the release you pinned for CI
    hooks:
      - id: gitleaks
```

Then `pre-commit install`. Skipping a single commit is `SKIP=gitleaks git commit`. Use the same revision as CI so the two cannot disagree about a finding.

## Exit codes and reports

The default exit code is 1 when leaks are found and 0 when none are; `--exit-code` changes the leak code, which is how report-only mode is done in a pipeline that cannot mark a job as allowed to fail. Formats available through `--report-format` are json, csv, junit, sarif and template.

## Checks

- Open a throwaway branch, commit an obviously fake token shaped like a vendor key, and confirm the hook and the job both fail. Delete the branch afterwards.
- Confirm the job name appears in the required checks list of the branch protection.
- Confirm the job log contains no secret value.
