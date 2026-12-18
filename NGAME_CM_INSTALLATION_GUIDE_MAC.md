# NGAME-CM — Installation Guide (macOS only)

**Status:** Separate Mac guide. **Not** the first production host. The first production machine is the Windows mini PC, and that install uses `NGAME_CM_INSTALLATION_GUIDE_PC.md` only. Do not follow this file on that PC.

**LaunchAgent steps (dashboard and scheduler) are untested draft.** They are written so a Mac install does not borrow the PC file. They have not been the production prove.

**Audience:** Technical consultant installing NGAME-CM on a **macOS** host that stays on (macOS 12 Monterey or later). Use **Terminal**.

**Not for:** The Financially Responsible Person (FRP). The FRP does not install this, does not open Terminal, and does not click once per business day.

**Not in this file:** Windows, Wave, QuickBooks sandbox / Development keys, email setup, or any other NGAME document. This is the **customer go-live** path: live QuickBooks Online, Production keys, one ngrok Connect click, then an unattended daily picture.

---

## How to use this file (read this once)

1. Keep **this** file open (or print the HTML). Start at **Step 1**. Do every step in order. Do not skip.
2. After each step: if it worked, go to the next numbered step. If it failed, use the **If this fails** table **under that same step**, then continue.
3. Do **not** open the PC guide, the combined installation guide, `IMPLEMENTATION_GUIDE.md`, or `NGROK_COOKBOOK.md` while you are installing. ngrok is **in this file**.
4. There are no “go do section X then return here” links. There is no Track A / Track B choice. There is no Windows column.
5. If you are sitting at the Windows mini PC, stop. Close this file. Use the PC guide.

**The order you will follow**

1. Terminal → 2. Sleep off → 3. Python → 4. Git → 5. Clone → 6. Virtual environment → 7–8. Production keys → 9–12. ngrok → 13–17. One Connect click → 18. Sandbox leftovers → 19–21. Ollama → 22. CM config (still off) → 23–25. Dashboard lamp → 26–28. Scheduler (idles) → 29. Lock → 30. One consultant picture → 31. Arm the 14-day clock → 32. What you say to the FRP → 33. Leave-site checklist.

You will **not** finish the 14 days during the visit. You do not tell the site CM is done until a later run of `python3 ngame_soak_check.py` prints `gate: PASSED`.

---

## What you are installing

NGAME-CM is automated ongoing snapshot surveillance. It notifies the FRP of meaningfully anomalous ledger-profile events. It does not see every QuickBooks save, does not ingest Audit Log, and does not perform a formal audit.

On this install, “notifies” means the dashboard **lamp** on this Mac: last run, last result, how many scheduled days succeeded in a row, and when the next run is due. Email is not part of this install. Do not tell the site that mail is sending.

Say this to a customer, and stop:

> We do not wiretap QuickBooks. We take a scheduled picture of the books, compare it to the learned profile, and notify you if that picture looks meaningfully off. We do not see every save, and we do not replace the QuickBooks Audit Log.

NGAME-CM runs on **one machine**: this Mac, and it stays on. The bookkeeper’s PC gets **no** NGAME software.

```
Bookkeeper's computer
  └─ browser → QuickBooks Online (cloud)
                      ↑
This Mac (does not sleep)
  └─ Clock → scheduler + lock → Intuit API (read-only)
         → same CPI path as Classic → journal + files → dashboard lamp
```

| Component | Where |
|-----------|--------|
| This clone, Python, Ollama | This Mac. Folder `~/Documents/ngame-cm` |
| ngrok | This Mac, **only** for the one Connect click. Then you stop it |
| `quickbooks_config.json` | This Mac. Secrets. Not in `ngame_cm_config.json` |
| Dashboard lamp | `http://localhost:5001/dashboard` on **this** Mac |
| Bookkeeper / other computers | **No NGAME install** |

The process listens on `0.0.0.0:5001`. There is no login yet. Do not treat a LAN address as a feature. Do not port-forward it. The bookmark is localhost on this Mac.

Do not install by editing a Classic `Documents/ngame` folder or an NGAME-POC checkout. Clone **ngame-cm** into its own folder.

Do not change extraction, CPI, z-score thresholds, or the 30-day window. Aligning the Ollama model name in Step 21 is allowed. Retuning the detector is not.

