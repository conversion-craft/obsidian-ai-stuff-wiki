"""URL normalisation for duplicate detection.

Deciding whether two URLs are the same source has exactly one correct answer, and
getting it wrong is invisible: a false merge produces one page where there should
be two, and nothing downstream reports anything. A real 59-link queue filed the
same repository twice because `/tree/main` was treated as a path rather than a
view of the repository root.

Scope is deliberately narrow. Slug generation and source-confidence scoring were
here too and were removed — nothing called them, and both need per-source
judgement that a function cannot make from the string alone.
"""

from __future__ import annotations

from urllib.parse import parse_qsl, urlsplit, urlunsplit

#: Query parameters that identify a referrer rather than a resource.
TRACKING_PARAMS = (
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "utm_id", "gclid", "fbclid", "mc_cid", "mc_eid", "ref", "ref_src",
    "co-from", "si",
)

_YOUTUBE_HOSTS = frozenset({"youtube.com", "m.youtube.com", "music.youtube.com"})
_YOUTUBE_SHORT = frozenset({"youtu.be"})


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
    - a GitHub `/tree/<branch>` suffix is dropped, so a link to a repository's
      default branch equals a link to the repository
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
