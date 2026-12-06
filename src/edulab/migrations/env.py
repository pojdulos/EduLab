from alembic import context
from edulab.core.database import Base
from edulab.core import auth
from edulab.modules.groups import models

connection = context.config.attributes["connection"]
context.configure(connection=connection, target_metadata=Base.metadata)
with context.begin_transaction():
    context.run_migrations()
