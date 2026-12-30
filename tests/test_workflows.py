"""The checks on the workflows themselves.

Two failures with no symptom. A job left out of the aggregate fails while the required
check reports success, so the pull request merges and the only trace is a red job nobody
has to look at. And a version pinned in two places diverges the first time one of them is
bumped, after which the same check runs on two versions of one tool.
"""

from __future__ import annotations

import re

import pytest

from tests.conftest import REPO, load_script

workflows = load_script("check_workflows.py")


GATING = """---
name: Demo
on: [push]

permissions: {}

env:
  TOOL_VERSION: '1.2.3'

jobs:
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - run: echo build
  lint:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - run: echo lint
  demo:
    if: always()
    needs:
      - build
      - lint
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - run: echo gate
"""

# No `if: always()` and no `needs:`, so it declares no aggregate at all.
UNGATED = """---
name: Loose
on: [schedule]

permissions: {}

jobs:
  solo:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - run: echo solo
"""


def known_ci_gate():
    """The extra contract enforced only for this repository's named gate files."""
    return (
        GATING.replace("  demo:\n", "  ci:\n")
        .replace(
            "    steps:\n      - run: echo gate\n",
            "    steps:\n"
            "      - name: Verify jobs\n"
            "        env:\n"
            "          NEEDS_JSON: ${{ toJSON(needs) }}\n"
            "        run: |\n"
            "          set -Eeuo pipefail\n"
            "          python3 scripts/check_job_results.py build lint\n",
        )
        .replace("    if: always()\n", "    name: ci\n    if: always()\n")
    )


def write_workflows(root, **files):
    directory = root / ".github" / "workflows"
    directory.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (directory / f"{name}.yml").write_text(text, encoding="utf-8")
    return root


# --- the aggregate ---------------------------------------------------------------


def test_a_complete_aggregate_passes(tmp_path, capsys):
    write_workflows(tmp_path, demo=GATING)
    assert workflows.check(tmp_path) == 0
    assert "1 aggregate(s) name every job" in capsys.readouterr().out


def test_a_job_missing_from_the_aggregate_fails(tmp_path, capsys):
    # The failure this file exists for: the required check goes green while `lint` is
    # red, so nothing stops the merge.
    write_workflows(tmp_path, demo=GATING.replace("      - lint\n", ""))
    assert workflows.check(tmp_path) == 1
    out = capsys.readouterr().out
    assert "job `lint` is missing from `demo`'s needs" in out
    assert "would not fail the required check" in out


def test_the_aggregate_naming_a_job_that_is_gone_fails(tmp_path, capsys):
    write_workflows(tmp_path, demo=GATING.replace("      - lint\n", "      - retired\n"))
    assert workflows.check(tmp_path) == 1
    assert "needs `retired`, which is not a job" in capsys.readouterr().out


def test_a_workflow_with_no_aggregate_is_skipped_not_failed(tmp_path, capsys):
    # scheduled.yml gates nothing, so requiring an aggregate of it would
    # be inventing a rule rather than enforcing one.
    write_workflows(tmp_path, loose=UNGATED)
    assert workflows.check(tmp_path) == 0
    assert "0 aggregate(s)" in capsys.readouterr().out


def test_two_aggregates_in_one_workflow_are_reported_not_guessed_at(tmp_path, capsys):
    second = (
        GATING
        + """  extra:
    if: always()
    needs:
      - build
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - run: echo extra
"""
    )
    write_workflows(tmp_path, demo=second)
    assert workflows.check(tmp_path) == 1
    assert "more than one job looks like the aggregate" in capsys.readouterr().out


def test_an_inline_needs_list_is_read(tmp_path):
    # The block list is this repository's style, not the contract; a rewrite to the
    # inline form must not make the gate go blind.
    inline = GATING.replace(
        "    needs:\n      - build\n      - lint\n", "    needs: [build, lint]\n"
    )
    write_workflows(tmp_path, demo=inline)
    assert workflows.check(tmp_path) == 0


def test_a_single_unlisted_need_is_read(tmp_path, capsys):
    single = GATING.replace("    needs:\n      - build\n      - lint\n", "    needs: build\n")
    write_workflows(tmp_path, demo=single)
    assert workflows.check(tmp_path) == 1
    assert "job `lint` is missing" in capsys.readouterr().out


def test_a_needs_shape_that_cannot_be_read_fails_loudly(tmp_path, capsys):
    # Reading it as an empty list would drop every dependency and still pass the file,
    # which is the vacuous pass this whole script is written against.
    broken = GATING.replace("      - build\n", "      build: {}\n")
    write_workflows(tmp_path, demo=broken)
    assert workflows.check(tmp_path) == 1
    assert "could not read this `needs:`" in capsys.readouterr().out


def test_a_needs_key_with_an_unreadable_value_fails_loudly(tmp_path, capsys):
    broken = GATING.replace("    needs:\n      - build\n      - lint\n", "    needs: {a: b}\n")
    write_workflows(tmp_path, demo=broken)
    assert workflows.check(tmp_path) == 1
    assert "could not read this `needs:`" in capsys.readouterr().out


def test_a_workflow_with_no_jobs_is_reported_not_skipped(tmp_path, capsys):
    write_workflows(tmp_path, demo="---\nname: Demo\non: [push]\npermissions: {}\n")
    assert workflows.check(tmp_path) == 1
    assert "found no job in this workflow" in capsys.readouterr().out


def test_a_job_key_with_a_trailing_comment_is_still_a_job(tmp_path, capsys):
    commented = GATING.replace("  lint:\n", "  lint:  # the linter\n")
    write_workflows(tmp_path, demo=commented)
    assert workflows.check(tmp_path) == 0


