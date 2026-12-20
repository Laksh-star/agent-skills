#!/usr/bin/env python3
"""Pre-flight model & execution-mode router for coding agents.

Stdlib only. Evaluates current model configuration, catalog freshness,
deprecation status, and task shape to recommend whether to stay on the
current model, switch tiers/orchestrator, or use parallel subagents.

Examples:
    python3 scripts/route_task.py --host antigravity \\
        --current-model "Gemini 4 Neon" --thinking high \\
        --task-type build --files 18 --tool-calls 80

    python3 scripts/route_task.py --check-freshness
    python3 scripts/route_task.py --self-test
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path

DEFAULT_CATALOG = Path(__file__).resolve().parent.parent / "references" / "model-catalog.json"

TASK_TYPES = (
    "qa",
    "setup",
    "small-edit",
    "feature",
    "debug",
    "build",
    "migration",
    "refactor",
    "architecture",
    "audit",
    "writing",
    "math",
)


def load_catalog(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def catalog_age_days(catalog: dict, today: date | None = None) -> tuple[int, bool]:
    today = today or date.today()
    updated = datetime.strptime(catalog["last_updated"], "%Y-%m-%d").date()
    age = (today - updated).days
    stale = age > int(catalog.get("stale_after_days", 30))
    return age, stale


def normalize(text: str) -> str:
    return " ".join(text.lower().replace("_", " ").replace("-", " ").split())


def find_model(host_cfg: dict, query: str | None) -> dict | None:
    if not query:
        return None
    q = normalize(query)
    for m in host_cfg.get("models", []):
        candidates = [m["id"], m["display_name"], *m.get("aliases", [])]
        if any(normalize(c) == q for c in candidates):
            return m
    for m in host_cfg.get("models", []):
        candidates = [m["id"], m["display_name"], *m.get("aliases", [])]
        if any(q in normalize(c) or normalize(c) in q for c in candidates):
            return m
    return None


def recommend_tier(task_type: str, files: int, tool_calls: int, parallel: bool) -> tuple[str, str]:
    if task_type in ("writing", "math"):
        return (
            "T3_DEEP" if tool_calls >= 15 else "T2_BALANCED",
            "Synthesis, math, and editorial prose lose voice/rigor under automated executor handoffs; keep on one cohesive model.",
        )
    if task_type in ("architecture", "audit"):
        return (
            "T3_DEEP",
            "High-judgment design and auditing benefit from uninterrupted frontier reasoning.",
        )
    if task_type in ("build", "migration", "refactor") and (tool_calls >= 30 or files >= 8):
        return (
            "T4_ORCHESTRATOR",
            "High tool-call edit/build/test loops save quota and wall-clock time when planning and execution are split.",
        )
    if task_type in ("qa", "setup", "small-edit") and tool_calls < 20 and files <= 3:
        return (
            "T1_FAST",
            "Short diagnostics, setup, and localized edits finish faster and cheaper on a fast utility model.",
        )
    if parallel and files >= 6:
        return (
            "T5_PARALLEL",
            "Independent workstreams across many files benefit from parallel workers or subagents.",
        )
    return (
        "T2_BALANCED",
        "Everyday multi-step coding and debugging sit in the balanced workhorse sweet spot.",
    )


def pick_host_model(host_cfg: dict, tier: str) -> tuple[dict | None, str | None]:
    active = [m for m in host_cfg.get("models", []) if m.get("status") == "active"]
    for m in active:
        if m.get("tier") == tier:
            return m, None
    for m in active:
        if tier in m.get("secondary_tiers", []):
            return m, host_cfg.get("orchestrator_pattern")
    if tier == "T4_ORCHESTRATOR":
        for m in active:
            if m.get("tier") == "T2_BALANCED":
                return m, host_cfg.get("orchestrator_pattern")
    if tier == "T5_PARALLEL":
        for m in active:
            if m.get("tier") in ("T4_ORCHESTRATOR", "T2_BALANCED"):
                return m, "Use parallel subagents or swarm workers with isolated workspaces."
    return (active[0] if active else None), None


def evaluate(args: argparse.Namespace, catalog: dict) -> dict:
    host_key = args.host if args.host in catalog["hosts"] else "generic"
    host_cfg = catalog["hosts"][host_key]
    age_days, is_stale = catalog_age_days(catalog)

    tier, rationale = recommend_tier(args.task_type, args.files, args.tool_calls, args.parallel)
    target_model, workflow_note = pick_host_model(host_cfg, tier)
    current = find_model(host_cfg, args.current_model)

    warnings: list[str] = []
    if is_stale:
        warnings.append(
            f"Catalog is {age_days} days old (last_updated: {catalog['last_updated']}); refresh from host docs."
        )
    if current and current.get("status") in ("leaving_soon", "deprecated"):
        rep = current.get("replacement", "an active tier model")
        warnings.append(
            f"Current model '{current['display_name']}' is marked {current['status']}; migrate to '{rep}'."
        )
    if args.current_model and not current:
        warnings.append(
            f"Current model '{args.current_model}' is not in catalog for host '{host_key}'; consider refreshing catalog."
        )

    status = "ALIGNED"
    if current and target_model:
        current_tiers = {current.get("tier"), *current.get("secondary_tiers", [])}
        if current.get("status") in ("leaving_soon", "deprecated"):
            status = "SWITCH_DEPRECATED"
        elif tier == "T4_ORCHESTRATOR" and host_cfg.get("supports_orchestrator") and current["id"] != target_model["id"]:
            status = "SWITCH_RECOMMENDED"
        elif tier == "T1_FAST" and (
            current.get("tier") == "T3_DEEP"
            or (current.get("tier") == "T2_BALANCED" and args.thinking in ("high", "extra_high"))
        ):
            status = "DOWNGRADE_RECOMMENDED"
        elif tier == "T3_DEEP" and current.get("tier") == "T1_FAST":
            status = "UPGRADE_RECOMMENDED"
        elif tier not in current_tiers and current["id"] != target_model["id"]:
            status = "SWITCH_RECOMMENDED"
    elif target_model:
        status = "RECOMMENDATION"

    parallel_note = None
    if args.parallel and tier != "T5_PARALLEL":
        parallel_note = "Parallel work detected: delegate independent slices or browser/UI work to subagents or swarm workers."

    return {
        "host": host_key,
        "host_display": host_cfg["display_name"],
        "status": status,
        "current_model": current["display_name"] if current else args.current_model,
        "current_thinking": args.thinking,
        "recommended_tier": tier,
        "recommended_tier_label": catalog["tiers"][tier]["label"],
        "recommended_model": target_model["display_name"] if target_model else None,
        "rationale": rationale,
        "workflow_note": workflow_note or parallel_note,
        "switch_instruction": host_cfg["switch_instruction"],
        "catalog_age_days": age_days,
        "catalog_stale": is_stale,
        "warnings": warnings,
    }


def run_self_test(catalog: dict) -> int:
    cases = [
        ("antigravity", "Gemini 4 Neon", "high", "build", 20, 120, False, "SWITCH_RECOMMENDED", "T4_ORCHESTRATOR"),
        ("antigravity", "Gemini 4 Neon", "high", "setup", 1, 10, False, "DOWNGRADE_RECOMMENDED", "T1_FAST"),
        ("antigravity", "Gemini 4 Neon", "high", "writing", 2, 25, False, "ALIGNED", "T3_DEEP"),
        ("antigravity", "Gemini 4 Argon", "medium", "feature", 3, 15, False, "SWITCH_DEPRECATED", "T2_BALANCED"),
        ("claude-code", "Claude Opus 5.5", "high", "setup", 1, 8, False, "DOWNGRADE_RECOMMENDED", "T1_FAST"),
        ("codex", "GPT-6 Luna", "low", "architecture", 5, 20, False, "UPGRADE_RECOMMENDED", "T3_DEEP"),
    ]
    for host, cur, thk, ttype, files, calls, par, exp_status, exp_tier in cases:
        ns = argparse.Namespace(
            host=host,
            current_model=cur,
            thinking=thk,
            task_type=ttype,
            files=files,
            tool_calls=calls,
            parallel=par,
        )
        res = evaluate(ns, catalog)
        assert res["status"] == exp_status, f"Expected {exp_status}, got {res['status']} for {cases}"
        assert res["recommended_tier"] == exp_tier, f"Expected {exp_tier}, got {res['recommended_tier']}"
    print(f"Self-test passed ({len(cases)} scenarios verified).")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG, help="Path to model-catalog.json")
    ap.add_argument("--host", default="generic", help="Agent host: antigravity, claude-code, codex, or generic")
    ap.add_argument("--current-model", default=None, help="Currently selected model name or id")
    ap.add_argument("--thinking", default="medium", choices=("low", "medium", "high", "extra_high"), help="Current thinking/reasoning effort")
    ap.add_argument("--task-type", default="feature", choices=TASK_TYPES, help="Primary shape of the upcoming task")
    ap.add_argument("--files", type=int, default=3, help="Estimated number of files touched")
    ap.add_argument("--tool-calls", type=int, default=15, help="Estimated tool-call volume")
    ap.add_argument("--parallel", action="store_true", help="Whether task has independent parallelizable workstreams")
    ap.add_argument("--check-freshness", action="store_true", help="Only report catalog age and staleness")
    ap.add_argument("--self-test", action="store_true", help="Run built-in routing assertions")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args()

    catalog = load_catalog(args.catalog)
    if args.self_test:
        return run_self_test(catalog)
    if args.check_freshness:
        age, stale = catalog_age_days(catalog)
        print(f"Catalog last_updated={catalog['last_updated']} age_days={age} stale={stale}")
        return 0

    result = evaluate(args, catalog)
    if args.json:
        print(json.dumps(result, indent=2))
        return 0

    print(f"[{result['status']}] Host: {result['host_display']} | Tier: {result['recommended_tier_label']} ({result['recommended_tier']})")
    if result["recommended_model"]:
        print(f"Recommended model: {result['recommended_model']}")
    print(f"Why: {result['rationale']}")
    if result["workflow_note"]:
        print(f"Workflow: {result['workflow_note']}")
    if result["status"] != "ALIGNED":
        print(f"How to switch: {result['switch_instruction']}")
    for w in result["warnings"]:
        print(f"Warning: {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
