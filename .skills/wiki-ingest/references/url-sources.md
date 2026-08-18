# Ingesting URL Sources

Reference for the `wiki-ingest` skill when the source is a **web URL** rather than a local file.
Triggered by `/ingest-url <url>`, "add this URL", "ingest this link", "save this page", a pasted
URL with "add this", or a line from the link queue (see `link-queue.md`).

Config resolution, the content trust boundary, and the QMD refresh step are the same as
`wiki-ingest/SKILL.md` — follow those; this file only covers the URL-specific mechanics.

## The routing principle

**Fetch first, then decide where it goes.** A page is filed by what it turns out to be about,
read from its actual content — never by what directory your shell happened to be in.

This matters because the common case is ingesting a queue of saved links from the vault root,
where there is no project context by definition. Routing on working directory sends every one
of those to the same fallback folder, and the fallback's only exit is a promotion rule that
scores against project folders that a queue ingest never creates. The result is a directory
that fills up and never drains. Content-based routing has no such dead end: every page gets a
shelf on the way in.

Destination, in precedence order:

| Situation | Goes to |
|---|---|
| Ingesting from inside a directory that maps to an **existing** `projects/<name>/` | `projects/<name>/references/` |
| Anything else (the normal case) | `references/<domain>/` per `_meta/topics.md` |
| Content fetched but fits no domain | `references/unsorted/` |
| Fetch failed — no content to judge | `references/unsorted/` with `stub: true` |

`misc/` is not a destination for URL sources. It remains in the vault for older pages and for
the project-affinity machinery, but nothing new lands there.

## Step U1: Preflight — choose the fetcher

Pick the extraction path from the URL **before** fetching. Getting this wrong is not a
degraded result, it is the wrong content entirely.

### YouTube URLs

If the host is `youtube.com`, `www.youtube.com`, `youtu.be`, or `m.youtube.com`:

**Do not use `WebFetch`.** For YouTube it returns the page shell — title, nav, footer, related
links — and none of the spoken content. A page written from that is a title with padding
around it, and it is not obvious from the output that anything is missing.

Use the `baoyu-youtube-transcript` skill to retrieve the real transcript. If that skill is not
available in the environment, fall back to `yt-dlp` with auto-subtitles:

```bash
yt-dlp --skip-download --write-auto-subs --sub-format vtt --sub-langs "en.*" <url>
```

If neither works, create a stub per Step U2 and say plainly that the transcript could not be
retrieved — do not write a page from the metadata and present it as covering the video.

**Transcript files are working artifacts, not wiki pages.** Write them under
`$OBSIDIAN_VAULT_PATH/_raw/transcripts/` (create it if needed), never to the vault root. They
are not indexed and are not linked from `index.md`. The wiki page cites the video URL as its
source, not the transcript file.

Set `source_type: video` in the page frontmatter.

### Everything else

Locate the `defuddle` CLI. It is often installed but not on `PATH` — a global npm install puts
the shim in npm's prefix directory, and a `PATH` edit does not reach shells that were already
running. Check the prefix directly before concluding it is missing:

```bash
command -v defuddle || ls "$(npm config get prefix 2>/dev/null)/defuddle.cmd" 2>/dev/null \
  || ls "$(npm config get prefix 2>/dev/null)/bin/defuddle" 2>/dev/null
```

If only the prefix path exists, call it by absolute path for the rest of the run.

**The command is `defuddle parse <url>`, not `defuddle <url>`.** Bare `defuddle <url>` exits 1
with `error: unknown command`, which reads like "not installed" and sends you to `WebFetch` —
so the extraction saving silently never happens even on a machine where the tool works.

```bash
defuddle parse "<url>" --md -f
```

- `--md` converts to markdown.
- `-f` prepends YAML frontmatter with title, author and source. Use that title for Step U6's
  slug rather than re-deriving it from the body.
- `-u "<browser user-agent>"` is a documented retry for hosts that return 403.

This strips ads, navbars, cookie banners and related-content sidebars, cutting token use
roughly 40-60% on a typical article.

