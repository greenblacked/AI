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


def _license(
    skill, text="MIT License\n\nCopyright (c) 2025 Upstream Org\n\nPermission is hereby granted.\n"
):
    (skill / "LICENSE").write_text(text, encoding="utf-8")
    return text.strip()


def test_a_skill_licence_is_read_from_the_file_and_kept_in_the_document(mini_repo):
    skill = _alpha(mini_repo)
    text = _license(skill)
    _, _, document, unresolved = portable.render_skill(skill)
    assert unresolved == []
    assert text in document
    # Above the repository notice, which still closes the document.
    assert document.index(text) < document.rindex(portable.NOTICE)
    assert document.rstrip().endswith(portable.NOTICE.rstrip())
    # The licence is a notice, not a runtime file section.
    assert "### LICENSE" not in document


def test_a_skill_without_a_licence_gets_no_licence_block(mini_repo):
    _, _, document, _ = portable.render_skill(_alpha(mini_repo))
    assert "Licence of the" not in document


def test_the_licence_reaches_the_plugin_bundle_and_the_export_is_deterministic(mini_repo, tmp_path):
    text = _license(_alpha(mini_repo))
    first, second = tmp_path / "one", tmp_path / "two"
    assert portable.export(mini_repo, first) == 0
    assert portable.export(mini_repo, second) == 0
    for path in (first / "skills" / "alpha.md", first / "plugins" / "engineering.md"):
        assert text in path.read_text(encoding="utf-8"), path.name
    assert "Licence of the" not in (first / "skills" / "beta.md").read_text(encoding="utf-8")
    for relative in ("skills/alpha.md", "plugins/engineering.md"):
        assert (first / relative).read_bytes() == (second / relative).read_bytes()
    assert portable.export(mini_repo, tmp_path / "check", check=True) == 0