def test_a_top_level_key_after_the_jobs_block_ends_the_walk(tmp_path):
    trailing = GATING + "\nconcurrency:\n  group:\n    name: demo\n"
    write_workflows(tmp_path, demo=trailing)
    assert workflows.check(tmp_path) == 0


def test_the_known_ci_gate_calls_the_shared_helper(tmp_path):
    write_workflows(tmp_path, ci=known_ci_gate())
    assert workflows.check(tmp_path) == 0


def test_the_known_gate_display_name_is_fixed(tmp_path, capsys):
    write_workflows(tmp_path, ci=known_ci_gate().replace("    name: ci\n", "    name: green\n"))
    assert workflows.check(tmp_path) == 1
    assert "must have display name `ci`" in capsys.readouterr().out


def test_the_known_gate_passes_the_whole_needs_object(tmp_path, capsys):
    write_workflows(tmp_path, ci=known_ci_gate().replace("toJSON(needs)", "toJSON(job)"))
    assert workflows.check(tmp_path) == 1
    assert "must pass `${{ toJSON(needs) }}`" in capsys.readouterr().out


def test_the_known_gate_helper_arguments_match_needs(tmp_path, capsys):
    write_workflows(
        tmp_path,
        ci=known_ci_gate().replace("check_job_results.py build lint", "check_job_results.py build"),
    )
    assert workflows.check(tmp_path) == 1
    assert "helper job IDs must exactly match its needs list" in capsys.readouterr().out


def test_the_known_gate_cannot_replace_the_helper_with_inline_shell(tmp_path, capsys):
    write_workflows(
        tmp_path,
        ci=known_ci_gate().replace(
            "python3 scripts/check_job_results.py build lint", "test success = success"
        ),
    )
    assert workflows.check(tmp_path) == 1
    assert "must call `python3 scripts/check_job_results.py`" in capsys.readouterr().out


def test_the_known_gate_condition_is_exact(tmp_path, capsys):
    write_workflows(tmp_path, ci=known_ci_gate().replace("if: always()", "if: always() && false"))
    assert workflows.check(tmp_path) == 1
    assert "must use exactly always()" in capsys.readouterr().out


def test_the_known_gate_helper_step_cannot_be_conditional(tmp_path, capsys):
    conditional = known_ci_gate().replace(
        "        env:\n          NEEDS_JSON:",
        "        if: false\n        env:\n          NEEDS_JSON:",
    )
    write_workflows(tmp_path, ci=conditional)
    assert workflows.check(tmp_path) == 1
    assert "helper step must be unconditional" in capsys.readouterr().out


def test_the_known_gate_helper_step_cannot_continue_on_error(tmp_path, capsys):
    softened = known_ci_gate().replace(
        "        env:\n          NEEDS_JSON:",
        "        continue-on-error: true\n        env:\n          NEEDS_JSON:",
    )
    write_workflows(tmp_path, ci=softened)
    assert workflows.check(tmp_path) == 1
    assert "may not continue on error" in capsys.readouterr().out


@pytest.mark.parametrize("key", ["if: false", "continue-on-error: true"])
def test_the_known_gate_rejects_a_forbidden_property_as_the_step_list_key(tmp_path, capsys, key):
    softened = known_ci_gate().replace("      - name: Verify jobs\n", f"      - {key}\n")
    write_workflows(tmp_path, ci=softened)
    assert workflows.check(tmp_path) == 1
    assert "helper step must be unconditional" in capsys.readouterr().out


def test_the_known_gate_job_cannot_continue_on_error(tmp_path, capsys):
    softened = known_ci_gate().replace(
        "    if: always()\n", "    if: always()\n    continue-on-error: true\n"
    )
    write_workflows(tmp_path, ci=softened)
    assert workflows.check(tmp_path) == 1
    assert "`ci` may not continue on error" in capsys.readouterr().out


@pytest.mark.parametrize(
    "extra",
    ["          exit 0\n", "          set +e\n", "          true\n"],
)
def test_the_known_gate_run_block_contains_only_strict_setup_and_helper(tmp_path, capsys, extra):
    softened = known_ci_gate().replace(
        "          python3 scripts/check_job_results.py build lint\n",
        extra + "          python3 scripts/check_job_results.py build lint\n",
    )
    write_workflows(tmp_path, ci=softened)
    assert workflows.check(tmp_path) == 1
    assert "followed by only the shared helper" in capsys.readouterr().out


# --- the pins --------------------------------------------------------------------


def test_a_pin_that_agrees_across_workflows_passes(tmp_path, capsys):
    write_workflows(
        tmp_path,
        demo=GATING,
        loose=UNGATED.replace(
            "permissions: {}\n", "permissions: {}\n\nenv:\n  TOOL_VERSION: '1.2.3'\n"
        ),
    )
    assert workflows.check(tmp_path) == 0
    assert "1 pin(s) agree" in capsys.readouterr().out


def test_a_pin_that_disagrees_across_workflows_fails(tmp_path, capsys):
    write_workflows(
        tmp_path,
        demo=GATING,
        loose=UNGATED.replace(
            "permissions: {}\n", "permissions: {}\n\nenv:\n  TOOL_VERSION: '9.9.9'\n"
        ),
    )
    assert workflows.check(tmp_path) == 1
    out = capsys.readouterr().out
    assert "TOOL_VERSION is pinned to more than one value" in out
    assert "1.2.3" in out and "9.9.9" in out


def test_a_pin_that_disagrees_within_one_workflow_fails(tmp_path, capsys):
    # The bug this check shipped with first: collecting pins into a mapping kept
    # whichever came last, so two values in one file collapsed into one and passed.
    twice = GATING.replace(
        "      - run: echo build\n",
        "      - run: echo build\n        env:\n          TOOL_VERSION: '9.9.9'\n",
    )
    write_workflows(tmp_path, demo=twice)
    assert workflows.check(tmp_path) == 1
    out = capsys.readouterr().out
    assert "TOOL_VERSION is pinned to more than one value" in out
    assert "1.2.3" in out and "9.9.9" in out


