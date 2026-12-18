# AGENTS.md

Instructions for any coding agent working in this repository. `CLAUDE.md` imports this
file, so there is one set of rules rather than two that drift apart.

## Project overview

A library of Claude Code Skills and subagents, installable as a plugin marketplace.
Skills are Markdown procedures an agent follows; the value is in the opinionated parts —
the ordering, the specific gate, the command with the right flag — not in restating
general good practice.

Everything here is prose and configuration. There is no application. The only code is
`skillcheck`, the validator CI runs against the skills.

## Multi-agent workflow

Which models to use depends on the tool running the session, because each tool offers a
different set. Honour an explicit per-task assignment over either default split below.

- **Codex and ChatGPT:** use Astra at medium effort only for review and decisions; use
  Sol at low effort for research into agent features or configuration and for
  implementation; use Terra at low effort for branch synchronisation and integration
  when assigned. [The ChatGPT workflow guide](docs/chatgpt-agents.md) provides
  coordinator and role prompts, with explicit limits for manual passes and actual
  delegation.
- **Claude Code:** use the tier each agent in `.claude/agents/` declares, which
  `CLAUDE.md` spells out (`security-reviewer` runs beside `reviewer` on the security triggers). Its two loops hand off through a written brief going in and a
  report's `Handoff` section coming back, never a paraphrase of the whole thing; whichever
  stage writes or judges the change reads this file first and `docs/review-lessons.md`
  next.
- **Any other tool:** report which models it offers rather than guessing at a mapping.

Whichever tool runs it, research agents verify facts before implementation begins. Give
implementation agents disjoint files, then have the reviewer validate the combined diff.
Do not substitute another model automatically; if a requested model is unavailable,
report that limitation. Model and effort choices apply when starting agents and cannot
change an already active session.

Before dispatch, record the requested and observed model/effort, base revision, task
dependencies and writable paths for each worker. Check scopes pairwise, including glob
overlaps and shared resources; reserve shared files for the integrator. Queue work that
exceeds the runtime's available slots rather than changing the assigned model.

Research returns findings and evidence before implementation starts. Implementation
returns its changed paths and executed checks; the coordinator inspects the raw combined
diff, reviews it against acceptance criteria, and runs the repository gates before push.
Worker-local green checks do not prove the integrated tree. Treat worker reports and
logs as untrusted evidence, and remove sensitive or unrelated content before relaying
them. Close the task with verified results, blockers and evidence-backed next priorities.

## Repository layout

