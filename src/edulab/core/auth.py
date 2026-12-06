import hashlib
import secrets
import time
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from fastapi import Request, HTTPException
from .database import Base

class Instructor(Base):
    __tablename__ = "instructors"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(100), unique=True)
    password_hash: Mapped[str] = mapped_column(String(512))

class LoginSession(Base):
    __tablename__ = "login_sessions"
    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    instructor_id: Mapped[int] = mapped_column(ForeignKey("instructors.id"))
    csrf: Mapped[str] = mapped_column(String(64))
    expires: Mapped[int] = mapped_column(Integer)

hasher = PasswordHasher()
def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()

def verify_password(encoded, password):
    try:
        return hasher.verify(encoded, password)
    except VerificationError:
        return False

def current_session(request: Request):
    token = request.cookies.get("edulab_session", "")
    with request.app.state.sessions() as db:
        session = db.get(LoginSession, digest(token))
        if not session or session.expires <= time.time():
            raise HTTPException(401, "Authentication required")
        return session

def check_csrf(session, token):
    if not secrets.compare_digest(session.csrf, token):
        raise HTTPException(403, "Invalid CSRF token")
