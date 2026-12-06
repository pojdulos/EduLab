from importlib.metadata import entry_points
import pytest
from fastapi.testclient import TestClient
from edulab.main import create_app
from edulab.core.auth import Instructor, hasher
from test_app import login

@pytest.mark.skipif(not any(e.name == "example" for e in entry_points(group="edulab.modules")),
                    reason="Install examples/example_module to exercise external package")
def test_installed_module(tmp_path, monkeypatch):
    monkeypatch.delenv("EDULAB_MODULES", raising=False)
    with TestClient(create_app(tmp_path / "disabled.sqlite")) as client:
        assert client.get("/example").status_code == 404
    monkeypatch.setenv("EDULAB_MODULES", "example")
    app = create_app(tmp_path / "enabled.sqlite")
    with TestClient(app) as client:
        with app.state.sessions() as db:
            db.add(Instructor(username="teacher", password_hash=hasher.hash("test-password-123")))
            db.commit()
        assert client.get("/api/v1/example/status").status_code == 401
        token = login(client)
        assert "Example module" in client.get("/example").text
        assert client.get("/module-static/example/example.css").status_code == 200
        assert client.get("/api/v1/example/status").json()["status"] == "ok"
        path = client.post("/groups", data={"name":"Example","csrf":token},
                           follow_redirects=False).headers["location"]
        assert f'href="/example{path}"' in client.get(path).text
        assert "Group ID:" in client.get("/example"+path).text
