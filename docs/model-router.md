<div align="center">

<p>
  <a href="../README.md"><strong>← Back to Agent Skills</strong></a> &nbsp;·&nbsp;
  <a href="../skills/model-router/SKILL.md"><strong>View SKILL.md</strong></a>
</p>

# `model-router`

*Pre-flight model and execution-mode advisor that matches task shape, tool-call scale, and live host catalogs to the right model tier or orchestrator before heavy work begins.*

</div>

---

## Origin

Born from a hindsight audit of real coding, migration, writing, and troubleshooting sessions across multi-hundred-tool-call workflows. Two full-stack production builds and cloud migrations alone consumed over 1,100 tool calls on a single frontier model end-to-end—where dynamic planner/executor orchestration would have cut quota and wall-clock time—while short MCP/Docker fixes burned high-reasoning quota unnecessarily, and long-form math/editorial writing benefited from staying on one cohesive model.

Distilling those patterns into a cross-agent meta-skill ensures every project starts with a fast, low-friction pre-flight check without hardcoding fast-changing model version names.

## What It Does

- Maps any upcoming task onto **five timeless capability tiers** (`T1_FAST`, `T2_BALANCED`, `T3_DEEP`, `T4_ORCHESTRATOR`, `T5_PARALLEL`) so core routing logic never goes stale.
- Reads live host lineups, thinking/reasoning levels, and deprecation flags from a refreshable `references/model-catalog.json` covering **Google Antigravity**, **Claude Code**, **OpenAI Codex CLI**, and a generic fallback.
- Provides a zero-dependency CLI (`scripts/route_task.py`) that evaluates current model configuration against task shape, checks catalog freshness (`stale_after_days`), flags `leaving_soon`/`deprecated` models, and outputs a crisp recommendation only when mismatched.
- Directly guides model choices when the agent spawns subagents or parallel swarm workers.

## What Was Tested

- Verified deterministic routing across 6 core scenarios via `python3 skills/model-router/scripts/route_task.py --self-test`:
  - Heavy multi-file build on a solo balanced/high model → recommends `T4_ORCHESTRATOR`
  - Short setup/troubleshooting on a high-reasoning model → recommends downgrading to `T1_FAST`
  - Long-form writing/math on a deep model → stays `ALIGNED` (avoids orchestrator handoff)
  - Retiring model (`leaving_soon`) → flags `SWITCH_DEPRECATED` with replacement
  - Cross-agent routing on Claude Code and Codex CLI (downgrade and upgrade paths)
- Verified catalog freshness check (`--check-freshness`), JSON output (`--json`), and full `scripts/validate-skills.py --strict` compliance.

## Known Limits

- **Cannot flip the host UI dropdown automatically:** In standard interactive sessions, the agent can only advise the user to switch the top-level session model (though it can apply tier choices directly when spawning subagents or swarm workers).
- **Catalog requires periodic refresh:** `references/model-catalog.json` ships with a snapshot verified on the date below and flags itself stale after 30 days so the agent can refresh it from the official `refresh_sources` URLs.
- **No external dependencies:** Uses Python 3 standard library only; no API keys or environment variables required.

## Status

- **Last verified:** 2026-12-20
- **Verified against:** Antigravity, Claude Code, and Codex CLI model lineups; `scripts/validate-skills.py --strict`
- **Hosts:** agent-agnostic

## Use This Skill

```bash
npx skills add Laksh-star/agent-skills
```
