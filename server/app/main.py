from fastapi import FastAPI
from .routes import auth, devices, health, playback

app = FastAPI(title="Home Spotify Controller Bridge", version="0.2.0")
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(playback.router)
app.include_router(devices.router)
