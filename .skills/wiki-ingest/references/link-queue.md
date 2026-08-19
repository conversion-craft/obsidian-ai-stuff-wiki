# Ingesting a Link Queue

Reference for the `wiki-ingest` skill when the source is a **file of URLs** rather than a
single link. Triggered by "process my queue", "ingest my links", "run the queue",
`/ingest-queue`, or any reference to the queue file by name.

**Resolve `OBSIDIAN_VAULT_PATH` first, via the Config Resolution Protocol in `AGENTS.md`, before
touching a queue file.** The current working directory is not the vault — do not assume it is.
A session can be opened anywhere (including this tool's own fork repo, which has no `.obsidian`
folder and is not a vault). Skipping this step means writing or reading `injestme.txt` in the
wrong place, silently, with no error.

The queue file is set by `OBSIDIAN_LINK_QUEUE` (default: `injestme.txt` at `$OBSIDIAN_VAULT_PATH`,
the resolved vault root — not the CWD). One URL per line. It is the vault owner's inbox: links
get pasted in over days or weeks and processed in batches.

Each URL still goes through `url-sources.md` in full. This file covers only what is different
when there are fifty of them at once.

## Why this needs its own handling

A hand-maintained file of pasted links is messy in specific, predictable ways, and every one of
them silently corrupts a batch ingest if unhandled:

- Two URLs end up concatenated on one line when a paste lands without a newline.
- Bookmarks get copied in by accident — browser internal pages, private share links.
- The same link gets pasted twice, weeks apart.
- Aggregator homepages get saved instead of the specific thing that was interesting on them.
- Already-processed lines stay in the file forever, so every run re-reads the whole history.

Left alone, these turn into pages built from error messages, duplicate pages, and a queue that
gets slower every run.

## Steps Q1-Q3 are one command

Cleaning, classifying and deduplicating a queue each have exactly one correct answer, so do not
work them out by reading the file:

```bash
obsidian-wiki queue-plan --json --pretty
```

It splits concatenated lines, drops non-web schemes, classifies aggregator and private URLs,
deduplicates within the queue, and checks every remaining entry against `.manifest.json` — and
it fetches nothing. Report its counts to the user before fetching anything.

The rest of this section explains what it does and why, so you can check its output and handle
anything it does not cover. Deciding what a fetched page is *about* is not in there; that stays
with you, from Step Q4 onward.

## Step Q1: Read and clean the queue

Read the file. For each line, in order:

**Split concatenated URLs.** A line containing `http` more than once is two or more URLs that
lost their newline. Split before each occurrence of `https://` or `http://` after the first
character. Treat each part as its own entry. Report the split.

**Drop blank lines and comments.** A line starting with `#` is a note to self, not a URL.

**Drop non-web schemes.** `chrome-native://`, `chrome://`, `about:`, `file://`, `edge://` are
browser internals that got bookmarked by accident. They are not fetchable and never will be.
Report them so the owner can confirm, and remove them from the file.

**Normalise for comparison.** Strip `utm_*` and other tracking parameters, strip a trailing
slash, lowercase the host, and treat `youtu.be/<id>` and `youtube.com/watch?v=<id>` as the same
source. Do this only for the duplicate check — ingest the URL as written.

## Step Q2: Classify each entry before fetching

Sort the cleaned list into three buckets. This is cheap and saves fetching things that were
never going to produce a page.

### Ingest

Anything that is a single, fetchable subject: a repo, an article, a video, a docs page, a
marketplace listing for one specific item.

### Skip — not single-subject

Aggregator and directory front pages, and listings that point at "everything by X" rather than
at one thing:

- Site homepages whose content is a leaderboard or trending list
- A user's repository listing sorted by stars
- Trending-range query URLs

These are not wrong to have saved — they are usually a note that something on that page was
interesting. Do not ingest them and do not guess which item was meant. Report them as
`needs-narrowing` and leave them in the queue. The owner can replace the line with the specific
link, or confirm dropping it.

**This is not a fetch failure and must not be recorded as one.** `skills.sh` and
`trendshift.io` both extract cleanly — 872 and 1,263 words respectively. They are perfectly
retrievable and still produce no useful page, because a leaderboard is not a subject. Keeping
the two apart matters: a fetch failure may be worth retrying later, whereas an aggregator front
page will still be an aggregator front page next month.

