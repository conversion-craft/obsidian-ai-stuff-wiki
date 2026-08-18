"""URL handling for the wiki-ingest URL path.

These four operations decide where a fetched source lands and whether it is a
duplicate. Each has exactly one correct answer for a given input, so they belong
here rather than being re-derived from prose on every ingest.

`normalise_url` in particular is the one that fails quietly: a queue processed
without it files the same repository twice under two URLs, and the duplicate is
only visible if you happen to read the whole queue afterwards.
"""

from __future__ import annotations

import re
from urllib.parse import parse_qsl, urlsplit, urlunsplit

#: Query parameters that identify a referrer rather than a resource.
TRACKING_PARAMS = (
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "utm_id", "gclid", "fbclid", "mc_cid", "mc_eid", "ref", "ref_src",
    "co-from", "si",
)

_YOUTUBE_HOSTS = frozenset({"youtube.com", "m.youtube.com", "music.youtube.com"})
_YOUTUBE_SHORT = frozenset({"youtu.be"})

#: Host -> (bucket, quality score). Order matters: first match wins.
_QUALITY_RULES: tuple[tuple[re.Pattern[str], str, float], ...] = (
    (re.compile(r"(^|\.)arxiv\.org$|(^|\.)doi\.org$"), "paper", 1.0),
    (re.compile(r"\.gov$|(^|\.)docs\.python\.org$|(^|\.)developer\.mozilla\.org$"), "official", 0.9),
    (re.compile(r"^docs\.|(^|\.)readthedocs\.io$"), "documentation", 0.85),
    (re.compile(r"(^|\.)github\.com$|(^|\.)gitlab\.com$"), "repository", 0.75),
    (re.compile(r"(^|\.)medium\.com$|(^|\.)substack\.com$|(^|\.)dev\.to$"), "blog", 0.55),
    (re.compile(r"(^|\.)youtube\.com$|(^|\.)youtu\.be$|(^|\.)vimeo\.com$"), "video", 0.5),
    (re.compile(r"(^|\.)skills\.sh$|(^|\.)plugins\.jetbrains\.com$"), "listing", 0.45),
    (re.compile(r"(^|\.)stackoverflow\.com$|(^|\.)news\.ycombinator\.com$|(^|\.)reddit\.com$"),
     "forum", 0.4),
)

#: Words that carry no meaning at the start of a filename.
_LEADING_FILLER = ("the", "a", "an", "how-to", "how-i", "why-i", "my")


def youtube_id(url: str) -> str | None:
    """Return the video id if `url` points at a YouTube video, else None.

    Handles the watch, short-link, embed and shorts forms, which are all the
    same source and must dedupe against each other.
    """
    parts = urlsplit(url if "//" in url else "//" + url)
    host = parts.netloc.lower().removeprefix("www.")
    path = parts.path.strip("/")
    if host in _YOUTUBE_SHORT:
        return path.split("/")[0] or None
    if host in _YOUTUBE_HOSTS:
        if path.startswith(("embed/", "shorts/", "live/")):
            return path.split("/", 1)[1].split("/")[0] or None
        for key, value in parse_qsl(parts.query):
            if key == "v":
                return value or None
    return None


def normalise_url(url: str) -> str:
    """Return a canonical form of `url` for duplicate comparison only.

    Never ingest the normalised form -- fetch the URL as the user wrote it. This
    exists so that two spellings of one source compare equal:

    - tracking parameters are dropped
    - a trailing slash is dropped
    - `youtu.be/<id>` and `youtube.com/watch?v=<id>` both become `yt:<id>`
    - a GitHub `/tree/<branch>` or `/blob/<branch>/...` suffix is dropped, so a
      link to a repository's default branch equals a link to the repository
    """
    url = url.strip()
    if not url:
        return ""

    vid = youtube_id(url)
    if vid:
        return f"yt:{vid}"

    parts = urlsplit(url if "//" in url else "//" + url)
    host = parts.netloc.lower().removeprefix("www.")
    path = parts.path

    if host in ("github.com", "gitlab.com"):
        # /owner/repo/tree/<branch> is a view of the repository root, so it
        # collapses. /owner/repo/tree/<branch>/<path> does NOT: a subdirectory is
        # its own subject, and merging it loses a source. Same reasoning leaves
        # /blob/<branch>/<file> alone -- there is always a file after the branch.
        segments = [s for s in path.split("/") if s]
        if len(segments) == 4 and segments[2] == "tree":
            path = "/" + "/".join(segments[:2])

    query = "&".join(
        f"{k}={v}" for k, v in parse_qsl(parts.query)
        if k.lower() not in TRACKING_PARAMS
    )
    path = path.rstrip("/")
    scheme = parts.scheme or "https"
    return urlunsplit((scheme, host, path, query, "")).lower()


def quality_bucket(url: str) -> tuple[str, float]:
    """Classify `url` by host into a source-quality bucket and score."""
    parts = urlsplit(url if "//" in url else "//" + url)
    host = parts.netloc.lower().removeprefix("www.")
    for pattern, bucket, score in _QUALITY_RULES:
        if pattern.search(host):
            return bucket, score
    return "unknown", 0.4


def base_confidence(url: str, distinct_sources: int = 1) -> float:
    """Confidence for a page built from `distinct_sources` copies of `url`'s kind.

    Matches the formula documented in `wiki-ingest/references/url-sources.md`:
    a single source scores `0.17 + 0.5 * quality`, and additional independent
    sources add a diminishing increment rather than compounding.
    """
    _, score = quality_bucket(url)
    value = 0.17 + 0.5 * score
    for extra in range(1, max(distinct_sources, 1)):
        value += 0.5 * score / (2 ** extra)
    return round(min(value, 1.0), 2)


def slugify_title(title: str, *, max_length: int = 60) -> str:
    """Turn a page title into a readable filename stem.

    Mechanical only. Judgement calls the caller still has to make -- qualifying
    a generic title like "Agent Skills", or stripping engagement bait from
    "Learn 97% of X in Under 19 minutes" -- cannot be done from the string
    alone, and are described in `url-sources.md` Step U6.
    """
    text = title.strip().lower()
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = re.sub(r"-{2,}", "-", text).strip("-")

    for filler in _LEADING_FILLER:
        if text.startswith(filler + "-"):
            text = text[len(filler) + 1:]
            break

    if len(text) > max_length:
        cut = text[:max_length]
        if "-" in cut:
            cut = cut.rsplit("-", 1)[0]
        text = cut.strip("-")

    return text


def unique_slug(slug: str, taken: set[str]) -> str:
    """Return `slug`, or the first `slug-N` not already in `taken`."""
    if slug not in taken:
        return slug
    n = 2
    while f"{slug}-{n}" in taken:
        n += 1
    return f"{slug}-{n}"