**Judge the output, not the exit code.** Check these three things in order, every time. Each
one catches a failure the others miss:

| Check | Signal | Verdict |
|---|---|---|
| 1. Crash dump | Body contains `Defuddle Error`, `at compile`, or `node_modules` stack frames | **Failed**, whatever the exit code |
| 2. Exit status | Non-zero, body is `Error: No content could be extracted` | Failed |
| 3. Word count | `word_count` in the `-f` frontmatter is under ~50 | Failed — too thin to distil |

Check 1 is not optional and cannot be replaced by a length threshold. Every `trendshift.io`
page makes `defuddle` throw a CSS-parser error, and it prints the stack trace **to stdout and
exits 0** — 14,000 to 20,000 characters reporting `word_count` between 417 and 1,263. A page
built from that would be a wiki entry about a JavaScript exception. Any size-based check passes
it; only looking at the content catches it.

Check 3 uses `defuddle`'s own `word_count`, which is why `-f` is worth passing even when you do
not need the title. `jetbrains.com/context/` exits 0 and reports `word_count: 8` — two
navigation links. By contrast a thin but real marketplace listing reports 68 to 138 words and
is perfectly usable, so the floor belongs around 50, not higher.

On any of the three, continue to the retry ladder in Step U2. If `defuddle` is unavailable at
all, go straight to `WebFetch`.

Report which fetcher you used in your summary to the user. A silent fallback to `WebFetch`
across a whole batch is invisible otherwise, and the difference in what gets extracted is
large enough to matter.

For `github.com` URLs, prefer the API over fetching rendered HTML — it gives description,
topics, stars and language as structured data:

```bash
gh api repos/OWNER/REPO --jq ".description, .topics, .stargazers_count, .language"
```

Set `source_type` to `repo`, `article`, `video`, `docs`, `listing` or `tool` as appropriate.

## Step U2: Fetch

Retrieve the content by the path chosen in Step U1.

### Retry with a different fetcher before giving up

**A failure from one fetcher is not evidence the page is unfetchable.** Neither fetcher
dominates the other, and the failures do not overlap:

| Host | `WebFetch` | `defuddle parse` |
|---|---|---|
| `openlm.ai/chatbot-arena/` | HTTP 403 on repeated attempts | 46,000 characters, clean |
| `trendshift.io/repositories/*` | full content, correctly parsed | CSS-parser crash, exit 0 |

Each recovers what the other cannot. Writing a stub off the first failure throws away readable
pages, and records a reason that is simply wrong — which then stops anyone retrying.

Work down this ladder, stopping at the first result that passes all three checks in Step U1:

1. The fetcher chosen in Step U1.
2. The other general fetcher — `defuddle parse` if you started with `WebFetch`, or `WebFetch`
   if `defuddle` failed, crashed, or is missing.
3. `defuddle parse "<url>" --md -u "<browser user-agent>"` — the documented path for 403s.
4. For a GitHub URL, `gh api repos/OWNER/REPO` and `gh api repos/OWNER/REPO/readme` instead of
   the rendered page. Prefer this from the start on GitHub: the API gives description, topics,
   stars and language as structured data, and the README carries what the metadata misses. The
   two disagree often enough to matter — one repo's API description still called it a "vibe
   coding tool" while its README documented a rewrite onto the engine's own protocol.

Record every fetcher you tried, not just the one that worked.

### When everything fails

Only these are genuinely unfetchable, and only after the ladder above:

| Failure | What it looks like | Reason to record |
|---|---|---|
| No extractable content | Every fetcher returns an error or under ~200 chars | `no extractable content (tried: <list>)` |
| Login wall | Body is a signup or sign-in prompt | `authentication required` |
| Private share link | Parse errors, header overflow, empty body | `authenticated share link` |
| Not a web URL | `chrome-native://`, `file://`, malformed | `not a fetchable URL scheme` |

Create a **stub** at `references/unsorted/<slug>.md` with the title inferred from the URL, the
URL itself, `stub: true`, and a body line:

