from importlib.metadata import entry_points
from pathlib import Path
import pytest
from sqlalchemy import text, inspect
from fastapi import APIRouter
from fastapi.testclient import TestClient
from edulab.core.database import database, migrate
from edulab.core.modules import ModuleSpec
from edulab.main import create_app

def test_failed_migration_rolls_back(tmp_path):
    root = tmp_path / "bad"
    (root / "versions").mkdir(parents=True)
    (root / "env.py").write_text(
        'from alembic import context\n'
        'context.configure(connection=context.config.attributes["connection"], '
        'version_table=context.config.attributes["version_table"], transactional_ddl=True)\n'
        'with context.begin_transaction():\n    context.run_migrations()\n')
    (root / "versions" / "bad.py").write_text(
        'from alembic import op\nrevision="bad"\ndown_revision=None\n'
        'def upgrade():\n    op.execute("CREATE TABLE bad_data (id INTEGER)")\n'
        '    raise RuntimeError("intentional failure")\n')
    engine, _ = database(tmp_path / "failure.sqlite")
    migrate(engine)
    before = set(inspect(engine).get_table_names())
    spec = ModuleSpec("bad", APIRouter(), migrations=root)
    with pytest.raises(RuntimeError, match="intentional failure"):
        migrate(engine, (spec,))
    assert set(inspect(engine).get_table_names()) == before
    engine.dispose()

@pytest.mark.skipif(not any(e.name == "example" for e in entry_points(group="edulab.modules")),
                    reason="Install example module")
def test_module_lifecycle(tmp_path, monkeypatch):
    from edulab_example import module
    from alembic.config import Config
    from alembic import command
    path = tmp_path / "existing.sqlite"
    engine, _ = database(path)
    migrate(engine)
    with engine.begin() as conn:
        conn.execute(text("INSERT INTO groups (name, archived) VALUES ('Existing', 0)"))
        gid = conn.execute(text("SELECT id FROM groups")).scalar_one()
        config = Config()
        config.set_main_option("script_location", str(module.migrations))
        config.attributes.update(connection=conn, version_table="alembic_version_example")
        command.upgrade(config, "example_0001")
        conn.execute(text("INSERT INTO example_notes (group_id, note) VALUES (:gid, 'saved')"), {"gid":gid})
    engine.dispose()
    for enabled in ("example", "", "example"):
        monkeypatch.setenv("EDULAB_MODULES", enabled)
        with TestClient(create_app(path)):
            engine, _ = database(path)
            with engine.connect() as conn:
                assert conn.execute(text("SELECT note, label FROM example_notes")).one() == ("saved", "")
                assert conn.execute(text("SELECT name FROM groups")).scalar_one() == "Existing"
                assert conn.execute(text("SELECT version_num FROM alembic_version_example")).scalar_one() == "example_0002"
            engine.dispose()
