"""Run from backend/: python -m scripts.check_gemini"""
import asyncio, wave
from google import genai
from app.config import settings

async def main():
    key = settings.gemini_api_key.get_secret_value()
    if not key:
        raise SystemExit("Set GEMINI_API_KEY in backend/.env")
    client = genai.Client(api_key=key, http_options={"api_version": "v1beta"})
    print("Live-capable models for your key:")
    for m in client.models.list():
        if "bidiGenerateContent" in (m.supported_actions or []):
            print("  ", m.name)
    audio = bytearray()
    async with client.aio.live.connect(model=settings.gemini_live_model,
                                       config={"response_modalities": ["AUDIO"]}) as s:
        await s.send_realtime_input(text="Greet a hotel guest in one sentence.")
        async for msg in s.receive():
            if msg.data:
                audio.extend(msg.data)
            if msg.server_content and msg.server_content.turn_complete:
                break
    if not audio:
        raise SystemExit("FAIL: connected, but no audio came back")
    with wave.open("check.wav", "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(24000); f.writeframes(bytes(audio))
    print("PASS: play backend/check.wav")

async def run():
    await asyncio.wait_for(main(), 60)

asyncio.run(run())