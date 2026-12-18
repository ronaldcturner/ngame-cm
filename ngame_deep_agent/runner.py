#!/usr/bin/env python3
"""
NGAME deep-agent runner.

When USE_DEEP_AGENT is on, creates a per-case audit trail, loads versioned
policy (AGENTS.md / skills), and runs judgment via the same Ollama client as
the classic LLM agent — with standing rules prepended to the prompt.

Full LangGraph/deepagents subagent loops come later; this step wires the
opt-in adapter and policy-stamped trail without changing the default path.
"""

from __future__ import annotations

import json
import logging
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import PACKAGE_DIR, read_policy_version

logger = logging.getLogger(__name__)

ARTIFACTS_ROOT = PACKAGE_DIR.parent / "artifacts" / "runs"

# Env flags (default off). Either name enables the path.
_ENV_FLAGS = ("USE_DEEP_AGENT", "NGAME_USE_DEEP_AGENT")


class DeepAgentNotEnabledError(RuntimeError):
    """Raised when the deep-agent path is invoked while the opt-in flag is off."""


def is_deep_agent_enabled() -> bool:
    """Return True when the opt-in deep-agent judgment path is requested."""
    for name in _ENV_FLAGS:
        if os.environ.get(name, "").strip().lower() in ("1", "true", "yes"):
            return True
    return False


def policy_paths() -> Dict[str, Path]:
    """Return paths to versioned policy artifacts in this package."""
    return {
        "package_dir": PACKAGE_DIR,
        "policy_version_file": PACKAGE_DIR / "POLICY_VERSION",
        "agents_md": PACKAGE_DIR / "AGENTS.md",
        "subagents_yaml": PACKAGE_DIR / "subagents.yaml",
        "skills_dir": PACKAGE_DIR / "skills",
        "investigate_skill": PACKAGE_DIR / "skills" / "investigate-anomaly" / "SKILL.md",
        "narrative_skill": PACKAGE_DIR / "skills" / "write-frp-narrative" / "SKILL.md",
    }


def describe_policy() -> Dict[str, Any]:
    """Inventory policy files for diagnostics (no LLM)."""
    paths = policy_paths()
    missing = [key for key, path in paths.items() if key != "package_dir" and not path.exists()]
    return {
        "policy_version": read_policy_version(),
        "enabled": is_deep_agent_enabled(),
        "wired": True,
        "paths": {key: str(path) for key, path in paths.items()},
        "missing": missing,
        "artifacts_root": str(ARTIFACTS_ROOT),
    }


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _load_policy_memory() -> str:
    """Concatenate standing rules + skill stubs for prompt memory."""
    paths = policy_paths()
    parts: List[str] = []
    for key in ("agents_md", "investigate_skill", "narrative_skill"):
        path = paths[key]
        if path.exists():
            parts.append(f"===== {path.name} ({path.parent.name}) =====\n{_read_text(path).strip()}")
    return "\n\n".join(parts)


def _new_run_id(explicit: Optional[str] = None) -> str:
    if explicit:
        safe = re.sub(r"[^A-Za-z0-9._-]+", "_", explicit).strip("_")
        return safe or datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _prepare_run_dir(run_id: str, policy_version: str) -> Path:
    run_dir = ARTIFACTS_ROOT / run_id
    evidence_dir = run_dir / "evidence"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "policy_version.txt").write_text(policy_version + "\n", encoding="utf-8")
    steps_path = run_dir / "steps.jsonl"
    if not steps_path.exists():
        steps_path.write_text("", encoding="utf-8")
    return run_dir


