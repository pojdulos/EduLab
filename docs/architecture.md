# Architecture

EduLab is a local-first server-centric educational laboratory application, independent of VirtRTG. Supervised participants use individual revocable access codes rather than permanent accounts. Instructor authentication is required. The server owns authorization and measurement integrity.

## Current capabilities

Instructor login/logout, group creation/editing/archiving, participant management and bulk paste, persistent SQLite data, modular navigation, revocable student access codes, independently installed extensions, module migrations and automated tests. Flat groups; minimal participant name and optional student number. No central student registry.

## Stack

Python 3.11+, FastAPI, Pydantic, SQLAlchemy 2, Alembic, SQLite, Jinja2, HTML/CSS and HTMX only where useful. pytest. No Node.js, Docker or external runtime services required. Serve assets locally. SQLite foreign keys, short transactions and WAL on local storage.

## Boundaries

Core provides configuration, authentication, database and explicit module registration. Groups owns its data and services. HTML routes call services. Access owns student grants and sessions. External extensions use the documented SDK. Exercises, resources, results and station integration remain future work.

## Security

Use password hashing, server-side revocable sessions, CSRF protection, escaped templates and authorization on every protected endpoint. Default to loopback; LAN deployment requires a documented HTTPS setup. Do not trust student-supplied measurement results.

## Acceptance

Automated tests plus independent Windows/Linux startup and browser verification. No release claim before verification.
