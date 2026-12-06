# Module registration (0.3 prototype)

Trusted Python packages can export a ModuleSpec from edulab.core.modules.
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

No external module database migrations yet. Do not create tables at import
time. Existing core migrations remain unchanged. Independent migrations
and a stable service interface need a subsequent design and test pass.

Backend integration is separate: the existing /api/v1/access endpoints
provide student authentication. Service credentials, transport security,
phantom assignment and result submission contracts are not implemented.
