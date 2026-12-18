# `ngame_deep_agent` (optional judgment path)

Graceful upgrade for NGAME-CM: versioned playbooks on disk + per-case audit trail.
**Off by default** — customer release keeps the classic LLM one-shot path.

## Enable

```bash
export USE_DEEP_AGENT=1
# or: export NGAME_USE_DEEP_AGENT=1
```

When enabled, `NGameLLMAnalysisAgent.analyze_misappropriation_risks` routes here.
On failure it **falls back** to classic analysis.

## Layout

| Path | Role |
|------|------|
| `POLICY_VERSION` | Human-owned policy stamp (e.g. `2026-12-17.1`) |
| `AGENTS.md` | Standing rules prepended as prompt memory |
| `subagents.yaml` | Investigator / narrator recipes (for later subagent loop) |
| `skills/*/SKILL.md` | Investigation / FRP narrative procedures |
| `runner.py` | Opt-in entry: trail + policy-aware Ollama judgment |

Case outputs under `artifacts/runs/<run_id>/` (gitignored):

- `policy_version.txt`
- `steps.jsonl`
- `evidence/`
- `narrative.md`
- `judgment.json`

Playbooks are **not** regenerated per case.

## Live default

Without the env flag, daily judgment is unchanged classic
`ngame_llm_analysis_agent.py` (taxonomy → Ollama rating).

## Audit stamps (step 3)

When fraud analysis is saved (`NGAME_Fraud_Analysis.json`):

- Top-level `judgment_audit`: `policy_version`, `judgment_path`, optional `run_id` / `run_dir`
- Same block copied into `management_dashboard.json` when that file exists
- Scheduled / CLI / dashboard journals attach `judgment_audit` on successful exits
  (`logs/ngame_runs.jsonl`, `logs/ngame_last_run.json`)
