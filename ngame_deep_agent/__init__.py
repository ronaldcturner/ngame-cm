"""
NGAME deep-agent package (optional judgment path).

Opt in with USE_DEEP_AGENT=1 or NGAME_USE_DEEP_AGENT=1.
Default live path remains classic one-shot analysis in ngame_llm_analysis_agent.py.
"""

from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
POLICY_VERSION_PATH = PACKAGE_DIR / "POLICY_VERSION"


def read_policy_version() -> str:
    """Return the human-owned policy version string (stripped)."""
    return POLICY_VERSION_PATH.read_text(encoding="utf-8").strip()


__all__ = ["PACKAGE_DIR", "POLICY_VERSION_PATH", "read_policy_version"]
