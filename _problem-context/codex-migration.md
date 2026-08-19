# Moving to Codex as the main driver

Recorded 2026-08-19. Nothing here has been acted on. Written so a cold session can pick it up
without re-deriving it.

## Why this exists

The vault work currently runs in Claude Code on someone else's $200 plan. That arrangement is
ending by choice, not by budget. Codex becomes the main driver.

The trigger question was whether to move a personal Codex subscription from the ~£80 tier to
the ~£200 tier. That question is deferred, for reasons in "The tier decision" below.

## What was verified on this machine

These were checked directly on 2026-08-19. They are facts about the current setup, not claims.

### The skills already moved

`~/.codex/skills/` holds 44 skills, including the full wiki set: `wiki-ingest`, `wiki-query`,
`wiki-lint`, `wiki-narrate`, `wiki-dedup`, `wiki-export`, `wiki-import`, `wiki-capture`,
`wiki-context-pack`, `wiki-dashboard`, `wiki-digest`, `wiki-agent`, `wiki-history-ingest`,
`llm-wiki`, `cross-linker`, `daily-update`, `code-understand`, `graph-colorize`, and the six
per-agent history ingesters.

Migration is not a rebuild. The skills are there.

Caveat that applies here as it does in Claude Code: `AGENTS.md` warns that installed copies of
`wiki-ingest` are stale against this fork. The Codex copy is an installed copy. Assume it is
stale until checked.

### The default model is the middle model at middle effort

`~/.codex/config.toml`, first two lines:

    model = "gpt-5.6-terra"
    model_reasoning_effort = "medium"

Everything that does not override this runs on it. The routing heuristic collected by the
research session has no row recommending mid-model at mid-effort for anything.

### The agent definitions exist twice, in two formats, and the live copies name a model Codex cannot use

Two sets of the same ads agents are on disk:

| Location | Format | Model line |
|---|---|---|
| `~/.codex/agents/*.md` — 25 files | Claude Code: `model:`, `tools:`, `maxTurns:` in YAML frontmatter | `model: sonnet` |
| `~/.codex/.tmp/marketplaces/ai-marketing-hub-codex-skills/plugins/codex-ads/agents/*.toml` | Codex: `name =`, `description =`, `model =`, `developer_instructions` | `model = "gpt-5"` |

`sonnet` is an Anthropic model name. Codex cannot honour it. So the 25 `.md` agents either fail
to load or load and drop the model line — either way they fall back to the Terra/medium default.

The `.toml` copies name `gpt-5`, which is also stale: GPT-5.4 and 5.4-mini retire in Codex on
31 August 2026, replaced by Terra and Luna respectively.

Which of the two directories Codex actually reads has not been established.

### No skill in the wiki repo pins a model

`grep -rn "^model:" .skills/` returns one hit, and it is inside a documentation example
(`hermes-history-ingest/references/hermes-data-format.md`). `~/.claude/agents/` does not exist.

Every subagent the ingest fires inherits the parent's model. This was true during the
2026-08-19 subagent experiment recorded in `ingest-cost-experiment.md`.

## What came from the research session and is NOT verified

A separate research session gathered the following. It is community reporting plus vendor pages,
filtered through one session's judgement, and it uses superlatives ("best", "the only") that
should be discounted. Treat every line here as a claim to test, not a finding.

- **Credits per million tokens:** Sol 125 in / 750 out; Terra 50 / 300; Luna 5 / 30. The exact
  figures are unverified. The ordering — Luna cheapest by a wide margin — is very likely right.
- **Published tier multipliers (5x, 20x) apply to the 5-hour window only.** No weekly number is
  published for any tier. If true, the tier upgrade cannot be evaluated from outside OpenAI.
- **The 5-hour limit was removed 12 July 2026 and restored 30 July 2026.** Offered as the reason
  online advice from that window contradicts everything else.
- **GPT-5.6 Sol costs the same per token as 5.5.** Higher bills come from 5.6 burning more tokens
  per task; Sol's Ultra reasoning can spawn internal agents that all bill back.
