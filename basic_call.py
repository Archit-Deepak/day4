import os
import time
from google import genai
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

message = "Hello! What's the capital of France? Answer in one sentence."

start = time.time()
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=message,
)
elapsed_ms = (time.time() - start) * 1000

print(f"User: {message}")
print(f"Assistant: {response.text}")
print(f"\nResponse time: {elapsed_ms:.0f}ms")