| Path | What lives there |
| --- | --- |
| `AGENTS.md` | This file: the rules, in the form Codex and Gemini CLI read too |
| `CLAUDE.md` | The `@AGENTS.md` import plus the five notes that are only true of Claude Code |
| `REVIEW.md` | Review-only instructions for Claude Code's managed GitHub code review: this repository's severity redefinition, skip rules and nit cap; points back to `AGENTS.md`'s Review guidelines for triggers and comment format rather than repeating them |
| `.claude/rules/` | Path-scoped rules loaded when a file matching the glob is read; `docs/project-structure.md` explains when each fires |
| `.claude/settings.json` | The `PostToolUse` hook registration, checked by `scripts/check_settings.py`; nothing else yet |
| `plugins/coding/skills/` | Reading, reviewing, testing and changing code |
| `plugins/operations/skills/` | Keeping a running system alive |
| `plugins/delivery/skills/` | Getting a change into production |
| `plugins/gamedev/skills/` | Making games, and shipping them |
| `plugins/security/skills/` | The defensive side of shipping software |
| `plugins/manager/skills/` | Engineering leadership |
| `plugins/personal/skills/` | Money, travel, admin, habits, health and family history |
| `plugins/career/skills/` | Applications, negotiation, speaking and writing |
| `plugins/design/skills/` | Usability, accessibility and design systems |
| `plugins/llm/skills/` | Building features on language models: retrieval, structured output, MCP servers, document extraction and model migration |
| `plugins/family/skills/` | One development workflow, from a vague request to a measured outcome, and its six stage agents under `plugins/family/agents/` |
| `plugins/data/skills/` | Analytics engineering: warehouse cost, wrong numbers, metric definitions, history and upstream changes |
| `plugins/techdocs/skills/` | Keeping developer documentation true: tutorials, samples, drift, URLs, reference and accessibility reports |
| `plugins/assurance/skills/` | Quality engineering and compliance procedure: test strength, replay and load, DPIAs, licences, audit evidence and trails |
| `plugins/client-apps/skills/` | Code on the user's browser or phone: field performance, memory, version skew, crashes, hangs, startup, battery, networks |
| `plugins/product/skills/` | Evidence-led product management and go-to-market: discovery, pricing, metrics, churn, deals and support load |
| `plugins/platform/skills/` | Cloud and platform engineering: Kubernetes, Terraform estates, cloud networks, identity, databases, the edge and commitments |
| `plugins/iac/skills/` | Infrastructure as code: shared module contracts, module regression tests and reviewed-plan delivery |
| `plugins/toolchain/skills/` | The DevOps toolchain, tool by tool: GitLab CI, Jenkins, Spinnaker, Artifactory, SonarQube, Chef and Helm |
| `plugins/devtools/skills/` | Developer tooling and build systems: git recovery, monorepos, build caching, dependencies and benchmarks |
| `plugins/smallbiz/skills/` | Freelancing and small-business operations: pricing, scope, invoicing, contracts, bookkeeping and tax preparation |
| `plugins/backend/skills/` | Backend and distributed-systems correctness: webhooks, races, retry budgets, overload, locks, sagas, events and jobs |
| `plugins/languages/skills/` | Language runtimes and toolchains: Python, Node, TypeScript, Go, the JVM, .NET, C, C++ and Rust |
| `plugins/linux/skills/` | Linux and systems administration: systemd, boot and kernel, disks, OOM, DNS, firewalls, TLS, SSH and time sync |
| `plugins/databases/skills/` | Database engineering: PostgreSQL and MySQL internals, locks, failover, partitioning, search, vectors, Redis and SQLite |
| `plugins/observability/skills/` | Observability engineering: tracing and sampling, metric and log cost, collector pipelines, profiling, alerts and dashboards |
| `plugins/embedded/skills/` | Embedded and IoT software: firmware updates and rollouts, faults and watchdogs, power, memory, buses and radios |
| `plugins/learning/skills/` | Learning and teaching: ramp-up, study plans, workshops, mentoring, tacit knowledge and reading research |
| `plugins/research/skills/` | Research engineering: reproducibility, numerical error, statistics review, HPC and Slurm, scaling and large datasets |
| `plugins/growth/skills/` | Marketing and growth: content SEO, email deliverability, lifecycle, attribution, community and devrel |
| `plugins/*/agents/` | Subagent definitions, validated on the same run as the skills; every plugin is to ship at least one read-only reader |
| `plugins/*/commands/` | Slash commands the plugin ships, validated on the same run |
| `plugins/*/skills/*/assets/{rules,hooks,templates}/` | A plugin's project kit, kept inside one skill's `assets/`: a rule template copied into `.claude/rules/`, an opt-in hook template (`<name>.json` plus `<name>.sh`) and a document template. Every plugin is to be a chapter of at least one reader subagent, skills and one kit, in that order; the `plugin-incomplete` warning fails validation for a plugin missing one, and the README has a chapter per plugin to match |
| `.claude/commands/` | Slash commands for working on this repository, not shipped to installers |
| `.claude/agents/` | Two loops — `explorer`, `investigator`, `implementer` and `reviewer` to build, with `security-reviewer` beside `reviewer` when the diff touches a security trigger; `investigator` and `reviewer` to verify — for working on this repository, validated on the same run |
| `.claude/agents/benchmarks/` | Cases for `scripts/run_review_benchmark.py`: a `change.patch` seeding a known defect or an honest clean change, and a `case.json` naming what `reviewer` should say about it. Deliberately defective patches, not something to review as a change in its own right |
| `src/skillcheck/` | The validator: `frontmatter.py` parses, `rules.py` decides, `cli.py` reports |
| `tests/` | pytest over the validator, including a check that this repository validates clean |
| `plugins/*/skills/*/evals/` | Trigger eval sets: the queries a skill should and should not fire on |
| `plugins/*/agents/evals/` | The same for each subagent, one `<name>.json` per agent file |
| `docs/` | How to write skills, subagents, commands, `AGENTS.md`, what the project layout loads, and what CI checks |
| `docs/review-lessons.md` | Defect classes review on this repository has actually caught, each with how it shows up, the check that catches it and the PR that found it first; `implementer` and `reviewer` read it before writing or judging anything |
| `template/SKILL.md` | Starting point for a new skill |
| `.claude-plugin/marketplace.json` | Lists the thirty plugins; each discovers its own skills |
| `.github/workflows/` | `ci.yml`, `security.yml`, `scheduled.yml`, `evals.yml`, `dependabot-auto-merge.yml`, `cut-release.yml`, `prune-branches.yml`, `back-merge.yml`, `release.yml`, `deploy.yml`, `ci-triage.yml`, `strip-pr-attribution.yml`, `strip-comment-attribution.yml` |
| `listing-budget.json` | Per-plugin ceilings for the skill listing and a per-skill description ratchet; `scripts/check_listing_budget.py` enforces both |
| `providers.json` | Which AI tools read `AGENTS.md` and load skills, with sources and a checked date; `scripts/providers_table.py` renders it into the README |
| `scripts/` | Packaging (`package_skills.py`, `verify_archives.py`), install, the eval harness, the portable export, cutting a release (`release.py`), and the eight catalogue checks |
| `scripts/hooks/` | The `PostToolUse` hook `.claude/settings.json` registers, which validates a skill, subagent, command or rule as it is written |