def test_a_step_level_pin_is_seen(tmp_path, capsys):
    # A pin can sit in a step-level block as well as at the top of the workflow,
    # so a check that only read the top of a file would have missed them entirely.
    stepped = UNGATED.replace(
        "      - run: echo solo\n",
        "      - run: echo solo\n        env:\n          TOOL_VERSION: '1.2.3'\n",
    )
    write_workflows(tmp_path, demo=GATING, loose=stepped)
    assert workflows.check(tmp_path) == 0
    assert "1 pin(s) agree" in capsys.readouterr().out


def test_a_digest_is_compared_like_any_other_pin(tmp_path, capsys):
    write_workflows(
        tmp_path,
        demo=GATING.replace("  TOOL_VERSION: '1.2.3'\n", "  TOOL_SHA256: 'aa'\n"),
        loose=UNGATED.replace(
            "permissions: {}\n", "permissions: {}\n\nenv:\n  TOOL_SHA256: 'bb'\n"
        ),
    )
    assert workflows.check(tmp_path) == 1
    assert "TOOL_SHA256 is pinned to more than one value" in capsys.readouterr().out


def test_npm_lock_pin_agrees_with_manifest_and_lockfile(tmp_path):
    write_workflows(
        tmp_path,
        demo=GATING.replace("  TOOL_VERSION: '1.2.3'\n", "  WRANGLER_VERSION: '2.1.291'\n"),
    )
    client = tmp_path / "deploy"
    client.mkdir()
    (client / "package.json").write_text(
        '{"dependencies": {"wrangler": "2.1.291"}}', encoding="utf-8"
    )
    (client / "package-lock.json").write_text(
        '{"packages": {"node_modules/wrangler": '
        '{"version": "2.1.291", "integrity": "sha512-abc"}}}',
        encoding="utf-8",
    )
    assert workflows.check(tmp_path) == 0


def test_npm_lock_pin_reports_missing_or_mismatched_lockfile(tmp_path, capsys):
    write_workflows(
        tmp_path,
        demo=GATING.replace("  TOOL_VERSION: '1.2.3'\n", "  WRANGLER_VERSION: '2.1.291'\n"),
    )
    client = tmp_path / "deploy"
    client.mkdir()
    assert workflows.check(tmp_path) == 1
    assert "missing package.json or package-lock.json" in capsys.readouterr().out

    (client / "package.json").write_text("{bad", encoding="utf-8")
    (client / "package-lock.json").write_text("{}", encoding="utf-8")
    assert workflows.check(tmp_path) == 1
    assert "lockfile is not JSON" in capsys.readouterr().out

    (client / "package.json").write_text(
        '{"dependencies": {"wrangler": "2.1.0"}}', encoding="utf-8"
    )
    (client / "package-lock.json").write_text(
        '{"packages": {"node_modules/wrangler": '
        '{"version": "2.1.1", "integrity": "sha256-wrong"}}}',
        encoding="utf-8",
    )
    assert workflows.check(tmp_path) == 1
    out = capsys.readouterr().out
    assert "depends on wrangler '2.1.0'" in out
    assert "installs wrangler '2.1.1'" in out
    assert "missing sha512 integrity" in out


def test_npm_lock_pin_reports_a_missing_client_directory(tmp_path, capsys):
    # A deleted or renamed client directory used to pass, and the install failed only
    # later, in the job that needed it.
    write_workflows(
        tmp_path,
        demo=GATING.replace("  TOOL_VERSION: '1.2.3'\n", "  WRANGLER_VERSION: '0.160.0'\n"),
    )
    assert workflows.check(tmp_path) == 1
    out = capsys.readouterr().out
    assert "::error file=deploy::" in out
    assert "WRANGLER_VERSION is pinned but deploy does not exist" in out
    assert workflows.check_npm_lock_pin(tmp_path, "WRANGLER_VERSION", "0.160.0") == 1


# --- repository secrets --------------------------------------------------------------

# Every secret a workflow may read. The repository calls no model API, so no model key
# belongs here; adding a name is a decision for review, not a way to pass the test.
ALLOWED_SECRETS = {
    "BACK_MERGE_APP_CLIENT_ID",
    "BACK_MERGE_APP_PRIVATE_KEY",
    "CLOUDFLARE_ACCOUNT_ID",
    "CLOUDFLARE_API_TOKEN",
    "GITHUB_TOKEN",
}
# `secrets.NAME` in any case. The lookbehind leaves out a job or output called `secrets`,
# as in `needs.secrets.result`.
SECRET_RE = re.compile(r"(?<![\w.-])secrets\s*\.\s*([A-Za-z_]\w*)", re.IGNORECASE)
# Every way to reach a secret without a literal name: `secrets['NAME']`, `secrets.*` and
# `toJSON(secrets)` in an expression, and `secrets: inherit` in any YAML spelling.
OPAQUE_SECRET_RE = re.compile(
    r"\$\{\{(?:(?!\}\}).)*(?<![\w.-])secrets\b(?!\s*\.\s*[A-Za-z_])"
    r"|(?<![\w.-])secrets[\"']?\s*:\s*[\"']?inherit\b",
    re.IGNORECASE | re.DOTALL,
)
# A repository variable is readable in plain text, so no credential belongs in one.
CREDENTIAL_VARIABLE_RE = re.compile(
    r"(?<![\w.-])vars\s*\.\s*(\w*(?:KEY|TOKEN|SECRET|PASSWORD)\w*)", re.IGNORECASE
)


def secret_problems(text: str) -> list[str]:
    names = {name.upper() for name in SECRET_RE.findall(text)}
    problems = sorted(names - ALLOWED_SECRETS)
    problems += sorted(set(CREDENTIAL_VARIABLE_RE.findall(text)))
    if OPAQUE_SECRET_RE.search(text):
        problems.append("secrets read without a literal name")
    return problems


