# Full end-to-end voice pipeline: STT → LLM → TTS
# Requires mpv for streaming audio: brew install mpv
import os
import time
import threading
from assemblyai.streaming.v3 import (
    StreamingClient,
    StreamingClientOptions,
    StreamingParameters,
    StreamingEvents,
    TurnEvent,
    StreamingError,
)
from assemblyai.extras import MicrophoneStream
from google import genai
from google.genai import types
from elevenlabs import stream as el_stream
from elevenlabs.client import ElevenLabs
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

gemini_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
elevenlabs_client = ElevenLabs(api_key=os.environ["ELEVENLABS_API_KEY"])

VOICE_ID = "JBFqnCBsd6RMkjVDRZzb"  # George
TTS_MODEL = "eleven_turbo_v2_5"

print("=" * 50)
print("  Full Voice Pipeline: STT → LLM → TTS")
print("=" * 50)
print()

# ─── Stage 1: STT (AssemblyAI streaming) ─────────────────────────────────────
transcript_parts = []
stt_done = threading.Event()

stt_client = StreamingClient(
    StreamingClientOptions(api_key=os.environ["ASSEMBLYAI_API_KEY"])
)


def on_turn(client, turn: TurnEvent):
    if turn.end_of_turn and turn.transcript:
        transcript_parts.append(turn.transcript)
        print(f"\n  ✓ {turn.transcript}", flush=True)


def on_error(client, err: StreamingError):
    print(f"\n[STT Error] {err}")


stt_client.on(StreamingEvents.Turn, on_turn)
stt_client.on(StreamingEvents.Error, on_error)

print("[STT] Connecting to AssemblyAI...")
stt_client.connect(StreamingParameters(sample_rate=16_000))
mic = MicrophoneStream(sample_rate=16_000)

stt_start = time.time()
print("[STT] Listening... Speak your question, then press Ctrl+C.\n")

stream_thread = threading.Thread(target=stt_client.stream, args=(mic,), daemon=True)
stream_thread.start()

try:
    stream_thread.join()
except KeyboardInterrupt:
    pass
finally:
    stt_client.disconnect()

stt_ms = (time.time() - stt_start) * 1000
transcript = " ".join(transcript_parts).strip()

if not transcript:
    print("[STT] No speech detected. Exiting.")
    exit(1)

print(f"\n[STT] Transcript: '{transcript}'")
print(f"[STT] Time: {stt_ms:.0f}ms\n")

# ─── Stage 2: LLM (Gemini) ───────────────────────────────────────────────────
print("[LLM] Querying gemini-2.5-flash (streaming)...")
llm_start = time.time()
first_token_time = None
reply = ""

print("[LLM] Response: ", end="", flush=True)
for chunk in gemini_client.models.generate_content_stream(
    model="gemini-2.5-flash",
    contents=transcript,
    config=types.GenerateContentConfig(
        system_instruction="You are a helpful assistant. Keep responses to 2-3 sentences."
    ),
):
    if chunk.text:
        if first_token_time is None:
            first_token_time = time.time()
        reply += chunk.text
        print(chunk.text, end="", flush=True)

llm_ms = (time.time() - llm_start) * 1000
ttft_ms = (first_token_time - llm_start) * 1000 if first_token_time else 0
print(f"\n[LLM] Time: {llm_ms:.0f}ms (TTFT: {ttft_ms:.0f}ms)\n")

# ─── Stage 3: TTS (ElevenLabs streaming) ─────────────────────────────────────
print("[TTS] Streaming via ElevenLabs...")
tts_start = time.time()
first_audio_logged = [False]


def measured_stream(audio_stream):
    for chunk in audio_stream:
        if chunk and not first_audio_logged[0]:
            ttfa_ms = (time.time() - tts_start) * 1000
            print(f"[TTS] Time to first audio: {ttfa_ms:.0f}ms")
            first_audio_logged[0] = True
        yield chunk


audio_stream = elevenlabs_client.text_to_speech.stream(
    VOICE_ID,
    text=reply,
    model_id=TTS_MODEL,
    output_format="mp3_44100_128",
)

el_stream(measured_stream(audio_stream))
tts_ms = (time.time() - tts_start) * 1000

# ─── Summary ─────────────────────────────────────────────────────────────────
print(f"\n{'=' * 50}")
print("  Latency Summary")
print(f"{'=' * 50}")
print(f"  STT (AssemblyAI):  {stt_ms:.0f}ms")
print(f"  LLM (Gemini):      {llm_ms:.0f}ms  (TTFT: {ttft_ms:.0f}ms)")
print(f"  TTS (ElevenLabs):  {tts_ms:.0f}ms")
print(f"  Total:             {stt_ms + llm_ms + tts_ms:.0f}ms")
print(f"{'=' * 50}")
