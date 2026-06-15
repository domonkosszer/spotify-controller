from typing import Optional
from fastapi import APIRouter, Depends, Query
from ..security import require_api_key
from ..spotify_service import spotify_client, spotify_call, status_payload, api_error, resolve_device_id

router = APIRouter(tags=["playback"])

@router.get("/status")
def status(_: None = Depends(require_api_key)):
    return status_payload(spotify_client())

# Backward-compatible alias for the old ESP/API.
@router.get("/current")
def current(_: None = Depends(require_api_key)):
    payload = status_payload(spotify_client())
    track = payload.get("track") or {}
    spotify = payload.get("spotify") or {}
    return {
        "is_playing": spotify.get("is_playing", False),
        "track": track.get("title"),
        "artist": track.get("artist"),
        "album": track.get("album"),
        "volume": payload.get("volume"),
        "device": spotify.get("active_device_name"),
        "device_id": spotify.get("active_device_id"),
        "progress_ms": track.get("progress_ms"),
        "duration_ms": track.get("duration_ms"),
    }

@router.post("/playpause")
def playpause(_: None = Depends(require_api_key)):
    sp = spotify_client()
    playback = spotify_call(sp.current_playback)
    if not playback:
        device_id = resolve_device_id(sp)
        if not device_id:
            api_error("NO_DEVICE", "No Spotify device found. Open Spotify on the target device first.", 404)
        spotify_call(sp.start_playback, device_id=device_id)
        return {"ok": True, "action": "play", "is_playing": True, "device_id": device_id}
    if playback.get("is_playing"):
        spotify_call(sp.pause_playback)
        return {"ok": True, "action": "pause", "is_playing": False}
    spotify_call(sp.start_playback)
    return {"ok": True, "action": "play", "is_playing": True}

@router.post("/next")
def next_track(_: None = Depends(require_api_key)):
    spotify_call(spotify_client().next_track)
    return {"ok": True, "action": "next"}

@router.post("/previous")
@router.post("/prev")
def previous_track(_: None = Depends(require_api_key)):
    spotify_call(spotify_client().previous_track)
    return {"ok": True, "action": "previous"}

@router.post("/volume")
def volume(delta: int = Query(default=0, ge=-100, le=100), set_to: Optional[int] = Query(default=None, ge=0, le=100), _: None = Depends(require_api_key)):
    sp = spotify_client()
    playback = spotify_call(sp.current_playback)
    if not playback:
        api_error("NO_DEVICE", "No active Spotify playback/device", 404)
    device = playback.get("device") or {}
    current_volume = device.get("volume_percent")
    if current_volume is None:
        api_error("VOLUME_UNSUPPORTED", "Current device has no volume control", 400)
    new_volume = set_to if set_to is not None else current_volume + delta
    new_volume = max(0, min(100, int(new_volume)))
    spotify_call(sp.volume, new_volume)
    return {"ok": True, "volume": new_volume}

@router.post("/shuffle")
def shuffle(enabled: bool = Query(...), _: None = Depends(require_api_key)):
    spotify_call(spotify_client().shuffle, enabled)
    return {"ok": True, "shuffle": enabled}

@router.post("/repeat")
def repeat(mode: str = Query(..., pattern="^(off|track|context)$"), _: None = Depends(require_api_key)):
    spotify_call(spotify_client().repeat, mode)
    return {"ok": True, "repeat": mode}

@router.post("/play-liked")
def play_liked(device_name: Optional[str] = Query(default=None), limit: int = Query(default=50, ge=1, le=50), _: None = Depends(require_api_key)):
    sp = spotify_client()
    device_id = resolve_device_id(sp, device_name=device_name)
    if not device_id:
        api_error("NO_DEVICE", "No Spotify device found. Open Spotify on the target device first.", 404)
    saved = spotify_call(sp.current_user_saved_tracks, limit=limit)
    uris = [item["track"]["uri"] for item in saved.get("items", []) if item.get("track")]
    if not uris:
        api_error("NO_LIKED_SONGS", "No liked songs found or missing user-library-read scope", 404)
    spotify_call(sp.start_playback, device_id=device_id, uris=uris)
    return {"ok": True, "action": "play-liked", "device_id": device_id, "tracks_loaded": len(uris)}
