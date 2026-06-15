# Spotify Controller API

All control endpoints are intended for LAN/Tailscale use only. If `SPOTIFY_BRIDGE_API_KEY` is configured, send `X-API-Key` on every ESP32 request.

## `GET /health`

Unauthenticated health check.

```json
{
  "ok": true,
  "service": "spotify-controller",
  "spotify_authenticated": true
}
```

## `GET /status`

Main ESP32 polling endpoint.

```json
{
  "ok": true,
  "spotify": {
    "authenticated": true,
    "device_available": true,
    "active_device_id": "device-id",
    "active_device_name": "Domonkos MacBook",
    "is_playing": true
  },
  "track": {
    "title": "Song Title",
    "artist": "Artist",
    "album": "Album",
    "duration_ms": 180000,
    "progress_ms": 42000
  },
  "volume": 57,
  "shuffle": false,
  "repeat": "off"
}
```

If no playback exists, `track` is `null` and `message` explains the state.

## Playback commands

```http
POST /playpause
POST /next
POST /previous
POST /prev
POST /volume?delta=5
POST /volume?delta=-5
POST /volume?set_to=50
```

Volume is clamped to `0..100`.

## Devices

```http
GET /devices
POST /devices/select
```

Select body:

```json
{
  "device_id": "spotify-device-id",
  "play": false
}
```

## Optional controls

```http
POST /shuffle?enabled=true
POST /repeat?mode=off
POST /repeat?mode=track
POST /repeat?mode=context
POST /play-liked
```

## Error shape

FastAPI wraps raised errors under `detail`:

```json
{
  "detail": {
    "code": "NO_DEVICE",
    "message": "No Spotify device found. Open Spotify on the target device first."
  }
}
```

Important codes:

- `UNAUTHORIZED`: missing/wrong API key
- `CONFIG_MISSING`: `.env` Spotify credentials missing
- `SPOTIFY_AUTH_ERROR`: OAuth/token problem
- `NO_DEVICE`: no Spotify device available
- `VOLUME_UNSUPPORTED`: current device has no volume control
- `NO_LIKED_SONGS`: liked songs unavailable or scope missing
