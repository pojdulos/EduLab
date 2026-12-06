from pathlib import Path
from fastapi import APIRouter, Depends, Request
from edulab.core.auth import current_session
from edulab.core.modules import ModuleSpec

ROOT = Path(__file__).parent
router = APIRouter(dependencies=[Depends(current_session)])

@router.get("/example")
def page(request: Request, session=Depends(current_session)):
    return request.app.state.templates.TemplateResponse(
        request=request, name="example/index.html", context={"csrf": session.csrf})

@router.get("/example/groups/{gid}")
def group_page(gid: int, request: Request, session=Depends(current_session)):
    return request.app.state.templates.TemplateResponse(
        request=request, name="example/index.html",
        context={"csrf": session.csrf, "gid": gid})

@router.get("/api/v1/example/status")
def status():
    return {"module": "example", "status": "ok"}

module = ModuleSpec("example", router, ("Example", "/example"),
                    ("groups", "access"), ROOT / "templates", ROOT / "static",
                    (("Example group", "/example/groups/{gid}"),),
                    migrations=ROOT / "migrations")
