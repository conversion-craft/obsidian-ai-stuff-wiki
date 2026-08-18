"""Which files count as vault pages, and which merely count as link targets.

`obsidian-wiki setup` installs the bundled skills into the vault once per agent
it supports, so an ordinary vault carries six near-identical copies of every
SKILL.md under dot-directories. Counting those as pages buried the real findings:
on a 17-page vault they contributed 338 files, 348 "missing frontmatter" hits and
1385 broken links, which makes the report useless rather than merely noisy.
"""

import io
import sys

import pytest

from obsidian_wiki import cli
from obsidian_wiki.lint import _iter_link_targets, _iter_pages, lint_vault
from obsidian_wiki.trust import iter_trust_pages


def page(path, *, title="X", summary="s"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"---\ntitle: {title}\ncategory: concepts\ntags: []\nsources: []\n"
        f"created: 2026-01-01\nupdated: 2026-01-01\nsummary: {summary}\n"
        f"base_confidence: 0.5\nlifecycle: draft\n---\n\nBody\n",
        encoding="utf-8")


@pytest.fixture
def vault(tmp_path):
    v = tmp_path / "vault"
    page(v / "concepts" / "real.md")
    page(v / "index.md")
    return v


def names(paths, vault):
    return sorted(p.relative_to(vault).as_posix() for p in paths)


class TestPageDiscovery:
    @pytest.mark.parametrize("agent_dir",
                             [".claude", ".agents", ".cursor", ".kiro", ".pi", ".windsurf"])
    def test_installed_skill_trees_are_not_pages(self, vault, agent_dir):
        page(vault / agent_dir / "skills" / "wiki-ingest" / "SKILL.md")
        assert "concepts/real.md" in names(_iter_pages(vault), vault)
        assert not any(agent_dir in n for n in names(_iter_pages(vault), vault))

    def test_obsidian_and_git_internals_are_not_pages(self, vault):
        page(vault / ".obsidian" / "notes.md")
        page(vault / ".git" / "x.md")
        assert names(_iter_pages(vault), vault) == ["concepts/real.md", "index.md"]

    def test_staging_and_archive_directories_are_not_pages(self, vault):
        for d in ("_raw", "_staging", "_archives"):
            page(vault / d / "draft.md")
        assert names(_iter_pages(vault), vault) == ["concepts/real.md", "index.md"]

    def test_meta_is_configuration_not_a_page(self, vault):
        page(vault / "_meta" / "topics.md")
        assert "_meta/topics.md" not in names(_iter_pages(vault), vault)

    def test_root_agent_instruction_files_are_not_pages(self, vault):
        """Their prose mentions [[wikilinks]], which would read as broken links."""
        for name in ("AGENTS.md", "CLAUDE.md", "GEMINI.md", "README.md"):
            (vault / name).write_text("See [[wikilinks]] and [[spec]].\n", encoding="utf-8")
        assert names(_iter_pages(vault), vault) == ["concepts/real.md", "index.md"]

    def test_a_nested_readme_is_still_a_page(self, vault):
        """Only the vault root copies are tooling; a README elsewhere is content."""
        page(vault / "concepts" / "README.md")
        assert "concepts/README.md" in names(_iter_pages(vault), vault)


class TestLinkTargets:
    def test_link_targets_include_configuration_that_pages_exclude(self, vault):
        page(vault / "_meta" / "topics.md")
        assert "_meta/topics.md" in names(_iter_link_targets(vault), vault)
        assert "_meta/topics.md" not in names(_iter_pages(vault), vault)

    def test_link_targets_still_exclude_dot_directories(self, vault):
        page(vault / ".claude" / "skills" / "x.md")
        assert not any(".claude" in n for n in names(_iter_link_targets(vault), vault))

    def test_a_link_to_meta_is_not_broken(self, vault):
        """index.md links the registry; the file is right there."""
        page(vault / "_meta" / "topics.md")
        (vault / "index.md").write_text(
            "---\ntitle: Wiki Index\n---\n\nFiling system: [[_meta/topics]]\n", encoding="utf-8")
        report = lint_vault(vault)
        assert report["findings"]["broken_links"] == []

    def test_a_link_to_nothing_is_still_broken(self, vault):
        (vault / "concepts" / "real.md").write_text(
            "---\ntitle: X\n---\n\nSee [[concepts/absent]].\n", encoding="utf-8")
        targets = [b["target"] for b in lint_vault(vault)["findings"]["broken_links"]]
        assert "absent" in targets

    def test_linking_configuration_does_not_rescue_a_page_from_orphanhood(self, vault):
        page(vault / "_meta" / "topics.md")
        (vault / "concepts" / "real.md").write_text(
            "---\ntitle: X\ncategory: concepts\ntags: []\nsources: []\n"
            "created: 2026-01-01\nupdated: 2026-01-01\nsummary: s\n---\n\n[[_meta/topics]]\n",
            encoding="utf-8")
        assert "concepts/real.md" in lint_vault(vault)["findings"]["orphan_pages"]


class TestTrustPageDiscovery:
    def test_trust_skips_the_same_directories_as_lint(self, vault):
        page(vault / ".claude" / "skills" / "x.md")
        page(vault / "_meta" / "topics.md")
        found = names(iter_trust_pages(vault), vault)
        assert "concepts/real.md" in found
        assert not any(".claude" in n or "_meta" in n for n in found)

    def test_trust_skips_root_instruction_files(self, vault):
        (vault / "AGENTS.md").write_text("x\n", encoding="utf-8")
        assert "AGENTS.md" not in names(iter_trust_pages(vault), vault)

    def test_trust_keeps_a_nested_readme(self, vault):
        page(vault / "concepts" / "README.md")
        assert "concepts/README.md" in names(iter_trust_pages(vault), vault)


class TestDoctorEncoding:
    """A Windows console is cp1252 and cannot encode the status emoji at all."""

    class _Out(io.StringIO):
        def __init__(self, encoding):
            super().__init__()
            self._enc = encoding

        @property
        def encoding(self):
            return self._enc

    REPORT = {"status": "warn", "checks": [
        {"name": "a", "status": "pass", "detail": "d", "hint": ""},
        {"name": "b", "status": "warn", "detail": "d", "hint": "h"},
        {"name": "c", "status": "fail", "detail": "d", "hint": ""},
        {"name": "d", "status": "unmapped", "detail": "d", "hint": ""},
    ]}

    def _render(self, encoding, monkeypatch):
        out = self._Out(encoding)
        monkeypatch.setattr(sys, "stdout", out)
        cli._print_doctor(self.REPORT)
        return out.getvalue()

    def test_cp1252_output_is_ascii_and_encodable(self, monkeypatch):
        text = self._render("cp1252", monkeypatch)
        text.encode("cp1252")  # would raise before the fallback existed
        assert "[ok]" in text and "[warn]" in text and "[FAIL]" in text

    def test_utf8_output_keeps_the_emoji(self, monkeypatch):
        assert "✅" in self._render("utf-8", monkeypatch)

    def test_an_unmapped_status_falls_back_rather_than_raising(self, monkeypatch):
        """A status the icon map does not know must not drop the check silently."""
        text = self._render("cp1252", monkeypatch)
        assert "[?] d: d" in text

    def test_a_missing_encoding_attribute_is_treated_as_unsafe(self, monkeypatch):
        monkeypatch.setattr(sys, "stdout", io.StringIO())
        assert cli._supports_unicode() is False
