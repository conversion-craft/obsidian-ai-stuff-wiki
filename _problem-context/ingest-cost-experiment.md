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
