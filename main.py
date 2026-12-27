from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlmodel import Session, select

from config import settings
from db import create_db_and_tables, engine
from models import User, UserRole
from auth import hash_password
from routers import auth, devices, audit, dashboard

app = FastAPI(
    title=settings.app_name,
    version="0.2.0",
    description="CTOS ONE — Central de operações digitais autorizadas. Inspirado conceitualmente no ctOS.",
    docs_url="/docs" if settings.environment != "production" else None,
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list + (["*"] if settings.environment == "development" else []),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

app.include_router(dashboard.router)
app.include_router(auth.router)
app.include_router(devices.router)
app.include_router(audit.router)

STATIC_DIR = Path(__file__).parent / "static"
if STATIC_DIR.exists():
    assets_dir = STATIC_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

@app.on_event("startup")
def on_startup():
    create_db_and_tables()
    with Session(engine) as session:
        exists = session.exec(select(User)).first()
        if exists is None and settings.bootstrap_admin_email and settings.bootstrap_admin_password:
            admin = User(
                email=settings.bootstrap_admin_email.lower().strip(),
                hashed_password=hash_password(settings.bootstrap_admin_password),
                full_name="Administrador",
                role=UserRole.ADMIN,
            )
            session.add(admin)
            session.commit()
            print(f"[CTOS] Admin bootstrap criado: {admin.email}")

@app.get("/")
def serve_frontend():
    index = STATIC_DIR / "index.html"
    if index.exists():
        return FileResponse(index)
    return {"message": "CTOS ONE API", "version": "0.2.0", "docs": "/docs", "health": "/health"}

@app.get("/{full_path:path}")
def spa_fallback(full_path: str):
    if full_path.startswith(("api/", "docs", "openapi.json", "health", "assets/")):
        return {"detail": "Not Found"}
    index = STATIC_DIR / "index.html"
    if index.exists():
        return FileResponse(index)
    return {"detail": "Frontend não encontrado"}
