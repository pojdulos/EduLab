# Module registration (0.3 prototype)

Trusted Python packages can export a ModuleSpec from edulab.sdk.
Declare an entry point under [project.entry-points."edulab.modules"].
The entry point name must equal the module ID. Explicitly enable installed
modules using EDULAB_MODULES (comma-separated IDs) before startup.
Built-in groups and access remain mandatory and are still coupled.
Programmatic tests can pass extra_modules to create_app.

Modules provide FastAPI routers, navigation, namespaced templates
(module_id/template.html), static resources (/module-static/module_id/...)
and group links (label, URL pattern with {gid}). Use unique URL prefixes.
Use current_session and check_csrf for instructor routes and mutations.
Modules run with full process privileges; install only trusted code.
Exact duplicate route detection is not a general route overlap detector.
Do not register routes under core paths such as /login or /logout.

External modules may declare migrations=Path(...) pointing to an Alembic script directory.
Use the supplied connection and version_table attributes in env.py, with
transactional_ddl=True (see example module). Core and enabled modules upgrade
in dependency order within one explicit SQLite BEGIN IMMEDIATE transaction.
Each module owns prefixed tables and its own alembic_version_<id> table.
Never commit, change transaction mode, or modify other modules' schemas in migrations.
Disabling a module leaves its schema and data intact. Back up before upgrading.
Only one server process should perform upgrades; downgrade is not automatic.
Do not create tables at import time. 

Backend integration is separate: the existing /api/v1/access endpoints
provide student authentication. Service credentials, transport security,
phantom assignment and result submission contracts are not implemented.

## Public SDK (generation 1)

Import ModuleSpec, current_session, check_csrf, database_session,
get_group, list_groups and list_participants from edulab.sdk.
GroupInfo and ParticipantInfo are immutable snapshots, not ORM entities.
Missing groups raise LookupError. Read functions do not commit.
Use database_session(request) as a context manager; commit explicitly
for writes to your own tables. These functions do not authorize callers:
protect instructor routes with Depends(current_session) and mutations
with check_csrf. Trusted modules are not sandboxed.
Declare sdk_version=1 explicitly in external module specifications.
An incompatible generation prevents startup. Student bearer authentication
remains available through the existing HTTP API; a dedicated SDK dependency
for student routes is deferred until needed.
The instructor session and template integration still expose existing
implementation objects; this is a provisional contract before 0.3 release.

R02 verification: CI run 47637539315 passed 10 tests on both Windows and
Ubuntu, including upgrade from pinned 0.2.0 source and preservation of an
issued access code. The upstream Starlette/httpx deprecation warning remains.
