"""Startup-only registration of trusted Python extensions."""
from dataclasses import dataclass
from importlib.metadata import entry_points
from pathlib import Path
import re
from fastapi import APIRouter
from fastapi.staticfiles import StaticFiles
from jinja2 import ChoiceLoader, PrefixLoader, FileSystemLoader

SDK_VERSION = 1

@dataclass(frozen=True)
class ModuleSpec:
    id: str
    router: APIRouter
    navigation: tuple[str, str] | None = None
    requires: tuple[str, ...] = ()
    templates: Path | None = None
    static: Path | None = None
    group_links: tuple[tuple[str, str], ...] = ()
    migrations: Path | None = None
    sdk_version: int = SDK_VERSION

def resolve_modules(builtins, enabled=(), extra=()):
    specs = list(builtins) + list(extra)
    discovered = entry_points(group="edulab.modules")
    for name in enabled:
        matches = [ep for ep in discovered if ep.name == name]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one installed module: {name}")
        spec = matches[0].load()
        if not isinstance(spec, ModuleSpec) or spec.id != name:
            raise ValueError(f"Invalid module declaration: {name}")
        specs.append(spec)
    by_id = {}
    for spec in specs:
        if not isinstance(spec, ModuleSpec) or not re.fullmatch(r"[a-z][a-z0-9_]*", spec.id):
            raise ValueError("Invalid module ID")
        if spec.id in {"static", "login", "logout", "api", "docs", "redoc", "module_static", "alembic_version"}:
            raise ValueError(f"Reserved module ID: {spec.id}")
        if spec.sdk_version != SDK_VERSION:
            raise ValueError(f"Incompatible SDK version for module {spec.id}: {spec.sdk_version}")
        if spec.id in by_id:
            raise ValueError(f"Duplicate module: {spec.id}")
        by_id[spec.id] = spec
    ordered, visiting, done = [], set(), set()
    def visit(name):
        if name in done:
            return
        if name in visiting or name not in by_id:
            raise ValueError(f"Cyclic or missing module dependency: {name}")
        visiting.add(name)
        for dependency in by_id[name].requires:
            visit(dependency)
        visiting.remove(name)
        done.add(name)
        ordered.append(by_id[name])
    for name in by_id:
        visit(name)
    return tuple(ordered)

def register_modules(app, templates, modules):
    loaders = {}
    routes = {(r.path, method) for r in app.routes for method in (getattr(r, "methods", None) or ())}
    for spec in modules:
        for route in spec.router.routes:
            if spec.id not in ("groups", "access"):
                allowed = (f"/{spec.id}", f"/api/v1/{spec.id}")
                if not any(route.path == prefix or route.path.startswith(prefix + "/") for prefix in allowed):
                    raise ValueError(f"Route outside module namespace: {route.path}")
            for method in getattr(route, "methods", None) or ():
                key = (route.path, method)
                if key in routes:
                    raise ValueError(f"Duplicate route: {key}")
                routes.add(key)
        app.include_router(spec.router)
        if spec.templates is not None:
            loaders[spec.id] = FileSystemLoader(str(spec.templates))
        if spec.static is not None:
            app.mount(f"/module-static/{spec.id}", StaticFiles(directory=spec.static), name=f"module-static-{spec.id}")
    templates.env.loader = ChoiceLoader([templates.env.loader, PrefixLoader(loaders)])
    templates.env.globals["navigation"] = [s.navigation for s in modules if s.navigation]
    templates.env.globals["group_links"] = tuple(link for s in modules for link in s.group_links)
    app.state.modules = modules
