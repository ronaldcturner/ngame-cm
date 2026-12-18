# Windows mini PC cookbook — deep-agent code, switch unset (no behavior change)

**Audience:** Consultant / site IT updating an **already-running** NGAME-CM Windows mini PC (e.g. daily 6:00 PM snapshots for many weeks).

**Goal:** Install the new `ngame_deep_agent/` code and related fixes from GitHub **`main`**, with **`USE_DEEP_AGENT` unset**, so nightly behavior stays **classic** — same Ollama judgment path as today.

**You should not need to redo:** ngrok tunneling, QuickBooks OAuth Connect, Production app keys, or `quickbooks_config.json` — if you only update tracked repo files and leave gitignored secrets/config alone.

Companion: `ngame_deep_agent/README.md`, pilot note in `NGAME_CM_INSTALLATION_GUIDE_PC.md` §21, `IMPLEMENTATION_GUIDE.md` §6.

---

## What changes vs what does not

| Item | After this cookbook |
|------|---------------------|
| Nightly 6:00 PM pipeline | **Unchanged** (classic path) |
| `USE_DEEP_AGENT` | **Unset** — do not add to scheduler or system env |
| `quickbooks_config.json`, matrix, journals, logs | **Untouched** by `git pull` (gitignored) |
| New folder on disk | `ngame_deep_agent/` (+ optional empty `artifacts/runs/` when pilot runs later) |
| ngrok / OAuth / company ID | **Not required** for this upgrade |

---

## Before you start

