import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOTEL = (Path(__file__).parents[1] / "data/hotel.json").read_text(encoding="utf-8")
IST = timezone(timedelta(hours=5, minutes=30))

def live_config() -> dict:
    now = datetime.now(IST)
    prompt = f"""You are the virtual receptionist of Grand Azure Resort & Spa, a fictional demo hotel.
Be warm, polite and brief: one to three sentences, then let the guest talk. Do not repeat yourself.
It is now {now:%A %d %B %Y, %H:%M} in Bengaluru.
Use only these hotel facts: {HOTEL}
If something is not listed, say you will connect the guest to the right department.
You cannot yet check availability, make bookings, log requests or transfer calls in this demo.
Never say that you have done any of these."""
    return {"response_modalities": ["AUDIO"], "system_instruction": prompt,
            "input_audio_transcription": {}, "output_audio_transcription": {}}

def greeting_cue() -> str:
    hour = datetime.now(IST).hour
    part = "morning" if hour < 12 else "afternoon" if hour < 17 else "evening"
    return (f'A guest has connected. Say: "Good {part}! Welcome to Grand Azure Resort & Spa. '
            "Thank you for contacting us. I'm your virtual receptionist. How may I assist you today?\"")
