"""
Judgment audit stamps for NGAME-CM (policy version + deep-agent run trail).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Optional

from ngame_env import repo_root

from . import read_policy_version

FRAUD_ANALYSIS_FILE = "NGAME_Fraud_Analysis.json"
MANAGEMENT_DASHBOARD_FILE = "management_dashboard.json"


def build_judgment_audit(llm_result: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Stable audit block: which playbook applied and how judgment ran."""
    audit: Dict[str, Any] = {
        "policy_version": read_policy_version(),
        "judgment_path": "classic",
    }
    if not llm_result or not isinstance(llm_result, dict):
        return audit

    audit["judgment_path"] = llm_result.get("judgment_path") or "classic"
    if llm_result.get("policy_version"):
        audit["policy_version"] = llm_result["policy_version"]
    if llm_result.get("run_id"):
        audit["run_id"] = llm_result["run_id"]
    if llm_result.get("run_dir"):
        audit["run_dir"] = llm_result["run_dir"]
    return audit


def attach_judgment_audit(fraud_doc: Dict[str, Any]) -> Dict[str, Any]:
    """Add top-level judgment_audit and mirror key fields into summary when present."""
    llm = fraud_doc.get("llm_result")
    audit = build_judgment_audit(llm if isinstance(llm, dict) else None)
    fraud_doc["judgment_audit"] = audit
    summary = fraud_doc.get("summary")
    if isinstance(summary, dict):
        summary["policy_version"] = audit["policy_version"]
        summary["judgment_path"] = audit["judgment_path"]
        if audit.get("run_id"):
            summary["deep_agent_run_id"] = audit["run_id"]
    return fraud_doc


def patch_management_dashboard(
    judgment_audit: Dict[str, Any],
    *,
    root: Optional[Path] = None,
) -> bool:
    """Merge judgment_audit into management_dashboard.json if it exists."""
    path = (Path(root) if root is not None else Path(repo_root())) / MANAGEMENT_DASHBOARD_FILE
    if not path.is_file():
        return False
    try:
        with path.open(encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict):
            data = {}
        data["judgment_audit"] = judgment_audit
        with path.open("w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, default=str)
            fh.write("\n")
        return True
    except Exception:
        return False


def judgment_audit_from_fraud_file(*, root: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    """Read judgment_audit (or build from llm_result) from NGAME_Fraud_Analysis.json."""
    path = (Path(root) if root is not None else Path(repo_root())) / FRAUD_ANALYSIS_FILE
    if not path.is_file():
        return None
    try:
        with path.open(encoding="utf-8") as fh:
            doc = json.load(fh)
        if not isinstance(doc, dict):
            return None
        if isinstance(doc.get("judgment_audit"), dict):
            return doc["judgment_audit"]
        llm = doc.get("llm_result")
        return build_judgment_audit(llm if isinstance(llm, dict) else None)
    except Exception:
        return None


def _fraud_file_matches_today(path: Path) -> bool:
    """Avoid stamping training-run journals with a stale fraud analysis file."""
    try:
        from ngame_cm_config import load_cm_config, local_now

        today = local_now(load_cm_config()).date().isoformat()
        with path.open(encoding="utf-8") as fh:
            doc = json.load(fh)
        if isinstance(doc, dict):
            for key in ("execution_time", "analysis_date"):
                raw = doc.get(key)
                if raw and str(raw)[:10] == today:
                    return True
    except Exception:
        pass
    try:
        import time

        return (time.time() - path.stat().st_mtime) < 7200
    except Exception:
        return False


def journal_extra_from_fraud_file(*, root: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    """Fields to merge into write_run_record(extra=...) after a fraud night."""
    base = Path(root) if root is not None else Path(repo_root())
    path = base / FRAUD_ANALYSIS_FILE
    if not path.is_file() or not _fraud_file_matches_today(path):
        return None
    audit = judgment_audit_from_fraud_file(root=root)
    if not audit:
        return None
    return {"judgment_audit": audit}