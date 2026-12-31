"""The ci-triage bisect probe: its exit code is the whole contract with git bisect."""

import os
import shutil
import stat
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PROBE = ROOT / "plugins/operations/skills/ci-triage/scripts/bisect-probe.sh"
BASH = shutil.which("bash") or "/bin/bash"


def run(cwd: Path, **env: str) -> int:
    # The shipped default test command is a placeholder the probe refuses to run, so the
    # cases that exercise the runner start from an adapted one.
    adapted = {"BISECT_TEST_CMD": "node_modules/.bin/jest tests/suspect.test.ts"}
    full = {**os.environ, "BISECT_BUILD_CMD": "true", **adapted, **env}
    # A fixed argv: the shipped probe and an absolute bash, nothing taken from input.
    result = subprocess.run([BASH, str(PROBE)], cwd=cwd, env=full, capture_output=True)  # noqa: S603
    return result.returncode


def test_the_placeholder_test_command_aborts_the_bisect(tmp_path: Path) -> None:
    # Unadapted, the path matches nothing and every commit would fail: abort (128+) rather
    # than let the bisect name a confident wrong commit.
    install_runner(tmp_path, 1)
    code = run(tmp_path, BISECT_TEST_CMD="node_modules/.bin/jest path/to/suspect.test.ts")
    assert code == 128


def test_the_shipped_default_aborts_before_the_build_runs(tmp_path: Path) -> None:
    # With BISECT_TEST_CMD unset the shipped default is used; the guard has to fire
    # before the build command, which here would leave a marker behind.
    marker = tmp_path / "built"
    env = {k: v for k, v in os.environ.items() if k != "BISECT_TEST_CMD"}
    env["BISECT_BUILD_CMD"] = f"touch {marker}"
    result = subprocess.run([BASH, str(PROBE)], cwd=tmp_path, env=env, capture_output=True)  # noqa: S603
    assert result.returncode == 128
    assert not marker.exists()


def test_a_real_path_containing_path_to_is_not_the_placeholder(tmp_path: Path) -> None:
    install_runner(tmp_path, 0)
    assert run(tmp_path, BISECT_TEST_CMD="node_modules/.bin/jest src/classpath/to/foo.test.ts") == 0


def install_runner(cwd: Path, exit_code: int) -> None:
    runner = cwd / "node_modules" / ".bin" / "jest"
    runner.parent.mkdir(parents=True)
    runner.write_text(f"#!/bin/sh\nexit {exit_code}\n")
    runner.chmod(runner.stat().st_mode | stat.S_IXUSR)


def test_a_commit_without_the_runner_is_skipped_not_fetched(tmp_path: Path) -> None:
    # The default runner is the commit's own binary; with none installed the commit is
    # untestable (125), never handed to a runner fetched from the registry.
    assert run(tmp_path) == 125


# 126 and 127 from a runner that did launch are failures like any other, not a skip.
@pytest.mark.parametrize(("runner_exit", "verdict"), [(0, 0), (1, 1), (126, 1), (127, 1)])
def test_the_installed_runner_decides(tmp_path: Path, runner_exit: int, verdict: int) -> None:
    install_runner(tmp_path, runner_exit)
    assert run(tmp_path) == verdict


def test_a_build_failure_is_skipped(tmp_path: Path) -> None:
    install_runner(tmp_path, 0)
    assert run(tmp_path, BISECT_BUILD_CMD="false") == 125


@pytest.mark.parametrize(
    "command",
    [
        "env FOO=bar node_modules/.bin/jest tests/suspect.test.ts",
        "NODE_OPTIONS=--max-old-space-size=4096 node_modules/.bin/jest tests/suspect.test.ts",
    ],
)
def test_a_wrapped_runner_that_is_missing_is_skipped(tmp_path: Path, command: str) -> None:
    # Whatever wraps the runner, the named binary is checked before the command runs.
    assert run(tmp_path, BISECT_TEST_CMD=command) == 125


def test_a_custom_runner_is_checked_instead_of_jest(tmp_path: Path) -> None:
    # Swapping jest for another runner means changing RUNNER with TEST_CMD; the probe
    # then checks that runner, and a commit without jest is no longer skipped for it.
    runner = tmp_path / "venv" / "bin" / "pytest"
    runner.parent.mkdir(parents=True)
    runner.write_text("#!/bin/sh\nexit 1\n")
    runner.chmod(runner.stat().st_mode | stat.S_IXUSR)
    env = {"BISECT_TEST_CMD": "venv/bin/pytest", "BISECT_RUNNER": "venv/bin/pytest"}
    assert run(tmp_path, **env) == 1
    runner.unlink()
    assert run(tmp_path, **env) == 125


def test_a_custom_command_that_exits_127_is_bad(tmp_path: Path) -> None:
    # With no runner to check, a returned 127 is the test's verdict, not a launch error.
    assert run(tmp_path, BISECT_TEST_CMD="sh -c 'exit 127'", BISECT_RUNNER="") == 1


def test_a_custom_command_decides(tmp_path: Path) -> None:
    assert run(tmp_path, BISECT_TEST_CMD="true", BISECT_RUNNER="") == 0
    assert run(tmp_path, BISECT_TEST_CMD="false", BISECT_RUNNER="") == 1
