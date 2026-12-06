"""Small synchronous client for administrator-configured trusted backends."""
import json
import re
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler, ProxyHandler
from urllib.error import URLError, HTTPError
import http.client

class BackendError(RuntimeError):
    """Sanitized failure; never includes remote response or credentials."""

class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class BackendClient:
    def __init__(self, base_url: str, *, token: str | None = None,
                 timeout: float = 5, max_bytes: int = 1024 * 1024):
        url = urlsplit(base_url)
        if (url.scheme not in ("http", "https") or not url.hostname
                or url.username is not None or url.password is not None
                or url.query or url.fragment or url.path not in ("", "/")):
            raise ValueError("Expected backend origin URL")
        if url.scheme == "http" and url.hostname not in ("localhost", "127.0.0.1", "::1"):
            raise ValueError("HTTPS required outside loopback")
        if not 0 < timeout <= 60 or not 0 < max_bytes <= 16 * 1024 * 1024:
            raise ValueError("Invalid backend limits")
        if token is not None and not re.fullmatch(r"[A-Za-z0-9._~+/-]+=*", token):
            raise ValueError("Invalid backend credential")
        self._origin = base_url.rstrip("/")
        self._token = token
        self._timeout = timeout
        self._max_bytes = max_bytes
        self._opener = build_opener(ProxyHandler({}), _NoRedirect())

    def get_json(self, path: str):
        """Read a fixed API path, not an arbitrary URL or user-provided path."""
        if not re.fullmatch(r"/[A-Za-z0-9_/-]+", path) or "//" in path:
            raise ValueError("Invalid backend API path")
        headers = {"Accept": "application/json"}
        if self._token is not None:
            headers["Authorization"] = "Bearer " + self._token
        request = Request(self._origin + path, headers=headers, method="GET")
        try:
            with self._opener.open(request, timeout=self._timeout) as response:
                if response.headers.get_content_type() != "application/json":
                    raise BackendError("Unexpected backend content type")
                data = response.read(self._max_bytes + 1)
                if len(data) > self._max_bytes:
                    raise BackendError("Backend response too large")
                return json.loads(data)
        except HTTPError as exc:
            exc.close()
            raise BackendError(f"Backend HTTP error ({exc.code})") from None
        except (URLError, OSError, http.client.HTTPException, ValueError, RecursionError):
            raise BackendError("Backend unavailable or invalid response") from None
