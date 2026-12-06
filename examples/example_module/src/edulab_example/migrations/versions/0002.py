from alembic import op
import sqlalchemy as sa
revision = "example_0002"
down_revision = "example_0001"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("example_notes", sa.Column("label", sa.String(100), nullable=False, server_default=""))

def downgrade():
    op.drop_column("example_notes", "label")
