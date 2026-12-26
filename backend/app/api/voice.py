import asyncio, logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from google import genai
from google.genai import types
from ..config import settings
from ..services.gemini_live import greeting_cue, live_config

router = APIRouter()
log = logging.getLogger("uvicorn.error")

async def from_browser(ws: WebSocket, session):
    while True:
        chunk = await ws.receive_bytes()
        if 0 < len(chunk) <= 32000:
            await session.send_realtime_input(
                audio=types.Blob(data=chunk, mime_type="audio/pcm;rate=16000"))

async def from_gemini(ws: WebSocket, session):
    while True:  # receive() ends after each turn
        got = False
        async for msg in session.receive():
            got = True
            sc = msg.server_content
            if sc and sc.interrupted:
                await ws.send_json({"type": "interrupted"})
            if msg.data:
                await ws.send_bytes(msg.data)
            if not sc:
                continue
            for role, t in (("guest", sc.input_transcription), ("ai", sc.output_transcription)):
                if t and t.text:
                    await ws.send_json({"type": "transcript", "role": role, "text": t.text})
            if sc.turn_complete:
                await ws.send_json({"type": "turn_complete"})
        if not got:
            raise ConnectionError("Gemini session closed")

@router.websocket("/ws/voice")
async def voice(ws: WebSocket):
    if ws.headers.get("origin") not in {settings.frontend_origin, "http://127.0.0.1:5173"}:
        await ws.close(code=1008)
        return
    await ws.accept()
    try:
        client = genai.Client(api_key=settings.gemini_api_key.get_secret_value(),
                              http_options={"api_version": "v1beta"})
        async with client.aio.live.connect(model=settings.gemini_live_model, config=live_config()) as session:
            await session.send_realtime_input(text=greeting_cue())
            await ws.send_json({"type": "ready"})
            tasks = [asyncio.create_task(f(ws, session)) for f in (from_browser, from_gemini)]
            try:
                done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
                for t in done:
                    t.result()
            finally:
                for t in tasks:
                    t.cancel()
                await asyncio.gather(*tasks, return_exceptions=True)
    except WebSocketDisconnect:
        pass
    except Exception as e:
        log.error("Voice session failed: %s: %s", type(e).__name__, str(e)[:300])
        try:
            await ws.send_json({"type": "error", "message": "The call dropped. Check the backend terminal, then start again."})
            await ws.close(code=1011)
        except Exception:
            pass
