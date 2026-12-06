"""Run with EDULAB_020_SOURCE pointing to a checkout of the accepted 0.2.0."""
import os
import subprocess
import sys
import re
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from edulab.main import create_app
from test_app import login

def test_upgrade_020(tmp_path, monkeypatch):
    source = os.environ.get("EDULAB_020_SOURCE")
    if not source:
        pytest.skip("Set EDULAB_020_SOURCE to the 0.2.0 checkout")
    path = tmp_path / "old.sqlite"
    env = dict(os.environ, PYTHONPATH=str(Path(source).resolve() / "src"))
    env.pop("EDULAB_MODULES", None)
    script = '''
import re, sys
from fastapi.testclient import TestClient
from edulab.main import create_app
from edulab.core.auth import Instructor, hasher
app = create_app(sys.argv[1])
with TestClient(app) as c:
    with app.state.sessions() as db:
        db.add(Instructor(username="teacher", password_hash=hasher.hash("test-password-123")))
        db.commit()
    def csrf(page):
        return re.search(r'name="csrf" value="([^"]+)"', page.text).group(1)
    c.post("/login", data={"username":"teacher","password":"test-password-123","csrf":csrf(c.get("/login"))})
    token = csrf(c.get("/groups"))
    group = c.post("/groups", data={"name":"Legacy","csrf":token}, follow_redirects=False).headers["location"]
    c.post(group+"/participants", data={"name":"Alice","student_number":"123","csrf":token})
    page = c.post(group+"/access", data={"hours":4,"csrf":token})
    code = re.search(r"<code>([^<]+)</code>", page.text).group(1)
    print(group)
    print(code)
'''
    group, code = subprocess.check_output([sys.executable, "-c", script, str(path)], env=env, text=True).strip().splitlines()
    monkeypatch.delenv("EDULAB_MODULES", raising=False)
    with TestClient(create_app(path)) as c:
        login(c)
        assert "Legacy" in c.get(group).text
        assert "Alice" in c.get(group).text
        assert "123" in c.get(group).text
        assert c.post("/api/v1/access/exchange", json={"code":code}).status_code == 200
