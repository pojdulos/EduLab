from dataclasses import FrozenInstanceError
import pytest
from fastapi import APIRouter
from edulab.sdk import ModuleSpec, SDK_VERSION, get_group, list_groups, list_participants
from edulab.core.modules import resolve_modules
from edulab.main import create_app
from edulab.modules.groups import service
from fastapi.testclient import TestClient

def test_sdk_snapshots(tmp_path):
    app = create_app(tmp_path / "sdk.sqlite")
    with TestClient(app):
        with app.state.sessions() as db:
            group = service.save_group(db, "SDK group")
            gid = group.id
            service.save_participant(db, gid, "Alice", "123")
            snapshot = get_group(db, gid)
            assert snapshot in list_groups(db)
            participants = list_participants(db, gid)
            with pytest.raises(LookupError):
                list_participants(db, -1)
        assert snapshot.name == "SDK group"
        assert participants[0].student_number == "123"
        assert participants[0].group_id == gid
        with pytest.raises(FrozenInstanceError):
            snapshot.name = "Changed"

def test_incompatible_sdk():
    with pytest.raises(ValueError, match="Incompatible SDK"):
        resolve_modules([], extra=[ModuleSpec("future", APIRouter(), sdk_version=SDK_VERSION+1)])