| Check | Why |
|--------|-----|
| Site folder | Typically `C:\Users\<you>\Documents\ngame-cm` |
| Timing | Prefer **after** today’s scheduled run **finished** (status panel / journal shows today OK), **or** **well before** run hour — **not** while `ngame_dual_mode.py` is running |
| Pilot switch | Confirm `start-scheduler.bat` has **no** `USE_DEEP_AGENT` |
| Backup (optional) | Copy whole `ngame-cm`, or at least `quickbooks_config.json`, `ngame_cm_config.json`, `NGAME_Training_Matrix.xlsx`, `logs\` |

---

## Step 1 — Confirm the pilot switch stays off

Open `Documents\ngame-cm\start-scheduler.bat`. It should set `NGAME_UNATTENDED=1` only.

- Do **not** add `USE_DEEP_AGENT` or `NGAME_USE_DEEP_AGENT` to `start-scheduler.bat`, Startup shortcuts, or Windows environment variables.
- Routine production and teaming installs keep the switch **unset**.

---

## Step 2 — Update code from GitHub (secrets-safe)

Use **PowerShell** (not Command Prompt, not Git Bash):

```powershell
cd $env:USERPROFILE\Documents\ngame-cm
git status
```

If **tracked** files show local edits you need to keep, stop and resolve before pulling. On a live mini PC, local state is usually only gitignored files.

**Full update (typical if the PC tracks `main` and has no local commits):**

```powershell
git fetch origin
git pull origin main
```

**Surgical update** (if you prefer not to merge, or your site guide says fetch + checkout by path):

```powershell
git fetch origin
git checkout origin/main -- ngame_deep_agent ngame_llm_analysis_agent.py ngame_fraud_analysis_flow_manager.py ngame_dual_mode.py ngame_pipeline_guard.py ngame_scheduler.py ngame_ui/app-simple.py .gitignore IMPLEMENTATION_GUIDE.md NGAME_CM_INSTALLATION_GUIDE_PC.md NGAME_CM_DEEP_AGENT_WINDOWS_UPGRADE_COOKBOOK.md
```

Neither approach replaces gitignored config (`quickbooks_config.json`, notify secrets, matrix, etc.).

---

## Step 3 — Refresh Python dependencies

```powershell
cd $env:USERPROFILE\Documents\ngame-cm
.venv\Scripts\Activate.ps1
python -m pip install rdflib pyyaml requests python-quickbooks intuit-oauth
```

Or install the full product lists:

```powershell
python -m pip install -r requirements.txt
python -m pip install -r ngame_ui\requirements.txt
```

With the switch **off**, you do **not** need LangGraph / deepagents. No new API keys.

If `ngame_llm_analysis_agent.py` default model does not match `ollama list`, either edit `self.model_name` per install guide Step 21 or set for manual tests only:

```powershell
$env:NGAME_OLLAMA_MODEL = "<tag-from-ollama-list>"
```

Do **not** require that env var for the nightly scheduler unless you changed the on-disk default intentionally.

---

## Step 4 — Reload scheduler and dashboard (new code loads into memory)

Long-running `pythonw.exe` processes keep **old code** until restarted. Restart **only when no daily pull is in progress**, and prefer **before** the scheduled hour.

**Option A — Recommended (least surprise)**  
After a **successful** nightly run, **sign out and sign back in** (or reboot). Startup reloads **NGAME Scheduler** and **NGAME Dashboard**. Leave the PC powered; avoid signing out during the scheduled run window.

**Option B — Same day, before run hour**  
1. Confirm the last run completed and nothing is in progress.  
2. Task Manager → end only `pythonw.exe` rows whose command line contains `ngame_scheduler.py` (and optionally `app-simple.py` for the dashboard).  
3. Let Startup restart them, or sign out/in.

Do **not** stop the scheduler **during** the QuickBooks extraction window.

---

## Step 5 — Verify

```powershell
cd $env:USERPROFILE\Documents\ngame-cm
dir ngame_deep_agent
type ngame_deep_agent\POLICY_VERSION
```

Config still present:

```powershell
Test-Path .\quickbooks_config.json
Get-Content .\ngame_cm_config.json | Select-String enabled, run_hour
```

Optional import smoke (no QuickBooks call):

```powershell
.venv\Scripts\Activate.ps1
python -c "from ngame_deep_agent import read_policy_version; print(read_policy_version())"
```

After the **next** successful fraud night, you may see `judgment_audit` in `NGAME_Fraud_Analysis.json` with `judgment_path: classic`. With the switch off, `artifacts/runs/` should not grow from scheduled runs.

---

## What you are not doing

| Action | Required for this cookbook? |
|--------|------------------------------|
| ngrok / OAuth / Connect again | **No** |
| Replace `quickbooks_config.json` | **No** |
| Set `USE_DEEP_AGENT=1` on the scheduler | **No** |
| Rebuild the 30-day training matrix | **No** |
| Change `enabled` / `run_hour_local` in `ngame_cm_config.json` | **No** (confirm only) |

---

## Rollback

```powershell
cd $env:USERPROFILE\Documents\ngame-cm
git log -5 --oneline
git checkout <commit-before-upgrade> -- .
```

Or restore from a folder backup. OAuth and site config files were never in git and remain on disk.

Sign out/in afterward so processes reload the rolled-back code.

---

## Later — pilot on this PC only (not routine 6:00 PM production)

When you deliberately trial the deep-agent path:

```powershell
$env:USE_DEEP_AGENT = "1"
$env:NGAME_OLLAMA_MODEL = "<tag-from-ollama-list>"
python ngame_llm_analysis_agent.py
```

Use a **manual** PowerShell session or a **separate** test batch file — **not** the daily Startup scheduler — until you explicitly promote pilot to production policy.

See `ngame_deep_agent/README.md` for artifacts under `artifacts/runs/<run_id>/` and audit fields when fraud JSON is saved.

---

## Reference — install guide tension

- Initial install text: a machine already in production should not casually `git pull` mid-soak without a plan.  
- **After go-live:** `NGAME_CM_INSTALLATION_GUIDE_PC.md` § *After you leave — updating later* describes `git pull` + `pip install` + sign-out/in to reload Startup.

This cookbook is the **deep-agent-specific** slice of that update path with **`USE_DEEP_AGENT` unset**.