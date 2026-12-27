"""The model review of changed skills: what is selected, what is sent and what fails closed.

No case here calls a model. The client is a stand-in that records the request, and Cisco's
reports are written the way version 2.3.1 writes them, including the one that matters most:
a failed model call that still exits 0.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from types import SimpleNamespace

import pytest

from tests.conftest import REPO, load_script

load_script("skill_scan_gate.py")
review = load_script("skill_model_review.py")

ALPHA = "plugins/demo/skills/alpha"
BETA = "plugins/demo/skills/beta"
FINDING = {
    "severity": "MEDIUM",
    "file": "SKILL.md",
    "line": 3,
    "title": "Runs a download",
    "reason": "It pipes a fetched script into a shell.",
    "fix": "Pin and check it.",
}


@pytest.fixture
def repo(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    root.mkdir()
    monkeypatch.chdir(root)
    for key, value in {
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_AUTHOR_NAME": "test",
        "GIT_AUTHOR_EMAIL": "test@example.invalid",
        "GIT_COMMITTER_NAME": "test",
        "GIT_COMMITTER_EMAIL": "test@example.invalid",
    }.items():
        monkeypatch.setenv(key, value)
    git("init", "--quiet", "--initial-branch=main")
    write(f"{ALPHA}/SKILL.md", "alpha\n")
    write(f"{ALPHA}/references/notes.md", "notes\n")
    write(f"{BETA}/SKILL.md", "beta\n")
    write("scripts/tool.py", "print()\n")
    write("accepted.json", '{"entries": []}\n')
    return SimpleNamespace(root=root, base=commit())


def git(*args):
    return subprocess.run(  # noqa: S603
        ["git", *args],  # noqa: S607 - relying on PATH, as the runner does
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def write(rel, text):
    path = review.Path(rel)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def commit():
    git("add", "-A")
    git("commit", "--quiet", "--allow-empty", "-m", "change")
    return git("rev-parse", "HEAD")


def select(repo, event="pull_request", base=None):
    out, output = repo.root.parent / "skills.txt", repo.root.parent / "output"
    rc = review.main(
        ["select", "--event", event, "--base", repo.base if base is None else base]
        + ["--out", str(out), "--github-output", str(output)]
    )
    return rc, out.read_text().splitlines() if out.exists() else None, output


def accept(sha256, which="review", **changes):
    entry = {"skill": ALPHA, "sha256": sha256, "pass": which, "class": "FP-defensive"}
    entry |= {"reason": "Quotes the pattern to warn against it.", **changes}
    write("accepted.json", json.dumps({"entries": [entry]}))


def gate(findings, which="review", skills=(ALPHA,)):
    return review.gate(list(skills), which, review.Path("accepted.json"), lambda *_: findings)


# select


def test_only_the_changed_skill_is_selected(repo):
    write(f"{ALPHA}/references/notes.md", "changed\n")
    write("scripts/tool.py", "print(1)\n")
    commit()
    rc, skills, output = select(repo)
    assert (rc, skills) == (0, [ALPHA])
    assert output.read_text() == "count=1\n"


def test_a_deleted_skill_and_an_unrelated_change_select_nothing(repo):
    git("rm", "-r", "--quiet", BETA)
    write("plugins/demo/agents/helper.md", "x\n")
    commit()
    assert select(repo)[:2] == (0, [])


def test_an_event_that_is_not_a_pull_request_selects_nothing(repo):
    write(f"{ALPHA}/SKILL.md", "changed\n")
    commit()
    rc, skills, output = select(repo, event="push", base="")
    assert (rc, skills, output.read_text()) == (0, [], "count=0\n")


@pytest.mark.parametrize("base", ["", "HEAD", "A" * 40, "0" * 40])
def test_an_unusable_base_fails(repo, base, capsys):
    assert select(repo, base=base)[0] == 1
    assert "::error" in capsys.readouterr().out


def test_a_skill_folder_with_an_unexpected_name_fails(repo, capsys):
    write("plugins/demo/skills/a b/SKILL.md", "x\n")
    commit()
    assert select(repo)[0] == 1
    assert "unexpected name" in capsys.readouterr().out


# what is read


def test_every_tracked_file_of_the_skill_is_read_and_nothing_else(repo):
    assert review.skill_files(ALPHA) == [
        ("SKILL.md", "alpha\n"),
        ("references/notes.md", "notes\n"),
    ]


def test_a_link_a_binary_an_oversized_and_an_empty_skill_are_refused(repo, monkeypatch):
    review.Path(ALPHA, "link.md").symlink_to("../../../../scripts/tool.py")
    commit()
    with pytest.raises(review.ReviewError, match="not a regular file"):
        review.skill_files(ALPHA)
    review.Path(BETA, "blob.bin").write_bytes(b"\xff\xfe\x00")
    commit()
    with pytest.raises(review.ReviewError, match="not readable UTF-8"):
        review.skill_files(BETA)
    git("rm", "--quiet", f"{BETA}/blob.bin")
    monkeypatch.setattr(review, "MAX_SKILL_BYTES", 2)
    with pytest.raises(review.ReviewError, match="over the 2 byte cap"):
        review.skill_files(BETA)
    with pytest.raises(review.ReviewError, match="no tracked file"):
        review.skill_files("plugins/demo/skills/none")


def test_git_missing_is_a_review_error(repo, monkeypatch):
    monkeypatch.setenv("PATH", str(repo.root))
    with pytest.raises(review.ReviewError, match="git ls-files failed"):
        review.skill_files(ALPHA)


# the verdict


@pytest.mark.parametrize(
    ("severity", "rc"),
    [("LOW", 0), ("MEDIUM", 1), ("HIGH", 1), ("CRITICAL", 1), ("UNHEARD-OF", 1)],
)
def test_medium_and_above_block(repo, severity, rc):
    assert gate([{**FINDING, "severity": severity}]) == rc


def test_an_acceptance_holds_for_one_digest_and_one_pass(repo, capsys):
    assert gate([FINDING]) == 1
    sha256 = capsys.readouterr().out.split("accept sha256 ")[1].split()[0]
    accept(sha256)
    assert gate([FINDING]) == 0
    assert gate([FINDING], which="judge") == 1
    write(f"{ALPHA}/references/notes.md", "changed\n")
    assert gate([FINDING]) == 1


@pytest.mark.parametrize(
    "changes", [{"reason": " "}, {"class": "REAL"}, {"pass": "both"}, {"skill": 1}]
)
def test_an_acceptance_that_is_not_complete_fails(repo, changes):
    accept("0" * 64, **changes)
    assert gate([]) == 1


@pytest.mark.parametrize("text", ["", "[]", '{"entries": 1}', '{"entries": ["x"]}'])
def test_an_unreadable_accepted_list_fails(repo, text):
    write("accepted.json", text)
    assert gate([]) == 1


def test_a_finding_cannot_open_a_workflow_command(repo, capsys):
    gate([{**FINDING, "title": "x\n::add-mask::y", "file": "a,line=9\n##[group]z"}])
    out = capsys.readouterr().out
    assert "\n::add-mask::" not in out
    assert "##[" not in out


def test_the_shipped_accepted_list_is_readable():
    review.read_accepted(REPO / ".github" / "skill-scan" / "model-review-accepted.json")


# judge: Cisco's model pass


def cisco(findings=(), used=("static_analyzer", "llm_analyzer"), failed=None):
    report = {"findings": list(findings), "analyzers_used": list(used)}
    return report | ({"analyzers_failed": failed} if failed else {})


def llm(severity="MEDIUM", rule="LLM_PROMPT_INJECTION", analyzer="llm"):
    return {"severity": severity, "rule_id": rule, "analyzer": analyzer, "title": "t"}


def judge(repo, report, rc="0"):
    results = repo.root.parent / "judge"
    results.mkdir(exist_ok=True)
    text = report if isinstance(report, str) else json.dumps(report)
    (results / "demo__alpha.json").write_text(text, encoding="utf-8")
    (results / "demo__alpha.rc").write_text(rc, encoding="utf-8")
    skills = repo.root.parent / "skills.txt"
    skills.write_text(f"{ALPHA}\n", encoding="utf-8")
    args = ["judge", "--skills", str(skills), "--results", str(results)]
    return review.main([*args, "--accepted", "accepted.json"])


def test_the_judge_blocks_on_its_own_findings_only(repo):
    assert judge(repo, cisco()) == 0
    assert judge(repo, cisco([llm(analyzer="static"), llm("LOW"), llm("INFO")])) == 0
    assert judge(repo, cisco([llm()])) == 1


@pytest.mark.parametrize(
    ("report", "rc", "message"),
    [
        (cisco([llm("INFO", "LLM_ANALYSIS_FAILED")]), "0", "the model call failed"),
        (cisco([llm("INFO", "LLM_CONTEXT_BUDGET_EXCEEDED")]), "0", "over the size budget"),
        (cisco(used=["static_analyzer"]), "0", "the model pass did not run"),
        (cisco(failed=[{"analyzer": "x", "error": "y"}]), "0", "an analyzer failed"),
        (cisco(), "2", "it exited 2"),
        (cisco(), "", "no exit code"),
        ("not json", "0", "no readable report"),
        ('{"findings": ["x"]}', "0", "no findings list"),
    ],
)
def test_a_judge_that_did_not_finish_fails(repo, capsys, report, rc, message):
    assert judge(repo, report, rc) == 1
    assert message in capsys.readouterr().out


def test_a_skill_list_naming_something_else_fails(repo):
    skills = repo.root.parent / "skills.txt"
    skills.write_text("../etc\n", encoding="utf-8")
    args = ["judge", "--skills", str(skills), "--results", ".", "--accepted", "accepted.json"]
    assert review.main(args) == 1


# review: the model request


class FakeAnthropic:
    """The two exception classes and the one call the script uses."""

    class APIStatusError(Exception):
        status_code = 401

    class APIConnectionError(Exception):
        pass

    def __init__(self, text='{"findings": []}', stop="end_turn", model="m", error=None):
        self.calls = []
        blocks = [] if text is None else [SimpleNamespace(type="text", text=text)]
        self.message = SimpleNamespace(stop_reason=stop, content=blocks, model=model)
        self.error = error
        self.beta = SimpleNamespace(messages=SimpleNamespace(stream=self.stream))

    def Anthropic(self):  # noqa: N802 - the name the package uses
        return self

    def stream(self, **request):
        self.calls.append(request)
        if self.error:
            raise self.error
        return self

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def get_final_message(self):
        return self.message


def run_review(repo, monkeypatch, fake):
    monkeypatch.setitem(sys.modules, "anthropic", fake)
    skills = repo.root.parent / "skills.txt"
    skills.write_text(f"{ALPHA}\n", encoding="utf-8")
    out = repo.root.parent / "review"
    args = ["review", "--skills", str(skills), "--out", str(out), "--model", "m"]
    return review.main([*args, "--accepted", "accepted.json"]), out


def test_the_request_holds_the_skill_files_and_no_tools(repo, monkeypatch):
    fake = FakeAnthropic()
    rc, out = run_review(repo, monkeypatch, fake)
    assert rc == 0
    (request,) = fake.calls
    *documents, ask = request["messages"][0]["content"]
    assert [(d["title"], d["source"]["data"]) for d in documents] == review.skill_files(ALPHA)
    assert ALPHA in ask["text"]
    assert "tools" not in request
    assert "betas" not in request
    assert "extra_body" not in request
    assert json.loads((out / "demo__alpha.json").read_text())["findings"] == []


def test_a_model_finding_from_the_requested_model_blocks(repo, monkeypatch, capsys):
    fake = FakeAnthropic(json.dumps({"findings": [FINDING]}))
    assert run_review(repo, monkeypatch, fake)[0] == 1
    assert "MEDIUM: Runs a download" in capsys.readouterr().out


def test_a_clean_answer_from_another_model_fails(repo, monkeypatch, capsys):
    rc, out = run_review(repo, monkeypatch, FakeAnthropic(model="other"))
    assert rc == 1
    assert "'other' answered, not the requested 'm'" in capsys.readouterr().out
    # The report is still kept, so the run shows which model answered and what it said.
    assert json.loads((out / "demo__alpha.json").read_text())["model"] == "other"


@pytest.mark.parametrize(
    ("blocks", "iterations"),
    [(["thinking", "fallback"], []), (["thinking"], ["message", "fallback_message"])],
)
def test_a_mid_stream_fallback_fails_under_the_requested_name(
    repo, monkeypatch, capsys, blocks, iterations
):
    fake = FakeAnthropic()
    fake.message.content[:0] = [SimpleNamespace(type=kind) for kind in blocks]
    fake.message.usage = SimpleNamespace(
        iterations=[SimpleNamespace(type=kind) for kind in iterations]
    )
    rc, out = run_review(repo, monkeypatch, fake)
    assert rc == 1
    assert "took over part way through from the requested 'm'" in capsys.readouterr().out
    assert json.loads((out / "demo__alpha.json").read_text())["model"] == "m"


@pytest.mark.parametrize(
    ("fake", "message"),
    [
        (FakeAnthropic(stop="refusal"), "stopped with 'refusal'"),
        (FakeAnthropic(stop="max_tokens"), "stopped with 'max_tokens'"),
        (FakeAnthropic(text=None), "no text"),
        (FakeAnthropic(text="{"), "not JSON"),
        (FakeAnthropic(text="[]"), "no findings list"),
        (FakeAnthropic(json.dumps({"findings": [{}]})), "no known severity"),
        (FakeAnthropic(json.dumps({"findings": [{**FINDING, "fix": 1}]})), "missing a field"),
        (FakeAnthropic(json.dumps({"findings": [{**FINDING, "line": True}]})), "no line number"),
        (FakeAnthropic(error=FakeAnthropic.APIStatusError()), "the API answered 401"),
        (FakeAnthropic(error=FakeAnthropic.APIConnectionError()), "could not be reached"),
    ],
)
def test_a_review_that_did_not_finish_fails(repo, monkeypatch, capsys, fake, message):
    assert run_review(repo, monkeypatch, fake)[0] == 1
    assert message in capsys.readouterr().out
