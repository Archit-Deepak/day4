import os
from google import genai
from google.genai import types
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

chat = client.chats.create(
    model="gemini-2.5-flash",
    config=types.GenerateContentConfig(
        system_instruction="You are a helpful assistant."
    ),
)

print("Chatbot ready. Type 'quit' or 'exit' to end.\n")

while True:
    user_input = input("You: ").strip()
    if not user_input:
        continue
    if user_input.lower() in ("quit", "exit"):
        print("Goodbye!")
        break

    print("Assistant: ", end="", flush=True)

    for chunk in chat.send_message_stream(user_input):
        if chunk.text:
            print(chunk.text, end="", flush=True)

    print()