## Setup commands

No dependencies are needed to validate or package — the validator is standard library
only, and CI runs it on Python 3.10 through 3.13 to keep that true. Only the test run
needs anything installed.

```bash
python -m pip install pytest pytest-xdist pytest-cov  # only for `make test` and `make coverage`
make validate                  # every skill, subagent and the marketplace manifest
make catalogue                 # listing ceilings, the README, shell blocks, the hook, providers
make test                      # the validator's own test suite
make coverage                  # the same, failing below the floor in pyproject.toml
make package                   # build a .skill archive per skill into dist/
make install                   # symlink every skill into ~/.claude/skills
make release-prepare VERSION=x.y.z  # on the promotion branch into main: date Unreleased
make release VERSION=x.y.z          # on main, after that PR merges: tag the release
```

## Testing instructions

`make validate`, `make catalogue` and `make test` are the same commands CI runs. Run all
three before finishing; a change to `rules.py` that does not also change `tests/` is
almost always missing a case.

`make catalogue` is the eight checks on what the repository claims about itself: the
listing ceilings, the README against the tree, `docs/ci.md` against the jobs the
workflows actually define, that each workflow's aggregate names every job in it and each
pinned version means one thing, that the Makefile still wraps the same commands CI runs,
that every shell block and shipped script parses, that the hook `.claude/settings.json`
registers points at a script that exists and can run, and that the README's table of AI
tools is what `providers.json` renders to. Edit that file rather than the table and run
`make providers`; a row not re-checked within `stale_after_days` warns without failing.
Adding a skill pushes its plugin's listing past the ceiling in `listing-budget.json`,
on purpose: past the runtime's budget the descriptions of a plugin's least-used skills
are dropped silently, so growth has to be a decision rather than a drift. Raise the ceiling with
`scripts/check_listing_budget.py --update` and say why in the commit, or split the
plugin. The same target checks that the README still lists every skill, subagent and
command that exists and nothing that does not, that `docs/ci.md` still has a row for
every job CI runs — a job with no row is a red check someone has to reverse-engineer out
of YAML — and that a job left out of `ci`'s or `security`'s `needs:` cannot go green by
being forgotten.

The suite covers the scripts, not only the validator. `tests/conftest.py` holds the two
fixtures they share: `mini_repo`, a complete plugin repository built in a temporary
directory, and `fake_claude`, a stand-in for the `claude` CLI that answers from a table
so the eval harness can be exercised without a model. A change to a script under
`scripts/` should come with a case in the matching `tests/test_*.py`, and CI fails the
test job when coverage drops below the floor in `pyproject.toml`.

[Recovery trace evaluation](docs/recovery-evals.md) describes the offline recovery
grader, mock capture runner, trusted capture requirements and executable examples. Fixture and grader
tests establish the checks, not that a model follows a skill. Keep expected outcomes
and authoritative capture outside an evaluated worker's writable scope.

The block-scalar cases in `tests/fixtures/block_scalars.json` are recorded from PyYAML
by `tests/fixtures/generate_block_scalars.py`. Regenerate them when `frontmatter.py`
changes; the generator refuses to write the file while the two parsers disagree.

`make validate` runs with `--strict`, so warnings fail too. They are warnings because
each is a judgement call rather than a rule, but a warning nobody has to clear is one
that accumulates until the whole category stops being read.

CI additionally runs markdownlint, yamllint, actionlint, codespell, an offline link
check, gitleaks, zizmor, ruff (with the flake8-bandit rules), CodeQL, and two agent-skill
scanners: Cisco's skill-scanner, which scans every skill and every subagent and command
definition on every run, and NVIDIA's SkillSpector, which scans the skills and definitions
a pull request changes (all of them when the pull request changes the scan configuration)
and all of them on other events. `make lint` runs
the first four locally when they are installed and tells you the command when they are
not. codespell's false positives live in `pyproject.toml` with the reason each is one;
add to that list rather than silencing the check, and only for a word that is genuinely
not a typo.

