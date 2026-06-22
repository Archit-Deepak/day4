import os
from assemblyai.streaming.v3 import (
    StreamingClient,
    StreamingClientOptions,
    StreamingParameters,
    StreamingEvents,
    TurnEvent,
    StreamingError,
)
from assemblyai.extras import MicrophoneStream
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

client = StreamingClient(
    StreamingClientOptions(api_key=os.environ["ASSEMBLYAI_API_KEY"])
)


def on_turn(client, turn: TurnEvent):
    if turn.end_of_turn and turn.transcript:
        print(f"\n{turn.transcript}", flush=True)


def on_error(client, error: StreamingError):
    print(f"\n[Error] {error}")


client.on(StreamingEvents.Turn, on_turn)
client.on(StreamingEvents.Error, on_error)

params = StreamingParameters(sample_rate=16_000)
client.connect(params)

mic = MicrophoneStream(sample_rate=16_000)

print("Listening... Press Ctrl+C to stop.\n")
try:
    client.stream(mic)
except KeyboardInterrupt:
    pass
finally:
    client.disconnect()
    print("\nTranscription ended.")
