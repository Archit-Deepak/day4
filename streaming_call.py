import os
import time
from google import genai
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

message = "Tell me a short interesting fact about space."

print(f"User: {message}")
print("Assistant: ", end="", flush=True)

start = time.time()
first_token_time = None

for chunk in client.models.generate_content_stream(
    model="gemini-2.5-flash",
    contents=message,
):
    if chunk.text:
        if first_token_time is None:
            first_token_time = time.time()
        print(chunk.text, end="", flush=True)

print()

if first_token_time:
    ttft_ms = (first_token_time - start) * 1000
    print(f"\nTime to first token: {ttft_ms:.0f}ms")