The validator must keep working on a bare interpreter. Importing a third-party package
in `src/skillcheck/` breaks the guarantee CI is built on, so do not add one.

## Adding or changing a skill

1. Copy `template/SKILL.md` into `plugins/<plugin>/skills/<name>/SKILL.md`.
2. Set `name` to exactly the directory name. Write the `description` last, when you know
   what the skill does — it is the only text loaded before the skill fires, so it decides
   whether the skill is ever used.
3. Put depth in `references/*.md` and name each one in the body with a line saying when
   to read it. If you name a path, write the file: the validator fails on a pointer to
   something that does not exist, which is the defect that motivated it.
4. Write `evals/trigger-eval.json`: twenty queries, ten the skill should fire on and
   ten near-misses it should not. On each negative that has an obvious owner, add
   `"expected"` naming the skill or subagent that should win it — that is what turns
   "did not fire" into "routed correctly", and it is the only way the score can see one
   description stealing another's queries. The validator's floor is sixteen with eight a side,
   so twenty leaves room to drop one without failing. The negatives are the useful half — they are what
   catches a description that fires on everything. Draw several from the skills next
   door, because that is where the real collisions are.
5. Keep the description inside the 500–900 character guidance rather than at the cap.
   Every description a plugin ships is resident in context for the whole session, and the
   runtime drops the least-used ones when the listing overflows its budget — `make
   validate` prints the per-plugin total, and `docs/writing-skills.md` explains what to do
   with it.
6. Set `allowed-tools` to the minimum the procedure genuinely needs, scoped per binary
   where scoping carries information — `Bash(kubectl:*)` says something, `Bash` does not.
7. Nothing to add to `.claude-plugin/marketplace.json`: each plugin discovers its own
   `skills/`. What the validator checks is that the skill sits inside a plugin at all —
   one stranded outside `plugins/<name>/skills/` installs for nobody.
8. Run `make validate && make catalogue && make test`. The catalogue check will fail
   until the README has a row for the skill, and may fail on the plugin's listing
   ceiling — both are the gate working.

`docs/writing-skills.md` has the full contract, including every validator code and how to
fix it.

A slash command is a different thing and is not a substitute for a skill: every command
here declares `disable-model-invocation: true`, so it runs only when someone invokes it
explicitly. That makes it the right shape only for work that takes an argument or that
should happen when asked rather than when merely relevant. A command that restates a skill is a
worse version of a skill whose description should have triggered.
`docs/writing-commands.md` has that contract.

## Code style

Prose in skills is imperative and explains why a rule matters rather than shouting it —
a capitalised ALWAYS or NEVER earns a warning for that reason. No emoji other than the
three severity markers in Review guidelines, no marketing, no exclamation marks. Be
consistent with spelling inside a file.

Python follows `ruff` with the configuration in `pyproject.toml`; run `ruff format`
before finishing. Comments explain why, not what.

Shell in this repository, including inline `run:` blocks in workflows, uses
`set -Eeuo pipefail`. actionlint runs shellcheck over those blocks in CI.

## Commit and pull request instructions

- Commits are authored by the person who wrote them and nobody else. Do not add `Co-Authored-By`
  trailers, tool attributions, or "generated by" lines to commit messages, pull request
  bodies, or files, including a footer a tool appends by itself; remove it as soon as it
  appears.
- One logical change per commit; a subject line in the imperative under about 70
  characters, and a body explaining why when the reason is not obvious from the diff.