> [Stub] Page could not be fetched — <specific reason from the table>. Enrich manually.

Record the reason **and which fetchers were tried**. "Could not be fetched" collapses several
different follow-up actions into one dead end: a login wall never becomes retrievable, but a
page that only defeated `WebFetch` may work on the next run through a different path. Then skip
to Step U9.

Note that a page fetching successfully and still being useless — an aggregator front page, a
trending list — is a different thing entirely. `skills.sh` and `trendshift.io` both extract
tens of thousands of characters cleanly; they are just not about one subject. That is
`needs-narrowing` in `link-queue.md`, not a fetch failure.

Do not guess a page's subject from its URL slug in order to file it. An unfetched page has no
known subject; `unsorted` is the honest answer.

## Step U3: Check for duplicates

Before creating anything, check whether this URL was already ingested:

- Grep `.manifest.json` for the URL in any `source_url` field.
- Grep the vault for the URL string (catches pages whose manifest entry was lost).
Normalise before comparing. The same thing gets saved under several URLs, and each of these
forms turned up in one real queue:

| Form | Normalise to |
|---|---|
| `?utm_*` and other tracking parameters | strip them |
| trailing slash | strip it |
| `youtu.be/<id>` and `youtube.com/watch?v=<id>` | the same video id |
| `github.com/o/r/tree/main`, `/tree/<branch>`, `/blob/...` | `github.com/o/r` |

A GitHub branch suffix is the easiest to miss, because `/tree/main` looks like a path rather
than a decoration. Left alone it files one repo twice.

**Also check for subject duplicates, not just URL duplicates.** Two different URLs can be the
same thing - a plugin's GitHub repo and its marketplace listing, a tool's repo and its docs
site. When one of them has readable content and the other does not, do not write a stub for the
empty one: fold it into the page that has content, note the second URL there, and record the
duplicate in the manifest with a `stub_reason` saying which page covers it.

If found: report which page covers it and offer to re-ingest for fresh content. Do not create
a second page.

## Step U4: Extract knowledge

From the fetched content, identify:

- **Title** — the page's actual title
- **Subject** — in one sentence, what is this *about*? This drives Step U5, so write it before
  you look at the registry, not after. Deciding the subject while staring at the list of
  existing topics biases toward whatever is already there.
- **Key claims** — the 3-7 most important assertions or findings
- **Entities** — people, tools, libraries, organizations
- **Related topics** — what fields or ideas this connects to
- **Open questions** — what the source raises but does not answer

Track provenance per claim:

- *Extracted* — the page explicitly states this (no marker needed)
- *Inferred* — you are generalizing or connecting to outside context → `^[inferred]`
- *Ambiguous* — the page is vague or contradicts itself → `^[ambiguous]`

## Step U5: Route — assign a domain and topic

Read `$OBSIDIAN_VAULT_PATH/_meta/topics.md`. If it does not exist, stop and tell the user to
run `wiki-setup` Step 3b — do not invent a filing structure on the fly, and do not fall back to
dumping the page somewhere. A missing registry is a setup problem, and papering over it is how
a vault ends up with one invented tag per page.

### Matching

Compare the subject from Step U4 against each topic's `Scope` and `Aliases`.

1. **Clear match** — use that topic. Its domain gives the target folder.
2. **Matches an alias** — use the canonical topic from the `Topic` column, not the alias.
3. **Matches two topics** — pick the one whose `Scope` covers the *point* of the source, not a
   technology it happens to mention. A tutorial about running Claude Code inside Unreal is
   `unreal-ai-tooling`, because someone looking for it is making a game.
4. **No match, but the domain is obvious** — add a new topic. See below.
5. **No domain fits either** — file under `references/unsorted/` with `domain: unsorted` and
   leave `topic:` empty. Say so in your summary. Do **not** invent a new domain; adding a shelf
   is the vault owner's decision, and a shelf nobody browses is worse than an honest `unsorted`.

### Adding a topic

New topics are normal and expected — the registry is designed to grow. Collections accumulate
subjects their owner never planned for, and a filing system that rejects them is one people
stop using.

