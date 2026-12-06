from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from alembic import command
from alembic.config import Config

class Base(DeclarativeBase):
    pass

def database(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine("sqlite:///" + path.resolve().as_posix(),
                           connect_args={"timeout": 10})
    @event.listens_for(engine, "connect")
    def configure(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")
        connection.execute("PRAGMA busy_timeout=10000")
    with engine.connect() as conn:
        conn.exec_driver_sql("PRAGMA journal_mode=WAL")
    return engine, sessionmaker(engine, expire_on_commit=False)

def migrate(engine, modules=()):
    """Upgrade core and enabled modules under one explicit SQLite transaction."""
    locations = [(Path(__file__).resolve().parents[1] / "migrations", "alembic_version")]
    locations.extend((spec.migrations, f"alembic_version_{spec.id}")
                     for spec in modules if spec.migrations is not None)
    with engine.begin() as conn:
        conn.exec_driver_sql("BEGIN IMMEDIATE")
        for location, version_table in locations:
            config = Config()
            config.set_main_option("script_location", str(location).replace("%", "%%"))
            config.attributes["connection"] = conn
            config.attributes["version_table"] = version_table
            command.upgrade(config, "head")
