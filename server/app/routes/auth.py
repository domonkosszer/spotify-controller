from fastapi import APIRouter
from fastapi.responses import HTMLResponse
from ..spotify_service import auth_manager

router = APIRouter(tags=["auth"])

@router.get("/login-url")
def login_url():
    return {"url": auth_manager().get_authorize_url()}

@router.get("/callback", response_class=HTMLResponse)
def callback(code: str):
    auth_manager().get_access_token(code, as_dict=True, check_cache=False)
    return """<html><body style='font-family: sans-serif'><h2>Spotify auth complete ✅</h2><p>You can close this tab. The server now has a token_cache.json.</p></body></html>"""
