import argparse
import getpass
import os
import secrets
import time
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Form, HTTPException, Depends
from fastapi.responses import RedirectResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, delete
from edulab.core.database import database, migrate
from edulab.core.auth import Instructor, LoginSession, hasher, digest, verify_password, current_session, check_csrf
from edulab.modules.groups import routes as groups
from edulab.modules.access import routes as access
from edulab.core.limits import AttemptLimiter
from edulab.core.modules import ModuleSpec, resolve_modules, register_modules
from fastapi.exceptions import RequestValidationError

ROOT = Path(__file__).parent

def create_app(path=None, secure_cookie=False, *, extra_modules=()):
    engine, sessions = database(Path(path or os.environ.get("EDULAB_DB", "data/edulab.sqlite")))
    @asynccontextmanager
    async def lifespan(app):
        try:
            migrate(engine, modules)
            yield
        finally:
            engine.dispose()
    app = FastAPI(title="EduLab", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    app.state.sessions = sessions
    templates = Jinja2Templates(directory=ROOT / "templates")
    app.state.templates = templates
    app.state.code_limiter = AttemptLimiter(limit=30)
    app.state.login_limiter = AttemptLimiter()
    builtins = (ModuleSpec("groups", groups.router, groups.navigation),
                ModuleSpec("access", access.router, requires=("groups",)))
    enabled = tuple(s.strip() for s in os.environ.get("EDULAB_MODULES", "").split(",") if s.strip())
    modules = resolve_modules(builtins, enabled, extra_modules)
    app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
    dummy_hash = hasher.hash(secrets.token_hex(32))

    @app.middleware("http")
    async def headers(request, call_next):
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'"
        return response

    @app.exception_handler(HTTPException)
    async def http_error(request, exc):
        if exc.status_code == 401 and request.method == "GET" and not request.url.path.startswith("/api/"):
            return RedirectResponse("/login", 303)
        return PlainTextResponse(str(exc.detail), status_code=exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        return PlainTextResponse('Invalid input', 422)

    @app.exception_handler(ValueError)
    async def invalid(request, exc):
        return PlainTextResponse("Invalid input", 400)

    @app.exception_handler(LookupError)
    async def missing(request, exc):
        return PlainTextResponse("Not found", 404)

    @app.get("/")
    def home():
        return RedirectResponse("/groups", 303)

    @app.get("/login")
    def login_page(request: Request):
        csrf = secrets.token_hex(32)
        response = templates.TemplateResponse(request=request, name="login.html", context={"csrf": csrf})
        response.set_cookie("login_csrf", csrf, httponly=True, samesite="strict", secure=secure_cookie, max_age=600)
        return response

    @app.post("/login")
    def login(request: Request, username: str=Form(...), password: str=Form(...), csrf: str=Form(...)):
        app.state.login_limiter.check(request.client.host if request.client else 'unknown')
        if not csrf or not secrets.compare_digest(csrf, request.cookies.get("login_csrf", "")):
            raise HTTPException(403, "Invalid CSRF token")
        if len(password)>1024 or len(username)>100:
            raise HTTPException(400, "Invalid input")
        with sessions() as db:
            user = db.scalar(select(Instructor).where(Instructor.username == username))
            valid = verify_password(user.password_hash if user else dummy_hash, password)
            if not user or not valid:
                raise HTTPException(401, "Invalid credentials")
            db.execute(delete(LoginSession).where(LoginSession.expires <= int(time.time())))
            old = request.cookies.get("edulab_session")
            if old:
                db.execute(delete(LoginSession).where(LoginSession.token_hash == digest(old)))
            token = secrets.token_urlsafe(32)
            db.add(LoginSession(token_hash=digest(token), instructor_id=user.id,
                                csrf=secrets.token_hex(32), expires=int(time.time())+28800))
            db.commit()
        response = RedirectResponse("/groups", 303)
        response.delete_cookie("login_csrf")
        response.set_cookie("edulab_session", token, httponly=True, samesite="strict", secure=secure_cookie, max_age=28800)
        return response

    @app.post("/logout")
    def logout(csrf: str=Form(...), session=Depends(current_session)):
        check_csrf(session, csrf)
        with sessions() as db:
            db.execute(delete(LoginSession).where(LoginSession.token_hash == session.token_hash))
            db.commit()
        response = RedirectResponse("/login", 303)
        response.delete_cookie("edulab_session")
        return response
    register_modules(app, templates, modules)
    return app

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["init", "serve"])
    parser.add_argument("--db", default=os.environ.get("EDULAB_DB", "data/edulab.sqlite"))
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    if args.command == "init":
        engine, sessions = database(Path(args.db))
        migrate(engine)
        with sessions() as db:
            if db.scalar(select(Instructor)):
                parser.error("Instructor already exists")
            username = input("Instructor username: ").strip()
            password = getpass.getpass("Password (at least 12 characters): ")
            if not username or len(username)>100 or not 12<=len(password)<=1024 or password != getpass.getpass("Repeat password: "):
                parser.error("Invalid username or password")
            db.add(Instructor(username=username, password_hash=hasher.hash(password)))
            db.commit()
        engine.dispose()
    else:
        import uvicorn
        uvicorn.run(create_app(args.db), host="127.0.0.1", port=args.port)

if __name__ == "__main__":
    main()
