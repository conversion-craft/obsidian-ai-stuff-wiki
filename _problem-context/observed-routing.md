# Observed Routing — What the Tool Actually Did

This documents how `obsidian-wiki` (via the `wiki-ingest` skill, URL-source path) actually
filed the 14 sources ingested so far into the vault at `C:\Users\Zac\_AIStuff\StuffVault`.
This is a factual record of output, pulled directly from `.manifest.json`, `index.md`, and
page frontmatter — not a summary of what it *should* do. Compare against
`content-survey.md` (what the source material actually is) to find the gap.

Vault state at time of writing: `projects/` is empty (0 project folders exist). No
`_meta/taxonomy.md` exists — every tag below was invented ad hoc per page, with nothing
to check it against.

## Routing outcome, all 14 sources

| # | Source URL | Landed in | Category | Stub pages also created | Tags applied |
|---|---|---|---|---|---|
| 1 | github.com/ar9av/obsidian-wiki | `misc/web-github-com-ar9av-obsidian-wiki.md` | misc | `concepts/llm-wiki-pattern.md`, `entities/andrej-karpathy.md` | knowledge-management, ai-agents, obsidian |
| 2 | skills.sh/nexscope-ai/…/dropshipping-product-research | `misc/web-www-skills-sh-nexscope-ai-ecommerce-skills.md` | misc | `concepts/dropshipping.md`, `entities/nexscope-ai.md` | ecommerce, ai-tools, skills |
| 3 | github.com/obra/superpowers | `misc/web-github-com-obra-superpowers.md` | misc | `concepts/red-green-refactor.md`, `concepts/subagent-driven-development.md` | ai-agents, methodology, tdd, skills |
| 4 | youtu.be/9NubqbSNbjg | `misc/web-youtu-be-9nubqbsnbjg.md` | misc | `entities/kokonutui.md`, `entities/magic-ui.md` | ui-components, vibe-coding, design-tools, ai-tools |
| 5 | github.com/mattpocock/skills | `misc/web-github-com-mattpocock-skills.md` | misc | — | agent-skills, claude-code, developer-tools |
| 6 | github.com/ComposioHQ/awesome-claude-skills | `misc/web-github-com-composiohq-awesome-claude-skills.md` | misc | — | agent-skills, claude-code, developer-tools |
| 7 | github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin | `misc/web-github-com-epicgames-unreal-skills.md` | misc | `entities/unreal-engine.md` | unreal, agent-skills, claude-code, game-dev |
| 8 | github.com/prajwalshettydev/UnrealGenAISupport | `misc/web-github-com-prajwalshettydev-unrealgenaisupport.md` | misc | — | unreal, mcp, generative-ai, game-dev |
| 9 | skills.sh/nexscope-ai/…/shopify-dropshipping | `misc/web-www-skills-sh-nexscope-shopify-dropshipping.md` | misc | — | ecommerce, ai-tools, skills |
| 10 | skills.sh/linkfox-ai/…/linkfox-dld-product-search | `misc/web-www-skills-sh-linkfox-dld-product-search.md` | misc | — | ecommerce, sourcing, ai-tools |
| 11 | llm-stats.com | `misc/web-llm-stats-com.md` | misc | `concepts/llm-benchmarking.md` | llm-benchmarks, ai-tools |
| 12 | artificialanalysis.ai | `misc/web-artificialanalysis-ai.md` | misc | — | llm-benchmarks, ai-tools |
| 13 | github.com/rohitg00/agentmemory | `misc/web-github-com-rohitg00-agentmemory.md` | misc | — | agent-memory, developer-tools, ai-agents |
| 14 | github.com/DeusData/codebase-memory-mcp | `misc/web-github-com-deusdata-codebase-memory-mcp.md` | misc | — | agent-memory, mcp, developer-tools |

## Aggregate facts

- **14/14 URL-sourced pages landed in `misc/`.** Zero went to a `projects/` folder, because
  zero project folders exist in this vault. The URL-ingest project-detection logic only
  checks the *current working directory* (git remote → `package.json`/`pyproject.toml` →
  folder name) — it never inspects the content of the link itself. Every one of these was
  ingested with the CWD set to the vault root, so all 14 auto-resolved to "no project
  context" regardless of topic.
- **10 stub pages were created as a side effect**, not a deliberate categorization decision.
  The mechanism: every new page needs ≥2 wikilinks to existing pages (`wiki-ingest` Step 5 /
  `url-sources.md` Step U5 minimum-wikilinks rule); when fewer than 2 relevant pages existed,
  a minimal stub was created to satisfy the link count. `entities/unreal-engine.md` and
  `concepts/llm-benchmarking.md` both exist purely because of this side effect, not because
  anyone decided "Unreal" or "LLM benchmarking" deserved a page.
- **25 unique tags exist across these 24 pages, invented per-page with no governing list.**
  `_meta/taxonomy.md` (the file `tag-taxonomy` skill is supposed to check against) does not
  exist in this vault. Near-duplicates are already visible: `ai-tools` vs `ai-agents` vs
  `developer-tools` are used somewhat interchangeably across pages 5–14 depending on which
  page was written in which pass, not on a consistent rule.
- **Affinity scoring never fired.** The `affinity: {}` field is present but empty on every
  misc page — it's designed to detect when a misc page's wikilinks/mentions cluster around an
  *existing* project, but with 0 projects in the vault, there was nothing to score against.
  It cannot promote a page out of `misc/` in this vault's current state, regardless of how
  many related pages accumulate there.
- **Topic clustering is real but invisible to the tool.** Pages 7–8 (Unreal) share a topic,
  as do 5–6 (skill marketplaces), 9–10 (e-commerce sourcing), 11–12 (LLM benchmarks), and
  13–14 (agent memory/MCP tooling). This clustering is visible by eye and was captured
  informally via `Related:` wikilinks between sibling pages during this session — but nothing
  in the ingest process itself detects or acts on it. It was manual cross-linking, not a
  system behavior.

## What this vault's categories/tags looked like *before* this session

Before this ingest, the vault had 4 sources ingested (rows 1–4 above), producing 4 `misc/`
pages, 4 concept pages, and 4 entity pages — 0 `skills/`, 0 `references/`, 0 `synthesis/`,
0 `journal/`, 0 `projects/`. All content so far has landed in exactly three of the seven
structural buckets (`misc`, `concepts`, `entities`); the other four have never been used.
