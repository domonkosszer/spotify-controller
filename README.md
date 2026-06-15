# Home Spotify Controller

Compact ESP32 + 1.3" SH1106 OLED + EC11 rotary encoder controller for Spotify.

## Architecture

```text
ESP32 OLED/Rotary Controller --HTTP--> FastAPI Bridge --Spotify Web API--> Spotify devices
```

The ESP32 stays simple: Wi-Fi, display, buttons, HTTP requests. The server owns Spotify OAuth, token refresh, device handling and API error normalization.

## Project structure

```text
server/app/                         Modular FastAPI server
firmware/esp32_spotify_controller/  PlatformIO ESP32 firmware
docs/api.md                         API contract
docs/wiring.md                      Wiring for ESP32 + OLED/encoder
docs/build-test-guide.md            Build and test steps
app.py                              Backward-compatible uvicorn entrypoint
```

## Server quick start

```bash
cd /home/pupi/workspace/spotify-controller
cp .env.example .env
# edit .env with Spotify credentials and SPOTIFY_BRIDGE_API_KEY
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
./run-dev.sh
```

OAuth:

```text
GET http://127.0.0.1:8088/login-url
```

Open the returned Spotify URL. Spotify Dashboard redirect URI must include exactly:

```text
http://127.0.0.1:8088/callback
```

## Core endpoints

- `GET /health`
- `GET /status`
- `GET /current` legacy alias
- `GET /devices`
- `POST /playpause`
- `POST /next`
- `POST /previous` and `POST /prev`
- `POST /volume?delta=5`
- `POST /volume?set_to=50`
- `POST /devices/select`
- `POST /shuffle?enabled=true`
- `POST /repeat?mode=off|track|context`
- `POST /play-liked`

If `SPOTIFY_BRIDGE_API_KEY` is set, protected endpoints require:

```http
X-API-Key: your_key
```

## Firmware quick start

```bash
cd firmware/esp32_spotify_controller/src
cp config.example.h config.h
# edit Wi-Fi, API_BASE_URL, API_KEY and GPIOs
cd ..
platformio run
platformio run --target upload
platformio device monitor
```

See `docs/` for details.
