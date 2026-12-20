---
name: model-router
description: Pre-flight model and execution-mode advisor for coding agents. Evaluates the active model, thinking effort, catalog freshness, deprecation status, and upcoming task shape to recommend the right capability tier, orchestrator mode, or subagent split before heavy work begins. Use when starting a multi-file build, migration, refactor, or deep audit, when asked which model to pick, or when choosing models for subagents and parallel workers.
license: MIT
---

# Model Router (Pre-Flight Advisor)

Select the right model tier and execution mode **before** burning frontier quota on mechanical edits—or wasting retries on an underpowered model—while staying completely silent when the active setup is already a good fit.

This skill is **agent-agnostic**. All routing rules target five timeless capability tiers and read current host lineups from `references/model-catalog.json` rather than hardcoding model versions in prose.

---

## 1. Five Timeless Capability Tiers

| Tier | Role | Best Fit | Avoid For |
|---|---|---|---|
| `T1_FAST` | Fast / Utility | Quick Q&A, MCP/Docker/env troubleshooting, small edits (≤3 files, `<20` tool calls), boilerplate, unit tests, fast browser/triage subagents | Deep architecture, elusive multi-service bugs |
| `T2_BALANCED` | Balanced Workhorse | Everyday feature coding, targeted debugging, 1–10 file edits, interactive pair programming, technical research | 100+ tool-call build loops (where `T4` saves quota) or trivial 1-step lookups |
| `T3_DEEP` | Deep Frontier Reasoning | System architecture, security/codebase audits, strategic repo reviews, complex math, high-craft technical or editorial writing | Repetitive mechanical edits after a plan is locked |
| `T4_ORCHESTRATOR` | Dynamic Orchestrator | Multi-file builds, migrations, large refactors, and iterative plan → edit → build → test → fix loops (`≥30` tool calls or `≥8` files) | Short Q&A, editorial prose, or pure math synthesis (handoffs dilute voice/rigor) |
| `T5_PARALLEL` | Parallel Swarm / Subagents | Independent concurrent workstreams, browser UI workflows, or sharded multi-module audits | Tightly coupled single-file edits |

---

## 2. Pre-Flight Protocol

Run this check before kicking off a non-trivial task, when explicitly asked which model to use, or before spawning subagents/parallel workers:

### Step 1 — Capture Runtime Context
Identify as many of these inputs as are visible in the current session:
- **Host:** `antigravity`, `claude-code`, `codex`, or `generic`
- **Current model & thinking/reasoning effort:** (`low`, `medium`, `high`, `extra_high`)
- **Task shape:** `qa`, `setup`, `small-edit`, `feature`, `debug`, `build`, `migration`, `refactor`, `architecture`, `audit`, `writing`, or `math`
- **Estimated scale:** rough file count, expected tool-call volume, and whether independent workstreams can run in parallel

### Step 2 — Check Catalog Freshness & Deprecations
Read `references/model-catalog.json` or run the bundled router script:

```bash
python3 scripts/route_task.py \
  --host <host> \
  --current-model "<active model>" \
  --thinking <low|medium|high|extra_high> \
  --task-type <task-type> \
  --files <count> \
  --tool-calls <estimate>
```

Add `--parallel` when independent slices or browser UI work can run concurrently, or `--json` for structured output.

- **Stale catalog or unknown model:** If `catalog_stale` is true (older than `stale_after_days`) or the active model is not listed in `references/model-catalog.json`, refresh the catalog from the host's `refresh_sources` URLs (using web search or live docs) and update `last_updated` before relying on model names.
- **Deprecated / leaving-soon model:** Always flag the replacement model from the catalog.

### Step 3 — Apply the Decision (Silent When Aligned)
Because a coding agent generally cannot flip the user's top-level model picker itself, follow two strict communication rules:

1. **If `ALIGNED`:** Say nothing about model selection and proceed directly with the user's task.
2. **If mismatched (`SWITCH_RECOMMENDED`, `DOWNGRADE_RECOMMENDED`, `UPGRADE_RECOMMENDED`, or `SWITCH_DEPRECATED`):** Emit a **2-line Pre-Flight Note** before executing heavy work:
   - **Line 1:** Current setup vs. recommended model/tier + one-sentence reason (e.g., quota/speed savings or reasoning depth).
   - **Line 2:** Exact host switch action (from `switch_instruction` in `references/model-catalog.json`) and ask whether to pause for the switch or continue as-is.
   - If the user declines or says "go ahead", respect their choice and do not repeat the prompt in the same task.

### Step 4 — Apply Directly to Subagents & Swarms
Whenever the agent itself controls child model selection (subagents, background workers, or parallel swarms), apply the tier mapping automatically without asking:
- **Browser / repetitive UI / log triage / sharded boilerplate** → `T1_FAST`
- **Scoped multi-file implementation workers** → `T2_BALANCED` (in isolated workspaces/branches)
- **Architecture review / final verification / hard debugging** → `T3_DEEP` or `inherit`

---

## 3. Keeping the Catalog Current

When the user asks to refresh the model catalog—or when `python3 scripts/route_task.py --check-freshness` reports `stale=True`:

1. Fetch current model lineups and deprecation notices from the `refresh_sources` listed per host in `references/model-catalog.json`.
2. Update each host's `models` list (`id`, `display_name`, `aliases`, `tier`, `thinking_levels`, `status`, and `replacement` for any retiring model).
3. Bump `last_updated` to today's ISO date (`YYYY-MM-DD`).
4. Run `python3 scripts/route_task.py --self-test` to verify the catalog schema and routing assertions pass.

---

## 4. Guardrails

- **Never nag on trivial turns:** Do not run or print pre-flight commentary for simple 1-turn questions unless the user asks for model advice or is running a deprecated model.
- **Never fabricate model names or pricing:** Only cite models present in `references/model-catalog.json` or verified live from official host documentation.
- **Separate planning from prose:** Do not recommend `T4_ORCHESTRATOR` for creative writing, long-form articles, or deep mathematical exposition—keep those on a single `T2_BALANCED` or `T3_DEEP` model.
- **Respect host capabilities:** On hosts without a built-in dynamic orchestrator (`supports_orchestrator: false`), recommend the host's manual two-phase `orchestrator_pattern` (plan with `T3_DEEP`, execute with `T2_BALANCED` or `T1_FAST`).
