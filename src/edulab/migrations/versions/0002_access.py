from alembic import op
import sqlalchemy as sa
revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("access_codes", sa.Column("participant_id", sa.Integer, sa.ForeignKey("participants.id", ondelete="CASCADE"), primary_key=True), sa.Column("code_hash", sa.String(64), nullable=False, unique=True), sa.Column("expires", sa.Integer, nullable=False))
    op.create_table("student_sessions", sa.Column("token_hash", sa.String(64), primary_key=True), sa.Column("participant_id", sa.Integer, sa.ForeignKey("access_codes.participant_id", ondelete="CASCADE"), nullable=False), sa.Column("expires", sa.Integer, nullable=False))
    op.create_index("ix_student_sessions_participant_id", "student_sessions", ["participant_id"])

def downgrade():
    op.drop_table("student_sessions")
    op.drop_table("access_codes")
