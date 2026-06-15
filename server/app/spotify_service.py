from typing import Optional

from fastapi import HTTPException
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from spotipy.exceptions import SpotifyException

from . import config


def auth_manager() -> SpotifyOAuth:
    if not config.CLIENT_ID or not config.CLIENT_SECRET or not config.REDIRECT_URI:
        raise HTTPException(status_code=500, detail={"code": "CONFIG_MISSING", "message": "Set SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET and SPOTIFY_REDIRECT_URI in .env"})
    return SpotifyOAuth(
        client_id=config.CLIENT_ID,
        client_secret=config.CLIENT_SECRET,
        redirect_uri=config.REDIRECT_URI,
        scope=config.SPOTIFY_SCOPES,
        cache_path=config.TOKEN_CACHE_PATH,
        open_browser=False,
    )


def spotify_client() -> spotipy.Spotify:
    return spotipy.Spotify(auth_manager=auth_manager())


def api_error(code: str, message: str, status_code: int = 400):
    raise HTTPException(status_code=status_code, detail={"code": code, "message": message})


def spotify_call(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except SpotifyException as exc:
        status = getattr(exc, "http_status", None) or 500
        reason = getattr(exc, "reason", None) or str(exc)
        if status in (401, 403):
            api_error("SPOTIFY_AUTH_ERROR", f"Spotify authorization failed: {reason}", status)
        if status == 404:
            api_error("SPOTIFY_NOT_FOUND", f"Spotify resource/device not found: {reason}", 404)
        api_error("SPOTIFY_API_ERROR", f"Spotify API error: {reason}", status)


def serialize_device(device: dict) -> dict:
    return {
        "id": device.get("id"),
        "name": device.get("name"),
        "type": device.get("type"),
        "is_active": device.get("is_active"),
        "volume": device.get("volume_percent"),
        "is_restricted": device.get("is_restricted"),
    }


def get_devices(sp: spotipy.Spotify) -> list[dict]:
    data = spotify_call(sp.devices) or {}
    return [serialize_device(d) for d in data.get("devices", [])]


def resolve_device_id(sp: spotipy.Spotify, device_name: Optional[str] = None, device_id: Optional[str] = None) -> Optional[str]:
    devices = get_devices(sp)
    if device_id and any(d.get("id") == device_id for d in devices):
        return device_id
    if device_name:
        needle = device_name.lower()
        for d in devices:
            if needle in (d.get("name") or "").lower():
                return d.get("id")
    for d in devices:
        if d.get("is_active"):
            return d.get("id")
    return devices[0].get("id") if devices else None


def status_payload(sp: spotipy.Spotify) -> dict:
    playback = spotify_call(sp.current_playback)
    devices = get_devices(sp)
    active_device = next((d for d in devices if d.get("is_active")), None)

    if not playback:
        return {
            "ok": True,
            "spotify": {
                "authenticated": True,
                "device_available": bool(devices),
                "active_device_id": active_device.get("id") if active_device else None,
                "active_device_name": active_device.get("name") if active_device else None,
                "is_playing": False,
            },
            "track": None,
            "volume": active_device.get("volume") if active_device else None,
            "shuffle": None,
            "repeat": None,
            "message": "No active playback" if devices else "No Spotify device found",
        }

    item = playback.get("item") or {}
    artists = item.get("artists") or []
    device = playback.get("device") or {}
    return {
        "ok": True,
        "spotify": {
            "authenticated": True,
            "device_available": bool(device.get("id") or devices),
            "active_device_id": device.get("id"),
            "active_device_name": device.get("name"),
            "is_playing": bool(playback.get("is_playing")),
        },
        "track": {
            "title": item.get("name"),
            "artist": ", ".join(a.get("name", "") for a in artists if a.get("name")),
            "album": (item.get("album") or {}).get("name"),
            "duration_ms": item.get("duration_ms"),
            "progress_ms": playback.get("progress_ms"),
        } if item else None,
        "volume": device.get("volume_percent"),
        "shuffle": playback.get("shuffle_state"),
        "repeat": playback.get("repeat_state"),
    }
