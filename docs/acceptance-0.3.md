# EduLab 0.3.0 acceptance candidate

Candidate f5dd63e479dea984a2626926615a358d149cdbba:
CI run https://github.com/pojdulos/EduLab/actions/runs/47638725866
passed 15 tests on Windows and Ubuntu, with one upstream Starlette/httpx
deprecation warning on each. Both packages were installed from wheels.
The legacy upgrade test uses the pinned actual 0.2.0 source.

## Desktop acceptance (passed)

Stop the server and back up the existing database before upgrading.
Use a test database or a copy of the existing database.
Install the candidate and the example package, enable example through
EDULAB_MODULES and start the server.

- Sign in and verify existing groups and participants.
- Create a test participant and issue a test access code.
- Open the Example navigation and group links.
- Stop the server, unset EDULAB_MODULES, restart and verify normal group management.
- Re-enable the module and verify its links return.

User reported all seven desktop checks passed and explicitly accepted the stage on 2026-12-06. This is user-reported evidence, separate from CI.

## Limitations

Local loopback development only; no production deployment security approval.
Trusted in-process extensions, no sandbox. Backend client supports bounded
JSON GET responses and socket-operation timeouts, not a total deadline.
No actual VirtRTG integration, privileged service credential issuance,
phantom assignment or projection submission.
Public release preparation (license, history, secrets and dependency review)
is a separate stage.
