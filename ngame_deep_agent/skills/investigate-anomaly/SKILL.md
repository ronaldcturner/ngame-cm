---
name: investigate-anomaly
description: >
  Investigate an escalated NGAME account anomaly against the asset-misappropriation
  taxonomy. Use when statistical agents have mapped top transaction-type anomalies
  to Chart of Accounts accounts and a structured risk judgment is required.
---

# Investigate anomaly (stub)

**Status:** migration step 1 stub — not executed by the live pipeline yet.

## When to use

After `ngame_account_mapping_agent` (or dual-mode equivalent) has produced
account mappings for top anomalies. Do **not** use for routine CPI scoring.

## Required inputs

- Account mapping slice (name, type, transaction type, balance / description as available)
- Path to `Asset_Misappropriation.ttl` (or equivalent taxonomy for the run)
- Run artifact directory: `artifacts/runs/<run_id>/`
- Active `POLICY_VERSION`

## Steps

1. Confirm the account is an escalation target (already selected upstream).
2. Load taxonomy class names; prefer exact labels from the ontology file.
3. Delegate detailed gathering to the `investigator` subagent when the runner supports it.
4. Write evidence notes under `artifacts/runs/<run_id>/evidence/`.
5. Append investigation steps to `artifacts/runs/<run_id>/steps.jsonl`.
6. Propose `risk_level`, `confidence`, `misappropriation_types`, and `risk_indicators`.

## Do not

- Regenerate or edit `AGENTS.md`, skills, or `subagents.yaml` during a case run
- Invent taxonomy types not present in the ontology
- Bypass recording `policy_version` on the trail
