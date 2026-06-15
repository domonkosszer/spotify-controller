from typing import Optional
from fastapi import Header, HTTPException
from .config import API_KEY

def require_api_key(x_api_key: Optional[str] = Header(default=None)) -> None:
    """Protect control endpoints. Empty API_KEY disables auth for first local dev."""
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail={"code": "UNAUTHORIZED", "message": "Invalid or missing X-API-Key"})
