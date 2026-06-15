import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.responses import HTMLResponse
import spotipy
from spotipy.oauth2 import SpotifyOAuth

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

SCOPE = " ".join([
    "user-read-playback-state",
    "user-modify-playback-state",
    "user-read-currently-playing",
    "user-library-read",
])

API_KEY = os.getenv("SPOTIFY_BRIDGE_API_KEY", "").strip()
CACHE_PATH = str(BASE_DIR / "token_cache.json")


def require_api_key(x_api_key: Optional[str] = Header(default=None)) -> None:
    """Protect endpoints. Empty API_KEY disables auth for initial dev."""
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing X-API-Key")


def auth_manager() -> SpotifyOAuth:
    client_id = os.getenv("SPOTIFY_CLIENT_ID", "").strip()
    client_secret = os.getenv("SPOTIFY_CLIENT_SECRET", "").strip()
    redirect_uri = os.getenv("SPOTIFY_REDIRECT_URI", "").strip()
    if not client_id or not client_secret or not redirect_uri:
        raise HTTPException(
            status_code=500,
            detail=(
                "Spotify credentials missing. Set SPOTIFY_CLIENT_ID, "
                "SPOTIFY_CLIENT_SECRET and SPOTIFY_REDIRECT_URI in .env"
            ),
        )
    return SpotifyOAuth(
        client_id=client_id,
        client_secret=client_secret,
        redirect_uri=redirect_uri,
        scope=SCOPE,
        cache_path=CACHE_PATH,
        open_browser=False,
    )


def spotify_client() -> spotipy.Spotify:
    return spotipy.Spotify(auth_manager=auth_manager())


app = FastAPI(title="Home Spotify Controller Bridge", version="0.1.0")


@app.get("/health")
def health():
    return {"ok": True, "service": "spotify-controller"}


@app.get("/")
def index():
    return {
        "service": "spotify-controller",
        "docs": "/docs",
        "login_url": "/login-url",
        "current": "/current",
    }


@app.get("/login-url")
def login_url():
    manager = auth_manager()
    return {"url": manager.get_authorize_url()}


@app.get("/callback", response_class=HTMLResponse)
def callback(code: str):
    manager = auth_manager()
    manager.get_access_token(code, as_dict=True, check_cache=False)
    return """
    <html><body style='font-family: sans-serif'>
      <h2>Spotify auth complete ✅</h2>
      <p>You can close this tab. The server now has a token_cache.json.</p>
    </body></html>
    """


@app.get("/current")
def current(_: None = Depends(require_api_key)):
    sp = spotify_client()
    playback = sp.current_playback()
    if not playback:
        return {
            "is_playing": False,
            "track": None,
            "artist": None,
            "album": None,
            "volume": None,
            "device": None,
            "progress_ms": None,
            "duration_ms": None,
        }

    item = playback.get("item") or {}
    artists = item.get("artists") or []
    device = playback.get("device") or {}

    return {
        "is_playing": playback.get("is_playing"),
        "track": item.get("name"),
        "artist": ", ".join(a.get("name", "") for a in artists if a.get("name")),
        "album": (item.get("album") or {}).get("name"),
        "volume": device.get("volume_percent"),
        "device": device.get("name"),
        "device_id": device.get("id"),
        "progress_ms": playback.get("progress_ms"),
        "duration_ms": item.get("duration_ms"),
    }


@app.get("/devices")
def devices(_: None = Depends(require_api_key)):
    sp = spotify_client()
    data = sp.devices() or {}
    return {
        "devices": [
            {
                "id": d.get("id"),
                "name": d.get("name"),
                "type": d.get("type"),
                "is_active": d.get("is_active"),
                "volume": d.get("volume_percent"),
                "is_restricted": d.get("is_restricted"),
            }
            for d in data.get("devices", [])
        ]
    }


def _resolve_device_id(sp: spotipy.Spotify, device_name: Optional[str] = None) -> Optional[str]:
    data = sp.devices() or {}
    devices = data.get("devices", [])
    if device_name:
        needle = device_name.lower()
        for d in devices:
            if needle in (d.get("name") or "").lower():
                return d.get("id")
    for d in devices:
        if d.get("is_active"):
            return d.get("id")
    return devices[0].get("id") if devices else None


@app.post("/play-liked")
def play_liked(
    device_name: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=50),
    _: None = Depends(require_api_key),
):
    sp = spotify_client()
    device_id = _resolve_device_id(sp, device_name=device_name)
    if not device_id:
        raise HTTPException(
            status_code=404,
            detail="No Spotify device found. Open Spotify on the target device first.",
        )

    saved = sp.current_user_saved_tracks(limit=limit)
    uris = [item["track"]["uri"] for item in saved.get("items", []) if item.get("track")]
    if not uris:
        raise HTTPException(status_code=404, detail="No liked songs found or missing user-library-read scope")

    sp.start_playback(device_id=device_id, uris=uris)
    return {"ok": True, "action": "play-liked", "device_id": device_id, "tracks_loaded": len(uris)}


@app.post("/playpause")
def playpause(_: None = Depends(require_api_key)):
    sp = spotify_client()
    playback = sp.current_playback()
    if not playback:
        raise HTTPException(status_code=404, detail="No active Spotify playback/device")

    if playback.get("is_playing"):
        sp.pause_playback()
        return {"ok": True, "action": "pause"}
    sp.start_playback()
    return {"ok": True, "action": "play"}


@app.post("/next")
def next_track(_: None = Depends(require_api_key)):
    spotify_client().next_track()
    return {"ok": True, "action": "next"}


@app.post("/prev")
def previous_track(_: None = Depends(require_api_key)):
    spotify_client().previous_track()
    return {"ok": True, "action": "previous"}


@app.post("/volume")
def volume(
    delta: int = Query(default=0, ge=-100, le=100),
    set_to: Optional[int] = Query(default=None, ge=0, le=100),
    _: None = Depends(require_api_key),
):
    sp = spotify_client()
    playback = sp.current_playback()
    if not playback:
        raise HTTPException(status_code=404, detail="No active Spotify playback/device")

    device = playback.get("device") or {}
    current_volume = device.get("volume_percent")
    if current_volume is None:
        raise HTTPException(status_code=400, detail="Current device has no volume control")

    new_volume = set_to if set_to is not None else current_volume + delta
    new_volume = max(0, min(100, int(new_volume)))
    sp.volume(new_volume)
    return {"ok": True, "volume": new_volume}
