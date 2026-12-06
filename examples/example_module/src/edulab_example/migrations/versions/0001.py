from alembic import op
import sqlalchemy as sa
revision = "example_0001"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("example_notes",
        sa.Column("group_id", sa.Integer, sa.ForeignKey("groups.id"), primary_key=True),
        sa.Column("note", sa.Text, nullable=False))

def downgrade():
    op.drop_table("example_notes")
