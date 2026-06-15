# Build and Test Guide

## 1. Server

```bash
cd /home/pupi/workspace/spotify-controller
source .venv/bin/activate
./run-dev.sh
```

In another terminal:

```bash
cd /home/pupi/workspace/spotify-controller
set -a
source .env
set +a
./test-api.sh
```

Manual smoke tests:

```bash
curl -fsS http://127.0.0.1:8088/health
curl -fsS -H "X-API-Key: $SPOTIFY_BRIDGE_API_KEY" http://127.0.0.1:8088/status
curl -fsS -H "X-API-Key: $SPOTIFY_BRIDGE_API_KEY" http://127.0.0.1:8088/devices
curl -fsS -X POST -H "X-API-Key: $SPOTIFY_BRIDGE_API_KEY" http://127.0.0.1:8088/playpause
```

If status says no device: open Spotify on phone/laptop and press play once.

## 2. Firmware

Install PlatformIO if needed, then:

```bash
cd /home/pupi/workspace/spotify-controller/firmware/esp32_spotify_controller/src
cp config.example.h config.h
# edit config.h
cd ..
platformio run
platformio run --target upload
platformio device monitor
```

## 3. Functional test checklist

- OLED shows boot screen.
- ESP32 connects to Wi-Fi.
- OLED changes from boot to track/status screen.
- Knob click toggles play/pause.
- Rotating knob changes volume in 5% steps.
- Optional previous/next buttons work.
- If server stops, OLED shows `Server offline`.
- If Spotify has no active device, OLED shows an API/Spotify error rather than crashing.

## 4. Common fixes

### Display blank

- Check SDA/SCL order.
- Confirm display is SH1106 for 1.3".
- Try 3V3 instead of 5V.
- Check I2C address if needed; common addresses are `0x3C` and `0x3D`.

### Encoder direction reversed

Swap CLK and DT pins in wiring, or invert logic in `input.cpp`.

### HTTP 401

`API_KEY` in firmware does not match `SPOTIFY_BRIDGE_API_KEY` in server `.env`.

### HTTP 404 / no device

Open Spotify on a real device first. The Spotify Web API can only control visible devices.

### Token/auth errors

Visit `/login-url` again. If scopes changed, remove/backup `token_cache.json` and re-authorize.
