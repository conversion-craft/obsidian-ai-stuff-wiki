---
title: Content Survey — Unprocessed injestme.txt URLs
category: reference
tags: [problem-context, content-survey]
sources: [C:\Users\Zac\_AIStuff\StuffVault\injestme.txt]
created: 2026-08-18
updated: 2026-08-18
---

# Content Survey: Unprocessed `injestme.txt` URLs

This document is a ground-truth factual survey of the URLs in `injestme.txt` that have
**not yet** been ingested into the wiki (50 of the 63 lines in the file were surveyed here;
the file's other 13 lines, plus one duplicate/malformed entry, are the ones already ingested
and are excluded). Line 63 (`youtu.be/NTmWqnPIb2s`) was added to `injestme.txt` after the
initial survey pass and appended below separately once fetched. Each entry below reflects what was actually retrieved by fetching the URL
(via `gh api` for GitHub repos, WebFetch for everything else) — not an inference from the URL
slug. Entries that could not be fetched, or that are not single-subject content, are listed
in the "Could not fetch / excluded" section with the specific reason, rather than guessed at.
This document draws no conclusions about wiki tool behavior — it is a factual inventory only.

## Cluster: Agent-skill marketplace listings (skills.sh / aihero.dev)

| URL | Description | Tag |
|---|---|---|
| https://www.skills.sh/sickn33/agentic-awesome-skills/youtube-summarizer | skills.sh marketplace listing for a "youtube-summarizer" skill: extracts YouTube transcripts and generates summaries using a "STAR + R-I-S-E framework," built on the `youtube-transcript-api` Python library. ~1,800 installs, by user sickn33, repo `agentic-awesome-skills`. | agent-skills |
| https://www.skills.sh/kostja94/marketing-skills/shipping-page-generator | skills.sh marketplace listing for a "shipping-page-generator" skill: guides creation of e-commerce shipping/delivery pages covering domestic and cross-border logistics, regulatory compliance (EU-focused), and "AI-era discoverability" for shopping agents. 972 installs; underlying repo `kostja94/marketing-skills` has 903 GitHub stars; passed Gen Agent Trust Hub/Socket/Snyk audits. (Note: in the raw file this URL was concatenated with an already-ingested `llm-stats.com` URL; only the shipping-page-generator portion was surveyed here.) | agent-skills |
| https://www.aihero.dev/skills | Landing/documentation page for "AI Skills for Real Engineers," a practical skill system/prompt library for engineers, tagline "use AI without giving up their standards." Installable via npm CLI or as a Claude Code plugin. Highlights 7 named skills (`/grill-me`, `/domain-model`, `/to-prd`, `/tdd`, etc.), organized into categories (Getting Started, Main Flow, Shaping, Upkeep, Productivity, Reference). Has a changelog with 5 releases (v1.0–v1.2, April–August 2026). | agent-skills |

## Cluster: Claude Code / agent skill collections & toolkits (GitHub)

| URL | Description | Tag |
|---|---|---|
| https://github.com/msitarzewski/agency-agents | GitHub repo, 146,100 stars, Shell. "A complete AI agency at your fingertips" — a large collection of specialized agent personas (frontend, community management, etc.) each with "personality, processes, and proven deliverables." No topics listed. | ai-agents |
| https://github.com/msitarzewski/agency-agents/tree/main/paid-media | Subpath of the repo above. Contains 7 markdown agent-definition files: paid-media-auditor, paid-media-creative-strategist, paid-media-paid-social-strategist, paid-media-ppc-strategist, paid-media-programmatic-buyer, paid-media-search-query-analyst, paid-media-tracking-specialist. | ai-agents |
| https://github.com/msitarzewski/agency-agents/tree/main/game-development | Subpath of the same repo. Contains agent-definition files (economy-designer, game-audio-engineer, game-designer, level-designer, narrative-designer, technical-artist) plus subfolders for engine-specific agents: `blender/`, `godot/`, `roblox-studio/`, `unity/`, `unreal-engine/`. | ai-agents |
| https://github.com/maystudios/claude-skills | GitHub repo, 21 stars, Python. "Production-ready Claude Code skills for Unreal Engine 5, llama.cpp, and OpenCode CLI integration." Topics include agent-skills, ue5, llama-cpp, pcg, pixel-art, gemini. | claude-code-skills |
| https://github.com/Shubhamsaboo/awesome-llm-apps | GitHub repo, 133,114 stars, Python. "100+ AI Agents, Agent Skills and RAG Apps - Free and Open Source." Topics: agents, llms, python, rag. | awesome-list |
| https://github.com/addyosmani/agent-skills | GitHub repo, 88,321 stars, JavaScript. "Production-grade engineering skills for AI coding agents." Topics: agent-skills, antigravity, claude-code, codex, cursor, skills. | claude-code-skills |
| https://github.com/rohitg00/awesome-claude-code-toolkit | GitHub repo, 2,526 stars, JavaScript. "The most comprehensive toolkit for Claude Code -- 135 agents, 35 curated skills, 42 commands, 176+ plugins, 20 hooks, 15 rules, 7 templates, 14 MCP configs, 26 companion apps, 52 ecosystem entries." | claude-code-toolkit |
| https://github.com/alirezarezvani/claude-skills | GitHub repo, 24,620 stars, Python. "345 Claude Code skills & agent skills & plugins (30+ Agents, 70+ custom commands, 330+ skills...) for Claude Code, Codex, Gemini CLI, Cursor, and 8 more coding agents" spanning engineering, marketing, product, compliance, finance, and productivity domains. | claude-code-skills |
| https://github.com/luongnv89/claude-howto | GitHub repo, 41,094 stars, Python. "A visual, example-driven guide to Claude Code — from basic concepts to advanced agents, with copy-paste templates." Topics: claude-code, guide, tutorial. | claude-code-guide |
| https://github.com/anthropics/claude-cookbooks/tree/main | GitHub repo (Anthropic org), 51,798 stars, Jupyter Notebook. "A collection of notebooks/recipes showcasing some fun and effective ways of using Claude." No topics listed. | claude-cookbook |