def test_no_workflow_reads_a_secret_outside_the_reviewed_list():
    directory = REPO / ".github" / "workflows"
    paths = sorted([*directory.glob("*.yml"), *directory.glob("*.yaml")])
    assert paths
    found = {path.name: secret_problems(path.read_text(encoding="utf-8")) for path in paths}
    assert {name: problems for name, problems in found.items() if problems} == {}


@pytest.mark.parametrize(
    "line",
    [
        "KEY: ${{ secrets.SKILL_REVIEW_API_KEY }}",
        "SET: ${{ secrets.model_api_key != '' }}",
        "KEY: ${{ secrets['MODEL_API_KEY'] }}",
        "ALL: ${{ toJSON(secrets) }}",
        "ALL: ${{ toJSON(secrets.*) }}",
        "ALL: ${{ join(secrets.*, ',') }}",
        "BOTH: ${{ secrets.GITHUB_TOKEN || secrets['MODEL_API_KEY'] }}",
        "    secrets: inherit",
        "    secrets: 'inherit'",
        '    "secrets": "inherit"',
        "  call: {uses: ./x.yml, secrets: inherit}",
        "KEY: ${{ vars.MODEL_API_KEY }}",
    ],
)
def test_an_unreviewed_secret_is_found(line):
    assert secret_problems(line)


@pytest.mark.parametrize(
    "line",
    [
        "T: ${{ secrets.GITHUB_TOKEN }}",
        "A: ${{ vars.CLOUDFLARE_ACCOUNT_ID || secrets.CLOUDFLARE_ACCOUNT_ID }}",
        "R: ${{ needs.secrets.result }}",
        "# no secrets here",
    ],
)
def test_a_reviewed_secret_and_plain_prose_pass(line):
    assert secret_problems(line) == []


def test_npm_installs_run_no_package_script_and_hold_no_secret():
    # A package's install script runs as the same user as every later step, so it could
    # change what a step holding the deploy token executes.
    installs = []
    for path in sorted((REPO / ".github" / "workflows").glob("*.yml")):
        for step in re.split(r"(?m)^ {6}- ", path.read_text(encoding="utf-8")):
            commands = re.findall(r"(?m)^\s*npm (?:ci|install|i)\b.*$", step)
            installs += commands
            for command in commands:
                assert "--ignore-scripts" in command, (path.name, command)
                assert not SECRET_RE.search(step), (path.name, command)
    assert installs


# --- the tree and the entry point --------------------------------------------------


def test_a_tree_with_no_workflows_is_reported(tmp_path, capsys):
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    assert workflows.check(tmp_path) == 1


def test_main_runs_the_check_over_a_root(tmp_path):
    write_workflows(tmp_path, demo=GATING)
    assert workflows.main([str(tmp_path)]) == 0


def test_this_repository_is_consistent(capsys):
    # Asserting the count, not just the exit code. Nought aggregates also exits 0, so a
    # change that made the aggregate unrecognisable would leave `ci` and `security`
    # unchecked and this test green — which is how the `if:` pattern was too narrow for
    # a whole review cycle.
    assert workflows.check(REPO) == 0
    assert "2 aggregate(s) name every job" in capsys.readouterr().out


def test_a_comment_between_the_jobs_key_and_the_first_job_is_ignored(tmp_path):
    commented = GATING.replace("jobs:\n", "jobs:\n  # the build, then the gate\n")
    write_workflows(tmp_path, demo=commented)
    assert workflows.check(tmp_path) == 0


def test_a_blank_line_inside_a_needs_list_does_not_end_it(tmp_path):
    # A blank line is formatting, not the end of the list, and reading it as the end
    # would silently drop every entry after it.
    spaced = GATING.replace("      - build\n      - lint\n", "      - build\n\n      - lint\n")
    write_workflows(tmp_path, demo=spaced)
    assert workflows.check(tmp_path) == 0


# --- the pin freshness nag ---------------------------------------------------------

freshness = load_script("check_pin_freshness.py")

MAKEFILE = "MARKDOWNLINT_PIN := 0.23.2\n"
ACTION_TAG = (
    "      - uses: DavidAnson/markdownlint-cli2-action@"
    "21c1be1b93ad9ed58fa840aacc3f279cde2a72ff  # v24.2.0\n"
)
PINNED = (
    """---
name: CI
on: [push]

permissions: {}

env:
  RUFF_VERSION: '0.16.1'
  GITLEAKS_VERSION: '8.30.1'
  CLAUDE_CODE_VERSION: '2.1.221'

jobs:
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
"""
    + ACTION_TAG
)


def answers(**overrides):
    """A fake fetcher: a table of URL to body, the shape the fake CLI uses."""
    table = {
        "https://pypi.org/pypi/ruff/json": '{"info": {"version": "0.16.1"}}',
        "https://api.github.com/repos/gitleaks/gitleaks/releases/latest": '{"tag_name": "v8.30.1"}',
        "https://registry.npmjs.org/@anthropic-ai/claude-code/latest": '{"version": "2.1.221"}',
        "https://raw.githubusercontent.com/DavidAnson/markdownlint-cli2-action/"
        "v24.2.0/package.json": '{"dependencies": {"markdownlint-cli2": "0.23.2"}}',
    }
    table.update(overrides)

    def get(url):
        if url not in table:
            raise KeyError(url)
        body = table[url]
        if isinstance(body, Exception):
            raise body
        return body

    return get


def write_pinned(root, workflow=PINNED, makefile=MAKEFILE):
    directory = root / ".github" / "workflows"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "ci.yml").write_text(workflow, encoding="utf-8")
    (root / "Makefile").write_text(makefile, encoding="utf-8")
    return root


