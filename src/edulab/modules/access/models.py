from sqlalchemy import ForeignKey, String, Integer
from sqlalchemy.orm import Mapped, mapped_column
from edulab.core.database import Base

class AccessCode(Base):
    __tablename__ = "access_codes"
    participant_id: Mapped[int] = mapped_column(ForeignKey("participants.id", ondelete="CASCADE"), primary_key=True)
    code_hash: Mapped[str] = mapped_column(String(64), unique=True)
    expires: Mapped[int] = mapped_column(Integer)

class StudentSession(Base):
    __tablename__ = "student_sessions"
    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    participant_id: Mapped[int] = mapped_column(ForeignKey("access_codes.participant_id", ondelete="CASCADE"), index=True)
    expires: Mapped[int] = mapped_column(Integer)