| Task | You | FRP |
|------|-----|-----|
| Install, OAuth, sleep off, scheduler | Yes | No |
| Click to take the daily picture | **No** | **No** |
| Read the lamp if they are at this Mac | Optional | Yes, when they look. Not a daily click |
| Audit Log | Advise | Still in the QuickBooks browser |
| Email / SMS | Not this install | No |

**Production values you need before Step 8**

Audithentic sends two strings out of band (not GitHub, not the example JSON):

1. **Production Client ID**
2. **Production Client Secret**

The callback URL does not exist until Step 13 on this Mac. You register it during the visit (Step 15), after ngrok shows Forwarding.

---

## What you need in hand (do not start Step 1 without these)

- [ ] This is a **Mac** (macOS 12 or later) that can stay on, not the bookkeeper PC, not the Windows mini PC
- [ ] It can stay plugged in and logged in
- [ ] Stable internet
- [ ] You will use **Terminal**
- [ ] Customer approved **read-only** API access to the **live** QBO company
- [ ] **Production Client ID and Production Client Secret**
- [ ] An **Audithentic owner** can add a Redirect URI during the visit
- [ ] A **Company Admin** or **Master Admin** of the **live** company will click Connect
- [ ] You have or will create a **free ngrok account** (that is not an Intuit account)

If any box is empty, stop and get it. Then start Step 1.

---

## Step 1 — Open Terminal the right way

1. Press **⌘Space**, type `Terminal`, press Return.
2. Do not paste PowerShell from the PC guide into this Mac.
3. Leave this window open.

**If this fails**

| You see | Do this |
|---------|---------|
| You are in a Windows remote session | Stop. Use the PC guide on the mini PC. |

**Done when:** You have a Terminal prompt (often `%`).

---

## Step 2 — This Mac must not sleep

The daily picture happens only if this machine is awake at the hour you set in Step 22. The display may sleep. The system may not.

1. Leave it on power.
2. **System Settings → Energy** (wording may be Battery or Lock Screen). Turn on **Prevent automatic sleeping when the display is off** for a desktop or Mac mini.
3. Confirm:

```bash
pmset -g
```

You want `sleep 0` on power. To set it:

```bash
sudo pmset -c sleep 0 disksleep 0
```

After a reboot, run `pmset -g` again.

A laptop with the lid closed is not this install. A UPS is later. Do not stop to buy one.

**Done when:** `pmset -g` shows `sleep 0` on charger power.

---

## Step 3 — Install Python 3.10 or later

Use `python3`, not Windows `python`.

```bash
python3 --version
```

