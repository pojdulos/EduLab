from alembic import op
import sqlalchemy as sa
revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("instructors", sa.Column("id", sa.Integer, primary_key=True), sa.Column("username", sa.String(100), nullable=False, unique=True), sa.Column("password_hash", sa.String(512), nullable=False))
    op.create_table("login_sessions", sa.Column("token_hash", sa.String(64), primary_key=True), sa.Column("instructor_id", sa.Integer, sa.ForeignKey("instructors.id"), nullable=False), sa.Column("csrf", sa.String(64), nullable=False), sa.Column("expires", sa.Integer, nullable=False))
    op.create_table("groups", sa.Column("id", sa.Integer, primary_key=True), sa.Column("name", sa.String(200), nullable=False), sa.Column("archived", sa.Boolean, nullable=False))
    op.create_table("participants", sa.Column("id", sa.Integer, primary_key=True), sa.Column("group_id", sa.Integer, sa.ForeignKey("groups.id", ondelete="CASCADE"), nullable=False), sa.Column("name", sa.String(200), nullable=False), sa.Column("student_number", sa.String(80), nullable=False))
    op.create_index("ix_participants_group_id", "participants", ["group_id"])

def downgrade():
    op.drop_table("participants")
    op.drop_table("groups")
    op.drop_table("login_sessions")
    op.drop_table("instructors")
