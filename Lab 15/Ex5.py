import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).resolve().parent / ".env")
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"]
)
MODEL = "invalid-provider/invalid-model-123"

messages = [{"role": "system", "content": "You are a helpful assistant for Aloha Bikes."}]

while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit", "bye"]:
        break
    if not user_input.strip():
        print("Please enter a message.")
        continue
    messages.append({"role": "user", "content": user_input})
    
    stream = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        stream=True
    )

    reply = ""
    print("Assistant: ", end="", flush=True)
    for chunk in stream:
        if not chunk.choices:
            continue
        piece = chunk.choices[0].delta.content
        if piece:
            print(piece, end="", flush=True)
            reply += piece
    print()
    
    messages.append({"role": "assistant", "content": reply})
    print(len(messages))