from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.db import Base, engine, ensure_extensions, ensure_visual_schema
from app.routers import admin, public
from app import models  # noqa: F401

settings = get_settings()
app = FastAPI(title="World Wisdom API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(public.router)
app.include_router(admin.router)

assets = Path(__file__).resolve().parents[3] / "assets"
if assets.exists():
    app.mount("/assets", StaticFiles(directory=str(assets)), name="assets")


@app.on_event("startup")
def startup() -> None:
    ensure_extensions()
    Base.metadata.create_all(bind=engine)
    ensure_visual_schema()
