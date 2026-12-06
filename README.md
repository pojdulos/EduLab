# EduLab

Local-first modular platform for supervised educational laboratories. 0.3.0; local development only.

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

Group creation, rename, archive/restore, participant editing, removal and bulk paste. Server-side sessions, password hashing and CSRF checks. One instructor, local loopback only. Student access codes, printable slips and session API are available. No VirtRTG integration or results yet. Local-only until HTTPS and deployment security are verified. See [access API](docs/access-api.md). HTML forms use normal page navigation; HTMX is deferred until useful. English interface initially.

See [architecture](docs/architecture.md). CI tests run on Windows and Ubuntu. Desktop acceptance passed. Deployment security review remains pending.


## Modules

Trusted external Python packages register through the edulab.modules entry point.
For the bundled example:

```sh
python -m pip install ./examples/example_module
```

Set EDULAB_MODULES=example in your environment and restart the server.
Unset it to disable the module without deleting its data.
See [module SDK and migrations](docs/modules.md) and
[backend integration](docs/backend-integration.md).
The example is not a production VirtRTG integration.
