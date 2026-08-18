# Potential improvements

Observed while building and running the content-based URL ingest, then ingesting a real
59-link queue end to end. Recorded rather than acted on. Nothing here is urgent; each entry
gives enough context to pick up cold.

Ordered by value, highest first.

---

## 1. Refresh stale topic hubs, not just detect them

**Status: detection done, acting on it not done.**

A hub in `synthesis/<topic>.md` is written when a topic reaches 3 pages. Add a fourth and the
hub's `## Pages` list is out of date, and its "what they agree on" / "where they conflict"
sections were written without that source.

`obsidian-wiki topics` already reports this — `hub_status()` in `obsidian_wiki/topics.py`
returns a `stale` list naming each hub and the pages it fails to list. What does not exist is
anything that acts on it.

Why it is not just a loop: refreshing a hub means re-reading the new source and revising three
analysis sections, which is judgement, not string manipulation. The mechanical part is only the
`## Pages` list.

**Worth doing:** add the `stale` check to `wiki-lint`'s report (check 11, Filing System Health,
already has the right shape), so a stale hub surfaces during normal maintenance rather than only
when someone runs `topics`. Then have `wiki-ingest` Step U8 refresh the analysis sections when
it adds a page to an existing hub, rather than only appending to `## Pages`.

**Risk if ignored:** hubs are the only thing in the vault that is not just a saved link. If they
silently drift, the vault degrades to a bookmark folder with extra steps.

---

## 2. A view of what is actually actionable

Every page carries a stance tag from `_meta/taxonomy.md` — `actionable`, `evaluate` or
`background`. Nothing reads them. After a 59-link ingest there is no way to ask "what could I
use this week" short of grepping.

**Worth doing:** an Obsidian Base at `_meta/actionable.base` filtering `tags` for `actionable`,
grouped by `domain`, showing `title`, `summary` and `source_url`. The `wiki-dashboard` skill
already knows how to write these; Bases are native to Obsidian 1.8+ with no plugin.

Roughly twenty minutes. It is the first thing that would make the vault useful rather than
merely tidy, which is why it ranks this high despite being small.

**Related:** the same treatment for `source_type: video` would give a watch-list, and for
`stub: true` a list of pages needing enrichment.

---

## 3. GitHub sub-directory sources produce thin pages

`github.com/<owner>/<repo>/tree/main/<subdir>` is a legitimate distinct subject — two of them
were ingested in the 59-link run (`agency-agents/paid-media` and `agency-agents/game-development`).
But the fetch path only lists filenames via the contents API, so the resulting pages are built
from a directory listing and little else.

**Worth doing:** when the URL is a subdirectory, fetch the subdirectory's own README if one
exists (`gh api repos/O/R/contents/<subdir>/README.md`), and fall back to reading two or three
of the files it lists. A directory of seven agent-definition files is well described by opening
one of them.

**Note:** `normalise_url` deliberately does *not* collapse subdirectories into the parent repo —
see `tests/test_urls.py::test_github_subdirectory_is_not_the_repo`. Merging them would lose a
source. Do not "fix" that while addressing this.

---

## 4. Nothing re-checks source freshness

Sources in this domain move fast. One tool was already stale on the day it was ingested — the
`UnrealGenAISupport` page notes a last push five months before ingest, for a plugin whose whole
value is keeping up with model releases. Nothing will ever revisit that.

**Worth doing:** record `source_checked` alongside `updated` in frontmatter, then a
`obsidian-wiki stale --older-than 180d` reporting pages whose source has not been re-fetched.
For GitHub sources this is cheap — `gh api repos/O/R --jq .pushed_at` compared against what the
page recorded.

**Deliberately not automatic re-ingest.** Re-fetching everything on a schedule burns tokens and
rewrites pages the owner may have edited. Report, and let a human choose.

---

## 5. `unsorted` never signals a missing domain

`url-sources.md` Step U5 says three or more related pages in `references/unsorted/` means a
domain is missing from the registry. Nothing surfaces that. After the full ingest `unsorted/`
holds exactly one page, so the rule has never fired — but it also has no way to fire.

**Worth doing:** add it to `wiki-lint` check 11 alongside the other filing-system findings:
count non-stub pages in `unsorted/`, and when it passes 3, report them together with their
summaries so the owner can judge whether they share a shelf.

**Keep it a prompt, not an action.** Adding a domain is the vault owner's decision — a shelf
nobody browses is worse than an honest `unsorted`.

---

## 6. The Windows test failures are environmental, and worth fixing anyway

119 tests fail on Windows, and none of them are caused by the ingest work — the count is
identical before and after. Two distinct causes:

- **Config-location tests** (`test_xdg_config_location.py`, the `lint` CLI tests, `test_write_config_preserves_user_keys.py`)
  set `HOME` on a temp directory and run the CLI as a subprocess. Windows resolves the config
  through `USERPROFILE` / `XDG_CONFIG_HOME`, so the subprocess reads the *real* user config and
  lints the real vault. The tests are correct about intent and wrong about the mechanism.
- **Symlink tests** in `test_trust.py` call `Path.symlink_to`, which needs Developer Mode or
  administrator rights on Windows.

**Worth doing:** have the test helper set `USERPROFILE` and `XDG_CONFIG_HOME` alongside `HOME`,
and mark the symlink tests `@pytest.mark.skipif` on a platform that cannot create them.

**Why it matters more than it looks:** with 119 red tests, nobody reads the output, so a real
regression hides in the noise. That is the same failure mode as the lint report burying 4 real
broken links under 1,385 false ones.

---

## Open decision: what to do about `base_confidence` and `provenance`

Not a task — a choice that needs making before either field is worth anything. Both are written
on every page and read by nothing.

`base_confidence` is derived from the source's host by a table in
`wiki-ingest/references/url-sources.md`, applied by the writing agent. A tested implementation
of that table briefly existed in `obsidian_wiki/urls.py` and was removed: nothing called it, and
writing code for a field that may not survive this decision is the wrong order to do things in.
`provenance` is a block of three floats the agent assigns by impression, with no counting behind
it at all.

The options, and what each costs, are discussed where this was raised. The short version: either
make them load-bearing (rank query results, gate what enters a synthesis hub, compute provenance
from the `^[inferred]` markers actually present in the body), or delete them. A number nobody
checks and nobody uses is worse than no number, because it looks like evidence.
