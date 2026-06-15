from pathlib import Path
from fastapi import APIRouter
from ..config import SERVICE_NAME, TOKEN_CACHE_PATH

router = APIRouter(tags=["health"])

@router.get("/health")
def health():
    return {"ok": True, "service": SERVICE_NAME, "spotify_authenticated": Path(TOKEN_CACHE_PATH).exists()}

@router.get("/")
def index():
    return {"service": SERVICE_NAME, "docs": "/docs", "health": "/health", "status": "/status", "login_url": "/login-url"}