To add one:

1. Choose a slug: lowercase, hyphenated, and specific enough to still make sense with twenty
   pages under it. `paid-ads` — not `ads`, not `meta-ads-2026`.
2. Check it is not an existing topic under another name. Scan every `Aliases` column in the
   file, not just the target domain's.
3. Append a row to that domain's table: `Topic`, a one-line `Scope`, any obvious `Aliases`,
   and `Pages` set to 1.
4. Tell the user: `New topic added: <topic> under <domain>.`

Do not ask permission first. Interrupting a batch of twenty links to confirm each new topic
defeats the point; `wiki-lint` reports near-duplicate topics afterwards, when there is enough
material to judge whether two of them are really the same thing.

### Project override

Only when the working directory genuinely maps to a project:

1. Run `git remote get-url origin` from the current directory. Strip host, org and the `.git`
   suffix to get a repo name.
2. If there is no git remote, check `package.json` (`name`), `pyproject.toml`
   (`[project] name`), `Cargo.toml` (`[package] name`), `go.mod` (last path segment), in order.
3. Normalise: lowercase, spaces and underscores to `-`, strip leading dots.

If that name matches an **existing** `projects/<name>/` directory, use project mode: the target
is `projects/<name>/references/<slug>.md`. Still assign `domain:` and `topic:` — they are useful
inside a project too.

If the name does not match an existing project folder, **create the project** only when the
name came from a git remote or a package manifest (steps 1-2). Those are real project markers.
A bare directory name is not — ingesting a link from `~/Downloads` should not create a project
called `downloads`. Fall through to domain routing instead.

If the current directory is the wiki repo itself or the vault, there is no project context.

**New project skeleton**, when one is warranted:

```
projects/<project-name>/
├── <project-name>.md          ← overview stub
├── concepts/
├── references/
└── skills/
```

Overview stub frontmatter:

```yaml
---
title: "<Project Name>"
category: project
tags: []
sources: []
created: "<ISO-8601 timestamp>"
updated: "<ISO-8601 timestamp>"
summary: "Project wiki for <project-name>. Created automatically via URL ingest."
---
```

Report: `Created new project <project-name> in the vault.`

## Step U6: Generate the slug and target path

The filename is what you will scan in the file explorer months from now, so derive it from the
**title**, not the URL. A URL-derived name like `web-youtube-com-watch-v-ntmwqnpib2s` is unique
but tells you nothing, which makes the folder unbrowsable exactly when the collection gets big
enough to need browsing.

1. Start from the page title from Step U4. If `defuddle -f` was used, its frontmatter `title`
   is already the cleaned page title — use that rather than re-deriving one from the body.
2. **If the title is generic, qualify it before going further.** A title of one or two words
   that restates a topic or domain name — "Agent Skills", "Context", "Skills" — produces a
   filename that says nothing and collides with the next one like it. Take the subtitle or
   tagline instead: "Agent Skills" plus "Production-grade engineering skills for AI coding
   agents" becomes `production-grade-engineering-skills-for-agents`. Falling through to the
   collision rule in step 8 does not help here, because `agent-skills-2` is no more meaningful
   than `agent-skills`.
3. Lowercase; replace spaces and `/` with `-`; drop anything that is not a letter, digit or `-`.
4. Collapse repeated `-`; trim leading and trailing `-`.
5. Drop leading filler words: `the`, `a`, `an`, `how-to`, `how-i`.
6. Cap at 60 characters, cutting at a word boundary.
7. If the result is empty or under 3 characters, fall back to hostname + first path segment.
8. If a file of that name already exists in the target folder and is a *different* source,
   append `-2`, `-3`, and so on.

Examples:

- "Learn 97% of Meta Ads in Under 19 minutes" → `learn-97-of-meta-ads-in-under-19-minutes`
- `github.com/kevinpbuckley/VibeUE` → `vibeue-unreal-engine-vibe-coding-tool`
- "Attention Is All You Need" → `attention-is-all-you-need`