- **Luna cannot run as a native Codex subagent.** Claimed cause: its catalogue metadata marks it
  multi-agent v1 while Sol and Terra are v2, and Codex rejects the mismatch. The workaround via
  custom agent config was described by its own author as a validation gap, not a guarantee.
- **Whether Codex spawns custom agents unprompted is contested.** Official docs suggest
  instructions can request delegation; the largest community collection says it will not and the
  agent must be named explicitly.
- **DeepSWE v1.1 (113 tasks, August 2026):** Luna at max effort 67.2% pass for $0.61/task; Sol at
  max effort 73% for $8.39/task. API dollars, not subscription credits.

### The routing heuristic, as collected

- Clear mechanical transforms → cheap model, low or medium effort
- Routine implementation → cheap model, high effort
- Bounded but genuinely hard work → cheap model, max effort
- Ambiguous investigation → raise the model tier, not the effort
- Vague brief → do not spend model on it, fix the brief first

## Open questions, in the order they gate each other

1. **Will Codex spawn a Luna subagent, or reject it?** Everything below depends on this. If Luna
   cannot hold a worker slot, the cheap-worker plan is blocked at the point where the saving is.
   Testable in one session; faster to test than to research further.

2. **Does Codex isolate subagent context the way Claude Code does?** The 2026-08-19 experiment cut
   identical work from 8.1M effective tokens to 2.24M — a 3.6x saving — using Claude Code's
   subagent mechanism. The skills migrated. Whether that isolation behaviour migrated is unknown.
   If it did not, the move costs more than the tier upgrade would have gained.

3. **Which agents directory does Codex read — `~/.codex/agents/` or the marketplace `.toml`?**
   Decides whether reconciling the two sets is a real fix or busywork.

4. **Has the ~£80 tier ever actually hit zero, or only run low?** On 2026-08-19 it stood at 13%
   remaining before the next day's reset. Running low is a system near capacity; running out is
   the signal that capacity is short.

## The shape a fix would probably take

Not a proposal. Recorded because it fell out of the analysis and would otherwise be re-derived.

Vault work splits along a line that already matches how the ingest runs:

- **Route to domain and topic, detect contradictions, decide a hub needs rewriting** — this is
  classification under ambiguity, which is the one row in the heuristic that says raise the tier.
  Keep this on the parent, at Terra or above.
- **Fetch, extract, fill the page template** — mechanical. This is where a cheap model at high
  effort plausibly belongs.

The subagent experiment already split the work this way, by accident rather than design. That
accident is the part worth preserving through the migration.

## The tier decision

Deferred, on these grounds:

- The default is mid-model at mid-effort with no working per-agent pins. Upgrading buys 4x more
  of a spend that is not yet configured.
- No weekly limit is published for either tier, so the thing being bought cannot be compared.
- 13% remaining is not running out.

Fix the model configuration, run one honest week, then the usage number means something.

## Also noted

`obra/superpowers@subagent-driven-development` was described by the research session as the
best-tested orchestration skill, at ~180,000 installs, and it does include model tiering by task
complexity. Install count measures discoverability, not fit. It assumes git worktrees, a written
spec and an automated test suite, and runs a review package plus up to five fix rounds per task.
Vault work has no test suite for the reviewer to check against, so the loop would spend rounds
without settling anything.

Roughly twenty skills specifically about model routing exist and none has more than ~250
installs. That is plausibly the finding rather than a gap in the market: routing needs to know
what the task is, and a standalone router does not.

OpenCode was raised as an alternative that pins a model per agent without fighting Codex's
metadata validation. It moves vault work from a flat subscription to marginal API spend, which
is a real trade rather than a free win.

## One thing that may make all of this moot

Codex may handle model selection itself, well enough that hand-tuning per-agent pins buys
nothing. Nothing above rules that out. If a week on the current default produces usage that
looks fine, the correct action is to close this file rather than work through it.