def test_every_pin_current_passes(tmp_path, capsys):
    write_pinned(tmp_path)
    assert freshness.check(tmp_path, answers()) == 0
    captured = capsys.readouterr()
    assert "all 4 pin(s) are current" in captured.out
    assert captured.err == ""


def test_a_pin_behind_upstream_is_a_warning_not_a_failure(tmp_path, capsys):
    # A tool that publishes weekly would turn every weekly run red, and a run that is
    # always red is one nobody reads. Behind is a warning annotation and a green run.
    get = answers(**{"https://pypi.org/pypi/ruff/json": '{"info": {"version": "0.17.0"}}'})
    write_pinned(tmp_path)
    assert freshness.check(tmp_path, get) == 0
    captured = capsys.readouterr()
    assert "| `RUFF_VERSION` | 0.16.1 | 0.17.0 | **behind** |" in captured.out
    assert "1 of 4 pin(s) need a look." in captured.out
    # On stderr, so the job summary the workflow tees stdout into stays a table.
    assert captured.err == (
        "::warning title=Pin behind::RUFF_VERSION is 0.16.1, upstream is 0.17.0\n"
    )
    assert "::warning" not in captured.out


def test_a_github_tag_is_compared_without_its_v(tmp_path, capsys):
    # The releases API returns `v8.30.1` and the workflow pins `8.30.1`; comparing them
    # raw would report every GitHub-sourced tool as permanently behind.
    write_pinned(tmp_path)
    assert freshness.check(tmp_path, answers()) == 0
    assert "| `GITLEAKS_VERSION` | 8.30.1 | 8.30.1 | current |" in capsys.readouterr().out


def test_a_pin_with_no_registry_registered_is_reported(tmp_path, capsys):
    # The table is written by hand and the workflows are not, so a new pin with no
    # entry would otherwise be skipped and the table would fall quietly behind.
    extra = PINNED.replace("  RUFF_VERSION:", "  NOVEL_VERSION: '1.0.0'\n  RUFF_VERSION:")
    write_pinned(tmp_path, workflow=extra)
    assert freshness.check(tmp_path, answers()) == 1
    out = capsys.readouterr().out
    assert "| `NOVEL_VERSION` | 1.0.0 | — | no upstream registered |" in out
    assert "1 pin(s) have no upstream registered" in out


def test_a_defect_still_fails_when_a_pin_is_also_behind(tmp_path, capsys):
    # Warnings never mask a defect: the exit follows the defect.
    extra = PINNED.replace("  RUFF_VERSION:", "  NOVEL_VERSION: '1.0.0'\n  RUFF_VERSION:")
    get = answers(**{"https://pypi.org/pypi/ruff/json": '{"info": {"version": "0.17.0"}}'})
    write_pinned(tmp_path, workflow=extra)
    assert freshness.check(tmp_path, get) == 1
    captured = capsys.readouterr()
    assert "1 pin(s) have no upstream registered" in captured.out
    assert "1 of 5 pin(s) need a look." in captured.out
    assert "::warning title=Pin behind::RUFF_VERSION" in captured.err


def test_a_registry_that_cannot_be_reached_is_reported_not_raised(tmp_path, capsys):
    # The whole point of running weekly and gating nothing: a registry being down is
    # a line in the table, not a traceback and not a blocked merge.
    get = answers(**{"https://pypi.org/pypi/ruff/json": OSError("connection reset")})
    write_pinned(tmp_path)
    assert freshness.check(tmp_path, get) == 0
    captured = capsys.readouterr()
    assert "could not ask pypi" in captured.out
    assert captured.err.startswith("::warning title=Pin not checked::RUFF_VERSION: could not")


def test_a_registry_error_cannot_break_out_of_its_annotation(tmp_path, capsys):
    # The error text comes from someone else's server. A percent sign in it is escaped
    # so it cannot forge an escape. It stays on one line because the error is reported
    # with repr; the raw line-break path is the next test's.
    failure = OSError("50% down\n::error::forged")
    get = answers(**{"https://pypi.org/pypi/ruff/json": failure})
    write_pinned(tmp_path)
    assert freshness.check(tmp_path, get) == 0
    lines = capsys.readouterr().err.splitlines()
    assert len(lines) == 1
    assert lines[0].startswith("::warning title=Pin not checked::")
    assert "50%25 down" in lines[0]


@pytest.mark.parametrize(
    "answer",
    [
        '{"info": {"version": "1.0\\n::add-mask::secret"}}',
        '{"info": {"version": "::stop-commands::x"}}',
        '{"info": {"version": 17}}',
        '{"info": {"version": "' + "9" * 80 + '"}}',
        '{"info": {"version": "x##[error]forged"}}',
    ],
)
def test_a_registry_answer_not_shaped_like_a_version_is_never_printed(tmp_path, capsys, answer):
    # The answer goes into the step log, where the runner reads a line starting with
    # `::` as a command, and the legacy `##[name]` form anywhere in a line. Anything
    # not shaped like a version is a failed lookup whose message never repeats it.
    write_pinned(tmp_path)
    assert freshness.check(tmp_path, answers(**{"https://pypi.org/pypi/ruff/json": answer})) == 0
    captured = capsys.readouterr()
    log = captured.out + captured.err
    assert "| `RUFF_VERSION` | 0.16.1 | ? | could not ask pypi: ValueError('not a version') |" in (
        captured.out
    )
    for rejected in ("add-mask", "stop-commands", "forged", "9" * 80):
        assert rejected not in log


def test_a_markdownlint_answer_not_shaped_like_a_version_is_refused(tmp_path, capsys):
    url = (
        "https://raw.githubusercontent.com/DavidAnson/markdownlint-cli2-action/v24.2.0/package.json"
    )
    body = '{"dependencies": {"markdownlint-cli2": "0.23.2\\n::add-mask::x"}}'
    write_pinned(tmp_path)
    assert freshness.check(tmp_path, answers(**{url: body})) == 0
    captured = capsys.readouterr()
    assert "could not ask the action: ValueError('not a version')" in captured.out
    assert "add-mask" not in captured.out + captured.err


