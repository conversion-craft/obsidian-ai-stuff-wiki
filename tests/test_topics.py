"""Tests for the topic registry: parsing, recounting, hub thresholds."""

import pytest

from obsidian_wiki.topics import (
    count_topics,
    hub_status,
    pages_for_topic,
    parse_registry,
    recount,
)

REGISTRY = """---
title: Topic Registry
---

# Topic Registry

## Domains

| Domain | Folder | Scope |
|---|---|---|
| `ai-tooling` | `references/ai-tooling/` | agents and skills |
| `craft` | `references/craft/` | how to work well |

## Topics: ai-tooling

| Topic | Scope | Aliases | Pages |
|---|---|---|---|
| `agent-skills` | Skill collections | skills | 2 |
| `agent-memory` | Persistent memory | memory | 0 |

## Topics: craft

| Topic | Scope | Aliases | Pages |
|---|---|---|---|
| `dev-methodology` | How to build | tdd | 0 |
"""


@pytest.fixture
def vault(tmp_path):
    v = tmp_path / "vault"
    (v / "_meta").mkdir(parents=True)
    (v / "_meta" / "topics.md").write_text(REGISTRY, encoding="utf-8")
    return v


def add_page(vault, rel, topic, domain="ai-tooling"):
    p = vault / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f'---\ntitle: X\ndomain: "{domain}"\ntopic: "{topic}"\n---\n\nBody\n',
                 encoding="utf-8")
    return p


class TestParseRegistry:
    def test_reads_rows_under_each_domain_heading(self):
        rows = parse_registry(REGISTRY)
        assert {r.topic for r in rows} == {"agent-skills", "agent-memory", "dev-methodology"}
        assert {r.domain for r in rows if r.topic == "dev-methodology"} == {"craft"}

    def test_ignores_the_domains_table(self):
        """Domain rows describe shelves, not topics, and must not become topics."""
        assert "ai-tooling" not in {r.topic for r in parse_registry(REGISTRY)}

    def test_captures_recorded_counts_and_aliases(self):
        row = next(r for r in parse_registry(REGISTRY) if r.topic == "agent-skills")
        assert row.recorded_pages == 2
        assert row.aliases == "skills"

    def test_empty_text_yields_nothing(self):
        assert parse_registry("") == []


class TestCountTopics:
    def test_counts_pages_by_topic(self, vault):
        add_page(vault, "references/ai-tooling/a.md", "agent-skills")
        add_page(vault, "references/ai-tooling/b.md", "agent-skills")
        add_page(vault, "references/craft/c.md", "dev-methodology", "craft")
        assert count_topics(vault) == {"agent-skills": 2, "dev-methodology": 1}

    def test_ignores_dot_directories(self, vault):
        """Installed skill trees live in dot-directories and are not vault pages."""
        add_page(vault, ".claude/skills/x.md", "agent-skills")
        assert count_topics(vault) == {}

    def test_pages_without_a_topic_are_not_counted(self, vault):
        p = vault / "references" / "ai-tooling" / "x.md"
        p.parent.mkdir(parents=True)
        p.write_text("---\ntitle: X\n---\n\nBody\n", encoding="utf-8")
        assert count_topics(vault) == {}

    def test_missing_references_directory_is_safe(self, vault):
        assert count_topics(vault) == {}

    def test_pages_for_topic_returns_vault_relative_paths(self, vault):
        add_page(vault, "references/ai-tooling/a.md", "agent-skills")
        assert pages_for_topic(vault, "agent-skills") == ["references/ai-tooling/a.md"]


