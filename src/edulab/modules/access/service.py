import secrets
import time
from sqlalchemy import select, delete
from edulab.core.auth import digest
from edulab.modules.groups.models import Group, Participant
from .models import AccessCode, StudentSession

def revoke(db, ids):
    db.execute(delete(AccessCode).where(AccessCode.participant_id.in_(ids)))

def issue(db, gid, hours, pid=None):
    if not 1 <= hours <= 8760:
        raise ValueError("Invalid duration")
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")
    group = db.get(Group, gid)
    if not group or group.archived:
        raise LookupError("Active group not found")
    query = select(Participant).where(Participant.group_id == gid).order_by(Participant.name)
    if pid is not None:
        query = query.where(Participant.id == pid)
    participants = db.scalars(query).all()
    if not participants:
        raise LookupError("No participants")
    revoke(db, [p.id for p in participants])
    expires = int(time.time()) + hours * 3600
    rows = []
    for p in participants:
        # 96 bits of entropy; 16 URL-safe characters.
        code = secrets.token_urlsafe(12)
        db.add(AccessCode(participant_id=p.id, code_hash=digest(code), expires=expires))
        rows.append((p.name, p.student_number, code))
    db.commit()
    return group, rows, expires

def identity(db, pid):
    p = db.get(Participant, pid)
    group = db.get(Group, p.group_id) if p else None
    if not group or group.archived:
        return None
    return {"participant_id": p.id, "group_id": group.id, "name": p.name}

def exchange(db, code):
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")
    now = int(time.time())
    grant = db.scalar(select(AccessCode).where(AccessCode.code_hash == digest(code)))
    if not grant or grant.expires <= now:
        return None
    info = identity(db, grant.participant_id)
    if not info:
        return None
    db.execute(delete(StudentSession).where(StudentSession.expires <= now))
    token = secrets.token_urlsafe(32)
    expires = min(grant.expires, now + 8*3600)
    db.add(StudentSession(token_hash=digest(token), participant_id=grant.participant_id, expires=expires))
    db.commit()
    return {"token": token, "expires": expires, **info}

def inspect(db, token):
    now = int(time.time())
    session = db.get(StudentSession, digest(token))
    if not session or session.expires <= now:
        return None
    grant = db.get(AccessCode, session.participant_id)
    if not grant or grant.expires <= now:
        return None
    info = identity(db, session.participant_id)
    return {**info, "expires": session.expires} if info else None
