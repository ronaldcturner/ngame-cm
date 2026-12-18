---
name: write-frp-narrative
description: >
  Turn investigation findings into an FRP-readable narrative and finalize the
  structured rating fields for NGAME management warnings. Use after investigate-anomaly.
---

# Write FRP narrative (stub)

**Status:** migration step 1 stub — not executed by the live pipeline yet.

## When to use

After investigation evidence exists for the escalated account(s) in the run folder.

## Required inputs

- Investigation findings / `risk_indicators` from the current run
- Active `POLICY_VERSION`
- Run artifact directory: `artifacts/runs/<run_id>/`

## Steps

1. Read investigation artifacts for the account.
2. Delegate polish to `compliance_narrator` when the runner supports it.
3. Write `artifacts/runs/<run_id>/narrative.md` (case-specific; may cover multiple accounts).
4. Ensure final JSON judgment fields match today's LLM agent contract:
   - `risk_level`, `confidence`, `misappropriation_types`, `risk_indicators`, `explanation`
5. Confirm `policy_version` is recorded alongside the judgment.

## Do not

- Change risk without citing investigation indicators
- Introduce types outside `Asset_Misappropriation.ttl`
- Treat this skill as a substitute for `ngame_management_warning_agent` (FRP packaging stays there)