### Skip — not retrievable

Private or authenticated URLs: personal share links (`gemini.google.com/app/...`), account
report pages, anything behind a login. Report as `not-retrievable` with the reason, and offer
to remove them.

**Report all three buckets before fetching anything**, with counts. Fifty links is a
long-running operation, and the owner should see what is about to happen while it is still
cheap to change.

## Step Q3: Check the queue against the manifest

For every entry in the ingest bucket, check the normalised URL against `source_url` in
`.manifest.json`. Anything already there is done — skip it silently and count it.

This is the check that keeps a growing queue file cheap to re-run. Without it, a queue that has
been processed three times re-fetches everything three times.

## Step Q4: Ingest

Run each remaining URL through `url-sources.md`, Step U1 onward.

**Batch the work.** With more than 10 URLs to fetch, dispatch them as parallel subagents in
groups of 5-8, exactly as `wiki-ingest/SKILL.md` Step 0 describes for large folders. Each
subagent gets an explicit instruction to follow `url-sources.md` and to leave `_meta/topics.md`
alone.

**One writer for the registry.** Subagents must not edit `_meta/topics.md`, `index.md`,
`.manifest.json` or `log.md` — concurrent writes to a shared file lose entries. Each returns
its assigned domain, topic and any new topic it wants added; the parent applies all of them
after the batch completes. Run the Step U8 hub check once at the end, not per page, or a topic
crossing 3 pages mid-batch triggers three separate hub rewrites.

**Order matters for clustering.** Ingest in queue order. Related links tend to be pasted
together, so sibling pages land near each other in time and the hub check fires once with the
full set rather than repeatedly.

## Step Q5: Mark the queue

After a successful ingest, the line is done. Do not delete it — the queue file is also a record
of what was saved and when.

Use the command rather than rewriting the file by hand — it matches results to queue lines
through the same normalisation the plan used, so a video recorded as `youtu.be/<id>` still
matches a queue line written as `youtube.com/watch?v=<id>`:

```bash
obsidian-wiki queue-mark --results results.json
```

where `results.json` is `{"ingested": {"<url>": "<page path>"}, "skipped": {"<url>": "<reason>"}}`.

The format it writes, for reference:

```
# done 2026-08-18 -> references/game-dev/vibeue-unreal-engine-vibe-coding-tool.md
# https://github.com/kevinpbuckley/VibeUE
```

Lines still to do stay uncommented at the top of the file, so opening it shows the remaining
work first.

For entries that were skipped, annotate with the bucket and reason so the next run does not
re-examine them:

```
# needs-narrowing (aggregator front page) https://trendshift.io/
# not-retrievable (authenticated share link) https://gemini.google.com/app/...
```

**Write the file once, at the end.** Rewriting it per URL risks losing lines the owner pasted
in while the batch was running.

## Step Q6: Report

Summarise:

- Ingested: N pages, broken down by domain
- New topics added, with their domains
- Topic hubs created or updated
- Skipped as duplicates: N
- Skipped as needs-narrowing: N, listed
- Skipped as not-retrievable: N, listed with reasons
- Fetch failures: N, listed with reasons and which are worth retrying
- Fetcher mix: how many via `defuddle`, `gh api`, transcript, plain `WebFetch`

The fetcher mix is worth stating every time. A batch that silently fell back to `WebFetch`
throughout produced thinner pages than it should have, and that is invisible in the pages
themselves.

## Quality checklist

- [ ] Concatenated lines split and reported
- [ ] Non-web schemes dropped and reported
- [ ] Aggregator and private URLs classified, not fetched, and left annotated in the queue
- [ ] Every ingest-bucket URL checked against `.manifest.json` before fetching
- [ ] Subagents did not write to `_meta/topics.md`, `index.md`, `.manifest.json` or `log.md`
- [ ] Registry and hub updates applied once by the parent, after the batch
- [ ] Queue file rewritten once, with processed lines annotated rather than deleted
- [ ] Report includes the fetcher mix and every skip reason
