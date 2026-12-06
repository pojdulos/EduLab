# Access API v1 (development)

POST /api/v1/access/exchange with JSON {"code":"<16 character code>"} returns token, expires (Unix UTC seconds), participant_id, group_id, name. GET /api/v1/access/session with Authorization: Bearer <token> validates the session and returns identity and expiry. Invalid or revoked credentials return 401; rate limited exchanges return 429. Never place secrets in URLs or logs. Multiple sessions are allowed; reissue, revoke, participant deletion and group archive invalidate sessions. No result-writing permission is implied.

Codes have 96 bits of random entropy; tokens 256 bits. SHA-256 digests only are stored. Passwords remain Argon2 hashes. Code print responses are not stored server-side; browser history, print spool and paper remain sensitive. A browser may resubmit a generation POST, issuing replacement codes.

Local development only. Before LAN use, configure HTTPS, trusted proxy boundaries, secure cookies, request size limits, filesystem permissions and backup protection; verify rate limits and dependency security. Current limiter is per source IP, in memory, single process, reset on restart. Do not trust arbitrary forwarded headers. No station credentials or results API yet.
