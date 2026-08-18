---
title: Topic Registry
category: meta
tags: []
created: 2026-08-18
updated: 2026-08-18
---

# Topic Registry

The filing system for this vault. Two levels:

- **Domain** — the shelf. Six of them. These change rarely; adding one is a deliberate decision.
- **Topic** — the folder on the shelf. Open-ended. New topics get added whenever something
  arrives that doesn't fit an existing one.

**This list is meant to grow.** It is not a restriction on what can be filed. Its only job is
to stop the same subject being filed three different ways — `dropshipping` in March,
`drop-shipping` in April, `ecom` in May. Ingest reads this file, tries to match, and adds a
new row when nothing matches. Nothing is ever rejected for not fitting.

## How ingest uses this file

1. Read the domain and topic tables below.
2. Match the fetched content against topic `Scope` and `Aliases`.
3. **Match found** → use that topic's `Topic` value as the page's `topic:` frontmatter field,
   and its domain as the target folder.
4. **No match** → pick the closest domain, invent a topic slug, append a row to that domain's
   table with `Pages: 1`, and tell the user: `New topic added: <topic> under <domain>.`
5. **No domain fits either** → file under `unsorted`, and say so. Do not invent a domain
   silently; adding a shelf is a decision for the vault owner.
6. Increment the `Pages` count for whichever topic was used.

Near-duplicate topics are expected and fine. `wiki-lint` reports them so they can be merged
later, when there is enough material to tell whether they are actually the same thing.

## Domains

| Domain | Folder | Scope |
|---|---|---|
| `ai-tooling` | `references/ai-tooling/` | AI coding agents, agent skills, memory systems, orchestration, model platforms. The dominant cluster in this vault. |
| `game-dev` | `references/game-dev/` | Unreal Engine and game development, **including** the AI tooling built for it. |
| `marketing` | `references/marketing/` | Getting attention and customers: paid ads, SEO, copy, outreach. |
| `ecommerce` | `references/ecommerce/` | Selling physical products: dropshipping, sourcing, storefronts. |
| `business` | `references/business/` | Monetization models and service selling — how the money is actually made. |
| `craft` | `references/craft/` | How to work well: methodology, learning, testing, design practice. |
| `unsorted` | `references/unsorted/` | Fits no shelf yet. Review periodically; a full `unsorted/` means a domain is missing. |

**Tie-break rule:** file by the domain you would *browse* when you have the problem, not by the
technology the thing is built from. An Unreal MCP plugin is `game-dev`, not `ai-tooling` —
you go looking for it when you are making a game, not when you are configuring an agent.

## Topics: ai-tooling

| Topic | Scope | Aliases | Pages |
|---|---|---|---|
| `agent-skills` | Skill collections, skill marketplaces, SKILL.md packages | skills, claude-code-skills, agent-skill | 0 |
| `agent-memory` | Persistent context and memory across agent sessions | memory, long-term-memory, context-memory | 0 |
| `agent-harness` | Orchestration layers, workflow engines, multi-agent coordination | orchestration, agentops, agent-os | 0 |
| `codebase-intelligence` | Code graphs and indexes that let agents read only what matters | code-graph, codebase-analysis, repo-intelligence | 0 |
| `claude-code` | Claude Code itself — guides, cookbooks, toolkits, plugins | claude-cli, cc | 0 |
| `llm-platforms` | Model access, routing, benchmarks, leaderboards, pricing | llm-benchmarks, llm-infrastructure, model-comparison | 0 |
| `agent-personas` | Collections of role-based agent definitions | agents, personas, subagents | 0 |
| `browser-automation` | Headless browsers and web automation built for agents | scraping, playwright, headless | 0 |
| `prompt-engineering` | Rules and instructions that shape agent output quality | prompting, agent-rules, cursor-rules | 0 |

## Topics: game-dev

| Topic | Scope | Aliases | Pages |
|---|---|---|---|
| `unreal-ai-tooling` | MCP servers, plugins and agents that drive Unreal Engine | unreal-mcp, ue5-ai, vibe-coding-unreal | 0 |
| `gamedev-agent-skills` | Agent skill packs aimed at game engines generally | game-skills, engine-skills | 0 |
| `unreal-engine` | The engine itself — its own systems and workflows | ue5, unreal | 0 |

## Topics: marketing

| Topic | Scope | Aliases | Pages |
|---|---|---|---|
| `paid-ads` | Meta/Google/TikTok paid advertising mechanics and creative | meta-ads, facebook-ads, google-ads, ppc, paid-social | 0 |
| `seo` | Search visibility, including visibility to AI search and shopping agents | search, aeo, ai-search | 0 |
| `client-acquisition` | Finding and contacting customers — outreach, lead generation | cold-outreach, lead-gen, prospecting | 0 |

## Topics: ecommerce

| Topic | Scope | Aliases | Pages |
|---|---|---|---|
| `dropshipping` | The no-inventory resale model and how stores using it are run | drop-shipping, ecom | 0 |
| `product-sourcing` | Finding suppliers and products — 1688, AliExpress, wholesale | sourcing, suppliers, product-research | 0 |
| `shopify` | Storefront platforms and their setup | store-platform, woocommerce | 0 |

## Topics: business

| Topic | Scope | Aliases | Pages |
|---|---|---|---|
| `ai-service-monetization` | Selling AI-produced work as a service to clients | ai-services, service-arbitrage, agency | 0 |
| `content-automation` | Automating content production for revenue | faceless-content, automation-tool | 0 |

## Topics: craft

| Topic | Scope | Aliases | Pages |
|---|---|---|---|
| `knowledge-management` | Note systems, wikis, second brains, this vault itself | second-brain, obsidian, pkm | 0 |
| `dev-methodology` | How to build: TDD, review loops, structured agent workflows | methodology, tdd, red-green-refactor | 0 |
| `design-systems` | UI component libraries, design specs, stopping generic AI output | ui-components, design-tools, ui-design-rules | 0 |
| `ai-assisted-learning` | What using AI does to skill acquisition; learning with agents | learning, pedagogy, novice-coders | 0 |

## Adding a domain

Only the vault owner adds a shelf. Do it when `unsorted/` has 3+ pages that clearly belong
together and clearly belong on none of the six. Add a row to the Domains table, create the
folder, move the pages, and set their `domain:` frontmatter.
