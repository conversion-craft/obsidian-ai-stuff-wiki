"""Tests for saved-link queue planning and marking."""

import json

import pytest

from obsidian_wiki.link_queue import (
    classify,
    mark_queue,
    plan_queue,
    split_entries,
)


@pytest.fixture
def vault(tmp_path):
    v = tmp_path / "vault"
    v.mkdir()
    return v


def write_queue(vault, *lines):
    (vault / "injestme.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_manifest(vault, urls):
    (vault / ".manifest.json").write_text(
        json.dumps({"sources": {u: {"source_url": u} for u in urls}}), encoding="utf-8")


class TestSplitEntries:
    def test_splits_a_line_holding_two_urls(self):
        """A paste that lost its newline; both halves are real sources."""
        urls, _, splits = split_entries(
            "https://www.skills.sh/a/b/chttps://llm-stats.com/\n")
        assert urls == ["https://www.skills.sh/a/b/c", "https://llm-stats.com/"]
        assert len(splits) == 1

    def test_keeps_ordinary_lines_intact(self):
        urls, _, splits = split_entries("https://example.com/a\nhttps://example.com/b\n")
        assert urls == ["https://example.com/a", "https://example.com/b"]
        assert splits == []

    def test_ignores_blank_lines_and_comments(self):
        urls, dropped, _ = split_entries("\n# a note\n\nhttps://example.com/a\n")
        assert urls == ["https://example.com/a"]
        assert dropped == []

    def test_reports_non_url_lines_separately(self):
        urls, dropped, _ = split_entries("not a url at all\n")
        assert urls == []
        assert dropped == ["not a url at all"]


class TestClassify:
    def test_browser_internal_pages_are_dropped(self):
        assert classify("chrome-native://newtab/")[0] == "scheme"
        assert classify("about:blank")[0] == "scheme"

    def test_aggregator_front_pages_need_narrowing(self):
        assert classify("https://www.skills.sh/")[0] == "narrow"
        assert classify("https://trendshift.io/")[0] == "narrow"

    def test_a_specific_page_on_an_aggregator_is_ingestable(self):
        """Only the front page is the problem; a repo detail page is one subject."""
        assert classify("https://trendshift.io/repositories/1236")[0] == "ingest"
        assert classify("https://www.skills.sh/owner/pack/skill")[0] == "ingest"

    def test_private_links_are_not_retrievable(self):
        assert classify("https://gemini.google.com/app/abc123")[0] == "private"
        assert classify("https://www.semrush.com/my_reports/constructor/1")[0] == "private"

    def test_ordinary_urls_are_ingestable(self):
        assert classify("https://github.com/o/r")[0] == "ingest"


class TestPlanQueue:
    def test_missing_queue_file_yields_an_empty_plan(self, vault):
        assert plan_queue(vault).to_ingest == []

    def test_sorts_entries_into_buckets(self, vault):
        write_queue(vault,
                    "https://github.com/o/r",
                    "https://www.skills.sh/",
                    "https://gemini.google.com/app/x",
                    "chrome-native://newtab/")
        plan = plan_queue(vault)
        assert plan.to_ingest == ["https://github.com/o/r"]
        assert [u for u, _ in plan.needs_narrowing] == ["https://www.skills.sh/"]
        assert [u for u, _ in plan.not_retrievable] == ["https://gemini.google.com/app/x"]
        assert plan.dropped_scheme == ["chrome-native://newtab/"]

    def test_skips_urls_already_in_the_manifest(self, vault):
        write_manifest(vault, ["https://github.com/o/done"])
        write_queue(vault, "https://github.com/o/done", "https://github.com/o/new")
        plan = plan_queue(vault)
        assert plan.to_ingest == ["https://github.com/o/new"]
        assert plan.already_ingested == ["https://github.com/o/done"]

    def test_manifest_match_survives_a_branch_suffix(self, vault):
        """The bug a real 59-link run hit: /tree/main filed the same repo twice."""
        write_manifest(vault, ["https://github.com/o/r"])
        write_queue(vault, "https://github.com/o/r/tree/main")
        plan = plan_queue(vault)
        assert plan.to_ingest == []
        assert plan.already_ingested == ["https://github.com/o/r/tree/main"]

    def test_manifest_match_survives_youtube_url_form(self, vault):
        write_manifest(vault, ["https://youtu.be/abc123"])
        write_queue(vault, "https://www.youtube.com/watch?v=abc123")
        assert plan_queue(vault).to_ingest == []

    def test_duplicates_inside_the_queue_are_reported_once(self, vault):
        write_queue(vault, "https://example.com/a", "https://example.com/a/")
        plan = plan_queue(vault)
        assert plan.to_ingest == ["https://example.com/a"]
        assert plan.duplicates_in_queue == ["https://example.com/a/"]

    def test_a_concatenated_line_contributes_both_urls(self, vault):
        write_queue(vault, "https://example.com/ahttps://example.com/b")
        plan = plan_queue(vault)
        assert plan.to_ingest == ["https://example.com/a", "https://example.com/b"]

    def test_unreadable_manifest_does_not_crash_the_plan(self, vault):
        (vault / ".manifest.json").write_text("{ not json", encoding="utf-8")
        write_queue(vault, "https://example.com/a")
        assert plan_queue(vault).to_ingest == ["https://example.com/a"]


class TestMarkQueue:
    def test_annotates_processed_lines_and_keeps_them(self, vault):
        write_queue(vault, "https://example.com/a", "https://example.com/b")
        result = mark_queue(vault, {"https://example.com/a": "references/x/a.md"},
                            today="2026-08-18")
        text = (vault / "injestme.txt").read_text(encoding="utf-8")
        assert result == {"remaining": 1, "annotated": 1}
        assert "# done 2026-08-18 -> references/x/a.md" in text
        assert "# https://example.com/a" in text
        # unprocessed work stays uncommented, above the processed block
        assert text.index("https://example.com/b") < text.index("---- processed ----")

    def test_records_skip_reasons(self, vault):
        write_queue(vault, "https://www.skills.sh/")
        mark_queue(vault, {}, skipped={"https://www.skills.sh/": "needs-narrowing"})
        assert "# skipped (needs-narrowing)" in (vault / "injestme.txt").read_text(encoding="utf-8")

    def test_says_so_when_the_queue_is_clear(self, vault):
        write_queue(vault, "https://example.com/a")
        mark_queue(vault, {"https://example.com/a": "references/x/a.md"})
        assert "queue is clear" in (vault / "injestme.txt").read_text(encoding="utf-8")

    def test_matches_results_across_url_spellings(self, vault):
        write_queue(vault, "https://www.youtube.com/watch?v=abc123")
        result = mark_queue(vault, {"https://youtu.be/abc123": "references/x/v.md"})
        assert result["annotated"] == 1

    def test_missing_queue_file_is_a_no_op(self, vault):
        assert mark_queue(vault, {}) == {"remaining": 0, "annotated": 0}
