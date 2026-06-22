# Requires mpv for real-time streaming playback: brew install mpv
import os
import time
from elevenlabs import stream as el_stream
from elevenlabs.client import ElevenLabs
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

TEXT = (
    "This audio is being streamed in real time using the ElevenLabs streaming API. "
    "Notice how playback begins almost immediately, before the full audio has been generated."
)
VOICE_ID = "JBFqnCBsd6RMkjVDRZzb"  # George
MODEL_ID = "eleven_turbo_v2_5"

client = ElevenLabs(api_key=os.environ["ELEVENLABS_API_KEY"])

print(f"Streaming: '{TEXT[:70]}...'")

start = time.time()
first_audio_logged = [False]


def measured_stream(audio_stream):
    for chunk in audio_stream:
        if chunk and not first_audio_logged[0]:
            ttfa_ms = (time.time() - start) * 1000
            print(f"[Time to first audio: {ttfa_ms:.0f}ms]")
            first_audio_logged[0] = True
        yield chunk


audio_stream = client.text_to_speech.stream(
    VOICE_ID,
    text=TEXT,
    model_id=MODEL_ID,
    output_format="mp3_44100_128",
)

el_stream(measured_stream(audio_stream))

total_ms = (time.time() - start) * 1000
print(f"Streaming complete. Total time: {total_ms:.0f}ms")