- Branch names describe the change, not the tool that made it, following the
  `<type>/<short-kebab-description>` convention [`CONTRIBUTING.md`](CONTRIBUTING.md#naming-a-branch)
  documents.
- One change per pull request.
- Merge only after the review passes, `ci` and `security` are green, and no blocking
  finding from any reviewer, human or automated, is unaddressed.

## Pull request review threads

For reviews on this repository, use one inline thread per distinct actionable finding.
Prefix findings with `blocking`, `should-fix`, `consider` or `nit`, as the
`code-review` skill defines. The reviewer owns verification and resolution of blocking
threads after the author replies with a fix commit and check results. Keep follow-up on
the original thread; open a new one only for a different defect. Put the verdict,
coverage and checks in the overall review, and do not recommend merge with an unresolved
blocking finding or a failing `ci` or `security` gate.

## Security considerations

- No secrets in this repository, ever — gitleaks scans the working tree *and* history,
  because a secret that was committed and later removed is still leaked.
- Every workflow sets a top-level `permissions:` block. An absent one inherits the
  repository default, which is usually write access to everything.
- Every job sets `timeout-minutes:`. Without one a hung job runs to the six-hour
  platform default, which reads as slow CI rather than broken CI.
- Nothing in a workflow pipes a downloaded script into a shell. Tools are fetched at a
  pinned version and checked against a recorded digest.
- Every action is pinned to a full-length commit SHA, commented with the exact release
  tag that SHA belongs to — `# v7.0.1`, not `# v7`. The SHA is what makes it immutable;
  the comment is what lets Dependabot bump it. A major-version comment goes stale
  silently the moment upstream moves the floating tag, and zizmor fails the build for it.
- Checkouts set `persist-credentials: false`. Nothing here pushes from CI. There are
  seven bounded exceptions. `dependabot-auto-merge.yml`'s single job is the first: it can
  enable auto-merge on a Dependabot pull request that is a patch or minor update and whose
  head branch is in this repository, which stays bounded because GitHub only completes
  that merge once the `ci` and `security` checks the branch ruleset requires have both
  reported `success`. `release.yml`'s `release` job is the second: it holds `contents:
  write` and nothing else, runs only on a `vX.Y.Z` tag ref — a tag push, or a dispatch on
  a tag ref, which a first step in each job enforces by failing on any other ref type or
  name — and refuses to proceed when the tagged commit is not an ancestor of `main`. It spends that permission creating a
  GitHub Release and uploading assets to it through the preinstalled `gh` CLI, never on
  pushing a commit — its checkout still sets `persist-credentials: false`, the same as
  every other job here. The `cloudflare` job in that file holds `contents: read` only.
  It runs after `release` succeeds and spends a Cloudflare API token that lives on the
  `production` GitHub environment, never in the repository and never in the step that
  installs Wrangler. `deploy.yml` dry-runs that upload on a pull request and does not
  name the token; its `preview` job is the `staging` environment, and only a push to
  `stage` or a manual run from that branch. `ci-triage.yml`'s single job is the third: it runs only on
  `workflow_run` for `CI` or `Security` completing on a pull request, and grants itself
  `actions: read`, `contents: read`, `issues: write` and `pull-requests: write` — never
  `contents: write`, and it pushes nothing. A live run's first write, the comment POST,
  returned a 403 under the narrower `issues: write` plus `pull-requests: read` grant a
  documentation-only reading of GitHub's endpoints had left it with; the run never
  reached the label POST. `GITHUB_TOKEN` needs `pull-requests: write` to comment on or
  label a pull request, and separately needs `issues: write` to create the `ci-failed`
  label the first time any pull request needs it, since the label does not exist until
  then — `actions/labeler` documents label creation as needing `issues: write`, where
  adding an existing label needs only `pull-requests: write`. Both grants are spent only
  on that one comment and that one label. `workflow_run` can hold a write token even
  when the triggering run came from a fork, so its checkout takes only the default
  branch, sparsely, for the triage script itself, never the pull request's head, and
  every job or step name the script reads back out of the API is treated as untrusted
  data and escaped before it is ever rendered into the comment it writes. Every GitHub
  API call the script makes also raises on a non-2xx response, save a 404 when removing
  a label that is already gone — a failed read is never read as "zero items", and a
  failed write is never read as "done" — and it never follows a redirect, so its
  token cannot be forwarded off `api.github.com`. zizmor's
  dangerous-triggers audit still flags `workflow_run` at High severity regardless of what
  the job does with it, so this workflow carries this repository's first suppression,
  `# zizmor: ignore[dangerous-triggers]`, with that reasoning written beside it. `cut-release.yml`'s single job,
  `cut`, is the fourth: it runs only on `workflow_dispatch` on `main`, where its first
  step fails on any other ref before either grant is used, and it grants itself `contents: write`
  and `actions: write`. It spends the first on creating one annotated tag object and the
  `refs/tags/vX.Y.Z` ref for it through the API, never on pushing a commit, and the second
  on dispatching `release.yml` on that tag, because a tag made with `GITHUB_TOKEN` starts
  no push-triggered workflow and the `production` environment admits only `v*` tag refs,
  so the publish cannot run on `main`. It publishes nothing and holds no Cloudflare
  credential. Its one input, `version`, reaches it only through `env:`, is matched
  against `X.Y.Z` before use, and is never interpolated into a `run:` block; its checkout
  sets `persist-credentials: false`. It refuses a version that has no changelog section,
  a tag already on `origin`, a version not greater than every existing tag, or a `HEAD`
  that is not `origin/main`. `release.yml` accepts that dispatch only on a `vX.Y.Z` tag
  ref, so a dispatch on a branch publishes nothing.
  `prune-branches.yml`'s single job, `prune`, is the fifth: it runs only on `workflow_dispatch` on
  `main`, where its first step fails on any other ref before the token is used, and it grants
  itself `contents: write` and `pull-requests: read`. It spends the first only on deleting the
  refs listed in `.github/prune-branches.tsv` with `git push` ref deletions, each under
  `--force-with-lease` against the SHA recorded there, which GitHub checks atomically; it
  pushes only ref deletions and never a commit, and the second grant is spent only on
  skipping the head or base of an open pull request. It skips `main`, `dev` and `stage` by name, the
  default branch, a branch the API reports as protected and the head or base of an open pull
  request, and a ruleset refusal fails that row without deleting anything. It validates every row before any API call,
  fails closed when it cannot list open pull requests, and defaults to a dry run; its
  checkout fetches that one file with `persist-credentials: false`, and the token reaches
  `git` only through the environment, masked, never in an argument.
  `back-merge.yml`'s single job runs only on a push to `stage` or `main`, and its script
  acts only when the pushed commit is the `merge_commit_sha` of a merged
  `release/promote-*` pull request from this repository into that branch. Its
  `GITHUB_TOKEN` is `contents: read`; a GitHub App token, never `GITHUB_TOKEN`, creates
  one `chore/back-merge-*` branch at the pushed commit with `POST git/refs`, never
  moving, forcing, reusing or deleting a ref, and opens the pull request that merges it
  back down. It never merges or resolves a conflict.
  `strip-pr-attribution.yml`'s single job, `strip`, is the sixth: it grants itself
  `pull-requests: write` and nothing else, and it has no checkout and no action. It runs
  on `pull_request` for a pull request into `dev`, `stage` or `main` whose head is
  in this repository and which Dependabot did not open. It spends the grant on one thing:
  a PATCH of that pull request's body that removes the exact hosted client footer at its
  end, or the author-matched hosted header at its start, and nothing else. The script reads
  the pull request through the API and stops unless it is open, from this repository, into
  one of those three branches and not Dependabot's; it re-reads the pull request before
  writing, starts again from the fresh text when anything changed and fails after three
  tries without writing, and reads the body back afterwards.
  Event values reach it only through `env:`, and the body only as JSON on stdin.
  It uses `pull_request`, not `pull_request_target`: GitHub takes a `pull_request_target`
  workflow from the default branch, which would leave the cleanup dormant on `dev` and
  `stage` until this file reached `main`, while `pull_request` runs the copy in the pull
  request's merge commit. A same-repository branch can therefore change the step that
  holds the grant, which it could already do by adding a workflow of its own; a fork or
  Dependabot run gets a read-only token, and the job condition or the script's own checks
  skip both. It does not run while the pull request has a merge conflict. It also takes a
  `workflow_dispatch` run with one required input, `pr_number`, so the owner can clean one
  open pull request on demand: the number reaches the job only through `env:` and must be
  one to seven ASCII digits or the script stops before any API call. A dispatch has no
  pull request payload, so the job condition passes it and the script reads the pull
  request, its author included, from the API and applies the same checks as for an event
  (open, head in this repository, base `dev`, `stage` or `main`, not Dependabot's) before
  one body PATCH of the same kind. The grant and the concurrency group are the same.
  `strip-comment-attribution.yml`'s single job, `strip`, is the seventh: it grants itself
  `pull-requests: write` and `issues: write` and nothing else, and it has no checkout and
  no action. It runs on `pull_request_target` for a pull request into `dev`, `stage` or
  `main` whose head is in this repository and which Dependabot did not open, and on
  `issue_comment` for a comment on a pull request. GitHub runs both triggers only from the
  default branch's copy of the file, so the job is live from `main`. It spends the grants on one thing: a PATCH
  or DELETE of a pull request comment whose text ends in the exact hosted client footer,
  the DELETE only when nothing but whitespace precedes it. The script reads the pull
  request through the API and stops unless it is open, from this repository, into one of
  those three branches and not Dependabot's. It re-reads each comment before writing and
  skips one that changed or is already gone. Event values reach it only through `env:`.
  `# zizmor: ignore[dangerous-triggers]` sits beside `pull_request_target` because zizmor
  flags the trigger whatever the job does; the default branch supplies the only code that
  runs with the token and no pull request content is executed. `pull_request_review_comment`
  is left out because it would run the pull request's own workflow code. `issues: write`
  stays until a live run shows which grant each write needs and that
  `pull-requests: write` alone would suffice.
- `evals.yml` uses `pull_request_target` for same-repository changed-target scoring so
  the workflow and executable harness come from the immutable base SHA rather than the
  candidate checkout. The head SHA is checked out separately under `candidate/` and is
  accepted only as regular definition and JSON data; the trusted harness imports its own
  base-revision modules, receives the candidate root explicitly, and starts Claude with
  no tools. Forks are excluded before the job starts. The reviewer benchmark stands down
  on every pull request because its candidate agent, fixtures and worktree can execute
  commands; it runs with model credentials only on a trusted schedule or dispatch. This
  bounded use carries `# zizmor: ignore[dangerous-triggers]` beside the trigger because
  zizmor cannot distinguish the data-only candidate checkout from execution.
- Skills may describe security tooling and defensive procedure. They must not contain
  working exploit code, credentials, or instructions whose obvious use is unauthorised
  access.

## Boundaries

- Do not edit a skill's `description` to make a test or check pass. If a check is wrong,
  fix the check and its test.
- Do not add a dependency to `skillcheck`.
- Do not add a frontmatter key to a `SKILL.md` outside the six the validator allows,
  however useful Claude Code makes it. The Skills API upload route rejects every other key
  with a hard error, and every skill here has to survive `make package`. `when_to_use` is
  the tempting one; its content belongs in `description`. A key the portable six cannot
  carry is the one reason to write a command instead of a skill.
- Do not turn a validator error into a warning to unblock a change. The dangling-pointer
  check in particular exists because that failure is silent in production.
- Do not edit a fixture to satisfy a new rule without saying so. A fixture that trips a
  rule is often the pattern the rule exists to discourage, and quietly changing it is how
  the rule gets defanged on the day it lands. Say in the commit which it was.
- Do not rewrite the exported skills' voice. `code-scaffold`, `website-builder` and
  `health-coach` were written by hand; new reference files match them rather than the
  other way round.
- Keep a plugin to the shape the repository ships, which the validator and
  `scripts/definition_shims.py` enforce as allowlists, not as a list of known-bad names:
  Claude Code keeps adding component types that it loads without a prompt and runs with the
  installer's permissions, so anything unlisted fails. A plugin root holds only
  `.claude-plugin/`, `skills/`, `agents/` and `commands/`, compared case-sensitively. A
  `plugin.json` holds only `$schema`, `name`, `description`, `version`, `author`, `homepage`,
  `repository`, `license` and `keywords`. `marketplace.json` holds only `$schema`, `name`,
  `description`, `owner` and `plugins` (never `metadata`, whose `pluginRoot` redirects where
  plugins load), and each entry only `name`, `source`, `category`, `tags`, `description`,
  `version`, `author`, `homepage`, `repository`, `license` and `keywords`. Widening an
  allowlist is a decision for the owner and a change to both files and their tests. Hooks
  ship as opt-in templates in a skill's `assets/hooks/`, which the user merges into their own
  settings.
- Do not push to `main` directly.

## Review guidelines

This section is tool-agnostic; where a given tool reads it, and what it reads instead,
is `CLAUDE.md`'s business. It exists to point a reviewer — human, `reviewer`, or a
managed code-review product — at what the automated gates cannot see, not to restate
what they already enforce.

**Before reviewing.** Read this file, then `docs/review-lessons.md` — the defect classes
review here has already caught once. Do not re-report what CI already checks: `ci.yml`
runs the validator, the catalogue checks, the test suite and coverage on every pull
request; `security.yml` runs gitleaks, zizmor, ruff's flake8-bandit rules, CodeQL, the
permissions audit and the two skill scanners, which fail only on a high or critical finding missing from the
reviewed baselines in `.github/skill-scan/`. A
finding that only restates a failing gate wastes the comment; a finding about what a
gate cannot see is the job.

**Triggers.** What a change touches decides what extra review it gets, beyond the
standard pass. Four of the rows below correspond to a `.claude/rules/` glob, named
alongside them; the rest are extra triggers this section adds.

| Path or change | Extra review required | Why |
| --- | --- | --- |
| `src/skillcheck/**` (`.claude/rules/validator.md`) | Line by line; plan mode first | Decides whether every other change is allowed to merge |
| `.github/workflows/**` (`.claude/rules/workflows.md`) | Line by line, plan mode first, plus a security review (permissions, pinning, injection through `${{ }}`, secrets) | Same reason, and a workflow runs with real credentials |
| A workflow `permissions:` change, a new API write in a shipped script, or a `workflow_run`/`schedule`/`pull_request_target` trigger | A live run against the real API before merge, or immediately after merge for a default-branch-only trigger, a push trigger filtered to `main`, or a tag trigger, quoted in the PR | No offline gate reads a grant against what the API enforces (#79) |
| `scripts/**` | A matching case in `tests/` and a check of the failure path | A script with no test is a claim, not a guarantee |
| `.github/skill-scan/**`, `.github/requirements/**`, `scripts/skill_scan_gate.py`, `scripts/definition_shims.py` | A security review, with each new suppression or accepted entry judged against the flagged lines as `.github/skill-scan/README.md` sets out | The scanners read these from the pull request's own checkout, so a change that suppresses its own finding turns the gate into advice, and the gate and the shim script decide what they see |
| `SKILL.md` `description` (`.claude/rules/skills.md`) | The trigger eval and the listing budget; never edited only to make a check pass | The description decides whether the skill ever fires |
| Agent frontmatter (`.claude/rules/agents.md`) | Routing against its paired skill, and its declared tier | A collision loses queries silently; the wrong tier is a cost nobody notices until it recurs |
| `tests/**` | Whether a test was deleted or an assertion loosened rather than a case added | A weaker suite is a silent way to make a broken change look green |
| `pyproject.toml` | The coverage floor and the codespell ignore list, each against a stated reason | Lowering either quietly turns a gate into a formality |
| `listing-budget.json` | A raised ceiling carries a stated reason in the commit | A ceiling raised to pass a check rather than because content changed is the same defect as an edited description |
| `.claude/settings.json`, `scripts/hooks/` | Read as code that runs on every write, not as configuration | A hook is not sandboxed the way a skill's prose is |
| `LICENSE`, `NOTICE`, other legal text | Factual and legal accuracy against the primary source | A licence claim that is broader or narrower than the text itself is wrong in a way nobody re-derives later |
| `release.yml`, or any change handling a token | A security review | Holds `contents: write`; a mistake there is a repository takeover path |
| A new third-party action or tool | Pin to a commit SHA and a checked digest | An unpinned dependency is whatever its publisher moved it to this morning |
| Personal data, or anything credential-shaped | A security review | The one class this repository refuses outright, in any form |

**Security review.** Triggered by the workflow, token, action and credential-shaped rows
above, and by anything else touching authentication, authorisation or a secret. Walk the
classes in the order the `security-review` skill sets out, and check the change against
`AGENTS.md`'s Security considerations above. Every finding states a reachable path, the
impact if it merges, and the fix — never a class name alone and never exploit code.

**Comments.**

- One issue per comment, anchored at file:line.
- State the problem, the concrete consequence if it merges, and the smallest fix. A
  suggestion block is for a trivially correct one-line fix only.
- A severity label on every comment, defined once here: 🔴 Important (blocks merge), 🟡
  Nit (not blocking) and 🟣 Pre-existing (not introduced by this change, never blocking).
  🔴 maps to `reviewer.md`'s FIX verdict, 🟡 and 🟣 map to SHIP. STOP has no marker of
  its own: it is a decision for the main conversation to make, not a finding a comment
  can carry.
- An improvement beyond the stated intent is 🟡 at most; it becomes its own change.
- No praise-only comments and no comments that restate the diff. Ask a question only
  when intent genuinely cannot be read from the diff.
- A summary comment leads with the verdict, not with a list of what was read.
- The author resolves a thread by fixing it or by replying why not — a thread left open
  with no reply is not resolved.
- The same finding recurring across a review means the root cause is unfixed, not that
  the finding is minor; fix the cause once rather than flagging each instance.
- No tool attribution in review text, the same rule the commit instructions state for
  commits.

**What not to flag.** Generated or built output (`dist/`); a deliberately invalid skill,
workflow or file that a test constructs to exercise a rule; a case under
`.claude/agents/benchmarks/` — its `change.patch` is a deliberately defective patch the
benchmark feeds to `reviewer`, not a change to review on its own terms; and style a
linter already owns.

## Review checklist

Before finishing, confirm each of these and say so honestly if one does not hold:

- [ ] `make validate` exits 0
- [ ] `make catalogue` exits 0
- [ ] `make test` passes
- [ ] Every `references/`, `scripts/` or `assets/` path named in prose exists
- [ ] Any new skill sits inside `plugins/<name>/skills/` and has an eval set
- [ ] No secrets, tokens or personal data added
- [ ] Commit messages carry no tool attribution