def test_a_legacy_command_marker_in_an_error_is_broken_everywhere(tmp_path, capsys):
    # An exception's repr can carry a server's own words, such as an HTTP reason
    # phrase. The runner honours `##[name]` anywhere in a line, so the marker is broken
    # in the table and in the annotation alike.
    failure = OSError("bad gateway ##[error]forged")
    write_pinned(tmp_path)
    assert freshness.check(tmp_path, answers(**{"https://pypi.org/pypi/ruff/json": failure})) == 0
    captured = capsys.readouterr()
    assert "##[" not in captured.out + captured.err
    assert "## [error]forged" in captured.out
    assert "## [error]forged" in captured.err


def test_inert_breaks_only_the_legacy_marker():
    assert freshness.inert("a ##[warning]b ## c #[d") == "a ## [warning]b ## c #[d"
    assert freshness.inert("2.1.291") == "2.1.291"


def test_an_annotation_escapes_line_breaks_and_percent(capsys):
    # A raw line break would end the command and let the rest of the text start one of
    # its own; workflow commands spell CR, LF and percent as %0D, %0A and %25.
    freshness.annotate("Pin behind", "a%b\r\n::error::forged")
    assert capsys.readouterr().err == ("::warning title=Pin behind::a%25b%0D%0A::error::forged\n")


def test_a_markdownlint_pin_that_does_not_match_the_action_is_reported(tmp_path, capsys):
    # The Makefile's copy is a claim about somebody else's package.json, and it goes
    # stale silently the first time Dependabot bumps the action.
    write_pinned(tmp_path, makefile="MARKDOWNLINT_PIN := 0.20.0\n")
    assert freshness.check(tmp_path, answers()) == 0
    captured = capsys.readouterr()
    assert "does not match the action" in captured.out
    assert captured.err == (
        "::warning title=Pin does not match::"
        "MARKDOWNLINT_PIN is 0.20.0, the pinned action ships 0.23.2\n"
    )


def test_a_markdownlint_lookup_that_fails_is_reported(tmp_path, capsys):
    url = (
        "https://raw.githubusercontent.com/DavidAnson/markdownlint-cli2-action/v24.2.0/package.json"
    )
    write_pinned(tmp_path)
    assert freshness.check(tmp_path, answers(**{url: OSError("no route")})) == 0
    captured = capsys.readouterr()
    assert "could not ask the action" in captured.out
    assert "::warning title=Pin not checked::MARKDOWNLINT_PIN" in captured.err


def test_no_markdownlint_pin_at_all_is_not_a_finding(tmp_path, capsys):
    # A tree without that pin has nothing to disagree with.
    write_pinned(tmp_path, makefile="PYTHON ?= python3\n")
    assert freshness.check(tmp_path, answers()) == 0
    assert "MARKDOWNLINT_PIN" not in capsys.readouterr().out


def test_a_tree_with_no_makefile_skips_the_markdownlint_check(tmp_path):
    directory = tmp_path / ".github" / "workflows"
    directory.mkdir(parents=True)
    (directory / "ci.yml").write_text(PINNED, encoding="utf-8")
    assert freshness.check(tmp_path, answers()) == 0


def test_fetch_refuses_a_url_that_is_not_https():
    # The audit S310 asks for, and the reason the suppression beside it is honest.
    try:
        freshness.fetch("file:///etc/passwd")
    except ValueError as error:
        assert "non-https" in str(error)
    else:  # pragma: no cover
        raise AssertionError("fetch accepted a file: URL")


def test_an_unknown_registry_is_a_programming_error():
    try:
        freshness.latest("carrier-pigeon", "ruff", answers())
    except ValueError as error:
        assert "no such registry" in str(error)
    else:  # pragma: no cover
        raise AssertionError("latest accepted an unknown registry")


def test_main_runs_the_freshness_check_over_a_root(tmp_path, monkeypatch):
    write_pinned(tmp_path)
    monkeypatch.setattr(freshness, "fetch", answers())
    assert freshness.main([str(tmp_path)]) == 0


def test_every_pin_in_this_repository_has_a_registry(capsys):
    # Offline half of the freshness check: the table must cover what the workflows
    # actually pin, which is the part that would otherwise rot.
    unregistered = sorted(set(freshness.pinned(REPO)) - set(freshness.SOURCES))
    assert unregistered == []


# --- the two holes review found ----------------------------------------------------


def test_an_aggregate_wrapped_in_an_expression_is_still_an_aggregate(tmp_path, capsys):
    # `if: ${{ always() }}` is the same job. Matching the whole value exactly made it
    # invisible, the workflow read as gating nothing, and an incomplete needs: passed.
    wrapped = GATING.replace("    if: always()\n", "    if: ${{ always() }}\n")
    write_workflows(tmp_path, demo=wrapped.replace("      - lint\n", ""))
    assert workflows.check(tmp_path) == 1
    assert "job `lint` is missing" in capsys.readouterr().out


def test_an_aggregate_with_a_compound_condition_is_still_an_aggregate(tmp_path, capsys):
    compound = GATING.replace("    if: always()\n", "    if: always() && !cancelled()\n")
    write_workflows(tmp_path, demo=compound.replace("      - lint\n", ""))
    assert workflows.check(tmp_path) == 1
    assert "job `lint` is missing" in capsys.readouterr().out


