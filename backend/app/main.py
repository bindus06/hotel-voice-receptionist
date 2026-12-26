import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.voice import router as voice_router
from .config import settings

app = FastAPI(title="Grand Azure Receptionist")
app.include_router(voice_router)
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin],
                   allow_methods=["*"], allow_headers=["*"])
HOTEL = json.loads((Path(__file__).parent / "data/hotel.json").read_text())

@app.get("/api/health")
def health():
    return {"status": "ok", "key_configured": bool(settings.gemini_api_key.get_secret_value())}

@app.get("/api/hotel/info")
def hotel_info():
    return HOTEL
