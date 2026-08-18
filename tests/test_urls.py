"""Tests for URL normalisation.

A false merge here is silent: two distinct sources become one page and nothing
downstream reports it. That is why this is code with tests rather than something
worked out per run.
"""

from obsidian_wiki.urls import normalise_url, youtube_id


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