Target path:

| Mode | Path |
|---|---|
| Domain (normal) | `references/<domain>/<slug>.md` |
| Project | `projects/<project-name>/references/<slug>.md` |
| Unsorted / stub | `references/unsorted/<slug>.md` |

## Step U7: Write the page

```yaml
---
title: "<page title>"
category: references
domain: "<domain>"
topic: "<topic slug, or empty when unsorted>"
project: "<project-name>"        # project mode only; omit otherwise
source_type: "<repo|article|video|docs|listing|tool>"
tags: [<up to 4 tags from _meta/taxonomy.md>]
sources:
  - "<URL>"
source_url: "<URL>"
created: "<ISO-8601 timestamp>"
updated: "<ISO-8601 timestamp>"
summary: "<1-2 sentences on what this is, under 200 chars>"
stub: false
provenance:
  extracted: 0.X
  inferred: 0.X
  ambiguous: 0.X
base_confidence: <computed — see below>
lifecycle: draft
lifecycle_changed: "<ISO date today>"
---
```

**Tags** come from `_meta/taxonomy.md` and describe *kind* and *stance* — `tool`, `tutorial`,
`case-study`, `actionable`, `evaluate`. Subject belongs in `topic:`. Never encode format in a
tag; that is `source_type:`.

**Computing `base_confidence`.** Classify the URL by host:

| Bucket | Hosts | Score |
|---|---|---|
| `paper` | `arxiv.org`, `doi.org`, conference sites | 1.0 |
| `official` | `*.gov`, official vendor docs (`docs.python.org`, `developer.mozilla.org`) | 0.9 |
| `documentation` | well-maintained third-party docs (`docs.docker.com`) | 0.85 |
| `repository` | `github.com` READMEs | 0.75 |
| `blog` | personal blogs, Medium, Substack, dev.to | 0.55 |
| `video` | YouTube and similar — one person's account, unreviewed | 0.5 |
| `listing` | marketplace and directory pages (`skills.sh`, plugin marketplaces) | 0.45 |
| `forum` | Stack Overflow, Hacker News, Reddit | 0.4 |
| `unknown` | anything else | 0.4 |

With 1 distinct source: `base_confidence = round(0.17 + 0.5 × quality_score, 2)`.

So `paper` → 0.67, `official` → 0.62, `documentation` → 0.60, `repository` → 0.55, `blog` →
0.45, `video` → 0.42, `listing` → 0.40, `forum`/`unknown` → 0.37.

Body sections:

- `## Overview` — 2-4 sentences on what this covers
- `## Key Points` — the main claims, with provenance markers
- `## Concepts` — `[[concepts/...]]` wikilinks; create minimal stubs for important missing ones
- `## Entities` — `[[entities/...]]` wikilinks for people, tools, orgs
- `## Open Questions` — omit the section if there are none
- `## Related` — wikilinks to connected pages. Always include the topic hub if one exists
  (`[[synthesis/<topic>]]`), and in project mode a link back to
  `[[projects/<project-name>/<project-name>]]`

Apply `visibility/internal` or `visibility/pii` if warranted. When in doubt, omit.

**Minimum wikilinks: 2.** Prefer real links over manufactured ones. Search `index.md` first;
then link the topic hub and any sibling page under the same `topic:`, which will usually get
you there on its own. Create a concept or entity stub only when the concept genuinely deserves
its own page — a stub created purely to satisfy a link count is a page nobody chose to make,
and enough of them turn the vault into a graph of things no one cared about.

## Step U8: Update the registry and check the cluster

1. **Recount the registry and check hub thresholds** with one command, rather than counting by
   eye:

   ```bash
   obsidian-wiki topics --recount
   ```

   It rewrites the `Pages` counts in `_meta/topics.md` to match what the vault actually holds,
   then reports which topics have reached the hub threshold with no hub, and which existing hubs
   no longer list every page under their topic. Drop `--recount` to report without writing.

   In a batch, run it **once at the end**, not per page — a topic crossing 3 pages mid-batch
   would otherwise trigger a hub rewrite on every subsequent page.