## Cluster: Unreal Engine / game-dev AI tooling

| URL | Description | Tag |
|---|---|---|
| https://github.com/Tideshift-Labs/Fathom | GitHub repo (Tideshift-Labs org), 14 stars, C#. "A Rider Plugin for improving UE5 C++ development for your LLM agent of choice." Topics: mcp-server, rider-plugin, ue5, unreal-engine-5. | unreal-engine |
| https://plugins.jetbrains.com/plugin/30185-fathom | JetBrains Marketplace listing titled "Fathom - IntelliJ IDEs Plugin." Page content was thin/JS-rendered (only the title and generic marketplace framing were retrievable), but it corresponds to the same "Fathom" plugin as the Tideshift-Labs GitHub repo above (Rider plugin for UE5 C++ + LLM agent tooling). | unreal-engine |
| https://github.com/kevinpbuckley/VibeUE | GitHub repo, 605 stars, C++. "Unreal Engine Vibe Coding tool." Topics include ai, blueprint, mcp, mcp-server, model-context-protocol, niagara, ue5, unreal-engine, vibe-coding. | unreal-engine |
| https://github.com/gamedev-skills/awesome-gamedev-agent-skills | GitHub repo (gamedev-skills org), 543 stars, Python. "67 game-dev skills for AI coding agents — Godot, Unity, Unreal, Phaser, PixiJS, three.js, Bevy, pygame, LÖVE, Roblox." Portable SKILL.md agent skills with an engine-routing loader; works across Claude Code, Cursor, Kiro, Codex, Copilot, Gemini CLI. | gamedev |
| https://www.top3d.ai/learn/claude-code-unreal-engine | Article/tutorial: "Claude Code + Unreal Engine 5 Game Development." Walks through connecting Claude Code to UE5 via two free MCP plugins — "UnrealClaude" (viewport screenshots, actor manipulation) and "VibeUE" (Blueprint editing, Python scripting) — and documents a hands-on build of an endless-runner game (fox character, procedural bridge, obstacle dodging, coin collection) done in ~15 minutes and ~14,000 Claude Opus tokens per feature. | unreal-engine |
| https://github.com/Donchitos/Claude-Code-Game-Studios | GitHub repo, 24,119 stars, Shell. "Turn Claude Code into a full game dev studio — 49 AI agents, 72 workflow skills, and a complete coordination system mirroring real studio hierarchy." Topics include game-design, godot, unity, unreal-engine. | gamedev |

## Cluster: AI agent memory / context / codebase-intelligence tools

