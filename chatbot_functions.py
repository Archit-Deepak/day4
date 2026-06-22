import os
import json
from datetime import datetime
from google import genai
from google.genai import types
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

TOOLS = types.Tool(
    function_declarations=[
        {
            "name": "get_current_time",
            "description": "Get the current local time and date",
            "parameters": {"type": "OBJECT", "properties": {}, "required": []},
        },
        {
            "name": "get_weather",
            "description": "Get the current weather for a city",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "city": {"type": "STRING", "description": "The name of the city"}
                },
                "required": ["city"],
            },
        },
    ]
)


def get_current_time():
    return datetime.now().strftime("%I:%M %p on %A, %B %d, %Y")


def get_weather(city):
    return f"The weather in {city} is partly cloudy, 24°C, with light winds from the southwest."


def run_tool(name, args):
    arg_display = ", ".join(
        f'"{v}"' if isinstance(v, str) else str(v) for v in args.values()
    )
    print(f"[function call] {name}({arg_display})")
    if name == "get_current_time":
        return get_current_time()
    elif name == "get_weather":
        return get_weather(args["city"])
    return "Unknown function"


chat = client.chats.create(
    model="gemini-2.5-flash",
    config=types.GenerateContentConfig(
        tools=[TOOLS],
        system_instruction="You are a helpful assistant with access to time and weather tools.",
    ),
)

print("Chatbot with functions ready. Type 'quit' or 'exit' to end.\n")
print("Try: 'what time is it?' / 'what's the weather in Mumbai?' / 'tell me a joke'\n")

while True:
    user_input = input("You: ").strip()
    if not user_input:
        continue
    if user_input.lower() in ("quit", "exit"):
        print("Goodbye!")
        break

    # Stream response; collect any function calls that arrive
    text = ""
    function_calls = []
    started = False
    current_input = user_input

    while True:
        for chunk in chat.send_message_stream(current_input):
            if chunk.text:
                if not started:
                    print("Assistant: ", end="", flush=True)
                    started = True
                text += chunk.text
                print(chunk.text, end="", flush=True)
            if chunk.function_calls:
                function_calls.extend(chunk.function_calls)

        if text:
            print()

        if not function_calls:
            break

        # Execute each function call and build response parts
        response_parts = []
        for fc in function_calls:
            args = dict(fc.args)
            result = run_tool(fc.name, args)
            response_parts.append(
                types.Part.from_function_response(
                    name=fc.name,
                    response={"result": result},
                )
            )

        # Reset for next loop iteration (send function results back)
        text = ""
        function_calls = []
        started = False
        current_input = response_parts