2. **At 3 or more, the topic gets a hub page** at `synthesis/<topic>.md` — created if missing,
   updated if it exists. This is the promotion path that does not require a project to exist.

   ```yaml
   ---
   title: "<Topic Name>"
   category: synthesis
   domain: "<domain>"
   topic: "<topic>"
   tags: []
   sources:
     - "<source_url of each member page>"
   created: "<ISO-8601 timestamp>"
   updated: "<ISO-8601 timestamp>"
   summary: "Hub for the <N> pages collected under <topic>."
   base_confidence: <mean of the member pages' base_confidence, rounded to 2dp>
   lifecycle: draft
   lifecycle_changed: "<ISO date today>"
   ---
   ```

   A hub needs `sources:` and `base_confidence` like any other page — it makes claims, and
   those claims inherit their reliability from the pages underneath. Carry every member page's
   `source_url` into `sources:`, and refresh both fields whenever a member is added.

   Body:

   - `## What this covers` — 2-3 sentences on what the topic means in this vault
   - `## Pages` — every page with this `topic:`, one line each with its one-line summary
   - `## What they agree on` — claims that recur across sources. This is the part worth
     reading later; a hub that only lists links is a folder with extra steps.
   - `## Where they conflict` — note disagreements rather than silently picking a side
   - `## Gaps` — what nothing here answers

   When updating an existing hub, add the new page to `## Pages` and revisit the three
   analysis sections — a new source is exactly when agreement and conflict change.

3. **Add the hub link** to the new page's `## Related` section, and link the hub from
   `index.md` under `## Synthesis`.

## Step U9: Update manifest and special files

**`.manifest.json`**:

```json
{
  "ingested_at": "TIMESTAMP",
  "source_url": "https://...",
  "source_type": "url",
  "fetcher": "defuddle|webfetch|gh-api|youtube-transcript",
  "stub": false,
  "stub_reason": null,
  "domain": "<domain>",
  "topic": "<topic>",
  "project": "<project-name or null>",
  "pages_created": ["references/<domain>/<slug>.md"],
  "pages_updated": ["synthesis/<topic>.md"]
}
```

Update `stats.total_sources_ingested` and `stats.total_pages`.

Recording `fetcher` is what makes a silent degradation findable later: if a batch of YouTube
links all show `webfetch`, those pages were written from page shells and need re-ingesting.
`stub_reason` carries the specific failure from Step U2 so a retry pass can skip the login
walls and try the 403s again.

**`index.md`** — add the page under `## References > ### <domain>`. Project mode: under
`## Projects > <project-name>`.

**`log.md`** — append:

```
- [TIMESTAMP] INGEST_URL url="<url>" page="references/<domain>/<slug>.md" domain="<domain>" topic="<topic>" fetcher="<fetcher>" mode=domain
```

Project mode uses `mode=project` and adds `project="<name>"`.

**`hot.md`** — update **Recent Activity** with the last 3 operations. Update **Key Takeaways**
if the page introduced something worth flagging.

## Quality checklist

- [ ] Fetcher chosen by URL type before fetching — YouTube never went through `WebFetch`
- [ ] Fetcher actually used is recorded in the manifest and reported to the user
- [ ] Subject written from content, before consulting the registry
- [ ] `domain:` and `topic:` set from `_meta/topics.md`; new topics appended and reported
- [ ] Filename derived from the title and readable on its own
- [ ] Tags from `_meta/taxonomy.md`, max 4, no format tags
- [ ] At least 2 wikilinks, preferring real ones over stubs made to hit the count
- [ ] `summary:` present and under 200 chars
- [ ] Provenance markers applied; `provenance:` block present
- [ ] Topic page count updated; hub created or refreshed at 3+ pages
- [ ] `.manifest.json`, `index.md` and `log.md` updated
- [ ] Failed fetches recorded with a specific reason, not filed by URL guesswork
- [ ] QMD refresh per the main SKILL.md (skip if `QMD_WIKI_COLLECTION` unset)
