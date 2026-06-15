from pydantic import BaseModel
from fastapi import APIRouter, Depends
from ..security import require_api_key
from ..spotify_service import spotify_client, get_devices, spotify_call, api_error

router = APIRouter(tags=["devices"])

class SelectDeviceRequest(BaseModel):
    device_id: str
    play: bool = False

@router.get("/devices")
def devices(_: None = Depends(require_api_key)):
    return {"ok": True, "devices": get_devices(spotify_client())}

@router.post("/devices/select")
def select_device(req: SelectDeviceRequest, _: None = Depends(require_api_key)):
    sp = spotify_client()
    devices = get_devices(sp)
    if not any(d.get("id") == req.device_id for d in devices):
        api_error("NO_SUCH_DEVICE", "Device not found. Open Spotify on the target device first.", 404)
    spotify_call(sp.transfer_playback, device_id=req.device_id, force_play=req.play)
    return {"ok": True, "selected_device_id": req.device_id, "play": req.play}
