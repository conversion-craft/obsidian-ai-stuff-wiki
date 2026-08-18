---
title: Tag Taxonomy
category: meta
tags: []
created: 2026-08-18
updated: 2026-08-18
---

# Tag Taxonomy

Canonical tag vocabulary. `tag-taxonomy` and `wiki-ingest` read this before assigning any tag.

## How tags relate to topics

Since [[_meta/topics]] exists, tags no longer carry the specific subject — the `topic:`
frontmatter field does that. Tags are the cross-cutting descriptors that let you slice
*across* topics: "show me everything that is a video", "show me everything I could actually
use tomorrow".

Keeping subject out of tags is what stops tag drift. A vault that puts subject in tags
accumulates one tag per page and ends up with near-synonyms like `ai-tools`, `ai-agents` and
`developer-tools` that mean roughly the same thing depending on when the page was written.
Subject lives in one governed field; tags stay few and stable.

**Rules**

- Max 4 tags per page. Most pages need 2.
- Lowercase, hyphenated.
- A tag must already be in a table below, or you are adding it deliberately with a reason.
- Never encode format in a tag (`ecommerce-video`, `claude-tutorial-video`). Format is
  `source_type:`; subject is `topic:`.
- `visibility/` tags are reserved, do not count toward the limit, and are never alias-mapped.

## Type tags — what kind of thing is this

| Tag | Use for |
|---|---|
| `tool` | Something you install and run: a CLI, plugin, MCP server, library |
| `skill-pack` | A collection of agent skills, prompts or personas |
| `tutorial` | Step-by-step instruction — article or video |
| `case-study` | Someone reporting what they did and what it earned or cost |
| `reference-list` | Awesome-lists, directories, leaderboards, aggregators |
| `commentary` | Opinion, research summary, argument — no procedure to follow |

## Stance tags — what to do about it

| Tag | Use for |
|---|---|
| `actionable` | Concrete enough to act on this week without further research |
| `evaluate` | Looks relevant, needs a trial before committing to it |
| `background` | Worth knowing, nothing to do |

## Alias map

Rewrite the left to the right. These are the collisions the previous vault produced.

| Alias | Canonical |
|---|---|
| `ai-tools`, `ai-agents`, `developer-tools`, `dev-tooling` | `tool` (subject goes in `topic:`) |
| `skills`, `agent-skills`, `claude-code-skills` | `skill-pack` |
| `awesome-list`, `claude-code-toolkit` | `reference-list` |
| `ecommerce-video`, `marketing-video`, `claude-tutorial-video`, `claude-code-skill-video` | `tutorial` (set `source_type: video`) |
| `ai-service-monetization-video`, `agent-orchestration-video` | `case-study` (set `source_type: video`) |
| `ai-learning-commentary` | `commentary` |
| `vibe-coding` | drop — too vague to slice on |

## Reserved

| Tag | Purpose |
|---|---|
| `visibility/public` | Explicitly public |
| `visibility/internal` | Excluded in filtered query/export mode |
| `visibility/pii` | Sensitive — excluded in filtered query/export mode |

## Adding a tag

Add a row above with a one-line "use for". If you cannot write that line without naming a
specific subject, it is a topic, not a tag — put it in [[_meta/topics]] instead.
