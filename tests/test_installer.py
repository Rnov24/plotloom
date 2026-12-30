"""Plug-and-play install: entry router + 18 craft skills + roles."""
from pathlib import Path

from plotloom.installer import install, skill_tree


def test_skill_tree_shape():
    files = skill_tree()
    assert "plotloom/SKILL.md" in files
    assert "plotloom/agents/openai.yaml" in files
    playbooks = [k for k in files if k.startswith("plotloom/reference/")]
    assert len(playbooks) == 10
    assert "plotloom/reference/story.md" in playbooks
    skill_mds = [k for k in files if k.endswith("/SKILL.md")]
    assert len(skill_mds) == 19  # entry router + 18 craft skills
    for rel, text in files.items():
        if rel.endswith("SKILL.md"):
            assert text.startswith("---\nname: ")
            assert "description:" in text.split("---")[1]


def test_install_idempotent_and_targets(tmp_path):
    root = tmp_path / "novel"
    first = install(root, "all", "Test Novel")
    assert first["ok"] and first["skills"] == 19 and first["roles"] == 7
    assert (root / ".claude/skills/plotloom/SKILL.md").exists()
    assert (root / ".agents/skills/scene-writing/SKILL.md").exists()
    assert (root / ".claude/agents/scene-writer.md").exists()
    second = install(root, "all", "Test Novel")
    assert second["files_written"] == 0


def test_committed_skills_tree_matches():
    root = Path(__file__).parent.parent / "skills"
    for rel, text in skill_tree().items():
        assert (root / rel).read_text(encoding="utf-8") == text, rel
