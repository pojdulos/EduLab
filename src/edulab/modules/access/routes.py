from datetime import datetime, timezone
from typing import Annotated
from fastapi import APIRouter, Request, Depends, Form, HTTPException, Header
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
from edulab.core.auth import current_session, check_csrf
from edulab.modules.groups import service as groups
from edulab.modules.groups.models import Participant
from . import service
from .models import AccessCode

router = APIRouter()
navigation = None

def date_label(timestamp):
    return datetime.fromtimestamp(timestamp, timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M %Z")

@router.get("/groups/{gid}/access")
def settings(gid: int, request: Request, session=Depends(current_session)):
    with request.app.state.sessions() as db:
        group = groups.group(db, gid)
        if group.archived:
            raise HTTPException(400, "Archived group")
        return request.app.state.templates.TemplateResponse(request=request, name="access.html",
            context={"group": group, "participants": groups.participants(db, gid), "csrf": session.csrf})

@router.post("/groups/{gid}/access")
def issue(gid: int, request: Request, hours: int=Form(...), pid: int=Form(0), csrf: str=Form(...), session=Depends(current_session)):
    check_csrf(session, csrf)
    with request.app.state.sessions() as db:
        group, rows, expires = service.issue(db, gid, hours, pid or None)
    return request.app.state.templates.TemplateResponse(request=request, name="codes.html",
        context={"group": group, "rows": rows, "expires": date_label(expires), "csrf": session.csrf})

@router.post("/groups/{gid}/access/revoke")
def revoke(gid: int, request: Request, pid: int=Form(0), csrf: str=Form(...), session=Depends(current_session)):
    check_csrf(session, csrf)
    with request.app.state.sessions() as db:
        groups.group(db, gid)
        query = select(Participant.id).where(Participant.group_id == gid)
        if pid:
            query = query.where(Participant.id == pid)
        service.revoke(db, list(db.scalars(query)))
        db.commit()
    return RedirectResponse(f"/groups/{gid}", 303)

class ExchangeRequest(BaseModel):
    code: str = Field(min_length=16, max_length=16, pattern=r"^[A-Za-z0-9_-]+$")

@router.post("/api/v1/access/exchange")
def exchange(body: ExchangeRequest, request: Request):
    request.app.state.code_limiter.check(request.client.host if request.client else "unknown")
    with request.app.state.sessions() as db:
        result = service.exchange(db, body.code)
    if not result:
        raise HTTPException(401, "Invalid or expired code")
    return result

@router.get("/api/v1/access/session")
def inspect(request: Request, authorization: Annotated[str | None, Header()] = None):
    if not authorization or not authorization.startswith("Bearer ") or len(authorization) != 50:
        raise HTTPException(401, "Invalid session")
    with request.app.state.sessions() as db:
        result = service.inspect(db, authorization[7:])
    if not result:
        raise HTTPException(401, "Invalid session")
    return result