def test_a_double_quoted_pin_is_compared(tmp_path, capsys):
    # Nothing forces single quotes — .yamllint extends default, where quoted-strings is
    # off — so a pin re-typed in double quotes must not drop out of the comparison.
    other = UNGATED.replace(
        "permissions: {}\n", 'permissions: {}\n\nenv:\n  TOOL_VERSION: "9.9.9"\n'
    )
    write_workflows(tmp_path, demo=GATING, loose=other)
    assert workflows.check(tmp_path) == 1
    assert "TOOL_VERSION is pinned to more than one value" in capsys.readouterr().out


def test_a_bare_pin_is_compared(tmp_path, capsys):
    other = UNGATED.replace("permissions: {}\n", "permissions: {}\n\nenv:\n  TOOL_VERSION: 9.9.9\n")
    write_workflows(tmp_path, demo=GATING, loose=other)
    assert workflows.check(tmp_path) == 1
    assert "TOOL_VERSION is pinned to more than one value" in capsys.readouterr().out


def test_a_pin_written_as_a_block_scalar_is_reported_not_misread(tmp_path, capsys):
    # Reading `>-` as the version string would record a value that is not one and
    # compare it against upstream for ever.
    folded = GATING.replace("  TOOL_VERSION: '1.2.3'\n", "  TOOL_VERSION: >-\n    1.2.3\n")
    write_workflows(tmp_path, demo=folded)
    assert workflows.check(tmp_path) == 1
    assert "could not read the value of `TOOL_VERSION`" in capsys.readouterr().out


def test_a_double_quoted_pin_is_read_by_the_freshness_check(tmp_path, capsys):
    write_pinned(tmp_path, workflow=PINNED.replace("'0.16.1'", '"0.16.1"'))
    assert freshness.check(tmp_path, answers()) == 0
    assert "| `RUFF_VERSION` | 0.16.1 | 0.16.1 | current |" in capsys.readouterr().out


def test_a_body_of_the_wrong_json_shape_is_a_row_not_a_traceback(tmp_path, capsys):
    # A list where an object was expected raises TypeError, which the narrow except
    # tuple missed. The raise happened mid-loop, so the table was never printed at all
    # and a job whose only output is a report produced a stack trace.
    get = answers(**{"https://pypi.org/pypi/ruff/json": "[]"})
    write_pinned(tmp_path)
    assert freshness.check(tmp_path, get) == 0
    captured = capsys.readouterr()
    assert "could not ask pypi" in captured.out
    assert "| Pin | Pinned | Upstream | State |" in captured.out
    assert "::warning title=Pin not checked::RUFF_VERSION" in captured.err


def test_the_token_goes_to_github_and_nowhere_else(monkeypatch):
    # A regression that sent GH_TOKEN to npm or PyPI would hand a repository-scoped
    # credential to a third party, and the pragma on the send used to hide this branch.
    monkeypatch.setenv("GH_TOKEN", "secret-value")
    github = freshness.build_request("https://api.github.com/repos/a/b/releases/latest")
    assert github.get_header("Authorization") == "Bearer secret-value"
    for elsewhere in (
        "https://pypi.org/pypi/ruff/json",
        "https://registry.npmjs.org/@openai/codex/latest",
        "https://raw.githubusercontent.com/a/b/v1/package.json",
    ):
        assert freshness.build_request(elsewhere).get_header("Authorization") is None


def test_no_token_in_the_environment_sends_no_header(monkeypatch):
    monkeypatch.delenv("GH_TOKEN", raising=False)
    request = freshness.build_request("https://api.github.com/repos/a/b/releases/latest")
    assert request.get_header("Authorization") is None


