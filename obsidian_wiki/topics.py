"""The topic registry in `_meta/topics.md`: parsing, recounting, hub thresholds.

The registry is a markdown table so a human can read and edit it in Obsidian.
That makes it prone to drifting out of step with the vault: a partly-failed
batch leaves counts too high, and a topic can cross the hub threshold without
anyone noticing.

Counting pages per topic and comparing against a threshold has one correct
answer, so it lives here rather than being recomputed by eye each run.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

#: Pages under this many for a topic do not justify a synthesis hub.
DEFAULT_HUB_THRESHOLD = 3

REGISTRY_RELATIVE_PATH = Path("_meta/topics.md")

_ROW_RE = re.compile(r"^\|\s*`([a-z0-9][a-z0-9-]*)`\s*\|(.*)\|\s*(\d+)\s*\|\s*$")
_DOMAIN_HEADING_RE = re.compile(r"^##\s+Topics:\s*([a-z0-9-]+)\s*$", re.I)
_TOPIC_FIELD_RE = re.compile(r'^topic:\s*"?([a-z0-9][a-z0-9-]*)"?\s*$', re.M)
_DOMAIN_FIELD_RE = re.compile(r'^domain:\s*"?([a-z0-9][a-z0-9-]*)"?\s*$', re.M)
_PAGES_SECTION_RE = re.compile(r"^##\s+Pages\s*$(.*?)(?=^##\s|\Z)", re.M | re.S)
_WIKILINK_RE = re.compile(r"\[\[([^\]|#]+?)(?:[|#][^\]]*?)?\]\]")


@dataclass
class TopicRow:
    """One row of a domain's topic table."""

    topic: str
    domain: str
    scope: str
    aliases: str
    recorded_pages: int
    line_index: int


def registry_path(vault: Path) -> Path:
    return vault / REGISTRY_RELATIVE_PATH


def parse_registry(text: str) -> list[TopicRow]:
    """Parse the topic tables. Domain tables are found by their headings.

    Rows above the first `## Topics: <domain>` heading are the domain table
    itself and are skipped -- they describe shelves, not topics.
    """
    rows: list[TopicRow] = []
    domain = ""
    for i, line in enumerate(text.splitlines()):
        heading = _DOMAIN_HEADING_RE.match(line.strip())
        if heading:
            domain = heading.group(1).lower()
            continue
        if not domain:
            continue
        m = _ROW_RE.match(line)
        if m:
            middle = m.group(2).split("|")
            rows.append(TopicRow(
                topic=m.group(1),
                domain=domain,
                scope=middle[0].strip() if middle else "",
                aliases=middle[1].strip() if len(middle) > 1 else "",
                recorded_pages=int(m.group(3)),
                line_index=i,
            ))
    return rows


def count_topics(vault: Path, *, root: str = "references") -> dict[str, int]:
    """Count pages carrying each `topic:` under `vault/<root>`."""
    counts: dict[str, int] = {}
    base = vault / root
    if not base.is_dir():
        return counts
    for path in base.rglob("*.md"):
        if any(part.startswith(".") for part in path.relative_to(vault).parts):
            continue
        m = _TOPIC_FIELD_RE.search(path.read_text(encoding="utf-8", errors="replace"))
        if m:
            counts[m.group(1)] = counts.get(m.group(1), 0) + 1
    return counts


def pages_for_topic(vault: Path, topic: str, *, root: str = "references") -> list[str]:
    """Vault-relative paths of every page under `root` with this `topic:`."""
    found = []
    base = vault / root
    if not base.is_dir():
        return found
    for path in sorted(base.rglob("*.md")):
        m = _TOPIC_FIELD_RE.search(path.read_text(encoding="utf-8", errors="replace"))
        if m and m.group(1) == topic:
            found.append(path.relative_to(vault).as_posix())
    return found


def recount(vault: Path, *, apply: bool = False) -> dict:
    """Compare recorded counts against the vault; optionally rewrite them.

    Returns the drift either way, so a caller can report without writing.
    """
    path = registry_path(vault)
    if not path.is_file():
        return {"registry_missing": True, "drift": [], "unregistered": [], "applied": False}

    text = path.read_text(encoding="utf-8")
    rows = parse_registry(text)
    actual = count_topics(vault)

    drift = [
        {"topic": r.topic, "domain": r.domain,
         "recorded": r.recorded_pages, "actual": actual.get(r.topic, 0)}
        for r in rows if r.recorded_pages != actual.get(r.topic, 0)
    ]
    unregistered = sorted(set(actual) - {r.topic for r in rows})

    if apply and drift:
        lines = text.splitlines()
        for row in rows:
            n = actual.get(row.topic, 0)
            if n != row.recorded_pages:
                line = lines[row.line_index]
                lines[row.line_index] = re.sub(r"\d+\s*\|\s*$", f"{n} |", line)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    return {"registry_missing": False, "drift": drift,
            "unregistered": unregistered, "applied": bool(apply and drift)}


def hub_status(vault: Path, *, threshold: int = DEFAULT_HUB_THRESHOLD) -> dict:
    """Which topics have earned a synthesis hub, and whether theirs is current.

    `missing` is a topic at or over the threshold with no hub. `stale` is a hub
    whose `## Pages` section no longer lists the same pages the vault holds --
    which happens whenever a topic gains a page after its hub was written.

    Reporting staleness is not the same as fixing it: refreshing a hub means
    revisiting its agreement and conflict sections, which needs the sources read.
    """
    counts = count_topics(vault)
    missing, stale, ok = [], [], []

    for topic, n in sorted(counts.items()):
        if n < threshold:
            continue
        hub = vault / "synthesis" / f"{topic}.md"
        pages = pages_for_topic(vault, topic)
        if not hub.is_file():
            missing.append({"topic": topic, "pages": n, "expected_hub": f"synthesis/{topic}.md"})
            continue

        section = _PAGES_SECTION_RE.search(hub.read_text(encoding="utf-8", errors="replace"))
        listed = set()
        if section:
            listed = {t.strip().strip("/") for t in _WIKILINK_RE.findall(section.group(1))}
        expected = {p[:-3] for p in pages}
        unlisted = sorted(expected - listed)
        if unlisted:
            stale.append({"topic": topic, "hub": f"synthesis/{topic}.md",
                          "pages": n, "unlisted": unlisted})
        else:
            ok.append({"topic": topic, "hub": f"synthesis/{topic}.md", "pages": n})

    return {"threshold": threshold, "missing": missing, "stale": stale, "ok": ok,
            "below_threshold": sorted(t for t, n in counts.items() if n < threshold)}