def _append_step(run_dir: Path, event: str, **payload: Any) -> None:
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "event": event,
        **payload,
    }
    with (run_dir / "steps.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, default=str) + "\n")


def _create_policy_aware_prompt(
    llm_agent: Any,
    account_info: str,
    taxonomy_info: str,
    policy_memory: str,
    policy_version: str,
) -> str:
    base = llm_agent._create_analysis_prompt(account_info, taxonomy_info)
    return (
        f"Standing policy (version {policy_version}) — follow these rules:\n"
        f"{policy_memory}\n\n"
        f"---\n"
        f"{base.strip()}\n"
    )


def analyze_misappropriation_risks(
    account_mappings: List[Dict[str, Any]],
    taxonomy_file: str,
    *,
    run_id: Optional[str] = None,
    llm_agent: Optional[Any] = None,
) -> Dict[str, Any]:
    """
    Policy-stamped judgment entry point (same I/O shape as the classic LLM agent).

    Requires USE_DEEP_AGENT / NGAME_USE_DEEP_AGENT. Uses the classic agent's
    Ollama + taxonomy helpers; prepends versioned AGENTS.md / skills as memory.
    """
    policy_version = read_policy_version()
    if not is_deep_agent_enabled():
        return {
            "success": False,
            "enabled": False,
            "wired": True,
            "error": (
                "Deep-agent path is wired but not enabled. "
                "Set USE_DEEP_AGENT=1 (or NGAME_USE_DEEP_AGENT=1) to opt in."
            ),
            "policy_version": policy_version,
            "taxonomy_file": taxonomy_file,
            "run_id": run_id,
            "analysis_timestamp": datetime.now(timezone.utc).isoformat(),
        }

    if llm_agent is None:
        # Late import avoids circular import at package load time.
        from ngame_llm_analysis_agent import NGameLLMAnalysisAgent

        llm_agent = NGameLLMAnalysisAgent()

    resolved_run_id = _new_run_id(run_id)
    run_dir = _prepare_run_dir(resolved_run_id, policy_version)
    policy_memory = _load_policy_memory()

    _append_step(
        run_dir,
        "run_started",
        policy_version=policy_version,
        taxonomy_file=taxonomy_file,
        account_mapping_count=len(account_mappings or []),
    )

    try:
        matches: List[Dict[str, Any]] = []
        risk_assessments: List[Dict[str, Any]] = []
        accounts_to_analyze = [
            (mapping.get("transaction_type"), account)
            for mapping in (account_mappings or [])
            for account in (mapping.get("accounts") or [])
        ]

        taxonomy: Dict[str, Any] = {}
        if accounts_to_analyze:
            taxonomy = llm_agent._load_misappropriation_taxonomy(taxonomy_file)
            if not taxonomy:
                error = f"Failed to load misappropriation taxonomy from {taxonomy_file}"
                _append_step(run_dir, "run_failed", error=error)
                return {
                    "success": False,
                    "enabled": True,
                    "wired": True,
                    "error": error,
                    "policy_version": policy_version,
                    "run_id": resolved_run_id,
                    "run_dir": str(run_dir),
                    "analysis_timestamp": datetime.now(timezone.utc).isoformat(),
                }

        for transaction_type, account in accounts_to_analyze:
            account_name = account.get("name", "unknown")
            _append_step(
                run_dir,
                "account_analysis_started",
                account_name=account_name,
                transaction_type=transaction_type,
            )

            account_info = llm_agent._prepare_account_info(account, transaction_type)
            taxonomy_info = llm_agent._prepare_taxonomy_info(taxonomy)
            prompt = _create_policy_aware_prompt(
                llm_agent,
                account_info,
                taxonomy_info,
                policy_memory,
                policy_version,
            )

            evidence_path = (
                run_dir / "evidence" / f"{re.sub(r'[^A-Za-z0-9._-]+', '_', account_name)}.txt"
            )
            evidence_path.write_text(
                f"policy_version: {policy_version}\n"
                f"transaction_type: {transaction_type}\n\n"
                f"{account_info}\n",
                encoding="utf-8",
            )

            llm_response = llm_agent._query_ollama_llm(prompt)
            if not llm_response.get("success"):
                _append_step(
                    run_dir,
                    "account_analysis_failed",
                    account_name=account_name,
                    error=llm_response.get("error"),
                )
                continue

            parsed = llm_agent._parse_llm_response(
                llm_response["response"], account, taxonomy
            )
            matches.extend(parsed.get("matches") or [])
            if parsed.get("risk_assessment"):
                risk_assessments.append(parsed["risk_assessment"])
            _append_step(
                run_dir,
                "account_analysis_completed",
                account_name=account_name,
                risk_level=(parsed.get("risk_assessment") or {}).get("risk_level"),
                matches_count=len(parsed.get("matches") or []),
            )

        overall_risk = llm_agent._calculate_overall_risk(risk_assessments)
        narrative_lines = [
            f"# NGAME deep-agent narrative",
            f"",
            f"- policy_version: `{policy_version}`",
            f"- run_id: `{resolved_run_id}`",
            f"- overall_risk: **{overall_risk.get('risk_level', 'UNKNOWN')}**",
            f"- assessments: {overall_risk.get('total_assessments', 0)}",
            f"",
        ]
        for assessment in risk_assessments:
            narrative_lines.append(
                f"## {assessment.get('account_name', 'account')} — {assessment.get('risk_level', 'UNKNOWN')}"
            )
            narrative_lines.append("")
            narrative_lines.append(assessment.get("explanation") or "(no explanation)")
            narrative_lines.append("")
        (run_dir / "narrative.md").write_text("\n".join(narrative_lines), encoding="utf-8")

        result = {
            "success": True,
            "enabled": True,
            "wired": True,
            "judgment_path": "deep_agent",
            "matches": matches,
            "risk_assessments": risk_assessments,
            "overall_risk": overall_risk,
            "policy_version": policy_version,
            "run_id": resolved_run_id,
            "run_dir": str(run_dir),
            "analysis_timestamp": datetime.now(timezone.utc).isoformat(),
        }
        (run_dir / "judgment.json").write_text(
            json.dumps(result, indent=2, default=str),
            encoding="utf-8",
        )
        _append_step(
            run_dir,
            "run_completed",
            overall_risk=overall_risk.get("risk_level"),
            matches_count=len(matches),
        )
        logger.info(
            "ngame_deep_agent.runner: completed run_id=%s policy_version=%s risk=%s",
            resolved_run_id,
            policy_version,
            overall_risk.get("risk_level"),
        )
        return result

    except Exception as exc:
        logger.exception("ngame_deep_agent.runner: failed")
        _append_step(run_dir, "run_failed", error=str(exc))
        return {
            "success": False,
            "enabled": True,
            "wired": True,
            "error": str(exc),
            "policy_version": policy_version,
            "run_id": resolved_run_id,
            "run_dir": str(run_dir),
            "analysis_timestamp": datetime.now(timezone.utc).isoformat(),
        }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    info = describe_policy()
    print(f"policy_version={info['policy_version']}")
    print(f"enabled={info['enabled']} wired={info['wired']}")
    print(f"missing={info['missing']}")
    for key, path in info["paths"].items():
        print(f"  {key}: {path}")
