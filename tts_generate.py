import os
import subprocess
from pathlib import Path
from elevenlabs.client import ElevenLabs
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

TEXT = "Hello! This is a test of the ElevenLabs text to speech API. It sounds pretty natural, doesn't it?"
VOICE_ID = "JBFqnCBsd6RMkjVDRZzb"  # George — change if not in your account
MODEL_ID = "eleven_turbo_v2_5"
OUTPUT_FILE = Path(__file__).parent / "output.mp3"

client = ElevenLabs(api_key=os.environ["ELEVENLABS_API_KEY"])

print(f"Generating speech for: '{TEXT}'")

audio = client.text_to_speech.convert(
    voice_id=VOICE_ID,
    model_id=MODEL_ID,
    text=TEXT,
    output_format="mp3_44100_128",
)

audio_bytes = b"".join(audio)

with open(OUTPUT_FILE, "wb") as f:
    f.write(audio_bytes)

print(f"Saved to {OUTPUT_FILE} ({len(audio_bytes):,} bytes)")
print("Playing...")
subprocess.run(["afplay", str(OUTPUT_FILE)])
print("Done.")
