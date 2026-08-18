---
title: Problem Statement
category: reference
tags: [problem-context]
created: 2026-08-18
updated: 2026-08-18
---

# Problem Statement

This repository (`obsidian-ai-stuff-wiki`, a fork of `Ar9av/obsidian-wiki` — `upstream` remote
still points at the original) is a skill-based framework for ingesting arbitrary sources (URLs,
documents, session history) into an Obsidian vault. The vault owner drops URLs into a running
queue file, `injestme.txt`, at the vault root (`C:\Users\Zac\_AIStuff\StuffVault\injestme.txt`),
and periodically runs the `wiki-ingest` skill to process them into vault pages.

Two documents sit next to this one:

- **`content-survey.md`** — a factual survey of what the ~50 not-yet-ingested links in that
  queue actually are, fetched directly (via `gh api` for GitHub repos, `WebFetch` for other
  pages, and a real transcript fetch for YouTube videos), not inferred from URL slugs.
- **`observed-routing.md`** — a factual record of how this tool actually organized the 14
  sources already ingested (which category, which tags, which side-effect pages were created),
  pulled directly from the live vault's frontmatter, not from memory or intent.

## Known facts (not diagnoses — draw your own)

- All 14 already-ingested sources landed in the vault's `misc/` category. `projects/` in the
  live vault is currently empty.
- The vault has no `_meta/taxonomy.md`. Every tag applied to every page so far was invented
  per-page, with nothing to check it against.
- `.env.example` documents an `OBSIDIAN_CATEGORIES` config variable ("wiki categories —
  directories created in the vault"), but grepping the codebase shows it is not read anywhere —
  `wiki-setup`'s actual directory-creation step hardcodes the six category names instead.
- The tool's own project-detection logic for URL ingest (`wiki-ingest/references/url-sources.md`)
  only inspects the *current working directory* (git remote → package manifest → folder name) —
  never the content of the URL being ingested.
- The URL-ingest path fetches non-GitHub URLs with `WebFetch`, including YouTube links. For
  YouTube, `WebFetch` only returns the page shell (title, nav, footer) — not the video's actual
  transcript. Separately, this environment has a working skill, `baoyu-youtube-transcript`, that
  fetches a YouTube video's full transcript directly (via YouTube's API, with a `yt-dlp`
  fallback) at no model cost until the result is actually read — it exists independently of this
  wiki tool's own ingest flow and is not currently wired into it.
- `wiki-ingest/SKILL.md` already names `defuddle` as its preferred fetch path for general web
  URLs ("if available, use defuddle instead of WebFetch — cuts token usage 40-60%"), but at the
  start of this session `defuddle` was not installed anywhere in this environment, so every
  fetch behind `content-survey.md` silently fell back to plain `WebFetch` the whole time. A
  `defuddle` skill (`joeseesun/defuddle-skill`, 1.2K installs on skills.sh) and the underlying
  `defuddle` CLI (`npm install -g defuddle jsdom`) have since been installed, and the npm global
  bin directory has been added to this machine's user `PATH` — so `defuddle` now resolves
  normally in any new shell and the capability the tool already assumed now actually exists.
  Same shape of gap as the YouTube one above: the tool's own instructions assumed a capability
  that was never actually wired up.

## Your task

Read both documents. Inspect the live vault (`C:\Users\Zac\_AIStuff\StuffVault`) and this repo's
actual code — don't take the summaries above as complete. Decide what, if anything, should
change about how this fork ingests, organizes, and extracts content so it better fits how this
vault is actually being used. No prescribed approach, no required scope — that's yours to
determine.
