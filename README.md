# NGAME-CM

NGAME-CM is automated, ongoing snapshot surveillance of a QuickBooks Online
ledger. On a schedule it takes a picture of the books, compares it to a learned
profile, and notifies the Financially Responsible Person (FRP) when that
picture looks meaningfully anomalous.

It does **not** see every QuickBooks save, it does **not** read the QuickBooks
Audit Log, and it is **not** a formal audit.

## Installing on a Windows PC

Follow the step-by-step guide. Do the steps in order and do not skip any:

- [NGAME_CM_INSTALLATION_GUIDE_PC.md](NGAME_CM_INSTALLATION_GUIDE_PC.md)
  (also available as [HTML](NGAME_CM_INSTALLATION_GUIDE_PC.html) and as a PDF
  in this repository)

Clone **this** repository, `ngame-cm`, into its own folder:

```powershell
cd "$env:USERPROFILE\Documents"
git clone https://github.com/ronaldcturner/ngame-cm.git
cd ngame-cm
```

Do **not** clone the older `ngame` ("Classic") repository for an NGAME-CM
install. It is a different project.

## Before you start: safety notes

- **No secrets are stored in this repository.** You create
  `quickbooks_config.json` yourself from `quickbooks_config.example.json`.
  That file is listed in `.gitignore`. Never commit it, never paste it into
  chats, issues, or emails, and never post a screenshot of it.
- **The dashboard has no login.** It serves `http://localhost:5001/dashboard`
  on the PC. Do not port-forward it and do not expose it to a network.
- **Production keys connect to a real company file.** The Windows guide uses
  Production keys. If you only want to try the software, use Sandbox keys from
  the Intuit Developer portal instead. The Windows guide does not cover that path.
- **Run it only on a machine you control.** The scheduler runs unattended.

## Contents

| Path | What it is |
|------|------------|
| `ngame_*.py`, `run_*.py`, `phase*_director_agent*.py` | The pipeline, agents, and entry points |
| `ngame_ui/` | The local dashboard |
| `quickbooks_config.example.json` | Template for your own (untracked) config |
| `NGAME_CM_*.md` / `.html` | Guides and reference documents |
| `*.ttl` | Ontology files used for transaction categories |

## License

Apache License 2.0. See [LICENSE](LICENSE).
