# Backend integration — development contract

EduLab modules are trusted in-process Python packages. VirtRTG is a separate
backend with its own storage and device state. No shared database.

## First integration

EduLab owns group membership, access grants and educational assignments.
VirtRTG owns phantom volumes, device instances, projection computation and
image files. The EduLab adapter reads device metadata and results through HTTP.
Do not implement phantom assignment or projection submission until the
VirtRTG contract is agreed.

Use versioned HTTP JSON endpoints, binary HTTP responses for images, and
HTTPS outside loopback. No message broker or persistent connection required
for the initial integration. Use bounded timeouts and explicit error states.
Never automatically retry non-idempotent exposure requests.

## Authentication

Student consoles exchange access codes with EduLab using the existing
/api/v1/access/exchange endpoint. A trusted VirtRTG backend can inspect the
student bearer token through /api/v1/access/session. The token is not a
service credential and does not authorize writing results to EduLab.
Future privileged service endpoints require separate scoped service
credentials. Do not send instructor cookies to VirtRTG.

Backend URLs and credentials are administrator configuration, never supplied
by students or arbitrary request parameters. Verify TLS certificates, do not
follow redirects carrying credentials, and do not log secrets.
Loopback HTTP is for local development only.

## Failure behavior

Unavailable VirtRTG must not prevent EduLab startup or group management.
Do not contact VirtRTG during module registration or database migration.
An unavailable backend is not equivalent to an empty phantom or result list.

## Initial scope

The SDK provides a small outbound HTTP client for a configured backend, with bounded
response size, timeout, TLS verification, no redirects and sanitized errors.
The client is tested against a local fake backend. No actual VirtRTG endpoints are assumed
until its API is reviewed. No generic device abstraction or service credential
issuance system is introduced at this stage.
