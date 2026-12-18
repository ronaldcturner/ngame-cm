# NGAME-CM — Windows mini PC: deep-agent upgrade (switch **off**)

**For:** Site IT / consultant updating an **already-running** PC (`Documents\ngame-cm`, daily scheduler on).

**Result:** New `ngame_deep_agent/` code on disk; **nightly behavior unchanged** (`USE_DEEP_AGENT` stays unset). **No** ngrok, OAuth, or `quickbooks_config.json` redo.

**When:** After last night’s run finished, **or** well before tonight’s — not during the scheduled pull.

**Tool:** PowerShell (repo root: `%USERPROFILE%\Documents\ngame-cm`).

---

## 1 — Sync code with GitHub

```powershell
cd $env:USERPROFILE\Documents\ngame-cm
git fetch origin
git reset --hard origin/main
git status
```

**Expect:** `Your branch is up to date with 'origin/main'`. Red **untracked** file names are normal (matrix, logs, config). **No** “changes to be committed.”

**Do not** `git commit` on the mini PC.

---

## 2 — Python dependencies

```powershell
cd $env:USERPROFILE\Documents\ngame-cm
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Finish with no errors.

---

## 3 — Reload scheduler and dashboard

**Sign out of Windows, then sign back in** (same user). Startup restarts NGAME.

- Do **not** add `USE_DEEP_AGENT` to `start-scheduler.bat` or system environment.
- **Defer** any Ollama app update until after tonight’s run and a quiet window.

---

## 4 — Verify

```powershell
cd $env:USERPROFILE\Documents\ngame-cm
dir ngame_deep_agent
Test-Path .\quickbooks_config.json
```

**Expect:** `ngame_deep_agent` shows subfolders and files; `True` for the config path.

Open pinned dashboard: `http://localhost:5001/dashboard` — four status lines and graph look normal.

---

## 5 — After tonight’s scheduled run

Check **Last run** / **Last result** on the dashboard. OK or LOW/MEDIUM/HIGH as usual means the upgrade is confirmed. No further steps for classic (switch-off) operation.

---

## Pilot later (not for routine production)

Only in a **manual** test shell, not on Startup scheduler: `USE_DEEP_AGENT=1`. See `ngame_deep_agent/README.md`.

---

## If something goes wrong

Restore repo to remote (site data still gitignored):

```powershell
cd $env:USERPROFILE\Documents\ngame-cm
git fetch origin
git reset --hard origin/main
```

Sign out/in again. Paste `git status` output to the app owner if pull/reset fails.