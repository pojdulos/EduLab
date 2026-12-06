# EduLab

Local-first modular platform for supervised educational laboratories. Initial 0.1.0 development candidate, not a verified release.

## Quick start (Python 3.11+)

Create a virtual environment: `python -m venv .venv`.

Activate it on Windows PowerShell: `.venv\Scripts\Activate.ps1`; on Linux: `source .venv/bin/activate`.

```sh
python -m pip install -e ".[test]"
python -m edulab.main init
python -m edulab.main serve
```

Open http://127.0.0.1:8000 and sign in with the instructor credentials created by init. Run tests with `python -m pytest`.

Data lives in data/edulab.sqlite by default. Stop the server before copying the database and any accompanying WAL files for backup. Keep backups private.

## Scope and limitations

Group creation, rename, archive/restore, participant editing, removal and bulk paste. Server-side sessions, password hashing and CSRF checks. One instructor, local loopback only. No student access codes, VirtRTG integration or results yet. No LAN deployment until HTTPS and login rate limiting are configured and tested. HTML forms use normal page navigation; HTMX is deferred until useful. English interface initially.

See [architecture](docs/architecture.md). Automated tests are supplied but execution and desktop acceptance remain pending.
