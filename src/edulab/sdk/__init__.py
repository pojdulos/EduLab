"""Public API for trusted EduLab extensions, SDK generation 1."""
from dataclasses import dataclass
from fastapi import Request
from sqlalchemy.orm import Session
from edulab.core.modules import ModuleSpec, SDK_VERSION
from edulab.core.auth import current_session, check_csrf
from edulab.modules.groups import service as _groups

@dataclass(frozen=True)
class GroupInfo:
    id: int
    name: str
    archived: bool

@dataclass(frozen=True)
class ParticipantInfo:
    id: int
    group_id: int
    name: str
    student_number: str

def database_session(request: Request) -> Session:
    """Return a session; caller must close it, preferably using with."""
    return request.app.state.sessions()

def list_groups(db: Session) -> tuple[GroupInfo, ...]:
    return tuple(GroupInfo(g.id, g.name, g.archived) for g in _groups.groups(db))

def get_group(db: Session, group_id: int) -> GroupInfo:
    g = _groups.group(db, group_id)
    return GroupInfo(g.id, g.name, g.archived)

def list_participants(db: Session, group_id: int) -> tuple[ParticipantInfo, ...]:
    _groups.group(db, group_id)
    return tuple(ParticipantInfo(p.id, p.group_id, p.name, p.student_number)
                 for p in _groups.participants(db, group_id))

__all__ = ["ModuleSpec", "SDK_VERSION", "GroupInfo", "ParticipantInfo",
           "database_session", "list_groups", "get_group", "list_participants",
           "current_session", "check_csrf"]