| URL | Description | Tag |
|---|---|---|
| https://github.com/thedotmack/claude-mem | GitHub repo, 91,138 stars, JavaScript. "Persistent Context Across Sessions for Every Agent" — captures session activity, compresses it with AI, and injects relevant context into future sessions. Works with Claude Code, OpenClaw, Codex, Gemini, Hermes, Copilot, OpenCode. Topics: ai-memory, chromadb, embeddings, long-term-memory, mem0, rag, sqlite. | agent-memory |
| https://www.jetbrains.com/context/ | JetBrains product landing page for "JetBrains Context" — described as "Codebase knowledge for AI agents," positioned under JetBrains' "AI for teams and organizations" line. Page is minimal (a "Get started" CTA); framed as agentic-software-development tooling. | agent-memory |
| https://github.com/coleam00/Archon | GitHub repo, 23,223 stars, TypeScript. "The first open-source harness builder for AI coding. Make AI coding deterministic and repeatable." Topics: automation, coding-assistant, workflow-engine, yaml. | agent-harness |
| https://github.com/affaan-m/ECC | GitHub repo, 240,919 stars, JavaScript. "The agent harness performance optimization system. Skills, instincts, memory, security, and research-first development for Claude Code, Codex, Opencode, Cursor and beyond." Topics: ai-agents, claude-code, developer-tools, mcp. (Star count as returned by the GitHub API — unusually high relative to comparable repos; reported as-is.) | agent-harness |
| https://github.com/Egonex-AI/Understand-Anything | GitHub repo (Egonex-AI org), 79,725 stars, TypeScript. "Graphs that teach > graphs that impress. Turn any code into an interactive knowledge graph you can explore, search, and ask questions about." Works with Claude Code, Codex, Cursor, Copilot, Gemini CLI. Topics include codebase-analysis, knowledge-graph, karpathy-llm-wiki, memory. | codebase-intelligence |
| https://trendshift.io/repositories/23329 | Trendshift trending-repo detail page for `tirth8205/code-review-graph` — "local-first code intelligence graph for MCP and CLI" that "builds a persistent map of your codebase so AI coding tools read only what matters." MIT license, 80 contributors, 30,500+ stars per the Trendshift page; ranked #2 on GitHub Trending (2026-07-20) and top of Trendshift's daily/weekly/monthly lists. | codebase-intelligence |

## Cluster: E-commerce / marketing AI skills

| URL | Description | Tag |
|---|---|---|
| https://github.com/nexscope-ai/ecommerce-skills | GitHub repo (nexscope-ai org), 723 stars, Python. "E-commerce skills for AI agents — product research, marketing automation, supply chain optimization, and business analytics" across Amazon, Shopify, Etsy, TikTok Shop. Topics include agent-skills, amazon-seller-tools, shopify-tools, tiktok-shop-automation. | ecommerce |
| https://github.com/AI-Marketing-Hub | GitHub organization page (not a single repo — `gh api repos/AI-Marketing-Hub` 404s; the org itself resolves). Org name "AI Marketing Hub Pro," description: "The pro community for mastering AI search, tools, workflows & strategies that drive rankings, conversions, authority, and lasting growth." Has 1 public repo. | marketing |

## Cluster: LLM infrastructure / model platforms

| URL | Description | Tag |
|---|---|---|
| https://openrouter.ai/ | Product homepage for OpenRouter — a unified API giving access to 500+ AI models from 80+ providers through one interface/API key (Anthropic, OpenAI, Google, Meta, etc.), with cost/uptime optimization, provider fallback, and data-privacy controls. Claims 10M+ users and 200+ trillion monthly tokens processed. | llm-infrastructure |
| https://trendshift.io/repositories/1236 | Trendshift trending-repo detail page for `catchorg/Catch2` — a modern C++-native testing framework for unit tests, TDD, and BDD (supports C++14/17+, legacy C++11/C++03 branches). Listed as #1 C++ repo on Trendshift's daily list (as of 2026-07-11) and #3 weekly; also #1 on GitHub Trending in Dec 2023. Not thematically related to AI agents/skills — it is simply whatever repo Trendshift's algorithm surfaced at that repository ID. | dev-tooling |

## Cluster: YouTube videos

These were re-surveyed using the actual transcript (via the `baoyu-youtube-transcript` skill),
not the title/metadata-only fetch used in the first pass — the original WebFetch pass only
returned page-shell content (titles, no captions), which is why an initial draft of this
section had "full description not retrievable" on every row. Key takeaways below are drawn
from the real transcript text.

