# Development rules

- Prefer KISS and YAGNI. Add dependencies only for concrete needs.
- Keep a modular monolith; explicit module registration, no dynamic plugin framework.
- Keep domain services independent of HTML and HTTP.
- Enforce authorization on the server; browsers are untrusted.
- No real participant data, credentials or databases in Git.
- Test changes and report unverified behavior. Keep commits small and explain decisions.
- Do not implement speculative features or integrate VirtRTG before requirements are agreed.
