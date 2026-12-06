import re
import pytest
from fastapi.testclient import TestClient
from edulab.main import create_app
from edulab.core.auth import Instructor, hasher

def csrf(response):
    return re.search(r'name="csrf" value="([^"]+)"', response.text).group(1)

@pytest.fixture
def client(tmp_path):
    app = create_app(tmp_path / "test.sqlite")
    with TestClient(app) as client:
        with app.state.sessions() as db:
            db.add(Instructor(username="teacher", password_hash=hasher.hash("test-password-123")))
            db.commit()
        yield client

def login(client):
    token = csrf(client.get("/login"))
    assert client.post("/login", data={"username":"teacher","password":"test-password-123","csrf":token}, follow_redirects=False).status_code == 303
    return csrf(client.get("/groups"))

def test_auth_and_csrf(client):
    assert client.get("/groups", follow_redirects=False).status_code == 303
    assert client.post("/groups", data={"name":"A","csrf":"bad"}).status_code == 401
    token = login(client)
    assert client.post("/groups", data={"name":"A","csrf":"bad"}).status_code == 403
    assert client.post("/logout", data={"csrf":token}, follow_redirects=False).status_code == 303
    assert client.get("/groups", follow_redirects=False).status_code == 303

def test_groups(client):
    token = login(client)
    response = client.post("/groups", data={"name":"Group A","csrf":token}, follow_redirects=False)
    assert response.status_code == 303
    path = response.headers["location"]
    assert client.post(path+"/bulk", data={"lines":"Alice\t123\nBob","csrf":token}).status_code == 200
    assert "Alice" in client.get(path).text
    assert client.post(path+"/archive", data={"archived":"true","csrf":token}).status_code == 200
    assert client.post(path+"/participants", data={"name":"Charlie","csrf":token}).status_code == 400

def test_roster_pages(client):
    token = login(client)
    path = client.post("/groups", data={"name":"Roster","csrf":token}, follow_redirects=False).headers["location"]
    assert client.get(path+"/participants/new").status_code == 200
    assert client.get(path+"/bulk").status_code == 200
    assert client.get(path+"/edit").status_code == 200
    client.post(path+"/participants", data={"name":"Alice","student_number":"123","csrf":token})
    page = client.get(path)
    assert '<table class="roster">' in page.text
    edit_url = re.search(r'href="([^"]+/participants/\d+/edit)"', page.text).group(1)
    assert 'value="Alice"' in client.get(edit_url).text
    delete_url = edit_url.removesuffix("/edit")+"/delete"
    assert "Confirm removal" in client.get(delete_url).text
    assert "Alice" in client.get(path).text
    client.post(delete_url, data={"csrf":token})
    assert "Alice" not in client.get(path).text