| URL | Title / Channel | Key takeaways | Tag |
|---|---|---|---|
| https://youtu.be/j_bAPw0kN6w | "how i made $260k/mo dropshipping products nobody talks about (store reveal case study)" — Romas Ecom | Sells "boring," evergreen, low-competition dropshipping products (lighting, home decor) via Google Ads instead of Facebook/TikTok video ads. Method: brainstorm ideas with ChatGPT → validate year-round demand with Google Trends → check search volume/CPC in Google Ads Keyword Planner → source cheap on AliExpress (often 10x markup) → improve images/titles with ChatGPT → bulk-import catalogs via "Copy"/"Poki" apps. Claims 25–35% margins at scale and a $1K/day target within 90 days; philosophy is building/scaling/exiting many boring-niche stores rather than chasing one viral "winning product." | ecommerce-video |
| https://www.youtube.com/watch?v=HTUh0OO6Kmo | "What AI does to the minds of novice coders" — JetBrains Academy | Research-based: leaning on AI as an "answer machine" while learning to code creates an illusion of competence and widens the gap between strong and struggling learners (cites an eye-tracking study of 21 intro CS students). Rule of thumb offered: you should be able to write anything you'd ask an AI to write; slower, effortful practice is better for retention and confidence. AI use is more defensible once you're past the foundational-learning phase. Not agent-tooling content — this is about the psychology/pedagogy of learning to code with AI assistance. | ai-learning-commentary |
| https://www.youtube.com/watch?v=bBlY5YOsKN8 | "How To Use Claude Design To Build Beautiful Sites" — AI LABS | Five-stage workflow: (1) write a `design.md` brand spec first — skipping this makes Claude Design fall back to generic-looking output; (2) generate a Claude Design "design system" from that file; (3) build wireframes before full designs to avoid expensive re-rolls; (4) build full designs + animations on top of the approved wireframe; (5) hand off to Claude Code via the Claude Design MCP so the design ships as working code, then back-check the build against the design.md. Notes Claude Design shares a 5-hour token quota with everything else on the plan, so front-loading planning matters for cost. | claude-tutorial-video |
| https://www.youtube.com/watch?v=b9k-AE4v5yI | "This Claude Code Skill make Building 10x Faster" — AI LABS | Problem framed: coding agents never check whether what you want to build already exists (as a paid tool, an OSS project, or published research) before building from scratch. Skill 1 ("Advised Project Approach") researches existing paid/OSS solutions, separates what applies to your context from what's just artifact of the original project's scale, and cost-checks pricing at build/launch/growth stages. Skill 2 ("Neuro Archive") is for genuinely novel problems: searches arXiv, gives each paper its own isolated sub-agent to read, then synthesizes a recommendation. A third skill ("Headstart") chains them — runs the cheap existing-solution check first, only escalates to paper search when the problem is actually novel. | claude-code-skill-video |
| https://www.youtube.com/watch?v=B6wbbz8UOvA | "Claude Fable 5 + Higgsfield MCP Will Make You Rich!" — Higgsfield AI | Workflow for selling AI-made short motion-design ads to local businesses: connect Higgsfield MCP to Claude, use a "motion design" skill to generate 15-second ad videos (storyboard → generated video) for a 3-niche portfolio. Client acquisition via a "client finder" skill that scrapes Google Maps/Kickstarter/Amazon-Shopify sellers for contact emails, then a Gmail MCP connector auto-sends personalized cold outreach at scale (200 emails in ~2 minutes). Reports 5 hours of work → 7 interested leads → ~$1,280 revenue in one day. Same "AI cold-outreach + service arbitrage" pattern as the e-commerce cluster, applied to motion-design services instead of physical products. | ai-service-monetization-video |
| https://www.youtube.com/watch?v=Tos-zPxYPuc | "How I Built My Own AgentOS on Claude's Agent SDK (So You Can Too)" — Danny Postma | Built a custom orchestration layer on Anthropic's managed Agent SDK: named agents (planner, senior dev, reviewers) each with scoped MCP/file-system access, run in disposable per-task containers. Two work modes — "Tasks" (structured pipeline: spec → plan → multi-agent plan review → implement → code review → done) and "Goals" (open-ended loops running until a self-written "definition of done" is satisfied, with spend/time/iteration caps). Agents reach the human via an async "inbox" (including multiple-choice questions), not synchronous chat. Falls back to a local Hetzner VM runner when cloud-managed-agent costs get too high (~$500/day cited). Directly adjacent to this vault's own agent-memory/orchestration cluster — a heavier personal version of the same problem space as `rohitg00/agentmemory` and `DeusData/codebase-memory-mcp`. | agent-orchestration-video |
| https://youtu.be/NTmWqnPIb2s | "Learn 97% of Meta Ads in Under 19 minutes" — Sabri Suby | Eight paid-ads tactics: prefer cheap/fast static ads over video (Meta's "Andromeda" algorithm favors statics), insert niche/identity keywords into ad copy to unlock targeting, use AI to mass-produce ad variants from one winning ad, make ads resemble native organic content rather than ads, use broad targeting with highly specific creative instead of interest-stacking, match landing-page headline to ad headline, retarget non-buyers with a different offer, and optimize for blended ROAS/net cash flow rather than per-ad ROAS. Pure paid-advertising mechanics — the only AI-agent mention is "feed your winning ad into an LLM to generate variants," a minor tactic, not the video's subject. Added to `injestme.txt` (line 63) after the initial survey pass; genuinely distinct from every other cluster here — loosely adjacent to e-commerce only via the shared "marketing for online sellers" theme. | marketing-video |

