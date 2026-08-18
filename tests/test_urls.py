"""Tests for URL normalisation, quality buckets and slug generation."""

from obsidian_wiki.urls import (
    base_confidence,
    normalise_url,
    quality_bucket,
    slugify_title,
    unique_slug,
    youtube_id,
)


class TestNormaliseUrl:
    def test_strips_tracking_parameters_but_keeps_real_ones(self):
        assert normalise_url("https://x.com/a?utm_source=nl&id=7") == "https://x.com/a?id=7"

    def test_strips_trailing_slash_and_www(self):
        assert normalise_url("https://www.example.com/a/") == normalise_url("https://example.com/a")

    def test_is_case_insensitive_on_host(self):
        assert normalise_url("HTTPS://Example.COM/A") == normalise_url("https://example.com/A")

    def test_github_tree_branch_is_the_same_repo(self):
        """A /tree/main suffix looks like a path but is a view of the repo."""
        bare = normalise_url("https://github.com/o/r")
        assert normalise_url("https://github.com/o/r/tree/main") == bare
        assert normalise_url("https://github.com/o/r/tree/develop") == bare

    def test_github_subdirectory_is_not_the_repo(self):
        """A subdirectory is its own subject; merging it would lose a source."""
        assert normalise_url("https://github.com/o/r/tree/main/paid-media") != \
            normalise_url("https://github.com/o/r")

    def test_two_subdirectories_stay_distinct_from_each_other(self):
        assert normalise_url("https://github.com/o/r/tree/main/paid-media") != \
            normalise_url("https://github.com/o/r/tree/main/game-development")

    def test_a_file_link_is_left_alone(self):
        """There is always a file after the branch, so nothing is safely collapsible."""
        assert normalise_url("https://github.com/o/r/blob/main/README.md") != \
            normalise_url("https://github.com/o/r")

    def test_youtube_forms_all_collapse_to_one_id(self):
        expected = "yt:dQw4w9WgXcQ"
        for url in (
            "https://youtu.be/dQw4w9WgXcQ",
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "https://youtube.com/watch?v=dQw4w9WgXcQ&t=42",
            "https://www.youtube.com/embed/dQw4w9WgXcQ",
            "https://www.youtube.com/shorts/dQw4w9WgXcQ",
        ):
            assert normalise_url(url) == expected, url

    def test_different_videos_stay_distinct(self):
        assert normalise_url("https://youtu.be/aaa") != normalise_url("https://youtu.be/bbb")

    def test_empty_input_is_safe(self):
        assert normalise_url("") == ""
        assert normalise_url("   ") == ""


class TestYoutubeId:
    def test_returns_none_for_non_youtube(self):
        assert youtube_id("https://github.com/o/r") is None

    def test_returns_none_for_youtube_non_video_pages(self):
        assert youtube_id("https://www.youtube.com/feed/subscriptions") is None


class TestQualityBucket:
    def test_known_hosts(self):
        assert quality_bucket("https://arxiv.org/abs/1706.03762")[0] == "paper"
        assert quality_bucket("https://github.com/o/r")[0] == "repository"
        assert quality_bucket("https://youtu.be/x")[0] == "video"
        assert quality_bucket("https://www.skills.sh/a/b/c")[0] == "listing"

    def test_unknown_host_falls_back(self):
        bucket, score = quality_bucket("https://some-random-site.example/x")
        assert bucket == "unknown"
        assert score == 0.4


class TestBaseConfidence:
    def test_matches_the_documented_single_source_values(self):
        assert base_confidence("https://arxiv.org/abs/1") == 0.67
        assert base_confidence("https://github.com/o/r") == 0.55
        assert base_confidence("https://youtu.be/x") == 0.42
        assert base_confidence("https://unknown.example/x") == 0.37

    def test_more_sources_raise_confidence_without_exceeding_one(self):
        one = base_confidence("https://github.com/o/r", 1)
        two = base_confidence("https://github.com/o/r", 2)
        assert two > one
        assert base_confidence("https://arxiv.org/abs/1", 12) <= 1.0


class TestSlugifyTitle:
    def test_produces_a_readable_stem(self):
        assert slugify_title("Learn 97% of Meta Ads in Under 19 minutes") == \
            "learn-97-of-meta-ads-in-under-19-minutes"

    def test_drops_leading_filler(self):
        assert slugify_title("The Agency Roster") == "agency-roster"
        assert slugify_title("How I Built My Own AgentOS") == "built-my-own-agentos"

    def test_expands_ampersand_rather_than_dropping_it(self):
        assert "and" in slugify_title("Skills & Plugins")

    def test_collapses_punctuation_runs(self):
        assert slugify_title("A -- B // C") == "b-c"

    def test_caps_length_at_a_word_boundary(self):
        slug = slugify_title("word " * 40, max_length=20)
        assert len(slug) <= 20
        assert not slug.endswith("-")

    def test_empty_title_yields_empty_string(self):
        assert slugify_title("   ") == ""


class TestUniqueSlug:
    def test_passes_through_when_free(self):
        assert unique_slug("alpha", set()) == "alpha"

    def test_suffixes_on_collision(self):
        assert unique_slug("alpha", {"alpha"}) == "alpha-2"
        assert unique_slug("alpha", {"alpha", "alpha-2"}) == "alpha-3"
