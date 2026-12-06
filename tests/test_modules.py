import pytest
from fastapi import APIRouter, Depends
from fastapi.testclient import TestClient
from edulab.core.modules import ModuleSpec, resolve_modules
from edulab.core.auth import current_session, Instructor, hasher
from edulab.main import create_app
from test_app import login

def test_dependencies():
    a = ModuleSpec("a", APIRouter())
    b = ModuleSpec("b", APIRouter(), requires=("a",))
    assert resolve_modules([], extra=(b, a)) == (a, b)
    with pytest.raises(ValueError):
        resolve_modules([], extra=(b,))
    with pytest.raises(ValueError):
        resolve_modules([], extra=(a, a))

def test_extension(tmp_path):
    router = APIRouter()
    @router.get("/example", dependencies=[Depends(current_session)])
    def example():
        return {"ok": True}
    spec = ModuleSpec("example", router, ("Example", "/example"), ("groups",))
    app = create_app(tmp_path / "test.sqlite", extra_modules=(spec,))
    with TestClient(app) as client:
        with app.state.sessions() as db:
            db.add(Instructor(username="teacher", password_hash=hasher.hash("test-password-123")))
            db.commit()
        assert client.get("/example", follow_redirects=False).status_code == 303
        login(client)
        assert client.get("/example").json() == {"ok": True}
        assert 'href="/example"' in client.get("/groups").text


def test_invalid_module_registration(tmp_path):
    with pytest.raises(ValueError, match="Reserved"):
        resolve_modules([], extra=(ModuleSpec("static", APIRouter()),))
    a = ModuleSpec("a", APIRouter(), requires=("b",))
    b = ModuleSpec("b", APIRouter(), requires=("a",))
    with pytest.raises(ValueError, match="Cyclic"):
        resolve_modules([], extra=(a, b))
    router = APIRouter()
    @router.get("/login")
    def invalid():
        return {}
    with pytest.raises(ValueError, match="namespace"):
        create_app(tmp_path / "invalid.sqlite", extra_modules=(ModuleSpec("bad", router),))
