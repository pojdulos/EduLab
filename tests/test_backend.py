import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import pytest
from edulab.sdk.backend import BackendClient, BackendError

@pytest.fixture
def backend():
    seen = []
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append((self.path, self.headers.get("Authorization")))
            if self.path == "/redirect":
                self.send_response(302)
                self.send_header("Location", "/target")
                self.end_headers()
                return
            if self.path == "/error":
                self.send_response(503)
                self.end_headers()
                self.wfile.write(b"private-secret")
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/plain" if self.path == "/text" else "application/json")
            self.end_headers()
            self.wfile.write(b"invalid" if self.path == "/invalid" else json.dumps({"ok": True}).encode())
        def log_message(self, *args):
            pass
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", seen
    finally:
        server.shutdown()
        server.server_close()
        thread.join()

def test_backend_client(backend):
    url, seen = backend
    client = BackendClient(url, token="test-token")
    assert client.get_json("/status") == {"ok": True}
    assert seen == [("/status", "Bearer test-token")]
    with pytest.raises(BackendError, match="302"):
        client.get_json("/redirect")
    assert not any(path == "/target" for path, _ in seen)
    for path in ("/invalid", "/text", "/error"):
        with pytest.raises(BackendError) as exc:
            client.get_json(path)
        assert "private-secret" not in str(exc.value)
        assert "test-token" not in str(exc.value)
    with pytest.raises(BackendError, match="too large"):
        BackendClient(url, max_bytes=2).get_json("/status")

def test_backend_configuration():
    for url in ("http://example.com", "https://user:pass@example.com", "https://example.com/path", "file:///tmp/x"):
        with pytest.raises(ValueError):
            BackendClient(url)
    client = BackendClient("https://example.com")
    for path in ("//other", "https://other", "/../x", "/x?token=secret"):
        with pytest.raises(ValueError):
            client.get_json(path)