If that fails, install from [python.org/downloads](https://python.org/downloads) or:

```bash
brew install python@3.13
```

Close Terminal and open a new window, then `python3 --version` again. You need **3.10** or later.

**Done when:** `python3 --version` prints 3.10 or later.

---

## Step 4 — Install Git

```bash
git --version
```

If Git is missing:

```bash
xcode-select --install
```

Open a new Terminal window and run `git --version` again.

**Done when:** `git --version` prints a version.

---

## Step 5 — Clone NGAME-CM into Documents

Do not clone `ngame.git`. Do not reuse `~/Documents/ngame` if that folder is Classic.

```bash
cd ~/Documents
git clone https://github.com/ronaldcturner/ngame-cm.git
cd ngame-cm
pwd
```

`pwd` should end in `/ngame-cm`. Write that full path down. Later plists need it. Example: `/Users/you/Documents/ngame-cm`. Call it **INSTALL_PATH**. It must not be an NGAME-POC path.

**If this fails**

| You see | Do this |
|---------|---------|
| `destination path 'ngame-cm' already exists` | `mv ngame-cm ngame-cm-old` then clone again. |
| `ls quickbooks_config.example.json` fails | `cd ~/Documents/ngame-cm`. |

**Done when:** `pwd` ends in `/ngame-cm` and `ls quickbooks_config.example.json` finds the file.

---

## Step 6 — Create the virtual environment and install packages

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -r ngame_ui/requirements.txt
```

The prompt must show `(.venv)`. Allow several minutes. New Terminal windows need `source .venv/bin/activate` again.

**Done when:** Both installs finished and the prompt shows `(.venv)`.

---

## Step 7 — Create `quickbooks_config.json`

```bash
cp quickbooks_config.example.json quickbooks_config.json
```

There is no file named `quickbooks_api`. That name is a block inside `quickbooks_config.json`.

**Done when:** `ls quickbooks_config.json` finds the file in `ngame-cm`.

---

## Step 8 — Fill Production keys (leave `redirect_uri` for Step 14)

1. Open `~/Documents/ngame-cm/quickbooks_config.json`.
2. Inside `"quickbooks_api"` set:

| Field | Value |
|-------|--------|
| `client_id` | Production Client ID |
| `client_secret` | Production Client Secret |
| `environment` | `production` |
| `redirect_uri` | Leave until Step 14 |
| `realm_id`, `access_token`, `refresh_token` | `""` |

3. Save. Do not paste Development keys.

**If this fails**

| You see | Do this |
|---------|---------|
| You only have sandbox keys | Stop. Get the Production values. |

**Done when:** Production client id, secret, and `"environment": "production"` are saved. Tokens are empty.

---

## Step 9 — Install ngrok (once on this Mac)

Intuit Production redirect URIs must be **https**. ngrok is a temporary tunnel to port **8000** for **one** Connect click. After tokens exist you stop it. The scheduler does not open a browser later. If a token dies, you come back and repeat the Connect click.

Install from [ngrok.com/download](https://ngrok.com/download) (macOS), or:

```bash
brew install ngrok
```

**Done when:** The install finished. You will prove `ngrok version` in Step 11 after a new Terminal window.

---

## Step 10 — Close Terminal and open a new window

1. Quit Terminal completely.
2. Open a new Terminal window.
3. Run:

```bash
cd ~/Documents/ngame-cm
pwd
```

**Done when:** `pwd` ends in `/ngame-cm`.

---

## Step 11 — Confirm ngrok is on PATH

```bash
ngrok version
```

**If this fails**

| You see | Do this |
|---------|---------|
| `ngrok: command not found` | Repeat Step 9, then open a **new** Terminal window. |

**Done when:** `ngrok version` prints a version.

---

## Step 12 — Save the ngrok authtoken

1. Sign up or sign in at [ngrok.com](https://ngrok.com). This is not Intuit.
2. Copy the token from [dashboard.ngrok.com/get-started/your-authtoken](https://dashboard.ngrok.com/get-started/your-authtoken).
3. In Terminal:

```bash
ngrok config add-authtoken "YOUR_AUTHTOKEN"
```

**Done when:** Terminal says **Authtoken saved**.

---

## Step 13 — Start the tunnel in Window A (leave it running)

This Terminal is **Window A**.

```bash
ngrok http 8000
```

The tunnel is running only if you see **Forwarding** and you are **not** back at a shell prompt.

Copy the **https** host character for character. Do not press Ctrl+C.

**If this fails**

| You see | Do this |
|---------|---------|
| authentication failed | Finish Step 12, then `ngrok http 8000` again. |
| Address already in use | Free port 8000, then retry. |

**Done when:** Window A shows a live https Forwarding URL and the prompt has not returned.

---

## Step 14 — Write the callback URL into `quickbooks_config.json`

The JSON value is the Forwarding host plus `/callback`. Example:

```text
https://abcd1234.ngrok-free.app/callback
```

https only. No trailing slash.

1. Set `redirect_uri` inside `"quickbooks_api"` to that string.
2. Save.
3. Leave Window A on the ngrok panel.

**Done when:** JSON matches today’s host plus `/callback`, and Window A is still the panel.

---

## Step 15 — Put today’s callback on the Intuit Production Redirect URIs list

Window A stays on the ngrok panel.

1. Sign in at [developer.intuit.com](https://developer.intuit.com) with the Audithentic **developer** account.
2. Open the NGAME app. Stay on **Production**.
3. If today’s `https://…/callback` is not on **Redirect URIs**, add it and **Save**. Refresh and confirm.

Do not run Step 16 until it is listed.

**Done when:** Today’s callback is on the Production list, JSON matches it, and Window A is still the panel.

---

## Step 16 — Open Window B and start the OAuth listener

Keep Window A on the ngrok panel. Open a **second** Terminal. This is Window B.

```bash
cd ~/Documents/ngame-cm
source .venv/bin/activate
python3 run_data_extraction.py
```

The listener lasts about **three minutes**. Go straight to Step 17.

**Done when:** Window A is still ngrok. Window B is running `run_data_extraction.py`.

---

## Step 17 — Finish Connect in the browser

1. Sign in at [qbo.intuit.com](https://qbo.intuit.com) if asked. Choose the **live** company.
2. Connect as Company Admin or Master Admin.
3. If ngrok shows **You are about to visit**, click **Visit Site**.
4. Success is **NGAME: OAuth complete. You can close this tab.**

A 502 after that success line is normal. A 502 before success means the listener died: rerun `python3 run_data_extraction.py` in Window B and Connect immediately.

**Done when:** The browser says OAuth complete.

---

## Step 18 — Stop ngrok and confirm tokens

1. In Window A, press **Ctrl+C**.
2. Confirm `access_token`, `refresh_token`, and `realm_id` are non-empty and `environment` is `production`.

A later dead token is `reconnect_required` in the journal. Repeat Steps 13–17 in person. The scheduler will not open a browser.

**Done when:** Tokens and `realm_id` are filled, and ngrok is stopped.

---

## Step 19 — Rename leftover sandbox files (safe if none exist)

```bash
cd ~/Documents/ngame-cm
[ -f NGAME_Training_Matrix.xlsx ] && mv NGAME_Training_Matrix.xlsx NGAME_Training_Matrix_sandbox.xlsx
[ -f quickbooks_ontology_Yesterday.ttl ] && mv quickbooks_ontology_Yesterday.ttl quickbooks_ontology_Yesterday_sandbox.ttl
[ -f quickbooks_ontology_Today.ttl ] && mv quickbooks_ontology_Today.ttl quickbooks_ontology_Today_sandbox.ttl
```

If a file is missing, that line does nothing. Continue.

**Done when:** Those files were renamed, or they were not there.

---

## Step 20 — Install Ollama

1. Open [ollama.com/download](https://ollama.com/download). Install **Ollama for macOS**. Launch it once. Leave the menu-bar icon running.
2. In Terminal:

```bash
ollama --version
ollama list
```

Training does not need Ollama. Phase II does. If it is down in Phase II, the scheduler records `ollama_unavailable` and does not invent a fraud result.

**Done when:** `ollama --version` works and the menu-bar icon is up.

---

## Step 21 — Pull the model and align the name

On a Mac with about 16 GB of RAM, `llama3.1:8b` matches the repo default. On a smaller Mac, pull `llama2:7b` and set the file to that tag. The pull tag and `self.model_name` must match. This is not a change to CPI or z thresholds.

```bash
ollama pull llama3.1:8b
ollama list
```

Edit `ngame_llm_analysis_agent.py` only if the NAME column is not already `llama3.1:8b`. Do not set `email_enabled` to true in `ngame_management_warning_agent.py`. Leave it false.

**Done when:** `ollama list` and `self.model_name` are the same tag (or you set `NGAME_OLLAMA_MODEL` to that NAME column).

**Pilot (teaming test sites only):** Do not set `USE_DEEP_AGENT` for routine operation. To trial the optional deep-agent judgment path, see `ngame_deep_agent/README.md` and `IMPLEMENTATION_GUIDE.md` §6.

---

## Step 22 — Smoke-test Ollama, then set the CM clock file

```bash
ollama run llama3.1:8b "Reply with the single word OK."
```

Use the tag you actually pulled. Exit with `/bye` or Ctrl+D.

Edit `~/Documents/ngame-cm/ngame_cm_config.json`. No secrets. Set the site’s zone and an hour after the bookkeeper usually posts. Leave the scheduler **off**:

```json
{
  "enabled": false,
  "timezone": "America/Los_Angeles",
  "run_hour_local": 18,
  "phase1_weekdays_only": true,
  "phase2_every_calendar_day": true,
  "dashboard_is_launcher": true
}
```

`enabled` stays **false** until Step 31.

**Done when:** Ollama answered, and the JSON file is saved with `enabled` false.

---

## Step 23 — Start the dashboard by hand once

```bash
cd ~/Documents/ngame-cm
source .venv/bin/activate
cd ngame_ui
python3 app-simple.py
```

Open **http://localhost:5001/dashboard**. Four lamp fields may be dashes. The green button says **Consultant override**. That is not the FRP’s daily button.

`GET /api/...` lines are the page refreshing. Press **Ctrl+C** when the page has loaded.

**Done when:** The dashboard loaded, and you stopped it with Ctrl+C.

---

## Step 24 — Dashboard LaunchAgent (untested draft)

This step has not been the production prove. Check it on this Mac before you rely on it.

Replace every `/Users/you/Documents/ngame-cm` below with **INSTALL_PATH** from Step 5.

```bash
mkdir -p ~/Library/LaunchAgents
mkdir -p ~/Documents/ngame-cm/logs
```

Create `~/Library/LaunchAgents/com.ngame.dashboard.plist` with this contents (five paths, all INSTALL_PATH):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>com.ngame.dashboard</string>
  <key>ProgramArguments</key>
  <array>
    <string>/Users/you/Documents/ngame-cm/.venv/bin/python3</string>
    <string>/Users/you/Documents/ngame-cm/ngame_ui/app-simple.py</string>
  </array>
  <key>WorkingDirectory</key>
  <string>/Users/you/Documents/ngame-cm/ngame_ui</string>
  <key>RunAtLoad</key>
  <true/>
  <key>KeepAlive</key>
  <true/>
  <key>StandardOutPath</key>
  <string>/Users/you/Documents/ngame-cm/logs/dashboard.log</string>
  <key>StandardErrorPath</key>
  <string>/Users/you/Documents/ngame-cm/logs/dashboard.err.log</string>
</dict>
</plist>
```

```bash
launchctl load ~/Library/LaunchAgents/com.ngame.dashboard.plist
```

Open **http://localhost:5001/dashboard**. If it fails, read `logs/dashboard.err.log`. A wrong INSTALL_PATH is the usual cause.

**Done when:** The page loads from the LaunchAgent, with no Terminal left running `app-simple.py`.

---

## Step 25 — Confirm the dashboard survives login

Log out and back in, or reboot. Open **http://localhost:5001/dashboard**. It should load with no Terminal. Run `pmset -g` again and confirm `sleep 0`.

**Done when:** After login, the lamp loads by itself.

---

## Step 26 — Confirm the scheduler idles

```bash
cd ~/Documents/ngame-cm
source .venv/bin/activate
python3 ngame_scheduler.py --once
```

You want `enabled` false and idle. If it pulls QuickBooks, set `enabled` back to false and stop.

**Done when:** `--once` idles.

---

## Step 27 — Scheduler LaunchAgent (untested draft)

Working directory is the **repository root**, not `ngame_ui`. Substitute INSTALL_PATH (five paths).

Create `~/Library/LaunchAgents/com.ngame.scheduler.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>com.ngame.scheduler</string>
  <key>ProgramArguments</key>
  <array>
    <string>/Users/you/Documents/ngame-cm/.venv/bin/python3</string>
    <string>/Users/you/Documents/ngame-cm/ngame_scheduler.py</string>
  </array>
  <key>WorkingDirectory</key>
  <string>/Users/you/Documents/ngame-cm</string>
  <key>EnvironmentVariables</key>
  <dict>
    <key>NGAME_UNATTENDED</key>
    <string>1</string>
  </dict>
  <key>RunAtLoad</key>
  <true/>
  <key>KeepAlive</key>
  <true/>
  <key>StandardOutPath</key>
  <string>/Users/you/Documents/ngame-cm/logs/scheduler.log</string>
  <key>StandardErrorPath</key>
  <string>/Users/you/Documents/ngame-cm/logs/scheduler.err.log</string>
</dict>
</plist>
```

```bash
launchctl load ~/Library/LaunchAgents/com.ngame.scheduler.plist
```

Do not add a crontab line that runs `ngame_dual_mode.py`.

**Done when:** `logs/scheduler.log` shows idle (`enabled` false).

---

## Step 28 — Confirm the scheduler survives login

Log out and back in. `logs/scheduler.log` should still show idle. The lamp should still load. If the log shows a QuickBooks pull, `enabled` was turned on too early. Set it false and reload the agent:

```bash
launchctl unload ~/Library/LaunchAgents/com.ngame.scheduler.plist
launchctl load ~/Library/LaunchAgents/com.ngame.scheduler.plist
```

**Done when:** After login, the scheduler log shows idle and the lamp loads.

---

## Step 29 — Prove the lock

Before Step 31. From `ngame-cm` with the venv active:

```bash
python3 run_training_flow.py
```

While it runs, start a second one. The second must exit **2** and print `NGAME pipeline already running`. Wait until the first finishes.

**Done when:** The second start was refused.

---

## Step 30 — One consultant picture, before the 14 days

If Step 29 already finished a live day, confirm `NGAME_Training_Matrix.xlsx` exists and do not run another. Otherwise run one Consultant override or one `python3 run_training_flow.py` now, with `enabled` still false.

A successful click after the clock is armed fails the 14-day proof.

**Done when:** One live picture succeeded, and `enabled` is still false.

---

## Step 31 — Arm the clock, then leave it alone

1. In `ngame_cm_config.json` set `"dashboard_is_launcher": false` and `"enabled": true`.
2. Reload the scheduler:

```bash
launchctl unload ~/Library/LaunchAgents/com.ngame.scheduler.plist
launchctl load ~/Library/LaunchAgents/com.ngame.scheduler.plist
```

3. `logs/scheduler.log` must stop saying it will idle. It waits until `run_hour_local`.
4. Do not click. Do not run the training or fraud scripts to help a day along.

**One planned failure, early.** A FAIL day is not one of the fourteen. The fourteen are the successes after the Mac recovers by itself.

- Phase I: unplug the network before that day’s hour until the journal shows a scheduled FAIL. Stopping Ollama does not count in Phase I.
- Phase II: stop Ollama or unplug the network before that day’s hour.

Restore network and Ollama. Do not click a retry. The next scheduled day must succeed on its own.

When you believe the fourteen are in a row:

```bash
cd ~/Documents/ngame-cm
source .venv/bin/activate
python3 ngame_soak_check.py
```

Claim CM only when it prints `gate: PASSED`.

**Done when:** The scheduler is running with `enabled` true, the button is hidden, and you know the 14-day score is still ahead.

---

## Step 32 — What you say to the FRP

Do not hand them `FRP_OPERATIONS_GUIDE.html`. That guide still says click every business day. Do not hand them this file.

> The computer stays on. It takes one picture of the books each scheduled day. You do not click to make that happen. If you open NGAME, read the four lines: last run, last result, how many days in a row, next time. We do not see every QuickBooks save. The Audit Log is still in QuickBooks, and you still review it there. Email is not turned on.

Bookmark on **this Mac**: `http://localhost:5001/dashboard`.

**Done when:** They have heard that paragraph and have the localhost bookmark.

---

## Step 33 — Leave-site checklist

1. [ ] `pmset -g` still shows `sleep 0` on power after a reboot.
2. [ ] The clone is `~/Documents/ngame-cm`. Classic and NGAME-POC trees were not modified.
3. [ ] Production tokens are in `quickbooks_config.json`. The CM JSON has no secrets.
4. [ ] After login, the lamp loads and `logs/scheduler.log` is moving.
5. [ ] Nothing in cron runs `ngame_dual_mode.py`.
6. [ ] The lock test refused a second run before the clock was armed.
7. [ ] One live picture succeeded before the clock was armed.
8. [ ] `enabled` is true and `dashboard_is_launcher` is false, or your notes say the clock is not armed.
9. [ ] ngrok is stopped.
10. [ ] The FRP heard Step 32. They did not receive the Classic daily-click guide.
11. [ ] You did not turn on email, a LAN login, SMS, or an hourly schedule.
12. [ ] You will not claim CM until `python3 ngame_soak_check.py` prints `gate: PASSED`.

---

## After you leave — updating later

```bash
cd ~/Documents/ngame-cm
git pull origin main
source .venv/bin/activate
pip install -r requirements.txt
pip install -r ngame_ui/requirements.txt
launchctl unload ~/Library/LaunchAgents/com.ngame.dashboard.plist
launchctl load ~/Library/LaunchAgents/com.ngame.dashboard.plist
launchctl unload ~/Library/LaunchAgents/com.ngame.scheduler.plist
launchctl load ~/Library/LaunchAgents/com.ngame.scheduler.plist
```

Confirm the CM JSON still has this site’s hour, zone, and `enabled` value. This Mac does not `git push`.

---

## Symptom index (stay in this file)

| Symptom | Step |
|---------|------|
| `python3` or `git` not found | 3–4 |
| Wrong folder | 5 |
| `redirect_uri` invalid | 8, 14–17 |
| ngrok not found / not authenticated | 9–13 |
| `invalid_grant` / `reconnect_required` | 18, then 13–17 |
| Dashboard will not load | 23–25, then `logs/dashboard.err.log` |
| Scheduler still idle after you armed it | 31 |
| Second run was not refused | 29 |
| `gate: NOT PASSED` | 31 |

---

*NGAME-CM · macOS installation guide · 2 Oct 2026 · Not the first production host · LaunchAgent steps untested · Email is not in this file*
