from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from edulab.core.auth import current_session, check_csrf
from . import service
from edulab.modules.access.models import AccessCode
from edulab.modules.access.service import revoke
from sqlalchemy import select
import time
from datetime import datetime, timezone

router = APIRouter(prefix="/groups", dependencies=[Depends(current_session)])
navigation = ("Groups", "/groups")

def redirect(path):
    return RedirectResponse(path, status_code=303)

@router.get("")
def index(request: Request, session=Depends(current_session)):
    with request.app.state.sessions() as db:
        return request.app.state.templates.TemplateResponse(request=request, name="groups.html",
            context={"groups": service.groups(db), "csrf": session.csrf})

@router.get("/{gid}")
def detail(gid: int, request: Request, session=Depends(current_session)):
    with request.app.state.sessions() as db:
        return request.app.state.templates.TemplateResponse(request=request, name="group.html",
            context={"group": service.group(db, gid), "participants": service.participants(db, gid), "csrf": session.csrf,
                     "codes": {c.participant_id: datetime.fromtimestamp(c.expires, timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M %Z") if c.expires > time.time() else "Expired" for c in db.scalars(select(AccessCode).join(service.Participant).where(service.Participant.group_id == gid))}})

@router.post("")
def create(request: Request, name: str=Form(...), csrf: str=Form(...), session=Depends(current_session)):
    check_csrf(session, csrf)
    with request.app.state.sessions() as db:
        obj = service.save_group(db, name)
        return redirect(f"/groups/{obj.id}")

@router.post("/{gid}/edit")
def edit(gid: int, request: Request, name: str=Form(...), csrf: str=Form(...), session=Depends(current_session)):
    check_csrf(session, csrf)
    with request.app.state.sessions() as db:
        service.save_group(db, name, gid)
    return redirect(f"/groups/{gid}")

@router.post("/{gid}/archive")
def archive(gid: int, request: Request, archived: bool=Form(...), csrf: str=Form(...), session=Depends(current_session)):
    check_csrf(session, csrf)
    with request.app.state.sessions() as db:
        db.connection().exec_driver_sql('BEGIN IMMEDIATE')
        service.group(db, gid).archived = archived
        if archived:
            revoke(db, [p.id for p in service.participants(db, gid)])
        db.commit()
    return redirect(f"/groups/{gid}")

@router.post("/{gid}/participants")
def add(gid: int, request: Request, name: str=Form(...), student_number: str=Form(""), csrf: str=Form(...), session=Depends(current_session)):
    check_csrf(session, csrf)
    with request.app.state.sessions() as db:
        service.save_participant(db, gid, name, student_number)
    return redirect(f"/groups/{gid}")

@router.post("/{gid}/bulk")
def bulk(gid: int, request: Request, lines: str=Form(...), csrf: str=Form(...), session=Depends(current_session)):
    check_csrf(session, csrf)
    with request.app.state.sessions() as db:
        service.bulk_add(db, gid, lines)
    return redirect(f"/groups/{gid}")

@router.post("/{gid}/participants/{pid}/edit")
def edit_participant(gid: int, pid: int, request: Request, name: str=Form(...), student_number: str=Form(""), csrf: str=Form(...), session=Depends(current_session)):
    check_csrf(session, csrf)
    with request.app.state.sessions() as db:
        service.save_participant(db, gid, name, student_number, pid)
    return redirect(f"/groups/{gid}")

@router.post("/{gid}/participants/{pid}/delete")
def delete(gid: int, pid: int, request: Request, csrf: str=Form(...), session=Depends(current_session)):
    check_csrf(session, csrf)
    with request.app.state.sessions() as db:
        service.remove_participant(db, gid, pid)
    return redirect(f"/groups/{gid}")

def form_page(request, session, gid, mode, pid=None):
    with request.app.state.sessions() as db:
        group = service.group(db, gid)
        participant = None
        if mode != "settings" and group.archived:
            raise ValueError("Archived group")
        if pid is not None:
            participant = next((p for p in service.participants(db, gid) if p.id == pid), None)
            if participant is None:
                raise LookupError("Participant not found")
        return request.app.state.templates.TemplateResponse(request=request, name="group_form.html",
            context={"group": group, "participant": participant, "mode": mode, "csrf": session.csrf})

@router.get("/{gid}/edit")
def settings_page(gid: int, request: Request, session=Depends(current_session)):
    return form_page(request, session, gid, "settings")

@router.get("/{gid}/participants/new")
def add_page(gid: int, request: Request, session=Depends(current_session)):
    return form_page(request, session, gid, "add")

@router.get("/{gid}/bulk")
def bulk_page(gid: int, request: Request, session=Depends(current_session)):
    return form_page(request, session, gid, "bulk")

@router.get("/{gid}/participants/{pid}/edit")
def edit_page(gid: int, pid: int, request: Request, session=Depends(current_session)):
    return form_page(request, session, gid, "edit", pid)

@router.get("/{gid}/participants/{pid}/delete")
def delete_page(gid: int, pid: int, request: Request, session=Depends(current_session)):
    return form_page(request, session, gid, "delete", pid)
