from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from app import models  # noqa: F401
from app.config import settings
from app.db import Base, engine
from app.routers import api, auth, pages, webhook

Base.metadata.create_all(bind=engine)

app = FastAPI(title="KODE Pulse")

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    max_age=60 * 60 * 24 * 30,
    same_site="lax",
    https_only=settings.is_production,
)

# The mobile/web app calls the API from other origins. It uses bearer tokens, not cookies,
# so allowing any origin does not expose anyone's login.
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

app.include_router(api.router, prefix="/api/v1", tags=["app-api"])
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(webhook.router, prefix="/api", tags=["webhook"])
app.include_router(pages.router, tags=["pages"])