class TestRecount:
    def test_reports_drift_without_writing_by_default(self, vault):
        add_page(vault, "references/ai-tooling/a.md", "agent-skills")
        result = recount(vault)
        assert result["drift"] == [
            {"topic": "agent-skills", "domain": "ai-tooling", "recorded": 2, "actual": 1}]
        assert result["applied"] is False
        assert "| 2 |" in (vault / "_meta" / "topics.md").read_text(encoding="utf-8")

    def test_apply_rewrites_the_counts(self, vault):
        add_page(vault, "references/ai-tooling/a.md", "agent-skills")
        assert recount(vault, apply=True)["applied"] is True
        text = (vault / "_meta" / "topics.md").read_text(encoding="utf-8")
        assert "| `agent-skills` | Skill collections | skills | 1 |" in text

    def test_apply_leaves_other_rows_alone(self, vault):
        add_page(vault, "references/ai-tooling/a.md", "agent-skills")
        recount(vault, apply=True)
        text = (vault / "_meta" / "topics.md").read_text(encoding="utf-8")
        assert "| `dev-methodology` | How to build | tdd | 0 |" in text
        assert "| `ai-tooling` | `references/ai-tooling/` | agents and skills |" in text

    def test_flags_topics_used_by_pages_but_absent_from_the_registry(self, vault):
        add_page(vault, "references/ai-tooling/a.md", "brand-new-topic")
        assert recount(vault)["unregistered"] == ["brand-new-topic"]

    def test_missing_registry_is_reported_not_raised(self, tmp_path):
        assert recount(tmp_path)["registry_missing"] is True

    def test_no_drift_when_counts_already_match(self, vault):
        add_page(vault, "references/ai-tooling/a.md", "agent-skills")
        add_page(vault, "references/ai-tooling/b.md", "agent-skills")
        assert recount(vault)["drift"] == []


class TestHubStatus:
    def test_topic_below_threshold_needs_no_hub(self, vault):
        add_page(vault, "references/ai-tooling/a.md", "agent-skills")
        add_page(vault, "references/ai-tooling/b.md", "agent-skills")
        status = hub_status(vault)
        assert status["missing"] == []
        assert "agent-skills" in status["below_threshold"]

    def test_topic_at_threshold_wants_a_hub(self, vault):
        for name in "abc":
            add_page(vault, f"references/ai-tooling/{name}.md", "agent-skills")
        status = hub_status(vault)
        assert [h["topic"] for h in status["missing"]] == ["agent-skills"]
        assert status["missing"][0]["expected_hub"] == "synthesis/agent-skills.md"

    def test_a_hub_listing_every_page_is_current(self, vault):
        for name in "abc":
            add_page(vault, f"references/ai-tooling/{name}.md", "agent-skills")
        hub = vault / "synthesis" / "agent-skills.md"
        hub.parent.mkdir(parents=True)
        hub.write_text(
            "---\ntitle: Agent Skills\n---\n\n## Pages\n\n"
            "- [[references/ai-tooling/a]]\n- [[references/ai-tooling/b]]\n"
            "- [[references/ai-tooling/c]]\n\n## Gaps\n\nnone\n", encoding="utf-8")
        status = hub_status(vault)
        assert status["missing"] == []
        assert status["stale"] == []
        assert [h["topic"] for h in status["ok"]] == ["agent-skills"]

    def test_a_hub_missing_a_new_page_is_stale(self, vault):
        """Adding a fourth page after the hub was written must be visible."""
        for name in "abcd":
            add_page(vault, f"references/ai-tooling/{name}.md", "agent-skills")
        hub = vault / "synthesis" / "agent-skills.md"
        hub.parent.mkdir(parents=True)
        hub.write_text(
            "---\ntitle: Agent Skills\n---\n\n## Pages\n\n"
            "- [[references/ai-tooling/a]]\n- [[references/ai-tooling/b]]\n"
            "- [[references/ai-tooling/c]]\n", encoding="utf-8")
        status = hub_status(vault)
        assert len(status["stale"]) == 1
        assert status["stale"][0]["unlisted"] == ["references/ai-tooling/d"]

    def test_threshold_is_configurable(self, vault):
        add_page(vault, "references/ai-tooling/a.md", "agent-skills")
        assert [h["topic"] for h in hub_status(vault, threshold=1)["missing"]] == ["agent-skills"]
