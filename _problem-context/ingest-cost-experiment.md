---
title: Ingest Cost Experiment
category: reference
tags: [problem-context]
created: 2026-08-19
updated: 2026-08-19
---

# Ingest Cost Experiment

A brief for a **fresh session**. It assumes no knowledge of the conversation that produced it.

The question: ingesting a batch of links has been feeling slow, and it is not clear whether
that is the framework, the depth of the pages being written, or the length of the session
doing the work. This run separates them.

## What was measured on 2026-08-19, and how

One session ingested 15 sources in two batches (9 repos and sites, then 6 YouTube videos),
inline — no subagents. Numbers came from two places: file modification times in the vault, and
the session's own token accounting.

**Wall clock**, reconstructed from `mtime` on the written pages and the fetched transcripts:

| Phase (6-video batch) | Time | Share |
|---|---|---|
| Fetch 6 transcripts, 3 parallel calls | 43 sec | ~7% |
| Read 151 KB / ~38k tokens of transcript | ~2 min | ~18% |
| Write 9 pages, ~32 KB out | 3 min 18 sec | ~30% |
| Bookkeeping: index, log, manifest, hot, topics, hub, queue-mark, lint | ~4 min | ~40% |

Per-page write cost was 20-35 seconds and did **not** grow across batches.

**Tokens**, for the whole session:

| | |
|---|---|
| Effective total | 8.1M |
| Turns | 240 |
| Context re-read per turn | 208k |
| Re-reading the conversation | 4.5M (55%) |
| New material arriving | 2.0M (25%) |
| Text generated | 1.15M (14%) |
| Standing instructions | 0.5M (6%) |

The two views disagree about what is expensive, and both are right. Generating text dominates
**minutes**. Carrying the conversation forward dominates **tokens**.

## The three hypotheses

1. **Session length.** A 240-turn session re-reads everything already in it on every turn. The
   151 KB of transcripts read at turn ~180 was re-read on every turn after that. Ingesting in a
   fresh session should cut the 55% bar directly, with no change to the ingest process.
2. **Context isolation.** A subagent reads a 25 KB transcript in its own context and returns a
   4 KB page. The parent never carries the other 21 KB. This compounds with hypothesis 1.
3. **Hub cost.** Roughly a third of everything generated (31 KB against 60 KB of source pages)
   was hubs and synthesis pages, not source pages. Upstream's equivalent step —
   `Step U5b: Affinity scoring` in the pre-fork `url-sources.md` — only writes a frontmatter
   block and prints a suggestion. The fork writes an analytical document, and rewrites it every
   time a topic gains a page. `synthesis/agent-harness.md` was written at 3 pages, refreshed at
   4, refreshed again at 6 — three generations in one session.

## Preconditions — check before starting

- [ ] **This is a brand-new session.** The whole point is the fresh baseline. If you have been
      talking for a while, stop and start again.
- [ ] **Nothing is filtering shell output.** Check `~/.claude/settings.json` for a `PreToolUse`
      hook on `Bash`. Token-reduction proxies exist that intercept `cat`, `grep`, `rg`, `find`,
      `curl` and `gh` and truncate them, and every source in an ingest arrives through exactly
      those commands. A truncated transcript reads exactly like a complete one, so pages get
      written from partial sources with nothing in the output showing the gap — and the run
      looks cheaper for the wrong reason. This is the same failure `url-sources.md` warns about
      for YouTube through `WebFetch`: not obvious from the output that anything is missing.

      **Checked on 2026-08-19, on this machine:** the hook is configured and it does not fire.
      `~/.claude/settings.json` has a `PreToolUse` hook on `Bash` running `rtk hook claude`,
      and `rtk` is not installed — every Bash call fails it with `command not found` and
      proceeds unfiltered. So output is complete, and the failed spawn costs milliseconds. Two
      consequences for this run: nothing needs disabling before starting, and if the config
      changes later, this precondition has to be re-checked rather than assumed. A ~1 KB
      `~/.claude/RTK.md` describing the absent tool is still loaded into every session; it is
      part of the 6% standing-instructions bar and worth deleting on its own merits, but it is
      not a variable in this experiment.
- [ ] **Read sources with the Read tool, not `cat`.** Claude Code's built-in `Read`, `Grep` and
      `Glob` bypass `Bash` hooks entirely, which makes the run robust whatever else is
      configured. Note that a standing "prefer Bash over the dedicated tools" instruction may be
      active; for source files in this run, it does not apply.
- [ ] `injestme.txt` has links waiting. Run `python -m obsidian_wiki queue-plan --json --pretty`
      **from the repo directory** to confirm. Running it from the vault picks up a stale
      installed copy with no `queue-plan` subcommand.

## The run

Take the **first 6 links** from the queue plan's `to_ingest`. Not more — the comparison is
against a 6-source batch.

