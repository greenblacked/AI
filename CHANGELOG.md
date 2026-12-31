# Changelog

All notable changes to this project are documented here. The format follows [Keep a
Changelog](https://keepachangelog.com/en/1.1.0/), and versioning follows [Semantic
Versioning](https://semver.org/spec/v2.0.0.html). A release is a git tag matching
`vX.Y.Z` plus the section below it; see [releasing a
version](docs/ci.md#releasing-a-version) for how one is cut.

## [Unreleased]

### Security

- `mutation-testing` pre-approves only `Read`, `Grep` and `Glob`, since it reads pull-request diffs and mutation reports other people wrote, and a planted instruction there could otherwise write test files unprompted.
- `/agent-diff-audit` tests an npm package name against the allowed pattern in the shell before it reaches `curl`, instead of checking it by eye only.

- Bound `unslop-ui` to a user-selected, read-only review and add contextual rendering,
  privacy and interaction checks informed by seven reviewed design resources. External
  installers, hooks and remote services are not shipped or invoked.

- Refuse a file under a plugin's `skills/` that belongs to no skill. Neither scanner read one, so a script in `skills/shared/` that a `SKILL.md` told the agent to run passed every check.
- `dmarc-report-reader` gives its parser with `python3 -c`, since `python3 -I` alone runs the report it is handed, has the parser open each archive itself rather than read it from a shell pipe, and prints only named, length-capped fields.
- `/agent-diff-audit` checks the characters of a package name before the name reaches a command.
- Five skills run `tsc`, `playwright`, `memlab` or `stryker` with `npx --no-install`, which never downloads a package though it may still use a global or cached copy, instead of teaching an unpinned `npx` fetch.
- The Grafana annotation and CrUX samples send their token or key in a header read from a file descriptor, so it appears in no argument list or URL, and the Grafana sample stops when its token is unset.
- Cisco's scan adds its offline data-flow analysis, lists medium findings in the log and counts each severity on the summary page. CodeQL also covers the shipped JavaScript and the workflows.

### Fixed

- The `ci-triage` bisect probe aborts the bisect when `BISECT_TEST_CMD` is still the placeholder, which would otherwise fail every commit and name a confident wrong one. Step 4 now says that `git bisect run` executes each commit's install scripts, build and tests under one approval.
- `build-cache-miss-hunt` no longer says its read-only grant covers editing.

### Added

- `product-screen-direction` returns a read-only direction brief and a layered review of a product screen. The design listing ceiling rises from 17,000 to 18,000 characters for the new skill.

- The `web` plugin, the thirty-first: web design and development, with four skills, the read-only `web-interface-reader` subagent for the source of a page or component, and a project kit under `motion-polish`: a stylesheet rule, a `PostToolUse` hook template that reports `transition: all` and a motion decision record.

- `agent-interface-design` skill in the web plugin: design tool-call rows, progress and stop, lasting approvals, failure states, AI disclosure and cost totals.

- `moodboard` skill in the web plugin: settle the visual direction with attributes and anti-attributes, annotated references, two or three directions and one anchor.

- `poster-design` skill in the web plugin: make one original static poster or art piece as PNG or PDF, with licences checked.

- `motion-polish` skill in the web plugin: decide whether product UI motion belongs, then tune and verify it.

- Existing design skills are extended with further checks and reference files, among them token files, reuse before building, the first screen and its peers, and repeat reviews.

- `unslop-ui` skill in the design plugin: review an app screen or component for eleven tells that make an interface look generated, such as colour left borders, restated help text, nested modals and mismatched skeletons, and return the smallest fix for each.

## [0.7.0] - 2026-12-14

### Changed

- Every agent under `.claude/agents/` now names the latest model by explicit ID rather than a bare alias, since an alias can resolve to an older release: `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5` and `claude-fable-5-2`. Efforts are unchanged. The shipped `family` plugin keeps the `sonnet` and `opus` aliases, which each provider resolves itself. The README agent table, `CLAUDE.md` and `docs/writing-agents.md` state the same IDs.

### Added

- `design-critique` skill in the design plugin: run a facilitated group critique of a design draft, with the question and the decision it feeds stated before anything is shown, the stage and out-of-scope feedback named, the designer presenting without defending, turns taken with seniors last, feedback phrased as observation, effect on the user goal and a question, critique kept apart from approval, and a written record of decisions and owners. A remote and asynchronous variant is in its reference file.

- `first-run-experience` skill in the design plugin: design the in-product flow from first sign-in to first value, starting from one named aha action and its time budget, cutting setup to what blocks that action, making the first screen a task, choosing between a checklist, a tour and sample data, and planning first-use empty states, permissions asked in context, resumable steps and the path for an invited teammate. Onboarding emails, new-hire onboarding and activation analysis route to their own skills.

- `dense-data-screen-layout` skill in the design plugin: lay out a table-heavy or list-heavy screen, covering column choice and order, table or card grid, density modes, filters that survive navigation, bulk actions across pages, pagination or infinite scroll and the empty and zero-results states. Chart choice, responsive reflow, forms and service dashboards route to their own skills.

- The `toolchain` plugin, the thirtieth: the DevOps toolchain tool by tool, with seven skills (`gitlab-ci-pipelines`, `jenkins-pipelines`, `spinnaker-pipelines`, `artifactory-repositories`, `sonarqube-quality-gates`, `chef-cookbooks` and `helm-releases`), the read-only `pipeline-definition-reader` subagent for a `.gitlab-ci.yml`, a Jenkinsfile or a Spinnaker pipeline JSON, and a project kit under `gitlab-ci-pipelines`: a path-scoped rule, a `PreToolUse` hook template that refuses a write adding `only:` or `except:` to a GitLab CI file, and a pipeline change record. A new plugin rather than more skills in `delivery` or `platform`: those own tool-neutral pipeline design and cloud estates, and a separate plugin stays installable alone. Its seven descriptions fit the runtime's default listing budget on their own, so `listing-budget.json` gains a `toolchain` ceiling of 6,000 characters, the README and `docs/` name `toolchain` beside `personal` and `iac` as fitting alone, and the recommended `skillListingBudgetFraction` moves from 0.5 to 0.55 because the marketplace listing now needs 0.502. `tests/test_kit_hooks.py` covers thirty hooks, the site gains a `toolchain` page look with its own palette and entrance, and both banners add the plugin.

- `prune-branches.yml`: a manual workflow that deletes the stale branches listed in `.github/prune-branches.tsv`, because cloud agent sessions cannot delete branches. It runs on `workflow_dispatch` on `main` only, with `contents: write` spent on deleting the listed refs and `pull-requests: read` on skipping open pull request heads. It validates every row first, deletes a branch only while it is still at its recorded SHA, never touches `main`, `dev`, `stage`, the default branch, a protected branch or an open pull request head, and defaults to a dry run. The list is the 83 branches the owner approved on 2026-11-24. `docs/ci.md` and `AGENTS.md` record it as the fifth bounded exception to "nothing here pushes from CI".

- `security-audit` in the `security` plugin: a generic, source-first audit of a whole codebase with no Cloudflare-specific checks, adapted from Cloudflare's security-audit skill (cloudflare/security-audit-skill at c1c8a8c, MIT, licence kept beside it). The body and companion files are the upstream text unchanged; the description and tool grant are this repository's. It maps trust boundaries and a coverage ledger, hunts with isolated sub-agents, validates every candidate independently, and writes `findings.json` and a report, running target code only in a sandbox with no network. The upstream companion guides, `report-schema.json` and the two findings validators come with it. The `security` listing ceiling in `listing-budget.json` rises from 27,000 to 28,000 characters for its description.

- `back-merge.yml`: once a promotion pull request has merged, it opens the pull requests that merge `stage` and `main` back down, `stage` into `dev` after a promotion into `stage`, and `main` into `stage` and `main` into `dev` after one into `main`. It runs on a `push` to `stage` or `main` only, and `scripts/back_merge.py` then asks GitHub which pull request the pushed commit belongs to and acts only when it is merged into that branch from this repository, from a `release/promote-dev-to-stage` or `release/promote-stage-to-main` head, with the pushed commit as its `merge_commit_sha`; anything else is a notice. Because a push has `GITHUB_REF` set to the branch, the `back-merge` environment limited to `stage` and `main` is effective, and the checkout is the protected branch's tip. Each pull request comes from a branch the job creates with `POST git/refs` at the pushed commit, `chore/back-merge-<source>-to-<destination>-<shortsha>`, using the App's token; it never moves, forces, reuses or deletes a ref, and the workflow token is `contents: read` only. It skips a pair that already has an open pull request or nothing to merge, and flags a conflict without resolving it. A GitHub App token in that environment is required, since pull requests made with `GITHUB_TOKEN` start none of the required checks: without it the job only prints a notice, and a bad key fails the job. `scripts/check_naming.py` gains `_PRE_RULE_COMMITS`, a list of released commits exempt from the subject rules by full 40-character SHA, holding only `5a91a7d`, so the first `stage` into `dev` back-merge passes `naming`. `docs/ci.md` says what to set up and how to resolve a conflict by hand.

### Removed

- `evals.yml`, its three locked model CLI clients and `scripts/install_eval_cli.py`, so no workflow reads a model key. Trigger scoring and the reviewer benchmark are run by hand with a signed-in CLI. Three benchmark cases that patched the removed files are gone, and a test now fails when a workflow reads a repository secret outside a reviewed list.

## [0.6.1] - 2026-11-17

### Security

- Require verified Terraform plan provenance and approved handling of plan data for IaC reviews. Keep raw values and sensitive identifiers out of review reports, and retain state backups under the backend's access and retention controls.
- Restrict credentialed pull request evaluations to same-repository PRs targeting protected `main`. Run the harness from the trusted event revision and handle candidate definitions and queries as data.
- Match accepted SkillSpector AE1 findings to their recorded evidence reasons and analysis phases. Reuse staging CI results only when the promotion checks can verify the matching tree and its successful runs.

### Fixed

- Reject symlinked legal files during skill packaging and reject unsafe skill names before writing portable exports.
- Bound nested rule-glob expansion during validation. Refresh reviewer benchmark fixtures to match the current code.

## [0.6.0] - 2026-11-06

### Added

- A common shape for every plugin: skills, at least one read-only reader subagent, and a project kit. The kit lives inside one skill's `assets/` and holds `rules/*.md` (a path-scoped rule copied into `.claude/rules/`), `hooks/<name>.json` with its `<name>.sh` (an opt-in hook template the user merges into their own settings) and `templates/*.md` (a document template). Plugins still never ship a hook that runs on install. The validator gains `plugin-root-entry` (an error for anything at a plugin root other than `.claude-plugin/`, `skills/`, `agents/` and `commands/`, compared case-sensitively, because Claude Code loads `hooks/`, `.mcp.json`, `monitors/` and whatever it adds next without a prompt) and widens `unscanned-component-path` from a list of component keys to allowlists: `plugin.json` may hold only `$schema`, `name`, `description`, `version`, `author`, `homepage`, `repository`, `license` and `keywords`, the marketplace top level only `$schema`, `name`, `description`, `owner` and `plugins` (`metadata.pluginRoot` redirects where plugins load, so `metadata` is out), and a marketplace entry only `name`, `source`, `category`, `tags`, `description`, `version`, `author`, `homepage`, `repository`, `license` and `keywords`. `scripts/definition_shims.py` enforces the same allowlists in the `security` workflow, so a new Claude Code component type fails closed. A `Plugins/` folder that differs from `plugins` only in case is `plugins-folder-case`. The validator also gains `kit-rule` and `kit-hook` (errors for a kit rule whose `paths:` does not parse, or a kit hook that is not valid, names a command outside `$CLAUDE_PROJECT_DIR/.claude/hooks/` or has no script beside it), and `plugin-incomplete`, a warning that fails strict validation for a plugin with no subagent or no complete kit. `template/` gains an agent template and a kit.

- Batch B of readers and kits, one per plugin for `languages`, `learning`, `linux`, `llm`, `observability`, `platform`, `product`, `research`, `smallbiz` and `techdocs`. Each plugin gains one read-only reader subagent with an eval set (`stack-dump-reader`, `interview-transcript-reader`, `journal-reader`, `schema-failure-reader`, `collector-metrics-reader`, `connection-table-reader`, `cancellation-note-reader`, `slurm-log-reader`, `receivables-reader` and `docs-search-log-reader`), and an opt-in project kit under one anchor skill: a path-scoped rule, a `PostToolUse` hook that reads the written file from disk and reports a defect (an unsafe site with no `SAFETY` contract, a rule with no reason, a relative `Exec` path, an open object schema, a pipeline with no `memory_limiter`, a sysctl ceiling with no evidence, a coded churn row with no quote, a batch script with no memory request, a lock with no date, a drift-map ignore with no reason) and a document template. The hooks are covered in `tests/test_kit_hooks.py` in both parser modes with a CPU budget, so the suite now runs twenty-one kit hooks. The paired skill delegates its bulky read to the reader, and `.github/skill-scan/cisco-policy.yaml` gains one scoped `ALLOWED_TOOLS_BASH_VIOLATION` entry per anchor skill.

- Batch C of project kits, one each for `coding` (`test-design`), `delivery` (`pipeline-hardening`), `design` (`distinctive-page-design`), `family` (`family-workflow`), `manager` (`decision-record`), `operations` (`runbook`), `personal` (`weekly-review`) and `security` (`security-review`), which leaves every plugin with a complete kit. Each is an opt-in rule, a `PostToolUse` hook that reads the written file from disk, and a template: fixed sleeps in tests, untrusted workflow fields expanded in a `run:` block, a bare `100vw` width, a waiver in a slice stage that is never waived, a decision record with fewer than two considered options, a runbook with no owner or last-verified date, a weekly review outside 3 to 5 commitments, and TLS verification switched off in a config file. `tests/test_kit_hooks.py` covers the twenty-nine hooks, and each hook refuses a file above 1 MiB. The `decisions-template.md` of `distinctive-page-design` and the two ADR templates of `decision-record` moved into `assets/templates/`.

### Changed

- `plugin-incomplete` is always a warning, so `make validate` and CI fail on a plugin added without a reader subagent or a complete project kit. The `PLUGIN_SHAPE_ENFORCED` toggle and the `notice` level it alone used are removed from `skillcheck`.
- The README is agents-first. Each plugin chapter now lists its `#### Subagents` before its `#### Skills`, with a one-sentence lead per subagent saying what to hand it and what it returns; "In one minute", "At a glance" and the Plugins lead explain how subagents, skills, commands and project kits fit together; and "How I work with agents" says the survey stage may run two `explorer`s on disjoint questions when the change rests on no outside claim. `scripts/check_readme.py` now expects the new section order, and a test fails the old Skills-first order.
- `weekly-review` no longer pre-approves `Write` or `Edit`: it reads messages, calendar entries and task items other people wrote, so it reads only and the review is returned in the reply or written at a prompt the user approves.
- The README is reordered so install comes first and the evidence comes before the catalogue: "In one minute", Install, "At a glance", "How I work with agents" (the build and verify loops as a diagram, with a table of each agent's model, effort and editing tools that `scripts/check_readme.py` checks against the agent's frontmatter and fails on when they disagree), "How quality is enforced" (every gate, what it catches and whether it feeds `ci` or `security`, and the dev, stage, main release flow as a diagram), then the plugin chapters. Each chapter's skills table is collapsed into `<details>` with the row text cut to its first sentence, and the section above the chapters is `## Plugins` rather than `## Skills`. The tools section is `## Other tools`, so `docs/using.md` and `docs/deepseek.md` link to `#other-tools`. The independence disclaimer and `NOTICE` no longer state that AI models were used: `NOTICE` drops its "Use of AI models" section and renumbers the sections after it. `scripts/check_readme.py` now reads a parenthesised count in a collapsed skills summary, such as `coding skills (29)`, against the plugin that ships them.
- The README is one chapter per plugin. Each has `#### Subagents`, `#### Skills`, `#### Commands` (only where the plugin ships commands) and `#### Project kit`, and the global Subagents and Commands sections are gone; the repository's own agents and commands sit under "Working on this repository". `scripts/check_readme.py` enforces the shape: the sections and their order, each subagent and command row in its own plugin's chapter, the kit table against the files under `assets/`, and a project kits column and count in the contents table.
- The catalogue site's menu below 64rem now opens as a drawer from the left edge over a dimmed backdrop, instead of a panel under the header. A tap on the backdrop, Escape or a link closes it, Tab stays inside it, and the page behind does not scroll while it is open. In the night and reactor themes the drawer is a raised surface with a soft edge, so it stands apart from the page.

## [0.5.2] - 2026-11-04

### Added

- The two skill scanners now read the subagent and command definitions as well as the skills: every `.md` below `agents/` or `commands/` in `plugins/*/` and `.claude/`, at any depth and in any case, following Claude Code's loader rather than the validator. Under `agents/`, anything other than a depth-one lowercase `<stem>.md` fails the run, a `README` included whatever its first line. Neither scanner has an agent or command type, so `scripts/definition_shims.py` wraps each file as a one-file skill and writes a `map.tsv` from shim id to source path. Cisco scans every definition on every run and the job counts them itself; SkillSpector scans the definitions a pull request changes, or all of them when the scan configuration, now including that script, changes, and the gate reports and matches findings against the real file. This covers the prompt-injection, exfiltration and obfuscation rules over a definition's instructions and frontmatter. It is not tool-grant analysis, which both scanners reserve for executable code. A `README.md` in a `commands/` folder is wrapped and counted like any command (Claude Code loads it as one, though the validator ignores it), with a minimal frontmatter added when it has none and its findings mapped back to the right line. A name outside the id pattern in those places fails the run, and so does a symbolic link or a submodule anywhere in the repository. The run also fails on a manifest that could load a definition from anywhere else: `agents`, `commands`, `skills` or `hooks` in a `plugin.json` or a marketplace entry, a marketplace `source` other than `./plugins/<plugin>`, or a manifest file in any other place. `make validate` fails on the first two (`unscanned-component-path`). The earlier statements that neither scanner reads these files are corrected in `docs/ci.md`, `.github/skill-scan/README.md`, `SECURITY.md` and `docs/best-practices.md`.

## [0.5.1] - 2026-11-03

### Added

- A weekly `dependency-advisories` job in `scheduled.yml` checks every package pinned in `.github/requirements/*.txt` against OSV through `scripts/check_lock_advisories.py`. Dependabot ignores that directory because a version edited into a hash-pinned lock breaks the install, so nothing else watched those locks for new advisories. A new advisory, an expired or invalid acceptance, or a lookup that could not complete turns the run red, naming the package and the advisory; a reviewed advisory is accepted in `.github/requirements/advisories-accepted.json` with a reason and an expiry no more than 180 days ahead. Packages behind an environment marker are audited too, which pip-audit does not do. A requirement line that is not a `name==version` pin fails the run instead of being skipped, an advisory id from OSV that is not plain fails closed, and the summary table renders third-party text in code spans.

## [0.5.0] - 2026-11-03

### Added

- `product-design` skill in the design plugin: builds a simplified, believable rendering of the user's own product for a hero, feature card, docs page, changelog or social card, as a still or a one-action scene handed to `motion-showcase` for capture. Written from scratch; the idea of a skill for faux product UI was prompted by Benji Taylor's Stageshow.

### Fixed

- The SkillSpector gate no longer fails on a scan that ran out of time. #365's dev → stage promotion failed `skillspector skill scan` with five new AE1 findings in `website-builder`, which had not changed, and a re-run passed. SkillSpector 2.13.1 raises AE1 for any referenced file whose inspection ended partial, including when one of its wall-clock budgets runs out on a stalled runner, and `scripts/skill_scan_gate.py` keyed AE1 without its reason. The gate now treats a report that records reason code `runtime_limit` as incomplete rather than as findings, and never matches it against the accepted list. Its first pass lists such skills and exits 3. The gate step in `security.yml` rescans each of them on its own, one at a time, and its final pass fails any that runs out of time again as an incomplete scan. Content-driven AE1 findings (`static_parse_limit`, `obfuscated_instruction_text`) still go through the accepted list unchanged.

### Security

- `distinctive-page-design` no longer pre-approves `Edit` or `Write`: writing the decision record and the page files now asks first. The skill reads briefs, captures and brand material it did not write, and now hands the product visual to `product-design`, which reads third-party design files and screenshots, so a planted instruction in that input could otherwise reach a pre-approved write.

- The two hashed scanner installs in `.github/requirements/` are regenerated through uv's resolver with the fixed versions of the dependencies that had advisories against them, instead of the hand-edited pins of Dependabot's #362, which broke both installs. `skill-scanner.txt` (Cisco skill-scanner 2.3.1) moves certifi to 2026.10.18 (GHSA-6q48-6c7w-9gw2), filelock to 4.2.1 (GHSA-v4x8-3wr5-3wq8) and litellm to 1.100.4 (GHSA-g5ff-637f-6q2m, fixed in 1.95.0; 1.100.4 is the first release past it without GHSA-7hp6-4w63-5g45), which brings in boto3, botocore, s3transfer, jmespath, python-dateutil, six and pydantic-settings; its anyio was already at 4.14.2. `skillspector.txt` (SkillSpector f3b25697) moves certifi to 2026.10.18, urllib3 to 2.8.0 (GHSA-8988-9cw3-xx77, GHSA-vxq7-64xx-v4gw, GHSA-gh4c-6fx4-qh6g), anyio to 4.14.2 (GHSA-82r6-8w77-94w6, GHSA-5p39-cfhj-2xmp, GHSA-3w57-8xmc-8v26), langgraph-sdk to 0.4.6 (GHSA-fvww-7h3r-vfhp, GHSA-3fx2-cqw9-xr3c), and langgraph to 1.2.14, the first release that requires that sdk. No advisory was reachable from either job, which runs static analysers only and no LLM. Every newly chosen release is at least seven days old, and each file's header now records the `--upgrade-package` pins so its documented regeneration reproduces it. `.github/dependabot.yml` ignores every dependency in that directory, because a line edited into a hash-pinned file breaks the install (for `site-browser.txt`, whose playwright and pytest pins must also match `ci.yml`, as much as for the two generated scanner locks); advisories still raise alerts, and `.github/skill-scan/README.md` says how to clear one.

## [0.4.1] - 2026-11-02

### Security

- `security.yml` scans the shipped skills with two third-party agent-skill scanners, Cisco's cisco-ai-skill-scanner 2.3.1 and NVIDIA's SkillSpector 2.13.1, in two new jobs the `security` gate requires. Each fails only on a high or critical finding that is not in a baseline reviewed by hand: a policy of file-scoped suppressions for Cisco that expire on 2027-05-02, and for SkillSpector a list of accepted findings keyed on rule, path and matched text, judged by the new `scripts/skill_scan_gate.py` rather than by SkillSpector's own baseline, which any edit to a flagged file would reopen. The triage of the current tree found 17 Cisco and 222 SkillSpector high or critical findings; all but one were false positives or deliberate procedure, and the one real finding, the state guard in `test-order-bisect` printing environment values, was fixed in #356 so that it reports only the names of changed variables. The guard's remaining snapshot line still matches SkillSpector's E2 rule and is accepted by design. Both jobs hold `contents: read` only, install hashed wheels into virtual environments of their own (SkillSpector from a checked commit, since it is not on PyPI), run no LLM or cloud analyser, and keep their full SARIF and JSON reports as run artifacts. Cisco scans every skill on every run; SkillSpector scans the skills a pull request changes (every skill when the pull request changes the scan configuration) and every skill on other events, and the gate also fails a report that says it left a file entirely uninspected. Neither tool reads subagent or command files, and pattern scanners are one layer of review rather than proof that a skill is safe; `.github/skill-scan/README.md` sets out the triage rule and how to refresh a baseline. `docs/ci.md`'s local `ruff` pin now matches the workflow's 0.16.10.

## [0.4.0] - 2026-11-02

### Added

- An independently installable `iac` topic with Terraform module contract, module regression test and reviewed-plan apply pipeline skills. The usage guide connects them to existing scaffolding, state repair, adoption, upgrades and security review without moving those skills. Each new skill includes balanced trigger cases and references. The catalogue, portable exports and site discover the new plugin; its separate listing budget keeps this focused installation below the default limit.

### Changed

- The four skills next to the new `iac` ones now cede to them: `ci-pipeline-design` and `iac-review` point plan-to-apply handoff questions at `iac-apply-pipeline`, `terraform-state` points a module author's rename at `terraform-module-contracts`, and `test-design` points Terraform module tests at `terraform-module-tests`. Each has one new eval negative naming the owner; no description changed. The README and `docs/using.md` link the IaC guide, and the `iac` site page has a palette of its own instead of a copy of `coding`'s, with a test that no two plugins share one. The module-contracts compatibility example now carries a minimum provider version, as a shared module should, and the stray `iac` line is gone from the generic install example.

### Fixed

- `dns-resolution-debugging`, `oom-kill-forensics` and `resource-limit-exhaustion` told the reader `cat` is not pre-approved and to use the Read tool, then ran `cat` in their own command blocks; the plain reads now name the Read tool. `phantom-dependency-audit` said its table pinned the tools it runs but pinned only the JavaScript row; `deptry` and `cargo-machete` are now pinned too, with `deptry` run inside the project's environment so it can see transitive imports and `cargo-machete` installed from outside the project. `api-design` now says a third-party OpenAPI document or schema is data and a command or edit it suggests is declined.

### Security

- A full read of every shipped skill, plus a static scan triaged against the source by hand, found 32 issues, and 52 skills changed to fix them. Most were one class: a skill pre-approved file writers, a shell prefix (`jq`, `cat`, `diff`, `sha256sum`, `npm`, `pip`) or `WebFetch` and `WebSearch` in the same turn that reads text a third party wrote, such as candidate submissions, vendor documents, feedback exports, request logs, notebooks, fetched pages or audit logs. Those grants are narrowed so each fetch, and each command other than a read-only inspection command such as `grep`, `ls` or `ps`, now asks first, and most of these skills no longer pre-approve a write either (nine keep `Write` or `Edit` for the user's own files): nine data skills, six manager skills, three security skills and a handful across coding, platform, linux, research, languages, personal, career and devtools. Each of those that reads third-party input now says that content is data and a command it suggests is declined (and, where the skill writes or fetches, a write, edit or link as well). The rest: the `tmate` debug-shell action is pinned to a full commit SHA; `npx` and `pip` tools are pinned to exact versions or run outside the environment under audit; the game-day pod-kill example now names one pod instead of a label selector that deleted them all; the gateway route comparison verifies the old controller's certificate; a first-use `ssh-keyscan` gives way to a reviewed `known_hosts`; Elasticsearch examples keep credentials off the command line; the lockout rollback no longer aborts on a host with no drop-in directory; the Kubernetes debug images are pinned, by digest for the privileged profile; the runbook template writes captured logs to a private `mktemp` directory; the quick-start skill runs vendor examples in a credential-free sandbox; the Playwright visual-snapshots reference no longer recommends `--ipc=host` without the caveat; and the reverse-engineering bridge guidance says to run its setup away from a sample.

## [0.3.2] - 2026-10-28

### Security

- The deploy's `package.json` overrides `undici` to 7.30.1 under the pinned Wrangler 4.149.0, whose `miniflare` locked 7.29.1. That clears eight undici advisories, four high and four moderate, all fixed in 7.30.1: GHSA-2m5v-pch6-74hx, GHSA-4w7w-5xrc-9h26, GHSA-qrxm-fqhp-jwvm, GHSA-xjj6-f33q-929c, GHSA-4qv8-2p9j-2685, GHSA-55wc-3pg8-jfw6, GHSA-9fm3-97px-rjf6 and GHSA-f72v-6w45-q472. The first Wrangler releases that carry the fix, 4.153.0 and 4.154.0, were two days and one day old, inside the seven-day cooldown this repository applies before adopting a release. undici 7.30.1 was thirteen days old; it is the 7.30 line's patch release, a minor step from 7.29.1, adds no dependencies or install scripts, and is the exact version Wrangler 4.153.0's own `miniflare` pins. `scripts/check_wrangler_pin.py` now fails when an override is older than an exact version a locked package declares, so a later Wrangler bump cannot be quietly downgraded by it. Only the `undici` entry of the lockfile changed, with the integrity npm publishes, and `npm ci` accepts it unchanged on npm 10 and 11.

## [0.3.1] - 2026-10-27

### Changed

- The release attaches one `skills-vX.Y.Z.zip` holding every `.skill` archive, beside the portable bundle, instead of one asset per skill. The v0.3.0 run uploaded 517 archives plus the bundle, one request per asset, and was stopped by `HTTP 403: You have exceeded a secondary rate limit` after about 457, leaving a draft; two assets stay far below GitHub's documented limit on content-creating requests. The per-skill archives are still built, verified and served from the catalogue site.

### Fixed

- A `release.yml` re-run after a failed run no longer passes green with the release left as an unpublished draft. `gh release view` finds a draft by tag, so the re-run took the upload branch, which exits 0 and leaves the draft as it was. A found draft is now deleted (the tag stays) and the release created again from the tagged commit, never published as found, because a draft needs no tag and anyone with write access could plant one; the step also fails unless the release is public and holds exactly the two expected assets. A re-run uses the tagged commit's `release.yml`, so this recovery applies only to tags cut after this change.

## [0.3.0] - 2026-10-27

### Added

- `security-reviewer` subagent in `.claude/agents/`, run by `/ship` beside `reviewer` when a diff touches a workflow, a `permissions:` block, a token or secret, a new third-party action or tool, a new API write in a shipped script, a `workflow_run`, `schedule` or `pull_request_target` trigger, `.claude/settings.json` or a hook, the `allowed-tools` of a skill that reads third-party input, or anything credential-shaped or personal. It walks the `security-review` skill's classes against `AGENTS.md`'s Security considerations, states a reachable path, the impact and the smallest fix for each finding, holds no editing tools, and both verdicts must be `SHIP` before merge. Fable at medium effort, with an eval set at `.claude/agents/evals/security-reviewer.json`.
- `change-discipline` skill in the coding plugin: size a change into one of four tiers before the first edit, make it work test-first with the smallest edit, then make it right with per-function CRAP, new structural duplication and diff-scoped mutation gates on the changed code only, keep a ledger of each action with its evidence, and stop after two failed fixes that rest on the same assumption.
- `work-to-note` skill in the techdocs plugin: turn finished work into one durable note in a Markdown vault, choosing the note type or declining, following the vault's own standard and taxonomy, marking each claim as checked against a source, checked on a running system or not checked, never claiming an evidence level the work did not reach, registering the note in its folder index, and recording a recurring defect as a lesson-ledger entry. Ships `scripts/check_note.py`, a read-only standard-library checker for the frontmatter, evidence section and link rules.
- `source-grounded-prompts` skill in the llm plugin: write, check and revise the prompt that makes a source-grounded notebook assistant produce a deck, memo, study guide, audio-overview script or mind map, with a structured style spec, nine style families, a grounding block, a read-only checker (`check_grounding.py`) that lists figures and quotations found in no uploaded source, and a one-variable-per-run revision loop.
- `distinctive-page-design` skill in the design plugin: design a new marketing or landing page from its real content instead of the default a code model converges on, with a shape chosen by a six-axis fingerprint, a visual material chosen by visible scoring, a decision record written before building, and a read-only stdlib lint whose floor rules cannot be waived and whose taste rules need a reviewed reason.
- `family-history-research` skill in the personal plugin: trace a family through records with a research question, a coverage list and log, source and information classes, five proof levels with a matching plain-language label, and a read-only audit of the registers that rejects a conclusion stronger than its evidence.
- `motion-showcase` skill in the design plugin: turn a finished static design into a looping showcase (MP4 and GIFs, captured frame by frame on a fake clock) or into scroll-triggered animation in a site's own code, with the background untouched, a still-fidelity gate before any motion, and overflow, seam and silent-beat checks before encoding.
- `feature-recreation` skill in the coding plugin: build an original implementation of a feature observed in another product, with a behaviour spec written before the reference is opened, the two-role clean-room split for showing independent creation, a licence check on anything actually carried across, and a shipped result that never names the product it was modelled on.
- `reverse-engineering` skill in the security plugin: lawful reverse engineering of native binaries, APKs, JARs, JVM class files, live web apps' shipped bundles and smart TV and streaming platforms, with a static-before-dynamic workflow and an isolated-environment gate for untrusted targets.
- An analysis-bridge layer for the analysis skills: `reverse-engineering` gains `references/analysis-bridge-tooling.md` (connect, route a target, keep Evidence IDs, recover a stalled provider), and `docs/using.md` documents pinning `rea-agents@6.8.0`, reading `setup --dry-run` first, the Node version floors and the licence boundary.
- Six artifact-specific siblings beside `reverse-engineering`: `firmware-analysis` (containers, region inventory and update verification), `packaged-desktop-app-analysis` (Electron/ASAR, Node single executable, PyInstaller, bundled JVM and managed CIL), `wasm-analysis`, `app-bundle-analysis` (bundle layout, signing, entitlements, runtime family), `native-function-matching` (two-build diffing) and `analysis-efficiency` (cut engine cost without losing evidence).
- `apk-analysis` skill in the security plugin: an authorised APK, AAB or split set from signing identity and certificate lineage through manifest components to the method that answers the question, with an evidence checklist and summary-first dex reads.
- `cil-assembly-analysis` skill in the security plugin: read an authorised managed CIL (ECMA-335) DLL, EXE or Mono/Unity Managed assembly from the CLI header and target framework through the type list to the decompiled method and its IL, including async and iterator lowering, obfuscation signals and the boundary where IL2CPP is no longer managed code.
- `authorized-device-debloat` skill in the security plugin: identify ad and bloat packages on a smart TV or streaming box the operator owns, and remove them as reversible, logged steps with a backup, rollback commands and a factory-reset or reimage recovery path — with DRM and other people's devices explicitly out of bounds.
- `graphql-review` skill in the backend plugin: read a GraphQL schema and the operation that is slow, find the N+1 resolver and batch it, bound query depth, cost and list sizes, disable production introspection, authorize each field against the object rather than the root, and evolve the schema additively.
- `grpc-runtime-debugging` skill in the backend plugin: read a gRPC status code as a failure class, separate the client's view from the server's, trace deadline propagation, check keepalive, connection reuse and load balancing, and confirm the retry policy is not amplifying the failure.
- `packet-capture-triage` skill in the linux plugin: read a pcap or flow log as the subject — filter to one conversation, then read the handshake, retransmissions, resets, window and MSS, TLS alerts and DNS timing, and attribute the delay to the client, the network, the server or the application.
- `regex-safety-review` skill in the coding plugin: identify the regex engine and whether it backtracks, spot nested quantifiers, overlapping alternations and adjacent ambiguous repetition, demonstrate the worst case with a long near-miss input, and rewrite the pattern as a linear-time expression or a parser.
- `skillcheck` gains the `relative-bundled-script` error for a command that runs a script the skill ships by a path relative to the working directory, in `SKILL.md` and `references/*.md` (a path in command position counts only in a shell-tagged fence, and a command after `cd` into `${CLAUDE_SKILL_DIR}`, on the same line or a later line of the same fence, is left alone), and checks `${CLAUDE_SKILL_DIR}/…` pointers, fenced or not, for existence under `dangling-reference`. A directory named like a reference is skipped, and a symlink that does not resolve to a file (missing, looping or a directory) is reported as `dangling-reference`, instead of crashing the run.

### Changed

- Retiered the repository's own subagents in `.claude/agents/`: `explorer` to Haiku at high effort, `investigator` to Opus at medium effort, `implementer` to Sonnet at medium effort, and `reviewer` to Opus at medium effort (it had Fable and no effort line). `CLAUDE.md`, `AGENTS.md`, `/ship`, the README and `docs/writing-agents.md`'s tier tables follow.
- `scripts/run_review_benchmark.py` takes `--agent NAME` (default `reviewer`) and reads cases from `.claude/agents/benchmarks/<NAME>/`; `security-reviewer` gets the read-only subset of the allowlist and a brief without the invitation to run the gates, plus two cases (an oversized grant with a `${{ }}` title injection, and a clean timeout bump).
- `/ship` re-evaluates its security triggers against the final diff after any stage 6 fix and runs a fresh `security-reviewer` beside `reviewer` when one matches; merge needs every applicable verdict `SHIP` on the final head.
- `website-builder` gains a landing-page reference: extra intake, page structure, layout patterns, conversion copy, content realism, a ship list and the indexing decision.

### Fixed

- `relative-bundled-script` reads an unprompted line in a `console` or `shell-session` fence as output, and reads `$ cd "${CLAUDE_SKILL_DIR}"` there as a directory change, so an accurate transcript is no longer rejected.
- `relative-bundled-script` scopes a `cd` into `${CLAUDE_SKILL_DIR}` to its own subshell and ends it at the next `cd`, and reads a `#` inside quotes as text rather than a comment, so a relative run after either no longer passes unreported.
- `skillcheck` reads a quoted frontmatter value strictly, as a YAML parser does: the first unescaped closing quote ends it, and a quote that does not close on its line, text after the closing quote (a non-breaking space included), or `#` with no space before it, or a double-quoted escape outside `\\`, `\"`, `\n`, `\t` and `\u` plus four hex digits, is `ambiguous-yaml`. `"a "quoted" word"` and `'it's here'` used to validate clean and fail on upload, and a trailing `# comment` after a quoted value was kept as part of it.

### Security

- `work-to-note`, `family-history-research` and `ci-triage` run their bundled scripts from `${CLAUDE_SKILL_DIR}` rather than a path relative to the working directory, where a file the project or a bisected commit holds at the same path would run in their place.

## [0.2.2] - 2026-10-24

### Fixed

- Two prose typos in skill text: a stray comma in the `architecture-diagrams` D2 reference's install sentence, and a sentence fragment in `k8s-triage`'s rollout-timing check.

## [0.2.1] - 2026-10-23

### Changed

- The catalogue site's theme switch now changes the page at once and animates only the switch: the radial reveal, the dip and the cross-fade are gone, the knob slides 20px over 300ms, and a change made in another tab or restored from the back/forward cache is followed.

## [0.2.0] - 2026-10-23

### Added

- Add the `growth` plugin, for marketing, growth and content operations, with twenty skills: `attribution-sanity-check`, `campaign-preflight`, `campaign-tagging-standard`, `community-health-review`, `community-moderation-policy`, `content-brief-from-serp`, `content-pruning-audit`, `content-refresh-triage`, `contributor-funnel`, `customer-story-production`, `deliverability-triage`, `devrel-impact-review`, `email-authentication-rollout`, `lead-quality-loop`, `lifecycle-sequence-design`, `low-traffic-page-testing`, `message-match-audit`, `paid-search-waste-audit`, `programmatic-seo-gate` and `sending-domain-warmup`.

- Add nine skills to the `llm` plugin: `agent-architecture-choice`, `agent-memory-design`, `context-compaction`, `llm-batch-processing`, `llm-classifier-design`, `llm-latency-budget`, `llm-provider-resilience`, `output-filter-calibration` and `tool-result-shaping`.

- Add six skills to the `security` plugin: `compromise-evidence-preservation`, `credential-stuffing-response`, `detection-engineering`, `intrusion-timeline`, `tenant-isolation-testing` and `vulnerability-disclosure`.

- Add the `research` plugin, for scientific and research engineering, with nineteen skills: `array-chunking-layout`, `batch-effect-audit`, `checkpoint-restart-design`, `convergence-study`, `fair-method-comparison`, `floating-point-error-hunt`, `hpc-resource-sizing`, `monte-carlo-run-length`, `nan-origin-trace`, `nondeterminism-bisect`, `nonindependence-audit`, `out-of-core-dataset-handling`, `paper-statistics-review`, `parallel-filesystem-hygiene`, `parallel-scaling-study`, `reproducible-analysis-environment`, `slurm-job-failure-triage`, `sweep-campaign-management` and `unit-mismatch-audit`.

- Add the `learning` plugin, for learning, teaching and knowledge work, with sixteen skills: `domain-ramp-up`, `exam-prep-plan`, `exercise-design`, `learn-new-technology`, `literature-scan`, `mentoring-cycle`, `paper-reading`, `paper-reproduction`, `reading-backlog`, `shadow-reverse-shadow`, `skill-acquisition-plan`, `tacit-knowledge-elicitation`, `teaching-pairing`, `team-training-curriculum`, `training-effectiveness-check` and `workshop-design`.

- Add six skills to the `manager` plugin: `headcount-case`, `inherited-team-audit`, `oncall-health-review`, `reorg-design`, `team-skills-matrix` and `tech-debt-case`.

- Add twenty skills to the `gamedev` plugin: `automated-playthrough`, `economy-exploit-response`, `game-accessibility-pass`, `game-audio-mix`, `game-compat-matrix`, `game-desync-forensics`, `game-input-mapping`, `game-load-times`, `game-memory-budget`, `game-patch-size`, `game-server-rollout`, `handheld-pc-readiness`, `loot-odds-verification`, `matchmaking-tuning`, `mod-support-design`, `npc-behaviour-debugging`, `physics-glitch-triage`, `procgen-seed-testing`, `scene-merge-conflicts` and `shader-compile-stutter`.

- Add the `embedded` plugin, for embedded, IoT and hardware-adjacent software, with twenty skills: `ble-connection-debug`, `brick-recovery`, `device-clock-handling`, `device-telemetry-design`, `device-trust-anchors`, `field-failure-triage`, `fieldbus-debug`, `firmware-code-review`, `flash-storage-durability`, `fleet-provisioning`, `hard-fault-triage`, `memory-footprint-budget`, `mqtt-session-debug`, `ota-fleet-rollout`, `ota-update-safety`, `rtos-concurrency-hunt`, `serial-bus-debug`, `sleep-current-hunt`, `sleep-wake-bug-hunt` and `watchdog-design`.

- Add the `observability` plugin, for observability engineering, with twenty skills: `alert-backtest`, `broken-trace-hunt`, `business-metric-alerting`, `cardinality-incident-response`, `change-event-correlation`, `collector-backpressure-triage`, `continuous-profiling-rollout`, `dependency-reliability-ledger`, `latency-histogram-design`, `log-volume-reduction`, `missing-metrics-hunt`, `otel-collector-pipeline-review`, `otel-semconv-upgrade`, `service-dashboard-rebuild`, `slow-dashboard-fix`, `synthetic-monitoring-design`, `tail-sampling-tuning`, `telemetry-migration`, `telemetry-redaction-audit` and `trace-latency-analysis`.

- Add the `databases` plugin, for database engineering in depth, with twenty skills: `clickhouse-parts-triage`, `connection-storm-recovery`, `deadlock-analysis`, `failover-client-hardening`, `index-pruning`, `innodb-purge-lag`, `integer-key-exhaustion`, `lock-queue-triage`, `postgres-full-text-search`, `redis-memory-triage`, `search-mapping-design`, `search-relevance-tuning`, `shard-allocation-triage`, `sqlite-in-production`, `table-partitioning`, `timeseries-retention-downsampling`, `typeahead-search-design`, `vacuum-bloat-triage`, `vector-index-tuning` and `xid-wraparound-defense`.

- Add the `linux` plugin, for Linux and systems administration, with twenty skills: `boot-failure-recovery`, `disk-failure-replacement`, `disk-full-triage`, `dns-resolution-debugging`, `firewall-rule-tracing`, `high-load-triage`, `kernel-crash-forensics`, `kernel-update-safety`, `linux-lockout-recovery`, `mtu-blackhole-hunt`, `oom-kill-forensics`, `permission-denied-triage`, `private-ca-trust-distribution`, `resource-limit-exhaustion`, `scheduled-job-debugging`, `ssh-access-debugging`, `systemd-unit-failure`, `time-sync-repair`, `tls-handshake-debugging` and `volume-resize`.

- Add the `languages` plugin, for problems that belong to one runtime or toolchain, with twenty skills: `cpp-sanitizer-triage`, `dotnet-memory-growth`, `dotnet-threadpool-starvation`, `go-gc-tuning`, `go-goroutine-leak`, `go-race-triage`, `jvm-classpath-conflict`, `jvm-gc-tuning`, `jvm-oom-triage`, `jvm-thread-dump-triage`, `native-core-dump-analysis`, `native-linking-errors`, `node-memory-leak`, `node-module-format-errors`, `python-import-failures`, `python-memory-growth`, `python-native-wheel-failures`, `python-typing-migration`, `rust-unsafe-review` and `typescript-strictness-migration`.

- Add the `backend` plugin, for backend and distributed-systems correctness, with twelve skills: `consumer-lag-triage`, `distributed-lock-audit`, `event-schema-evolution`, `hot-partition-hunt`, `overload-protection`, `rate-limiter-design`, `saga-design`, `scheduled-job-reliability`, `search-index-sync`, `timeout-and-retry-budget`, `transaction-race-hunt` and `webhook-integration`.

- Add six skills to the `career` plugin: `raise-negotiation`, `severance-negotiation`, `managing-up`, `technical-interview-prep`, `take-home-assignment` and `interview-retrospective`.

- Add the `smallbiz` plugin, for freelancing and small-business operations, with twenty skills covering rates and quotes (`billing-rate-calculation`, `fixed-price-quote`, `retainer-design`, `statement-of-work`, `prospect-qualification`), delivery and scope (`scope-creep-response`, `stalled-project-recovery`, `subcontract-client-work`, `client-offboarding`, `estimate-actuals-review`, `client-profitability-review`), getting paid (`invoice-hygiene`, `late-payment-chase`, `invoice-dispute-resolution`, `services-agreement-checklist`) and the books (`monthly-bookkeeping-close`, `cashflow-forecast-13-week`, `finance-separation-cleanup`, `tax-set-aside`, `year-end-tax-pack`). Procedure, not professional advice.

- Add the `devtools` plugin, for developer tooling and build systems, with ten skills: `git-history-recovery`, `git-history-purge`, `branch-rebase-repair`, `affected-build-selection`, `build-cache-miss-hunt`, `slow-build-profile`, `dependency-resolution-conflict`, `phantom-dependency-audit`, `partial-release-recovery` and `benchmark-methodology`.

- Add eleven experiment and machine-learning skills to the `data` plugin: `experiment-design`, `experiment-readout`, `srm-diagnosis`, `switchback-test-design`, `causal-inference-review`, `forecast-backtesting`, `feature-leakage-audit`, `model-error-analysis`, `serving-skew-replay`, `model-drift-monitoring` and `notebook-to-production`. The plugin's description and tags now cover experiments and machine learning.

- Add the `platform` plugin, for cloud and platform engineering, with twenty-two skills. Cluster and IaC: `apiserver-pressure`, `spot-readiness`, `connection-exhaustion-hunt`, `k8s-network-policy`, `gateway-api-migration`, `k8s-storage`, `monolith-state-split`, `brownfield-iac-adoption`, `iac-version-upgrade`, `ephemeral-environments` and `resource-decommission`. Cloud foundations: `bootstrap-dependency-audit`, `ip-exhaustion-recovery`, `data-transfer-forensics`, `dns-operations`, `intermittent-502-hunt`, `workload-identity`, `db-major-upgrade`, `db-replication`, `restore-canary`, `cdn-configuration` and `commitment-planning`. `cost-review`, `secret-rotation`, `pipeline-hardening`, `disaster-recovery-exercise` and `k8s-triage` now cede the topics these skills own.

- Add the `product` plugin, for evidence-led product management and go-to-market, with twenty-two skills. Discovery and pricing: `jobs-timeline-interview`, `request-triage`, `fake-door-test`, `concierge-mvp`, `design-partner-program`, `spec-premortem`, `roadmap-disruption-triage`, `pricing-research`, `discount-discipline`, `price-change-rollout` and `feature-sunset`. Growth and go-to-market: `escalated-account-recovery`, `metric-anomaly-triage`, `activation-analysis`, `metric-gaming-audit`, `churn-analysis`, `dunning-recovery`, `competitor-signal-watch`, `win-loss-review`, `rfp-response`, `poc-plan` and `contact-reduction-review`.

- Add the `client-apps` plugin, for code that runs on a user's browser or phone, with twenty-two skills. Browser: `web-vitals-triage`, `bfcache-eligibility`, `hydration-mismatch-hunt`, `browser-memory-leak-hunt`, `deploy-version-skew`, `pwa-service-worker`, `csp-report-only-rollout`, `webkit-only-bug-triage`, `web-app-seo`, `async-ui-races` and `text-input-edge-cases`. Native and cross-platform: `datetime-bug-hunt`, `locale-edge-sweep`, `crash-triage`, `anr-watchdog-triage`, `mobile-startup-and-jank`, `battery-drain-diagnosis`, `lie-fi-resilience`, `on-device-migration-safety`, `deep-link-routing`, `push-notification-delivery` and `app-size-budget`.

- Add the `assurance` plugin, for quality engineering and compliance procedure, with eleven skills: `test-order-bisect`, `mutation-testing`, `property-based-testing`, `fuzz-harness`, `traffic-replay-diff`, `load-testing`, `dpia`, `licence-compliance`, `control-evidence`, `risk-acceptance-register` and `audit-trail-design`. `test-design` now cedes scoring a suite by injected faults to `mutation-testing`, and `capacity-planning` cedes scripting and running the load test to `load-testing`.

- Add the `techdocs` plugin, for keeping developer documentation true, with eleven skills: `tutorial-clean-room`, `code-sample-testing`, `docs-drift-detection`, `screenshot-rot`, `docs-url-permanence`, `error-catalogue`, `openapi-diff-gate`, `docs-search-vocabulary`, `terminology-lock`, `cli-reference` and `accessibility-conformance-report`.

- Add the `data` plugin, for analytics data, with its first eleven skills: `scan-cost-forensics`, `join-fanout-hunt`, `metric-reconciliation`, `metric-movement-decomposition`, `late-data-maturity`, `as-of-history`, `upstream-change-defense`, `consumer-discovery`, `entity-resolution`, `data-quality-checks` and `spreadsheet-retirement`. Each finds why a number is wrong or expensive and fixes the cause rather than the symptom.

- Add a subscription pricing page to the catalogue site at `/pricing/`, linked from the
  navigation. It compares the monthly plans of five assistant providers, totals the
  chosen plans per month and per year against a fixed baseline, and offers three example
  combinations. Each card links the provider's own pricing page; the prices are an
  editorial snapshot dated on the page, not a live feed. Without scripting it shows
  the default selection and its totals, and its plan choices and presets stay disabled
  until the page's script enables them. It builds its controls from the site's allowed
  tags and is covered by tests for its links, tiers, default totals and rendering.

### Fixed

- On the catalogue site, a page title that is one long skill name now wraps on a phone instead of pushing the page wider than the screen.
- On the catalogue site, an error code or environment variable quoted in a skill's description or eval query, such as `ERR_PACKAGE_PATH_NOT_EXPORTED`, now wraps instead of pushing the page wider than a phone screen.
- On the catalogue site, a press on the theme switches while the theme change is spreading across the page is no longer lost, and several quick presses end on the theme the last one asked for. A page taller than sixteen screens now fades to the new theme instead of running the spreading change, which lagged on a throttled phone.
- On the catalogue site, turning off the console theme now puts back the day or night choice made before it, instead of forgetting it. A visitor who never chose still follows the clock.

## [0.1.13] - 2026-10-21

### Added

- Add the `llm` plugin for building features on language models, with five skills:
  `rag-design` (a retrieval pipeline shown to retrieve the right passages, with a small
  labelled eval before tuning, permission filtering and refusal on weak retrieval),
  `structured-output` (the schema as contract, the provider's native or strict mode,
  validation in code and a bounded repair loop that fails closed), `mcp-server-design`
  (task-shaped tools, `isError` results, transport and authorisation choices, and a
  `tools/list` snapshot test), `document-extraction` (values read from scans and photos
  with source region, confidence and independent cross-checks) and `model-migration`
  (a retirement or upgrade carried out against a frozen baseline, a canary and a decision
  record). Its listing ceiling in `listing-budget.json` is new, set at 5,000 characters
  for these five skills, so the plugin fits the runtime's default listing budget; the
  catalogue site gives it a page, its own look and an introduction.
- Add seven skills: `data-visualisation` and `visual-review` to `design`, for turning data
  into a readable chart and for reviewing a rendered page from screenshots without trusting a
  vision model for what code can measure; `architecture-diagrams` and `feature-spec` to
  `coding`, for diagrams drawn as code that renders where it is read and for a written spec
  and checkpointed plan before any code; `agent-extension-audit` to `security`, for vetting a
  third-party skill, plugin, hook or MCP server before installing it; and `game-localisation`
  and `game-playtest` to `gamedev`, for taking a game to many languages and for running a
  playtest that ends in decisions.
- Add three subagents: `screenshot-reader` to `design`, which reads screenshots in its own
  context and returns findings by file and region; `extension-reader` to `security`, which
  reads a quarantined third-party extension without running it; and `llm-trace-reader` to
  `operations`, which reads an LLM usage or trace export for cost and latency hotspots.
- Add the `/visual-review` command to `design`, which runs the `visual-review` procedure on a
  page and hands crops to `screenshot-reader`.
- Add reference files to existing skills: a charts and graphics reference to
  `accessibility-audit`, an injection architecture reference to `agent-security-review`, a
  judge calibration reference to `agent-evaluation`, a visual snapshots reference to
  `e2e-testing`, a test-first loop reference to `test-design`, and a telemetry, caching and
  limits reference to `llm-cost`.
- Draw each plugin page's skill to subagent routing as an inline SVG graph at build
  time. The `family` page keeps its own workflow layout and has no graph yet. An edge is
  a subagent's name shown as inline code on the skill's rendered page, outside code
  blocks. Names after a "Not for" or "Do not use for" phrase in the same paragraph or
  list item draw no edge, so the graph is derived from the files and cannot drift from
  them. A name shipped by two other plugins draws no edge.

### Changed

- Accept `release/` as a branch type, for a promotion from `dev` into `stage` or from
  `stage` into `main`, so a promotion no longer has to borrow `chore/`.
- Split the portable router into a per-plugin index once the combined `router.md` would
  exceed its size budget. `router.md` then lists one `router-<plugin>.md` per plugin,
  each keeping every skill's full trigger and each checked against the same budget; the
  budget and the per-entry trigger cap are unchanged. The combined router sat 16 bytes
  under the budget, so any new skill would have overflowed it.
- Route model moves to `model-migration`. `agent-evaluation` now cedes planning a move to
  another model to it, and two queries about swapping a model or an alias that
  `agent-evaluation`'s trigger set listed as positives are now negatives owned by
  `model-migration`. Two distant negatives (profiling and codebase-orientation) were
  dropped, which takes the set from twelve positives and ten negatives to ten a side, so
  earlier trigger scores for `agent-evaluation` are not comparable and need a rerun on the
  revised set. This is a routing correction, not a change to make a check pass. The `llm` skills also name each other as owners in their
  descriptions and trigger sets, and `ai-enablement`'s RAG negative now names `rag-design`.
- Narrow `game-balance` to tuning numbers from playtest evidence. Running a playtest session
  now belongs to `game-playtest`, so the balance skill's playtest protocol is replaced by a
  short reference on carrying a playtest finding into a hypothesis about a number. This is a
  routing correction for the new skill, not an edit made to pass a check.
- Raise the skills badge, the plugin counts and the recommended
  `skillListingBudgetFraction` (0.123 to 0.134) for the new skills.
- Raise the `coding`, `design`, `gamedev` and `security` listing ceilings in
  `listing-budget.json` because this change adds skills to each: `architecture-diagrams`
  and `feature-spec` to `coding`, `data-visualisation` and `visual-review` to `design`,
  `game-localisation` and `game-playtest` to `gamedev`, and `agent-extension-audit` to
  `security`. The `llm` plugin gets its first ceiling.

### Security

- Run Playwright and Jest from the project's own `node_modules/.bin` in `ui-ux-review`,
  `e2e-testing`, `test-design` and `ci-triage`, not through `npx`. When a package is not
  installed locally and standard input is not a terminal, npm assumes `--yes` and `npx`
  installs and runs whatever the registry serves at that moment. The `ci-triage` bisect
  probe now skips a commit whose lockfile has no test runner instead of fetching one,
  checking for the runner before the test starts so that a test's own exit 126 or 127
  still marks the commit bad, with tests for its exit codes, and `ui-ux-review`, `e2e-testing` and `test-design` drop the
  `Bash(npx:*)` pre-approval that only these commands used.
- Remove the last `npx` calls from the skills. `accessibility-audit` and
  `website-builder`'s audit references install their audit tools at exact versions into
  a directory outside the audited project, with a version-controlled lockfile and
  `--ignore-scripts`, then call that directory's binaries against an installed browser. Prisma, Wrangler and
  jscodeshift run from the project's own `node_modules/.bin`, and the deploy job in
  `website-builder`'s example pipeline installs from the lockfile before calling
  Wrangler. The retired `observatory-cli` gives way to MDN's HTTP Observatory, and
  `accessibility-audit` drops `Bash(npx:*)`, and `website-builder` and `game-builder`,
  whose improve modes read a site or a game someone else wrote, now pre-approve only
  `Read`, `Grep` and `Glob`, so every command, fetch and write asks first.

## [0.1.12] - 2026-10-19

### Security

- Treat a contributor's `AGENTS.override.md`, and any name Codex's
  `project_doc_fallback_filenames` setting lists, as an instruction file in the review
  contract, the same as `AGENTS.md`. Codex loads the override in preference to
  `AGENTS.md` in the same directory and reads configured fallbacks after it, but the
  inert-path allowlist and the blocking-finding rule named neither, so a
  `docs/AGENTS.override.md` was read as inert Markdown and could reach the gate
  worktree.
- Make deleting an instruction file, or renaming one away, a blocking finding on a
  contributor change in the review contract, the same as adding or editing one. The
  rule said only "adds or edits", so a deletion of `CLAUDE.md` or of a `.claude/` path
  was left to the owner-must-run flow, whose checklist the owner can clear. The reviewer
  role card in `docs/chatgpt-agents.md` now states the same rule beside its own inert-paths
  list, and the sentence in `reviewer.md`, `docs/chatgpt-agents.md` and `docs/using.md`
  that sent dot-prefixed `.claude/` paths to the owner-must-run flow now makes them a
  blocking finding, leaving only paths such as `.github/` to that flow.
- Require the owner who starts a contributor review to state the resolved
  `project_doc_fallback_filenames` list, read from their own trusted Codex configuration
  and given as a list, `[]` when empty, in the brief. The contract named the setting but not its values,
  which live outside the repository, so a contributor's `docs/TEAM_GUIDE.md` was still
  inert prose when the reviewer's configuration listed `TEAM_GUIDE.md`. The reviewer now
  treats a changed path whose basename matches a stated name, at any depth, as an
  instruction file under the same blocking rule, takes the list from nothing in the
  contributor's branch, and stops and asks when the brief does not state it rather than
  assuming it empty. Every instruction-file name, the fixed ones and the stated
  fallbacks alike, is compared case-insensitively, because a case-insensitive checkout (default macOS and Windows)
  loads `docs/team_guide.md` where `TEAM_GUIDE.md` is configured, and `claude.md` as
  `CLAUDE.md`, which an exact-case comparison read as inert Markdown.

## [0.1.11] - 2026-10-18

### Fixed

- Correct stale technical claims across the coding skills: the `Deprecation`,
  `Sunset` and `RateLimit` headers in api-design, the Playwright version and flake
  count in e2e-testing, the OpenAI evaluation reference in agent-evaluation, what a
  `PostToolUse` hook can stop, staticcheck's SA1019, and the refactoring research
  citation.
- Pin website-builder's CI example to commit SHAs with read-only permissions, job
  timeouts, and have its Lighthouse job audit the build it deploys.
- Give website-builder the `Scope` section its siblings have, note the macOS
  alternatives to `flock` and `sha256sum`, and keep agent-delegation's brief template
  in one place.

### Changed

- Give each plugin page on the catalogue site its own look: the plugin name in large
  coloured capitals with its own entrance, from typed keys for coding to a lifting
  redaction for security, and a coloured accent bar on every skill row. Palettes hold
  4.5:1 contrast in day and night, collapse to one colour in the console theme, and the
  heading is whole when motion is reduced.
- Make the gamedev prototype a written handoff: `game-greenlight` hands `game-builder`
  a brief with the riskiest question, scope, budget and go, no-go and pivot criteria;
  `game-builder` builds to it rather than offering fresh concepts and reports evidence
  against each criterion, keeping a build, a self-playtest and watched players apart.
  A criterion nobody could test is reported unverified or blocked, and `/level` carries
  that status through its stages instead of treating it as passed.
- Add worked examples and concrete numbers to the coding agent skills: a task-graph
  example in agent-orchestration, a filled checkpoint contract in agent-handoff,
  rerun counts in agent-failure-diagnosis, and delegation sizing figures.
- Show the per-worker `storageState` fixture in e2e-testing's Playwright reference so
  the worker-scoped session is concrete, and fold application-caching's duplicated
  rollout and rollback steps into its failure-and-rollout reference.

### Security

- Install the eval CLIs from committed, integrity-locked npm trees with lifecycle
  scripts disabled, in a step that holds no model credentials. Previously a package
  install script ran in, or on the same runner state as, the step that held the API
  keys.

## [0.1.10] - 2026-10-15

### Changed

- Document merging `main` back into `dev` after every release, so dev carries the
  dated changelog and the action bumps that land only on `main`. When `dev` has moved
  on since the release, the difference from `main` is the unreleased `dev` work, which
  stays.

## [0.1.9] - 2026-10-15

### Added

- Smooth the day and night switch: the new theme now spreads from the switch with a soft,
  feathered edge on a gentler curve, the knob glides across while the sun turns into the
  moon, and a browser without view transitions cross-fades the colours instead of
  jumping. A second press while the first reveal is still finishing keeps its own soft
  edge. With motion reduced the theme still changes at once.
- Give the catalogue site one motion language. Pages rise in under a steady header as
  you move between them; a theme chosen by hand spreads out from its switch; header and
  footer links draw their underline from the left; a skill row slides and shows an arrow
  on hover; buttons, chips and pills lift and press; a choice in the profile picker or
  the checklist ticks in; rows the finder brings back fade in; the front page's plugins
  rise as they scroll into view; and opening a FAMILY stage grows the panel, fades its
  lines in turn, pops the letter and tints the stage in its own colour. Every movement
  sits behind `prefers-reduced-motion`; the cues themselves (the underline, the arrow,
  the open stage's tint) show either way.
- Add an offline page and a service worker to the catalogue site. `/sw.js` keeps the
  pages a visitor opens (a plain 200 HTML response only, never a redirect, so Cloudflare
  Access's sign-in is never stored), serves them again when the connection is lost, and
  shows `/offline/` for anything else, which also lists the pages saved on the device.
  The caches are named for the build and the last sixty pages are kept; `_headers` serves
  the worker with `no-cache`.
- Add four skills: `retrieval-evaluation` to `coding` for judging a retriever or ranking
  change against a reproducible benchmark; `feature-flag-lifecycle` and
  `safe-backfill` to `delivery` for wiring and retiring a flag once the rollout is
  chosen and for a checkpointed one-off data repair; and `problem-validation` to `design` for testing
  whether a problem is real before anything is built.
- Merge the `family` plugin page into `/family/`: one page with the typed heading, the
  install command, a profile picker that highlights the stages a role owns, each stage as a
  disclosure naming its agent, verdicts and next hop, a slice checklist kept in the
  browser, the skills with search and the subagents. `/plugins/family/` redirects there,
  and `/family/example/` walks one real slice through all six stages.
- Add the `/family:family` command to the `family` plugin: it frames a request into
  `docs/slices/<name>/frame.md` with the stage templates beside it, prints the next hop and
  stops. `family-workflow` gains the slice-folder convention and a pull request template
  with one label per stage.
- Replace the site's plain "Not found" page with a 404 that types its own number in, in
  three of the FAMILY stage colours, shows the address that was asked for, and suggests up
  to three real pages when it is a near miss, so `/statr/` or `/family-workflw/` offers
  the page that was meant. Home, Start, a search of the catalogue and FAMILY are always
  there, and with scripts off the page is the heading, a sentence and those links.
- Add error pages for 403, 500, 502 and 503 at `/errors/403` and so on, each one file with its styles
  and script inline and nothing loaded from anywhere, so a host can show one in place of
  a failing page. Each has its own effect: a lock that closes, digits that shake, a link
  that drops signal, and a slow progress pulse for maintenance; the 5xx pages have a
  Retry button. They follow the system's light or dark scheme or the choice made on the
  site, stop all motion when it is reduced, and are marked `noindex`.

### Changed

- Serve the website's two typefaces, Instrument Sans and Newsreader, from its own domain
  instead of Google Fonts: no request leaves for a font host, and the files are cached for
  a year under names that carry a hash of their bytes. Both are under the SIL Open Font
  License 1.1, whose text ships beside them and is named in `NOTICE`. Wrapping a bare web
  address in rendered prose, which ran past a 360 px screen once the real serif was
  measured, is fixed with it.
- Redraw the site's tab and home-screen icons as bold cyan "AI" letters on a navy tile,
  so the letters stay sharp at a browser tab's 16 pixels instead of shrinking the crystal
  picture into a blur.
- List the `family` plugin second, right after `coding`, in the marketplace manifest, the
  README and the website, instead of last.
- Write each portable router row as a plain `skills/<name>.md` path and its trigger,
  without the list marker and colon, so `router.md` stays inside its size budget with
  four more skills.
- Separate qualitative from quantitative reads in `information-architecture`'s guidance
  on card sorts and tree tests: five to fifteen participants finds groupings and wrong
  turns, but a tree test's success rate, or a comparison between two trees, needs a
  study sized for the margin it reports.
- Say in `frame-claim-ledger` why its `Agent` grant stays unscoped: the plugin ships no
  research agent, so the claim agent is whichever read-only one the session has, and
  naming one would refuse the rest. The claim brief now tells every agent to write no
  file and run nothing that changes the checkout, since one that holds `Bash` can write
  without an editing tool.
- Build on `dev` in `/ship`: it branches from `origin/dev`, opens its pull request into
  `dev` and squash-merges there, `reviewer` measures an owner change against
  `merge-base HEAD origin/dev` by default, and `CONTRIBUTING.md` says to branch from
  `dev`. `stage` and `main` take only promotions, so a branch cut from `main` missed
  everything `dev` had not promoted yet.
- Prepare a release on the promotion branch from `stage` into `main` instead of a separate
  pull request: `make release-prepare` dates the changelog there, so after that one merge
  Cut release runs straight from `main`.

### Fixed

- Keep the FAMILY page's verdict routes to the routing contract: `FRAMED` and `PROPOSED`
  now go through the main conversation, which accepts the slice or the approach first,
  and `PASS` reaches launcher only once the Inspect owner answers the go or no-go.
- Stop the FAMILY page calling its stage agents read-only: the inspector can run
  commands, so the page now says they have no editing tools and that the inspector runs
  checks only on a change the owner wrote, as the `family-workflow` skill already does.
- Stop the README calling the subagents read-only: some hold `Bash`, so it now counts
  them as subagents and says each FAMILY stage agent has no editing tools, as the site does.
- Run `make naming` and `make attribution` against `origin/dev`, the base a feature pull
  request targets, as CI does; they diffed against `origin/main`, so every commit on `dev`
  not yet promoted was checked as the branch's own. A promotion passes its own base,
  `make naming BASE=origin/main`. `check_attribution.py`'s default range follows.
- Stop a FAMILY stage row from vanishing for a second when it is opened and then left:
  its entrance animation no longer replays when focus moves away.
- Split field labels and error messages between `form-design` and `content-design`.
  `form-design` owns which fields a form asks for, their order, when it validates, where
  an error appears and the keyboard flow; `content-design` owns the words. Each now names
  the other in its description and scope, and each eval set routes a near miss to the
  other.
- Name `family` in `docs/writing-skills.md`'s list of the ten plugins and give it a row
  in `AGENTS.md`'s layout table; a test now checks both against the marketplace manifest.
- Describe the `family` stage agents as having no editing tools rather than as
  read-only in `family-workflow`: `inspector` holds `Bash` and can run commands, which
  it does only on a change the owner wrote.
- Ship each `family` stage agent with the tier `stage-tiering` states: `framer`,
  `maker`, `launcher` and `yielder` on `sonnet` at medium effort, `architect` and
  `inspector` on `opus` at the tool's default effort. Without a `model` line every stage
  ran on the main conversation's model. `stage-tiering` no longer tells you to edit the
  installed plugin, which an update replaces, and drops its `Edit` grant.
- Use the inspector's own meaning of `STOP` in `family-relay`'s routing reference and
  `fresh-inspector-rounds`' round protocol: the frame supplied no success criterion, and
  a person supplies one. A change the owner did not write is a `FIX`, not a `STOP`.
- End each `family` stage agent's return block with a `### Handoff` section naming the
  first question for the next stage and its owner. `family-relay` passes the next hop
  only that section, and no agent returned one. `fresh-inspector-rounds`' copy of the
  inspector's return block carries it too.
- Say in `/ship` that the trusted checkout for a contributor review sits exactly at the
  pinned base, as a clone checked out there or a detached worktree, since `reviewer`
  stops when `HEAD` is anything else.
- Have `reviewer` resolve `refs/review/<n>` to one validated commit SHA before reading a
  contributor's change, and use that SHA in every later diff, show and merge, so a forced
  re-fetch of the ref mid-review cannot change what is read, gated or merged.
- Stop counting a contributor's `CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md` or anything
  under a `.claude/` segment as inert Markdown in the review allowlist. Those files load
  as instructions wherever a session opens, so `reviewer` now treats adding or editing
  one as a blocking finding, and the ChatGPT and usage guides say the same.
- Return `FIX` pending the owner, not `STOP`, when `reviewer` judges a contributor's
  permissions, API-write or `workflow_run` change with no live check: the live check is
  an owner-must-run item, as the contributor rules and the ChatGPT guide already said,
  and the verdict section now agrees with them.
- List a contributor change's paths with `--no-renames` in `reviewer`, `investigator`,
  `/ship`, `/verify` and the ChatGPT and usage guides. With rename detection on, moving
  a test into `docs/` listed only the new Markdown path, which passed the safe-name check
  and the inert-content allowlist while the test was gone. A reviewer benchmark case and
  a review lesson cover it.
- Run CI in full when a pull request's base is retargeted. `edited` covers a new base as
  well as a new title or body, and the earlier run's pull request list reports the base
  as it is now, so a retarget was answered with the two description checks from a run
  against the old base. `scope` now reads the event's `changes`, treats only a title or
  body edit as text, and counts only earlier runs that list this pull request.
- Show each plugin command on the site's Workflows page by the name an installed plugin
  runs it under, `/plugin:command`, rather than the bare command name.

## [0.1.8] - 2026-10-10

### Added

- Open the `family` plugin's page on the same typed F.A.M.I.L.Y. heading as the FAMILY
  page, with a link to the stage-by-stage guide; every other plugin keeps its plain name.

## [0.1.7] - 2026-10-10

### Added

- Add six skills to the `family` plugin that run its stage agents together:
  `family-relay` routes each stage agent's verdict to the next hop and steps back a stage
  when a verdict repeats; `plan-drift-gate` checks a build against maker's plan before
  inspection; `fresh-inspector-rounds` starts each review round on a new inspector and
  reopens Architect when a finding recurs; `frame-claim-ledger` settles the claims a
  hard-to-reverse decision rests on first; `yield-to-lesson` accepts a retro item only as
  a check the next inspection can fail on; `stage-tiering` sets a model tier per stage.
  The family listing ceiling rises to fit them, and the recommended
  `skillListingBudgetFraction` rises to 0.119.
- Type the FAMILY page's heading in on arrival: F.A.M.I.L.Y., one stage letter and its
  dot at a time, then the stages rise in. Each stage has its own colour, used again on
  its letter and a rule beside it, at least 5.3:1 against the day background and 9:1 at
  night; the console theme stays one colour. CSS only, so reduced motion or no scripts
  shows the whole word at once, and screen readers hear "The FAMILY workflow".

### Changed

- Return the fix packet in `fresh-inspector-rounds` to the contributor when the change
  is not the owner's, so the main conversation applies fixes only to a slice the owner
  wrote and never patches a contributor's change on the trusted checkout. With an unknown
  author the loop stops and the packet goes to whoever asked for the review.
- Let `family-relay`, `plan-drift-gate` and `fresh-inspector-rounds` edit the tree, since
  each runs the build or the fix itself when no writing agent is used, and route a
  launcher `N-A` through a written Launch waiver before Yield.
- Close three gaps in the FAMILY workflow skills. `launcher` returns `READY` only with a
  go from the Inspect owner, so a missing or no-go decision is a `NOT READY` that
  `family-relay` routes back to the Inspect owner rather than to release. `stage-tiering`
  says that `CLAUDE_CODE_EFFORT_LEVEL` overrides every agent's `effort`, unlike the model
  setting. `yield-to-lesson` accepts a lesson on a fixed number of runs before and after,
  not by retrying until one catches.
- Replace the stroked "AI" tab icon with the crystal "AI" artwork, shipped as a 64 px
  `favicon.png` and a 180 px `apple-touch-icon.png` for phone home screens. Both are
  cut square from the artwork and stored under `scripts/site_assets/`.
- Give each FAMILY stage one owner and a first question. The Inspect owner (QA where
  present) owns the go/no-go that closes Inspect, and `launcher` takes it as input and
  returns `NOT READY` only for a missing path, signal or rollback. `inspector` reports each
  success criterion as holding, failing or not assessed and leaves severity-ranked findings
  to `code-review`. The solo, developer and QA skills name the agent for each step. Only
  Architect and Launch may be waived, in writing. A profile is the role and depth is light
  or full per slice, recorded in the frame. The family trigger evals route the
  success-criterion, acceptance and cadence queries to one owner each, the agent evals name
  real neighbouring skills as negatives, and the `launcher`, `architect`, `maker` and
  `inspector` verdicts that were undefined now have a line.

## [0.1.6] - 2026-10-10

### Added

- Add three skills to the `design` plugin: `visual-design` for hierarchy, type scale,
  colour roles and spacing, `responsive-design` for layouts from 320 px up with
  content-first breakpoints, and `form-design` for designing or changing a form, with
  `ui-ux-review` keeping the diagnosis of an existing one. The design listing now runs
  past the runtime's default budget, so the install advice raises
  `skillListingBudgetFraction` to 0.115.

### Changed

- Update the deploy's pinned Wrangler to 4.149.0, with sharp 0.35.5 in the same lock
  file, and move the `WRANGLER_VERSION` pins in `deploy.yml` and `release.yml` with it.

### Fixed

- Give each portable router line its full 100 characters of trigger again. 0.1.4 cut
  them to 85 to fit the router's 16 KiB budget, which took 15 more characters off every
  long trigger; each line now names its file as `- skills/<name>.md:` instead of a
  Markdown link that repeated the name, and that is what keeps the router in budget.

## [0.1.5] - 2026-10-10

### Added

- Show an "AI" icon in the browser tab. The site now ships `favicon.svg`, the header's
  mark drawn as strokes on a dark tile so it reads on light and dark tabs, and every
  page links to it.

## [0.1.4] - 2026-10-09

### Added

- Add a tenth plugin, `family`, built around one development workflow, FAMILY: Frame,
  Architect, Make, Inspect, Launch and Yield. It ships the `family-workflow` skill, one
  skill per profile (`solo-development`, `developer-workflow`, `qa-workflow` and
  `team-workflow`) that sets how deep each stage goes, six read-only stage subagents
  (`framer`, `architect`, `maker`, `inspector`, `launcher` and `yielder`), and a
  hand-drawn `/family/` page on the catalogue site. `inspector` runs a change's checks
  only when the owner wrote it, and hands pull request and diff review to `code-review`.
- Add three skills to the `design` plugin: `content-design` for the words in an
  interface, `information-architecture` for navigation, taxonomy and findability, and
  `design-handoff` for the build spec a developer works from.
- Test the catalogue site in a real browser. A new `test site in a browser` job builds
  the real catalogue, serves it locally and drives it in the Chrome the runner already
  ships: Back returns to the page you came from and never to another site, the bar and
  To top appear and hide when they should, a jump to a heading lands below both bars,
  the theme follows the clock and remembers a choice, the finder filters and counts, no
  page scrolls sideways on a phone, and the controls are at least 44 px. Breaking each of
  those behaviours on purpose turned its test red. Playwright and everything the job
  installs comes from a lock file with every package hashed, installed with
  `pip --require-hashes`. The tests that only checked that a
  CSS or script line existed are replaced, and `make test-browser` runs the same tests
  locally.

### Changed

- Run the full suite before stage and only what a promotion can still break on the way
  into `main`. A new `scope` job reads the GitHub API and git: a pull request into `main`
  whose tree is the one stage's pull request passed in full, apart from the changelog
  and the release benchmark patch, and the push to `main` after it, skip the test
  matrix, the browser tests and the linters of unchanged files, and keep validate,
  catalogue, spelling, markdown, links, attribution, naming, package, every security
  check and, on the pull request, the dry-run deploy. An edit to a pull request's description re-runs only
  attribution and naming once the code has passed against the same base. Anything the
  job cannot prove is a full run, and the aggregate accepts a skipped job only when the
  scope named it.
- Run the test suite on every core. `make test` and the CI `test` job run pytest through
  pytest-xdist, and the 3.13 leg measures coverage in each worker through pytest-cov, so
  the floor still covers every test. Locally the suite drops from about 100 s to about
  55 s, with the same coverage. The install tests link a five-skill tree built per test
  instead of every shipped skill eight times, and one test still links the whole tree.
  Both new test-only packages are pinned and registered with the weekly pin check.

### Fixed

- Stop the agent roles running code or commands taken from a contributor's change. In
  the review loop, `reviewer` and `investigator` take an Author field that `/verify`
  passes (absent means contributor). A printed command is data to check by reading, run
  only for an owner-authored change, in a throwaway directory with no network or
  credentials. On a contributor change `reviewer` runs the gates only when every changed
  path is inert content (Markdown under `plugins/` or `docs/`, a trigger eval set, or
  the root `README.md` or `CHANGELOG.md`, as regular files). Otherwise it runs no gates
  and cites no CI, because a contributor's pull request runs the contributor's own
  workflow files and `Makefile`, and returns `FIX` pending the owner, who runs the gates,
  confirms the required `ci` and `security` checks passed on the current head, and
  confirms `.github/workflows/`, `Makefile`, `pyproject.toml` and the scripts CI calls
  are unchanged against the merge-base (treating CI as untrusted if not); the gates run
  only in a disposable sandbox with no credentials and no network, never in the owner's
  normal environment or clone; `SHIP` is never returned by the reviewer itself on such a change, though a `FIX` whose only open items are the owner-must-run ones (no blocking finding, and the candidate based on the current base) is cleared by the owner's completed checklist recorded on the PR, live check included, for that head commit on that base tip only (a new push voids it, as does a base advance, detected by re-fetching and comparing both refs against the pinned base and reviewed SHA before accepting and again before merge; a post-merge live check is recorded as named but not yet run; a blocking finding or the rebase `FIX` still needs a fix and a fresh review).
  A changed path must also have a whole NUL-delimited name matching
  `^\.?[A-Za-z0-9_][A-Za-z0-9._-]*(/\.?[A-Za-z0-9_][A-Za-z0-9._-]*)*$` (each segment may start with one dot, then a letter, digit or underscore) to be canonical: a name such
  as `docs/$(cmd).md` makes the change non-inert, is never put in a command and is a
  blocking finding asking for a rename (dot-prefixed paths such as `.github/` and `.claude/` are canonical but non-inert, since they are outside the inert allowlist, so they go to the owner-must-run flow, not a rename), and paths are listed NUL-delimited and read in
  single quotes. Such a `FIX` goes back to the owner or contributor, never
  to `implementer`. The build loop (`/ship`, `explorer`, `implementer` and the ChatGPT
  coordinator's build loop) is owner-only: with contributor content the owner has not
  adopted (not on the base branch) in the checkout, `/ship` returns `STOP` and the
  change goes to a fresh `reviewer` delegation with the loop "contributor review" (plus
  `investigator` only for an outside claim). `explorer` and `implementer` carry the same
  guard and stop without running anything. The ChatGPT workflow guide and
  `docs/using.md` carry the same rules. A contributor review runs only from a clean worktree at the pinned base SHA (`HEAD` must equal it exactly, so an older ancestor checkout is `STOP`), never the contributor's, because Claude Code loads agents,
  settings, hooks and instructions from the checkout it opens, and Codex and ChatGPT
  read AGENTS.md and repository instructions from it: the contributor's head is fetched
  as a ref and read with git, and a session opened inside a contributor or stale checkout returns
  `STOP`. The base must be `dev`, `stage` or `main` (any other is `STOP`) and is pinned to its SHA after the fetch; the reviewer is given both, and before any command requires `<base>` to be a full hex SHA equal to the base tip and `<n>` to be all digits (else `STOP`). The reviewer runs inert-only gates on that SHA with `refs/review/<n>`
  merged in (`--no-ff`); a candidate not based on the current base (`git merge-base` differs from the base tip) is `FIX` asking for a rebase before any gate runs, as is a merge conflict; and `<base>` is the
  pinned SHA.
- Stop seven skill pages scrolling sideways on a phone. A long path or identifier in
  running text had no place to break, so one wide `code` span pushed the page past the
  screen; inline code in prose may now break anywhere, and code blocks still scroll
  inside their own box. The new browser tests found it.

## [0.1.3] - 2026-10-06

### Added

- Add the `design` plugin, the ninth, with four skills: `ui-ux-review` reviews one screen
  or flow against usability heuristics with ranked, evidenced findings; `accessibility-audit`
  audits against WCAG 2.2 Level AA, automated pass first and the manual pass automation
  cannot do second; `design-system` sets up role-named tokens, themes and component states,
  including where glass materials belong; `usability-test-plan` plans a small test with
  real people and turns the sessions into severity-rated fixes. The plugin is listed in the
  marketplace under `development` and fits the default listing budget on its own. The install
  advice's `skillListingBudgetFraction` rises from 0.101 to 0.105, which the whole
  marketplace's descriptions now need.
- Add a bar with Back on every catalogue page below the front page. It appears once the
  page has scrolled past its own Back button and hides again near the top, so Back is
  never out of reach on a long skill page. It spans the header's width, so on a wide
  screen Back sits under the header's left edge, clear of the text; it sits on the solid
  page colour below the header, so text scrolls under it and never shows behind the
  button. It is a labelled landmark straight after the header, so the keyboard reaches
  it before the page body, and a jump to a heading lands below it.
- Add To top to every catalogue page, floating at the bottom right. Like the header, it
  goes away while the reader scrolls down and comes back on the way up and at the end
  of the page, so it does not sit over the text being read. On a narrow screen it is a
  round 48px button with only the arrow, on a denser glass tint than Back's so text
  behind it does not compete with the arrow; from 1440px wide, where the margin beside
  the text column can hold it, it carries its label. The footer leaves room to scroll
  clear of it. It respects reduced motion and moves focus to the home link.
- Restyle Back and To top as Material Design 3 buttons made of Liquid Glass: a full
  pill with a leading icon and Material's 8% and 12% state layers, on a translucent,
  blurred tint with a specular top edge, a sheen and a floating shadow, with tokens per
  theme.

### Changed

- Keep the weekly scheduled run green when a pinned tool publishes a release. A pin
  behind upstream, a registry that could not be asked, or a markdownlint pin that no
  longer matches its action is now a warning annotation on the run, with the table still
  in the job summary; the run fails only for a pin with no upstream registered. Claude
  Code and Codex publish nearly every week, so the old rule left the run red nearly every
  week. A registry answer that is not shaped like a version is refused without being
  repeated, since the step log reads a line starting with `::` as a command, and the
  legacy `##[name]` marker is broken wherever outside text is printed, since the runner
  honours it anywhere in a line. Bump
  `CLAUDE_CODE_VERSION` from 2.1.287 to 2.1.291 and `CODEX_VERSION` from 0.160.0 to
  0.160.1.

### Fixed

- Make `design-system`'s inventory count distinct colours: the command counted matching
  lines, so a colour used twice counted twice and two colours on one line counted once.
  Its contrast table now has one row per pair and state and one column per theme, so a
  hover colour that fails only in dark mode has a cell to fail in.

## [0.1.2] - 2026-10-05

### Added

- Add a Back button to every catalogue page below the front page, a tonal pill with a
  leading arrow in the style of Material Design 3, the same shape as the Download and
  View source buttons. It returns to the previous page when that page is on this site,
  and otherwise goes to the page above: the plugin for a skill, the front page for the
  rest, the not-found page included. Without JavaScript it is a plain link to that
  page.

### Fixed

- Stop `scripts/run_review_benchmark.py --jobs` from failing at random when two cases
  create their worktrees at once. `git worktree add` and `remove` now run one at a
  time under a lock, each worktree gets a unique name, and a failed `add` reports git's
  own message instead of only its exit status.

## [0.1.1] - 2026-10-05

### Fixed

- Smoke-test releases and the stage Preview through `workers.dev` instead of the custom
  domain. Bot Fight Mode on the zone answers GitHub runners with a 403, which rolled
  production back on `v0.1.0` twice, and it cannot be skipped by a WAF rule. The
  blocking check is now `scripts/smoke_site.sh` against the Worker's `workers.dev`
  address plus a read of `wrangler deployments status` (`read_wrangler_deploy.py
  --active-is`) showing the deployed version at 100%, and the deploy must list
  `ai.szolotov.com (custom domain)` as a target. The custom-domain request is logged
  for information and cannot fail the job.
- Stop the stage Preview from fetching stage pages. Stage is behind Cloudflare Access,
  which serves a GitHub runner its login page or a redirect to it, so the `workers.dev`
  smoke failed every stage deploy. The `preview` job now checks only that `wrangler
  preview` uploaded and reported `https://stage.ai.szolotov.com`.
- Stop a pull request description edit from leaving a red `ci` on the head commit. An
  `edited` event no longer cancels the run in flight, which the `ci` gate counted as a
  failure, and the `attribution` and `naming` jobs read the title and body from the API
  when they run, with `pull-requests: read`, instead of from the event payload frozen at
  the moment the run was triggered.

## [0.1.0] - 2026-10-04

### Added

- Cut a release from the Actions tab. After the prepare pull request merges, running Cut
  release on `main` with a version checks it with the new `scripts/release.py check`
  (a non-empty changelog section, no such tag on `origin`, a version greater than every
  existing tag, `HEAD` equal to `origin/main`), creates the annotated tag through the API
  and dispatches `release.yml` on it. `release.yml` now also accepts `workflow_dispatch`,
  but only on a `vX.Y.Z` tag ref; its first step in each job refuses anything else.
  `make release` and a hand-pushed tag still work.
- Grow the catalogue site from one page into a full site, in a new design. The front
  page now lists the eight plugins, each linking to its own page at `/plugins/<plugin>/`
  with its skills, and each skill to a page at `/plugins/<plugin>/<skill>/` carrying its
  description, install line, allowed tools, rendered `SKILL.md`, references and the queries
  it fires on and goes elsewhere for. `/start/`, `/workflows/`, `/examples/` and
  `/quality/` add the install steps and usage guide, the shipped subagents and commands,
  example requests, and figures computed from the repository at build time; they are
  reached from the footer. The header drops the text "Black" button for a day/night
  switch and a console theme, in Instrument Sans and Newsreader loaded from Google Fonts.
  The Markdown is rendered by `scripts/site_markdown.py`, standard library only, which
  escapes all source text, shows raw HTML as text and keeps only `http`, `https`,
  `mailto`, fragment and in-repository links.
- Publish a released catalogue to Cloudflare Workers. A `vX.Y.Z` tag still cuts the
  GitHub Release, and the same workflow then uploads that version's skill archives,
  portable bundle and marketplace manifest as static assets on the Worker `ai`, served
  at `https://ai.szolotov.com` and on its `workers.dev` host. Pull requests dry-run the
  upload with no credential. A push to `stage` uploads a Preview named `stage` of the
  same Worker, served at `https://stage.ai.szolotov.com`; production keeps running the
  last tagged version. With one Worker the staging token can also deploy production,
  so `docs/ci.md` has the owner protect `stage` with a ruleset. The Cloudflare token is
  an environment secret, not a repository secret; what to create is in `docs/ci.md`.
- `scripts/smoke_site.sh` retries `version.txt` until it reports the expected version,
  so a host still serving the previous version while a deploy propagates no longer
  fails a healthy deploy.

- Add three skills to `coding` for building the environment an agent works in:
  `agent-instructions` writes or repairs a repository's `AGENTS.md` and the `CLAUDE.md`
  that imports it, and passes only when a session with no history answers five fixed
  questions from the repository alone; `agent-guardrails` turns a rule or a repeated
  agent mistake into the cheapest mechanism that enforces it, proven by failing on a real
  violation first; `agent-failure-diagnosis` attributes one recurring agent failure to
  instructions, tools, state, verification or scope and changes one thing at a time. All
  three work in Claude Code and, through the portable export or the skills directory, in
  ChatGPT and Codex. `agent-evaluation` gains a reference on removing one harness
  component at a time to see whether it still earns its place. The coding ceiling in
  `listing-budget.json` moves from 18,000 to 20,500 because three skills were added, and
  the install advice's `skillListingBudgetFraction` from 0.098 to 0.101, which the budget
  check requires at the new total. `ai-enablement` no longer claims writing an
  `AGENTS.md` in its description, and its eval query about it is now a negative owned by
  `agent-instructions`, so two descriptions do not claim one request.

- Add a bounded mock recovery runner that generates observations and final state from
  evaluator-controlled outcomes, independently of candidate tool request sequences.

- Add an offline recovery trace grader with deterministic cases for stale repository
  state, uncertain remote writes, worker quiescence and superseded generations. Its
  synthetic fixtures validate the grader rather than claiming live model performance.

- Add the `/agent-ready` command to `manager`, cloning a repository and actually running
  the fenced shell commands its `AGENTS.md` contains — after listing them and stopping for
  confirmation, and with a stripped environment, which is not a sandbox — checking the
  `AGENTS.md` chain's size against Codex's 32 KiB project-doc cap and its
  silent-truncation behaviour, and flagging the path and shape of an exposed secret before
  anyone hands the repository to an agent.
- Add the `/agent-diff-audit` command to `coding`, running mechanical detectors over an
  agent-written diff against a base ref — shrunk test counts, newly silenced checks
  including ESLint's `--suppress-all` and suppressions-file surface, and dependency lines
  that 404 against their own registry — then handing the flagged list to `code-review`.
- Add the `review-comment-miner` subagent to `coding`, reading a pile of exported PR
  review comments or postmortem action items and returning recurring clusters with an
  independent-instance count and a quoted example, leaving the choice of what a recurring
  finding becomes to whoever owns that surface. `new-skill` now hands off to it by name
  when a candidate skill comes from an uncounted backlog of complaints.
- Add the `test-history-reader` subagent to `coding`, reading hundreds of JUnit, pytest or
  `go test -json` reports across many CI runs into a flake-rate ledger for non-browser
  suites — each test's rate with its denominator, co-failure clusters, and a quarantine
  order ranked by CI time and retries burned — leaving the quarantine policy itself to
  `ci-triage`. `ci-triage` and `e2e-testing` now hand off to it by name for the bulk
  historical read.
- Add the `supply-chain-exposure-reader` subagent to `security`: given a compromised
  package, action SHA or version window, it walks lockfile git history and CI run logs
  across every repository in scope and returns which repositories, workflow runs and
  jobs actually resolved or executed the bad version, split from merely present in
  history, with the secrets each executed run's job could reach — never a secret's
  value, only its name — so the raw logs and history never enter the caller's context.
  `dependency-triage`'s cross-repository blast-radius step now hands off to it by name.
- Add the `security-test-engagement` skill to the `security` plugin, covering
  commissioning and running an authorised penetration test, red-team exercise or
  bug-bounty engagement from the asset owner's side: signed authorisation and scope
  before anything starts, rules of engagement with stop conditions, a confirmed
  emergency contact, rules for test data and accounts, and a path from each finding to a
  confirmed retest. The skill's own text carries no attack technique, tool command or
  payload. `game-day` now names it as the owner of the "security red-teaming or
  penetration testing" exclusion it already carried. Raise the `security` plugin's
  listing ceiling to 11,500 for the new skill.
- Add a `k8s-upgrade` skill to `operations`: sequence a planned Kubernetes minor
  upgrade — control plane, add-ons, node pools — finding removed and deprecated APIs
  from live traffic before the window opens rather than from git manifests, clearing
  every blocking PodDisruptionBudget before the drain, and canarying one node pool
  across a full traffic peak before rolling the rest. `k8s-triage`'s cede for a cluster
  upgrade planned in advance now names it. Raise the `operations` plugin's listing
  ceiling to 15,500 for the new skill.
- Add a `mobile-release` skill to `delivery`: stage or phase a shipped iOS or Android
  build through the app store's own rollout, where the binary itself cannot be
  recalled — an agreed crash-free halt threshold set before the rollout starts, a
  server-side flag for every risky behaviour, the API compatibility window and
  force-upgrade path for old clients, and a store rejection triaged against the
  guideline it cites. Apple's fixed phased-release schedule, its 30-day pause limit,
  its release-to-all-users override, and that a manual download always gets the
  current version are stated as fact; Play Store mechanics are left to the console,
  which the skill points at for its current staged-rollout options rather than
  assuming a schedule for Android.
  `release-strategy` and `game-certification` now cede a shipped binary's own rollout
  to it. Raise the `delivery` plugin's listing ceiling to 9,500 for the new skill, and
  `gamedev`'s to 10,500 for `game-certification`'s longer cede clause.
- Fold the `llm-model-lifecycle` idea into `agent-evaluation` as
  `references/model-lifecycle.md` rather than shipping it as its own skill, since
  `agent-evaluation`'s description already claims the release-gate act it deepens:
  pin a dated model snapshot rather than a moving alias, track a vendor's own
  retirement date on a named owner's calendar the way `certificate-automation` tracks
  a certificate's expiry, and the production drift signals — refusal rate,
  schema-violation rate, output-length distribution — to watch once a version is
  live. No new listing cost.
- Add a `schema-design` skill to `coding`: model the tables for a new feature before any
  migration exists — the query list first, a deliberate primary-key strategy, constraints
  pushed into the database, soft delete as a whole-table decision with its partial unique
  index, and every type chosen on purpose instead of inherited from an ORM default. Points
  finished DDL at `db-migration` and unresolved query tuning at `sql-performance`; those
  two skills, plus `api-design`, now cede back to it for greenfield schema work. Raise
  the coding ceiling for the new description.
- Add an `agent-delegation` skill to `coding`: brief one coding agent on one bounded task
  with a runnable done-check set before anything else, the failing evidence pasted in
  rather than described, an explicit scope fence over tests, CI config, lint and coverage
  thresholds and lockfiles, named stop conditions, and evidence required back rather than
  a claim of "done". `agent-orchestration`'s cede for "a single bounded change" now names
  it as the owner. Raise the coding plugin's listing ceiling from 16,000 to 18,000 across
  schema-design and agent-delegation.
- Add `router.md` and one `router-<plugin>.md` per plugin to the portable export: a
  line per skill naming when it applies and the `skills/<name>.md` path to open then,
  sized to fit inside a terminal agent's own document budget rather than a whole
  bundle. `scripts/export_portable.py` fails the export before writing anything if a
  router grows past `ROUTER_BUDGET_BYTES`.
- Add the `page-history-reader` subagent to `operations`, reading a quarter of pager or
  alert history — PagerDuty, Opsgenie, Grafana OnCall or Cloud IRM, a Prometheus `ALERTS`
  range query, or a plain CSV — and returning per-rule fires, action rate, off-hours share
  and a suggested keep/tighten/demote/delete bucket for `alert-design`'s step 10, so the
  raw export never enters the caller's context.
- Add the `certificate-automation` skill to the `security` plugin: inventory a whole
  estate's TLS certificates from certificate-transparency logs and endpoint scans first,
  classify every endpoint by ACME capability, automate issuance and renewal on ACME
  Renewal Information with a lifetime-fraction backstop, and monitor for renewal failure —
  ahead of the CA/Browser Forum's ballot SC-081 cutting maximum certificate validity from
  398 to 200 days on 2026-03-15, 100 days on 2027-03-15 and 47 days on 2029-03-15. Raise
  the `security` plugin's listing ceiling accordingly. The `operations` plugin's ceiling
  and `game-live-ops`'s recorded description length also moved in this run of
  `check_listing_budget.py --update`: both are the script recomputing every plugin's
  ceiling and every skill's recorded length from what is actually on disk today, not a
  change made to either skill.
- Add an `incident-response` skill to `operations`: platform-agnostic incident command,
  severity and mitigation-by-symptom for a live production incident on any surface — a
  managed database, a third-party dependency, a VM fleet, serverless, a CDN or DNS
  provider — with `references/incident-command.md` moved from `k8s-triage`, which now
  hands off to it for anything that is not a Kubernetes workload. Raise the `operations`
  plugin's listing ceiling to 14,500 for the new skill and the cedes retargeted at it.
- Add `.github/workflows/ci-triage.yml` and `scripts/ci_triage.py`, a Python port of
  `greenblacked/status-page`'s `ci-triage.cjs`: on a pull request's `CI` or `Security`
  run completing, keep one self-updating comment naming each failed job, its failed
  step and a likely local command, with a `ci-failed` label kept in step with it. Reads
  only run, job and step metadata through the GitHub API, checks out only the default
  branch, and never touches the pull request's head.

### Changed

- Verify Terraform backend/provider identity and the live Kubernetes target before
  state operations or incident mutations. Bind review evidence to remote revision
  identities or a recorded local tree, and recheck freshness before the verdict.

- Align live agent task and runtime status records, check ownership overlaps before
  dispatch, and filter untrusted worker evidence before relaying it. Add a copyable
  checkpoint and successor receipt for interrupted work.
- Cover delegated agent output in security review and distinguish candidate-caused
  permission failures from evaluation infrastructure outages.
- Clarify that ambiguous GitLab publication failures require reconciliation before a
  write retry, even when the failure appears transient.

- Point terminal-agent AGENTS.md advice at the new router instead of a whole plugin
  bundle or `index.md`, in `docs/using.md`, `README.md` and the portable export's own
  shipped README: both are far past Codex's 32 KiB `project_doc_max_bytes` default,
  which truncates silently past that budget.
- Add a cede clause to `secret-rotation`'s description pointing scheduled renewal or an
  ACME rollout at the new `certificate-automation` skill — a genuine routing boundary
  between the two, not a change made to pass a check. Trimmed repeated filler
  ("provider", "whenever") elsewhere in the same description to keep it clear of the
  validator's headroom warning; its recorded length moved from 967 to 973 characters
  accordingly, and the `security` plugin stays well under its 11,000 ceiling at 10,473.
- Narrow `k8s-triage` to Kubernetes workload symptoms: drop its "or a live production
  incident" claim and the generic declare, comms-cadence, handoff and
  mitigated-versus-resolved steps, each replaced with a pointer to the new
  `incident-response` skill, which now owns them for every surface, Kubernetes included.
- Retry the actionlint and gitleaks downloads in `ci.yml` and `security.yml` on a
  transient network failure, with a 20-second connect timeout and a 60-second cap
  applied per attempt rather than libcurl's 300-second default, so the worst case of
  four attempts stays inside the five-minute job timeout; drop the thirteen
  fast-finishing jobs across both workflows from a ten-minute to a five-minute timeout,
  so a hang there is caught sooner; and add a `concurrency` group to
  `dependabot-auto-merge.yml`, the one workflow that had none, so a second push cancels
  a stale, still-idempotent run instead of racing it.
- Add `--retry-max-time 150` to the same two curl calls: `--retry` honours a server's
  `Retry-After` header and `--max-time` only bounds a single transfer, not the wait
  between retries, so a 429 or 503 with a long enough `Retry-After` could otherwise still
  run past the job's five-minute `timeout-minutes` even with every other cap in place. No
  retry is scheduled after 150 seconds, so the last attempt finishes within the job
  timeout regardless of what a server asks for.
- Re-run `ci.yml` when a pull request's title, body or base branch is edited, so the
  `naming` and `attribution` jobs check the current text instead of leaving a stale
  result standing.
- Define the GitHub pull request review thread lifecycle for findings, replies and resolution.
- Bring the README's CI section and documentation list, and CONTRIBUTING.md's pre-PR
  command list, up to date with the naming and attribution checks, the review
  instructions doc and the settings GitHub records outside this tree.
- Record that the owner enabled GitHub's native secret scanning, push protection,
  Dependabot alerts and Dependabot security updates on 2026-09-26, alongside the existing
  CI checks rather than in place of them, in `docs/ci.md`'s settings section and
  `docs/best-practices.md`'s status tables.
- Record the security settings as of 2026-10-03: the owner re-confirmed secret scanning,
  push protection, Dependabot alerts and Dependabot security updates, and private
  vulnerability reporting is confirmed on from the public API. Record that CodeQL runs
  from `security.yml`'s `codeql` job and that GitHub's default setup must stay off, since
  the two cannot both upload; `SECURITY.md` and the README now name these controls too.
  Stop claiming that Dependabot alerts cover what is pinned here: GitHub raises none for
  an action pinned by SHA, which every action here is, nor for a tool pinned in a
  workflow variable, and `pyproject.toml` declares no runtime dependencies, so
  `.github/dependabot.yml`'s version updates are what keep actions current. Name the
  unpinned `hatchling` build backend as the one package no update covers.
- Stop `docs/ci.md` and `CONTRIBUTING.md` from implying `make naming` and `make
  attribution` check the pull request title and body locally: the Makefile targets never
  set `PR_TITLE` or `PR_BODY`, so only CI checks them, once the pull request exists.
- Give the README a centred header with a navigation line, and collapse the provider
  comparison table behind a `<details>` toggle.
- Add a light and dark banner (`docs/assets/banner-light.svg`,
  `docs/assets/banner-dark.svg`) above the README's header, switching with the reader's
  GitHub theme via the `<picture>` pattern.
- Extend `/ship` to run `explorer` and, when the change rests on an outside claim,
  `investigator` in parallel for the survey stage, then merge the reviewed change itself
  once `reviewer`, `ci` and `security` pass, rather than stopping at judgement; move
  `implementer` and `investigator` off Opus onto Sonnet, with `effort` set per stage
  (`implementer` high, `explorer` and `investigator` medium); widen
  `docs/review-lessons.md`'s ledger to any review of a change here — the review stage, an
  automated PR reviewer, or a live run — and add a live-run trigger to `AGENTS.md`'s
  Review guidelines for a workflow `permissions:` change, a new API write in a shipped
  script, or a `workflow_run`/`schedule`/`pull_request_target` trigger.

### Removed

- Remove Bifrost, and OpenRouter as a general-purpose gateway, from the provider table,
  `docs/deepseek.md` and `providers.json`. OpenRouter stays as the one documented route
  to a DeepSeek model, for Claude Code only.

### Fixed

- Roll a failed production release back to the version that was serving before it. The
  `cloudflare` job now records that version with `wrangler deployments status --json`
  before deploying and passes its ID to `wrangler rollback`; without one, Wrangler picks
  the version uploaded before the newest, which after an earlier failed release is that
  failed release.
- Correct the initial catalogue's unpublished release claim and link to its immutable
  commit, keeping first-release preparation compatible with that comparison baseline.
- Refresh the Claude Code, Codex and Gemini CLI pins. Set the Claude trigger classifier's
  permission mode explicitly to `dontAsk` so the CLI's changed default cannot enable
  automatic approvals. Codex's unspecified model now defaults to GPT-6.1 Sol; compare
  eval runs only with the same explicit model and rerun both baseline and candidate.

- Bind recovery fences and late commits to submission attempt identities, so delayed
  notifications cannot authorize a retry of a newer pending request.

- Compare recall, specificity and expected-neighbour routing alongside aggregate rate
  in trigger-eval baseline reports, including legacy reports with missing metrics.

- Give `ci-triage.yml`'s job `pull-requests: write` alongside `issues: write`, rather
  than `issues: write` with `pull-requests: read`: a live run's first write, the
  triage comment, returned a 403 under the narrower grant, since `GITHUB_TOKEN` needs
  `pull-requests: write` to comment on or label a pull request regardless of GitHub's
  published endpoint data listing those endpoints under "Issues *or* Pull requests".
  `issues: write` stays, since creating the `ci-failed` label the first time a pull
  request needs it — the label does not exist until then — needs that grant
  separately from labelling with it once it exists.

## [Initial catalogue] - 2026-09-24

Initial catalogue snapshot; no release tag has been published. The catalogue at this commit:

- **89 agent skills** across eight plugins you install separately: `coding` (18 skills,
  3 subagents), `gamedev` (11 skills, 1 subagent, 1 command), `operations` (15 skills, 5
  subagents, 2 commands), `delivery` (9 skills, 1 subagent), `security` (11 skills, 3
  subagents, 2 commands), `manager` (13 skills, 2 subagents, 1 command), `personal` (7
  skills, 2 subagents) and `career` (5 skills).
- **Seventeen read-only subagents** shipped across seven of those plugins, each denied
  the tools it should not have, plus four more in `.claude/agents/` that ship to nobody
  and only run the two loops this repository uses on itself.
- **Six slash commands** shipped across four plugins, plus six more in
  `.claude/commands/` for working on this repository.
- **`skillcheck`**, the standard-library-only validator behind `make validate`: it
  checks frontmatter, dangling `references/` pointers, trigger eval sets and the
  marketplace manifest, and runs on Python 3.10 through 3.13.
- **A portable export** (`make portable`) that flattens every skill into a file any
  assistant that reads text can use, for ChatGPT, Grok, Codex and anything else with no
  skills loader of its own.
- **CI and Security gates**: `ci` validates, tests, lints and packages; `security` runs
  gitleaks, zizmor, ruff's flake8-bandit rules and CodeQL. Both are required checks on
  `main`.
- **Licence notice in every distributed artefact**: each `.skill` archive carries a
  `LICENSE.txt` and a `NOTICE.txt` beside `SKILL.md`, and the portable export carries
  `LICENSE` and `NOTICE` at its root and a short copy of the notice at the foot of every
  skill file and plugin bundle. The copyright notice names Serhii Zolotov (GitHub:
  greenblacked).

[Unreleased]: https://github.com/greenblacked/AI/compare/v0.7.0...HEAD
[0.7.0]: https://github.com/greenblacked/AI/compare/v0.6.1...v0.7.0
[0.6.1]: https://github.com/greenblacked/AI/compare/v0.6.0...v0.6.1
[0.6.0]: https://github.com/greenblacked/AI/compare/v0.5.2...v0.6.0
[0.5.2]: https://github.com/greenblacked/AI/compare/v0.5.1...v0.5.2
[0.5.1]: https://github.com/greenblacked/AI/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/greenblacked/AI/compare/v0.4.1...v0.5.0
[0.4.1]: https://github.com/greenblacked/AI/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/greenblacked/AI/compare/v0.3.2...v0.4.0
[0.3.2]: https://github.com/greenblacked/AI/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/greenblacked/AI/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/greenblacked/AI/compare/v0.2.2...v0.3.0
[0.2.2]: https://github.com/greenblacked/AI/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/greenblacked/AI/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/greenblacked/AI/compare/v0.1.13...v0.2.0
[0.1.13]: https://github.com/greenblacked/AI/compare/v0.1.12...v0.1.13
[0.1.12]: https://github.com/greenblacked/AI/compare/v0.1.11...v0.1.12
[0.1.11]: https://github.com/greenblacked/AI/compare/v0.1.10...v0.1.11
[0.1.10]: https://github.com/greenblacked/AI/compare/v0.1.9...v0.1.10
[0.1.9]: https://github.com/greenblacked/AI/compare/v0.1.8...v0.1.9
[0.1.8]: https://github.com/greenblacked/AI/compare/v0.1.7...v0.1.8
[0.1.7]: https://github.com/greenblacked/AI/compare/v0.1.6...v0.1.7
[0.1.6]: https://github.com/greenblacked/AI/compare/v0.1.5...v0.1.6
[0.1.5]: https://github.com/greenblacked/AI/compare/v0.1.4...v0.1.5
[0.1.4]: https://github.com/greenblacked/AI/compare/v0.1.3...v0.1.4
[0.1.3]: https://github.com/greenblacked/AI/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/greenblacked/AI/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/greenblacked/AI/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/greenblacked/AI/compare/9365d19bd40e79f52463b046927b17cfd448bb79...v0.1.0
[Initial catalogue]: https://github.com/greenblacked/AI/tree/9365d19bd40e79f52463b046927b17cfd448bb79