def test_blinding_only_the_pin_value_pattern_still_fails(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(workflows, "PIN_RE", re.compile(r"^NEVERMATCHES$"))
    write_workflows(tmp_path, demo=GATING)
    assert workflows.check(tmp_path) == 1
    assert "could not read the value of" in capsys.readouterr().out


SITE_BROWSER_LOCK = REPO / ".github" / "requirements" / "site-browser.txt"


def test_the_browser_lock_hashes_every_package_and_matches_the_ci_pins():
    # The browser job installs with --require-hashes, so every requirement needs an exact
    # version and at least one digest, or pip refuses the whole file; and the versions it
    # locks have to be the ones the workflow and the weekly pin check name.
    text = SITE_BROWSER_LOCK.read_text(encoding="utf-8")
    entries = re.findall(
        r"^([A-Za-z0-9_.-]+)==([^\s\\]+) \\\n((?:    --hash=sha256:[0-9a-f]{64}(?: \\\n|\n))+)",
        text,
        re.MULTILINE,
    )
    names = {name.lower(): version for name, version, _ in entries}
    assert len(entries) == len(re.findall(r"^[A-Za-z0-9_.-]+==", text, re.MULTILINE))
    assert all(hashes.count("--hash=sha256:") >= 1 for _, _, hashes in entries)
    ci = (REPO / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    for package, pin in (("playwright", "PLAYWRIGHT_VERSION"), ("pytest", "PYTEST_VERSION")):
        expected = re.search(rf"^  {pin}: '([^']+)'$", ci, re.MULTILINE).group(1)
        assert names[package] == expected, (package, names[package], expected)
    assert "--require-hashes -r .github/requirements/site-browser.txt" in ci


SECURITY_WORKFLOW = REPO / ".github" / "workflows" / "security.yml"
SKILL_SCAN_JOBS = {
    "skill-scanner": ".github/requirements/skill-scanner.txt",
    "skillspector": ".github/requirements/skillspector.txt",
}


def security_job(name: str) -> str:
    text = SECURITY_WORKFLOW.read_text(encoding="utf-8")
    jobs, _ = workflows.jobs_in(text)
    return workflows.job_body(text, jobs, next(job for job in jobs if job.name == name))


def run_blocks(body: str) -> list[str]:
    """The literal text of every `run: |` block in one job body."""
    blocks = []
    for match in re.finditer(r"^( +)run: \|\n((?:\1  .*\n|\n)+)", body, re.MULTILINE):
        blocks.append(match.group(2))
    return blocks


def locked(path: str) -> dict[str, str]:
    # An entry may carry an environment marker, `name==1.0 ; sys_platform == 'win32'`.
    text = (REPO / path).read_text(encoding="utf-8")
    entries = re.findall(
        r"^([A-Za-z0-9_.-]+)==([^\s\\;]+)(?: ;[^\\\n]*)? \\\n"
        r"((?:    --hash=sha256:[0-9a-f]{64}(?: \\\n|\n))+)",
        text,
        re.MULTILINE,
    )
    assert entries
    assert len(entries) == len(re.findall(r"^[A-Za-z0-9_.-]+==", text, re.MULTILINE))
    return {name.lower(): version for name, version, _ in entries}


@pytest.mark.parametrize(("job", "requirements"), sorted(SKILL_SCAN_JOBS.items()))
def test_each_skill_scanner_installs_only_hashed_wheels(job, requirements):
    # Every requirement needs an exact version and a digest, or --require-hashes refuses
    # the whole file; --only-binary keeps a missing wheel from turning into a source build.
    locked(requirements)
    body = security_job(job)
    assert f"--require-hashes --only-binary=:all: -r {requirements}" in body
    assert f"hashFiles('{requirements}')" in body


def test_the_cisco_pin_is_the_version_its_lock_installs():
    text = SECURITY_WORKFLOW.read_text(encoding="utf-8")
    pinned = re.search(r"^  SKILL_SCANNER_VERSION: '([^']+)'$", text, re.MULTILINE).group(1)
    assert locked(SKILL_SCAN_JOBS["skill-scanner"])["cisco-ai-skill-scanner"] == pinned


def test_skillspector_is_installed_from_the_checked_commit_not_a_tarball():
    text = SECURITY_WORKFLOW.read_text(encoding="utf-8")
    commit = re.search(r"^  SKILLSPECTOR_COMMIT: '([0-9a-f]{40})'$", text, re.MULTILINE)
    assert commit
    body = security_job("skillspector")
    assert 'test "$(git -C "$src" rev-parse HEAD)" = "$SKILLSPECTOR_COMMIT"' in body
    assert "--no-deps --no-build-isolation" in body
    assert "/archive/" not in body and "tar.gz" not in body and "codeload" not in body
    # The build backend is part of the hashed lock, since the build runs without isolation.
    assert "hatchling" in locked(SKILL_SCAN_JOBS["skillspector"])
    assert commit.group(1) in (REPO / SKILL_SCAN_JOBS["skillspector"]).read_text()


@pytest.mark.parametrize("job", sorted(SKILL_SCAN_JOBS))
def test_each_skill_scanner_reads_the_tree_and_nothing_more(job):
    body = security_job(job)
    grant = re.search(r"^    permissions:\n((?:      .*\n)+)", body, re.MULTILINE).group(1)
    assert grant.strip() == "contents: read"
    assert "secrets." not in body
    assert "upload-sarif" not in body
    for block in run_blocks(body):
        assert block.lstrip().startswith("set -Eeuo pipefail")
        assert "${{" not in block


@pytest.mark.parametrize("job", sorted(SKILL_SCAN_JOBS))
def test_each_skill_scanner_is_in_the_security_aggregate(job):
    aggregate = security_job("security")
    assert re.search(rf"^      - {re.escape(job)}$", aggregate, re.MULTILINE)
    assert re.search(rf"check_job_results\.py \\\n\s+.*\b{re.escape(job)}\b", aggregate)


def test_each_skill_scanner_keeps_its_reports_when_it_fails():
    for job in SKILL_SCAN_JOBS:
        body = security_job(job)
        assert "actions/upload-artifact@" in body
        upload = body[body.index("actions/upload-artifact@") :]
        assert "if: always()" in upload


def test_no_llm_or_cloud_analyser_is_switched_on():
    for job in SKILL_SCAN_JOBS:
        body = security_job(job)
        for flag in (
            "--use-llm",
            "--use-virustotal",
            "--use-aidefense",
            "--use-osv",
            "--enable-meta",
            "--adjudicate",
        ):
            assert flag not in "".join(run_blocks(body)), (job, flag)
    assert "--no-llm" in security_job("skillspector")


def test_the_skillspector_base_commit_arrives_through_env():
    body = security_job("skillspector")
    assert "BASE_SHA: ${{ github.event.pull_request.base.sha }}" in body
    assert "--no-renames -z --name-only" in body


def test_the_cisco_job_scans_definitions_through_shims_with_the_same_policy():
    body = security_job("skill-scanner")
    blocks = "".join(run_blocks(body))
    assert "scripts/definition_shims.py" in blocks
    scans = [b for b in run_blocks(body) if 'skill-scanner" scan-all' in b]
    assert len(scans) == 2
    for block in scans:
        assert "--policy .github/skill-scan/cisco-policy.yaml" in block
        assert "--fail-on-severity high" in block


def test_the_skillspector_job_scans_shims_and_watches_the_script_as_scan_configuration():
    body = security_job("skillspector")
    assert "scripts/definition_shims.py" in "".join(run_blocks(body))
    # Changing the script changes which files are wrapped and how, so it rescans everything.
    config = re.search(r"git diff --no-renames -z --name-only .*?\| tr", body, re.DOTALL).group(0)
    assert "scripts/definition_shims.py" in config
    assert "scripts/skill_scan_gate.py" in config


def test_the_definition_steps_keep_the_job_permissions_and_pins():
    for name in SKILL_SCAN_JOBS:
        body = security_job(name)
        assert "persist-credentials: false" in body
        for line in re.findall(r"uses: (\S+)", body):
            assert re.fullmatch(r"[\w./-]+@[0-9a-f]{40}", line), line