1. Group the 6 by likely topic. **You will need to fetch the titles first** — as of
   2026-08-19 the queue is 38 bare `youtu.be/<id>` links with no titles and no comments, so
   there is nothing in the file to group on. Titles come back in about 3.5 seconds each,
   without touching the transcript:

   ```bash
   yt-dlp --skip-download --no-warnings --print "%(title)s" "<url>"
   ```

   Run the six together. On this machine `yt-dlp` is not on `PATH`; it lives at
   `~/AppData/Local/AIMH/media-tools/yt-dlp`.

   Then read `_meta/topics.md` in the vault for the current registry and group against it. A
   guess is fine; it is a dispatch hint, not a decision. Titles are enough to be roughly right
   and cheap enough that being wrong costs nothing.
2. Dispatch one subagent per topic group. Each one gets: the URLs, the instruction to follow
   `.skills/wiki-ingest/references/url-sources.md` **in this checkout** from Step U1, and the
   instruction to write the pages for its group **and** that group's hub if the topic reaches 3
   pages. Tell it to read sources with the Read tool.
3. Each subagent returns: the page paths it wrote, its assigned domain and topic, any topic it
   wants added to the registry, and any case where the content did not match the topic hint.
4. The parent does registry, `index.md`, `log.md`, `.manifest.json`, `hot.md` and `queue-mark`
   once, after all subagents finish. **The parent must not read the sources.** If it does, the
   experiment measures nothing.

Aim for pages around **1,500-2,000 bytes**. The 2026-08-19 run produced a 4,026-byte median
against a 1,583-byte median from earlier sessions, and nothing in the skill specifies a length.
Holding depth near the older baseline keeps this run comparable to both.

## What to record, in `_problem-context/`

Append the results to this file under a `## Results` heading.

- Total effective tokens and turn count for the session (ask for a usage breakdown at the end).
- Wall clock from first fetch to last bookkeeping write. `find` with `-printf '%TH:%TM:%TS %p'`
  over the vault gives this for free afterwards.
- Number of pages written, and their median size in bytes.
- How many of those were source pages against hubs and synthesis pages.
- Whether any subagent overrode its topic hint, and whether that was right.

## What this run is not for

Do not optimise anything. Do not edit the skill files. Do not extend the batch past 6 because
it is going well. A previous session was asked for optimisations and produced a list of
inventions for problems that were never diagnosed; this brief exists to get numbers first.

If something looks obviously wrong mid-run, record it here rather than fixing it.

## Comparison baseline

| | 2026-08-19 inline run |
|---|---|
| Sources | 6 videos |
| Session total | 8.1M effective tokens, 240 turns |
| Median page | 4,026 bytes |
| Pages | 9 (6 source, 1 concept, 2 entity) plus 1 hub, 1 hub refreshed |
| Wall clock | ~10 min for the batch |

A fresh session doing the same 6 sources through subagents should move the 4.5M re-read figure
most. If it does not, hypothesis 1 and 2 are wrong and the cost is in the ingest process itself
— which would point at the hub step, and make hypothesis 3 the thing to test next.

## Results — 2026-08-19, subagent run

Six videos, four subagents, fresh session, parent read no sources. All preconditions held.

**One precondition changed since the brief was written.** `~/.claude/settings.json` now has
`"PreToolUse": []` — an empty array, not a configured `rtk hook claude` entry. So there is no
hook to fail; nothing intercepts `cat`, `grep` or `curl` at all. The brief's note about `rtk`
being absent is now stale in the details but right in the conclusion: output was complete.
Subagents were told to read sources with the Read tool regardless.

### Tokens

Effective tokens, weighting cache reads at 0.1x, cache writes at 2x and output at 5x.

| | Inline run | This run |
|---|---|---|
| Sources | 6 videos | 6 videos |
| Effective total | 8.1M | **2.24M** |
| Parent turns | 240 | **37** |
| Context re-read per turn | 208k | **80k** |
| Re-reading the conversation | 4.5M (55%) | **215k (9.6% of total)** |

Split by where the work happened:

| | Effective | Share |
|---|---|---|
| Four subagents | 1.63M | 72.7% |
| Parent session | 612k | 27.3% |

Within the parent's 612k: standing instructions 81k (13.3%), re-reading the conversation 215k
(35.1%), new material arriving 179k (29.3%), text generated 137k (22.4%).

Per subagent: 311k, 374k, 420k, 526k. The largest was the two-video group that also refreshed
the biggest hub.

### Wall clock

Start 10:00:36, last page written 10:07:51, bookkeeping finished 10:11:38.

| Phase | Time |
|---|---|
| Fetch 6 titles, in parallel | 4 sec |
| Subagents: fetch, read, write (4 in parallel) | 7 min 11 sec |
| Parent bookkeeping | 3 min 47 sec |
| **Total** | **11 min 2 sec** |

Subagent durations were 4:08, 4:48, 5:04 and 6:27. The batch takes as long as its slowest
member, so the wall clock is set by the two-video group, not the total work.

### Pages

12 new pages, plus 2 hubs refreshed in place.

| Kind | Count | Median bytes |
|---|---|---|
| Source pages | 6 | 2,210 |
| Concepts | 3 | 1,891 |
| Entities | 2 | — (1,140 and 2,088) |
| Hub, new | 1 | 2,654 |
| Hubs refreshed | 2 | 2,917 and 5,648 |

