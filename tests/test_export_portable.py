"""The portable export keeps what a skill ships at its root and its own licence."""

from __future__ import annotations

from tests.conftest import load_script

portable = load_script("export_portable.py")


def _alpha(mini_repo):
    return mini_repo / "plugins" / "engineering" / "skills" / "alpha"


def test_root_level_runtime_files_are_exported(mini_repo):
    skill = _alpha(mini_repo)
    (skill / "check.cjs").write_text("const ok = `x`;\nconsole.log(ok);\n", encoding="utf-8")
    (skill / "schema.json").write_text('{"type": "object"}\n', encoding="utf-8")
    source = skill / "SKILL.md"
    source.write_text(
        source.read_text(encoding="utf-8") + "\nRun `node <skill-dir>/check.cjs`.\n",
        encoding="utf-8",
    )
    _, _, document, unresolved = portable.render_skill(skill)
    assert unresolved == []
    assert "### check.cjs" in document
    assert "```javascript\nconst ok = `x`;" in document
    assert "### schema.json" in document
    assert '```json\n{"type": "object"}' in document


def test_root_level_file_fence_outgrows_backticks_inside_it(mini_repo):
    skill = _alpha(mini_repo)
    (skill / "notes.txt").write_text("```\ninner\n```\n", encoding="utf-8")
    _, _, document, _ = portable.render_skill(skill)
    assert "````text\n```\ninner\n```\n````" in document
