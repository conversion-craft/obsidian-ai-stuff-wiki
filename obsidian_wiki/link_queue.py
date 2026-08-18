"""Planning and marking of the saved-link queue (`injestme.txt` by default).

A hand-maintained file of pasted URLs is messy in predictable ways, and every
one of them corrupts a batch ingest silently if unhandled: two URLs concatenated
when a paste lost its newline, browser-internal pages bookmarked by accident,
the same link pasted twice weeks apart, and lines that were already processed on
a previous run.

`plan_queue` does the part with one correct answer -- clean, classify, dedupe --
and fetches nothing. Deciding what a page is *about* stays with the agent.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from obsidian_wiki.urls import normalise_url

DEFAULT_QUEUE_NAME = "injestme.txt"

_URL_RE = re.compile(r"https?://[^\s]*?(?=https?://|$)")

#: Schemes that are not fetchable web content. Bookmarking one is always a slip.
NON_WEB_SCHEMES = ("chrome://", "chrome-native://", "edge://", "about:", "file://",
                   "view-source:", "brave://", "vivaldi://")

#: Fetchable, but not *about* one subject. Ingesting these produces a page on
#: "everything trending", which is nothing. Distinct from a fetch failure: these
#: retrieve cleanly and will still be aggregators next month.
NOT_SINGLE_SUBJECT = (
    (re.compile(r"^https?://(www\.)?skills\.sh/?$"), "aggregator front page"),
    (re.compile(r"^https?://trendshift\.io/?$"), "aggregator front page"),
    (re.compile(r"trendshift\.io/github-trending-repositories"), "generic trending query"),
    (re.compile(r"github\.com/[^/]+\?tab=repositories"), "a user's repo listing, not one repo"),
    (re.compile(r"^https?://(www\.)?github\.com/?$"), "site root"),
)

#: Behind authentication. No fetcher recovers these, so retrying is wasted work.
NOT_RETRIEVABLE = (
    (re.compile(r"gemini\.google\.com/app/"), "private authenticated share link"),
    (re.compile(r"chatgpt\.com/(c|share)/"), "private conversation link"),
    (re.compile(r"semrush\.com/my_reports/"), "authentication required"),
    (re.compile(r"docs\.google\.com/.*/edit"), "authentication required"),
)


@dataclass
class QueuePlan:
    """What a queue run should do, decided before anything is fetched."""

    to_ingest: list[str] = field(default_factory=list)
    already_ingested: list[str] = field(default_factory=list)
    needs_narrowing: list[tuple[str, str]] = field(default_factory=list)
    not_retrievable: list[tuple[str, str]] = field(default_factory=list)
    dropped_scheme: list[str] = field(default_factory=list)
    split_lines: list[tuple[str, list[str]]] = field(default_factory=list)
    duplicates_in_queue: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "to_ingest": self.to_ingest,
            "already_ingested": self.already_ingested,
            "needs_narrowing": [{"url": u, "reason": r} for u, r in self.needs_narrowing],
            "not_retrievable": [{"url": u, "reason": r} for u, r in self.not_retrievable],
            "dropped_scheme": self.dropped_scheme,
            "split_lines": [{"line": l, "urls": u} for l, u in self.split_lines],
            "duplicates_in_queue": self.duplicates_in_queue,
            "stats": {
                "to_ingest": len(self.to_ingest),
                "already_ingested": len(self.already_ingested),
                "needs_narrowing": len(self.needs_narrowing),
                "not_retrievable": len(self.not_retrievable),
                "dropped_scheme": len(self.dropped_scheme),
                "split_lines": len(self.split_lines),
                "duplicates_in_queue": len(self.duplicates_in_queue),
            },
        }


def queue_path(vault: Path, queue: str | None = None) -> Path:
    return Path(queue) if queue else vault / DEFAULT_QUEUE_NAME


def split_entries(text: str) -> tuple[list[str], list[str], list[tuple[str, list[str]]]]:
    """Split queue text into URLs, non-web entries, and a record of split lines.

    A line holding more than one `http` is two URLs that lost their newline. Both
    halves are real entries; dropping the line loses a source silently.
    """
    urls: list[str] = []
    dropped: list[str] = []
    splits: list[tuple[str, list[str]]] = []

    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        found = [u for u in _URL_RE.findall(line) if u]
        if len(found) > 1:
            splits.append((line, found))
            urls.extend(found)
        elif found:
            urls.append(found[0])
        else:
            dropped.append(line)
    return urls, dropped, splits


def classify(url: str) -> tuple[str, str]:
    """Return `(bucket, reason)` for one URL. Bucket is ingest, narrow or private."""
    if url.lower().startswith(NON_WEB_SCHEMES):
        return "scheme", "not a fetchable URL scheme"
    for pattern, reason in NOT_SINGLE_SUBJECT:
        if pattern.search(url):
            return "narrow", reason
    for pattern, reason in NOT_RETRIEVABLE:
        if pattern.search(url):
            return "private", reason
    return "ingest", ""


def _manifest_urls(vault: Path) -> set[str]:
    path = vault / ".manifest.json"
    if not path.is_file():
        return set()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    sources = data.get("sources", {})
    if isinstance(sources, dict):
        raw = list(sources.keys())
    else:
        raw = [s.get("source_url") or s.get("path") or "" for s in sources]
    return {normalise_url(u) for u in raw if u}


def plan_queue(vault: Path, queue: str | None = None) -> QueuePlan:
    """Decide what to fetch, what to skip, and why. Fetches nothing."""
    path = queue_path(vault, queue)
    plan = QueuePlan()
    if not path.is_file():
        return plan

    urls, dropped, splits = split_entries(path.read_text(encoding="utf-8", errors="replace"))
    plan.dropped_scheme.extend(dropped)
    plan.split_lines.extend(splits)

    done = _manifest_urls(vault)
    seen: set[str] = set()

    for url in urls:
        bucket, reason = classify(url)
        if bucket == "scheme":
            plan.dropped_scheme.append(url)
            continue

        key = normalise_url(url)
        if key in seen:
            plan.duplicates_in_queue.append(url)
            continue
        seen.add(key)

        if bucket == "narrow":
            plan.needs_narrowing.append((url, reason))
        elif bucket == "private":
            plan.not_retrievable.append((url, reason))
        elif key in done:
            plan.already_ingested.append(url)
        else:
            plan.to_ingest.append(url)

    return plan


def mark_queue(
    vault: Path,
    results: dict[str, str],
    *,
    queue: str | None = None,
    skipped: dict[str, str] | None = None,
    today: str | None = None,
) -> dict[str, int]:
    """Rewrite the queue with processed lines commented out and annotated.

    Processed entries are kept, not deleted -- the file doubles as a record of
    what was saved. Unprocessed entries stay uncommented at the top, so opening
    the file shows the remaining work first.
    """
    path = queue_path(vault, queue)
    if not path.is_file():
        return {"remaining": 0, "annotated": 0}

    stamp = today or date.today().isoformat()
    skipped = skipped or {}
    by_key = {normalise_url(u): (u, page) for u, page in results.items()}
    skip_key = {normalise_url(u): (u, why) for u, why in skipped.items()}

    urls, _, _ = split_entries(path.read_text(encoding="utf-8", errors="replace"))
    remaining: list[str] = []
    annotated: list[str] = []
    seen: set[str] = set()

    for url in urls:
        key = normalise_url(url)
        if key in seen:
            continue
        seen.add(key)
        if key in by_key:
            annotated.append(f"# done {stamp} -> {by_key[key][1]}\n# {url}")
        elif key in skip_key:
            annotated.append(f"# skipped ({skip_key[key][1]}) {url}")
        else:
            remaining.append(url)

    header = ("# Remaining to ingest\n" + "\n".join(remaining) + "\n"
              if remaining else "# Remaining to ingest (none - queue is clear)\n")
    body = "\n# ---- processed ----\n" + "\n".join(annotated) + "\n" if annotated else ""
    path.write_text(header + body, encoding="utf-8")
    return {"remaining": len(remaining), "annotated": len(annotated)}