Median across all 11 non-hub new pages: 2,088 bytes. Against the 4,026-byte median of the
inline run, and the 1,583-byte median of earlier sessions.

**The 1,500–2,000 byte target was not reached, and all four subagents independently said why.**
Frontmatter alone runs 575–740 bytes depending on title length and whether a `provenance:`
block is present. That leaves 800–1,400 bytes for the six required body sections. Every agent
made two trimming passes and stopped, reporting that further cuts meant dropping real claims.
This is a property of the page template, not of the agents' verbosity.

### Hub cost

Bytes generated, counting a hub rewrite in full:

| | Bytes | Share |
|---|---|---|
| Source pages | 13,470 | 40.1% |
| Concepts and entities | 8,922 | 26.5% |
| Hubs (1 new, 2 rewritten) | 11,219 | **33.4%** |

Almost exactly the one-third the brief measured in the inline run. Hypothesis 3 is unaffected
by moving to subagents, which is what you would expect — the hub step costs the same wherever
it runs.

### Topic-hint overrides

One of four. The `codebase-intelligence` hint on "Your codebase is NOT ready for AI" was
overridden to `craft` / `dev-methodology`. The subagent's reasoning: the registry scopes
`codebase-intelligence` to "code graphs and indexes" and all three existing pages there are
tools, whereas the video argues you restructure the repo instead of indexing it. It applied the
registry's own tie-break rule — file by what you would browse when you have the problem. That
reads as correct, and the resulting page is now the counterpoint to the whole
`codebase-intelligence` cluster, which is recorded as a flagged contradiction in `hot.md`.

The other three matched. One partial: the LLM-tokens video was filed under `agent-engineering`
without overriding, and the subagent flagged that a new `llm-fundamentals` topic would fit it
better. Not acted on — moving that page would drop `agent-engineering` back to 2 pages and
unmake the hub written in the same run. Recorded as a decision for later.

### Observed during the run, not fixed

1. **Shared entity pages are a write-contention point.** Three subagents wrote
   `entities/matt-pocock.md`; four of the six videos are his. Two edits failed with "file has
   changed since last read" before landing. No duplicate was created and the merge is coherent,
   but the page's `summary` still reads as if it were built from two videos, and its `topic:` is
   `agent-engineering` when it now spans `agent-skills` and `dev-methodology` too. Nothing in
   the skill assigns an owner for a shared entity page in a parallel batch.
2. **Transcript output path is inconsistent.** Five transcripts landed at
   `_raw/transcripts/<channel>/<slug>/`; one landed at
   `_raw/transcripts/youtube-transcript/<channel>/<slug>/` because the fetch skill's
   `--output-dir` defaults to a `youtube-transcript` folder and that subagent did not override it.
3. **The direct transcript path is failing.** All six videos returned empty snippets from
   InnerTube and fell back to `yt-dlp`. The fallback worked every time. Worth knowing before the
   fallback is ever removed.
4. **ASR quality.** One transcript renders "Claude" as "Cloud" and "Anthropic" as "on topic"
   throughout. The agent read past it, but the cached file has the errors baked in.

### What this says about the three hypotheses

**Hypothesis 1 and 2 are confirmed, together.** Total effective cost fell from 8.1M to 2.24M
for identical work — about a quarter. The re-read bar, which was 4.5M and 55% of the inline
run, is 215k here. Both changes were applied at once, so this run cannot separate "fresh
session" from "subagents"; it only shows the pair works.

**Hypothesis 3 is untouched and still standing.** Hubs were 33.4% of everything generated,
against roughly a third inline. Isolation moved where that cost is paid, not how much it is.
Three hub documents were written for six sources, one of them 5,648 bytes. That is the largest
remaining number, which is not the same as it being a problem.

**Whether hubs are worth their cost is an open question. Do not treat it as settled.** After
this run the vault owner read one hub — `synthesis/agent-skills.md`, the largest at 5,648
bytes — and judged it useful and worth keeping. That is one sample out of fifteen. It is enough
to say the hub step is not obviously waste. It is not enough to say every hub earns its cost,
and it says nothing about the rewrite-on-every-addition behaviour, which is where the repeated
spend actually comes from.

Also worth knowing before anyone acts on this: the hub step was not designed as an analysis
feature. Commit `d8673de` added it while fixing a routing bug that stranded every page in
`misc/`. Its whole stated rationale is "Topics reaching 3 pages get a hub in `synthesis/` — a
promotion path that does not require any project to exist." That is a filing decision. The
analytical document, and the full rewrite each time a topic gains a page, arrived later and no
commit argues for them. The same commit records that it was verified on an 18-page vault; the
vault now holds 120 pages, and 13 topics sit at or over the 3-page threshold.

**A new finding the brief did not anticipate:** the page-size target cannot be met by trying
harder. Frontmatter is 30–45% of the 2,000-byte budget. Any future attempt to hold pages near
1,500 bytes has to shrink the template, not instruct the writer.