## Cluster: Misc AI agent tooling (design, creative, automation)

| URL | Description | Tag |
|---|---|---|
| https://github.com/DietrichGebert/ponytail/tree/main | GitHub repo, 105,329 stars, JavaScript. "Makes your AI agent think like the laziest senior dev in the room. The best code is the code you never wrote." Topics: agent-skills, cursor-rules, prompt-engineering, yagni. A coding-philosophy/prompt-engineering tool, not game-dev or ecommerce despite adjacent star counts. | prompt-engineering |
| https://github.com/miqdadbadjuber/anti-slop | GitHub repo, 355 stars, JavaScript. "Design rules to stop AI coding agents from generating generic 'AI slop' UI." No topics listed. | ui-design-rules |
| https://github.com/JohnKinyanjui/sprite-maker | GitHub repo, 222 stars, Rust. "An open source ai sprite maker." No topics listed. | creative-tool |
| https://github.com/swping999/scene-card-studio | GitHub repo, 75 stars, Python. "AI visual director for turning personal photos into structured, editable visual narratives." Topics: ai-tools, generative-ai, image-generation, photo-narrative, visual-storytelling. | creative-tool |
| https://github.com/lexmount/moli | GitHub repo (lexmount org), 559 stars, Rust. "Best headless browser for AI agents. Lite, Fast, High-Compatibility." Topics: ai-agents, browser-automation, playwright, puppeteer, web-scraping, servo. | browser-automation |
| https://github.com/FujiwaraChoki/MoneyPrinterV2 | GitHub repo, 31,588 stars, Python. "Automate the process of making money online." Topics: automation, twitter, youtube — appears to be a content/social-automation tool rather than an AI-agent-skills project per se. | automation-tool |

## Could not fetch / excluded

| URL | Reason |
|---|---|
| https://gemini.google.com/app/a9ab91833a0edd39 | SKIP — private/authenticated Gemini app share link. WebFetch returned a parse error ("Header overflow"), consistent with an auth-gated JS application rather than static content; no page content was retrievable. |
| https://www.skills.sh/ | SKIP — generic homepage/leaderboard for the skills.sh platform, not single-subject content (confirmed via fetch: it's an intro + trending-skills leaderboard, no specific skill). |
| https://openlm.ai/chatbot-arena/ | SKIP — fetch failed twice with HTTP 403 Forbidden (bot-blocked). No content retrieved; not guessing at topic from the URL slug per instructions. |
| chrome-native://newtab/ | SKIP — not a real fetchable URL; this is the browser's native new-tab page, not web content. |
| https://www.semrush.com/my_reports/constructor/14852757 | SKIP — private/authenticated Semrush "My Reports" page. Fetch returned only a login/signup prompt; no report content is accessible without authentication. |
| https://trendshift.io/ | SKIP — confirmed via fetch to be the Trendshift homepage: a general trending-repository discovery/aggregation tool, not single-subject content. |
| https://github.com/rohitg00?tab=repositories&q=&type=&language=&sort=stargazers | SKIP — a GitHub profile's repository listing (317 repos, sorted by stars), not a single repo. For reference, top items visible were `ai-engineering-from-scratch`, `agentmemory`, `pro-workflow`, `awesome-claude-code-toolkit`, `k8sgames`, `skillkit` — but this URL as given is "browsing rohitg00's repos generally," not a pointer to any one of them. |
| https://trendshift.io/github-trending-repositories?trending-range=360&trending-limit=100 | SKIP — confirmed via fetch to be a generic GitHub-trending-repositories aggregator view (360-day range, top 100), not single-subject content. |

## Cluster sizes

| Cluster | Count |
|---|---|
| Agent-skill marketplace listings (skills.sh / aihero.dev) | 3 |
| Claude Code / agent skill collections & toolkits (GitHub) | 10 |
| Unreal Engine / game-dev AI tooling | 6 |
| AI agent memory / context / codebase-intelligence tools | 6 |
| E-commerce / marketing AI skills | 2 |
| LLM infrastructure / model platforms | 2 |
| YouTube videos | 7 |
| Misc AI agent tooling (design, creative, automation) | 6 |
| **Total successfully surveyed** | **42** |
| Excluded (SKIP, with reason) | 8 |
| **Total URLs in this survey** | **50** |
