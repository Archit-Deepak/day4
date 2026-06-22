import os
from pathlib import Path
import assemblyai as aai
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

aai.settings.api_key = os.environ["ASSEMBLYAI_API_KEY"]

# To use a local file instead, replace AUDIO_SOURCE with a Path:
#   AUDIO_SOURCE = Path(__file__).parent / "sample.wav"
AUDIO_SOURCE = "https://assembly.ai/sports_injuries.mp3"

transcriber = aai.Transcriber()

print(f"Transcribing: {AUDIO_SOURCE}")
transcript = transcriber.transcribe(AUDIO_SOURCE)

if transcript.status == aai.TranscriptStatus.error:
    print(f"Transcription failed: {transcript.error}")
else:
    print(f"\nTranscript:\n{transcript.text}")
    words = transcript.words or []
    if words:
        duration_s = words[-1].end / 1000
        print(f"\nAudio duration: {duration_s:.1f}s  |  Words: {len(words)}")
