import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).resolve().parent / ".env")
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"]
)
MODEL = "openrouter/free"

import time
from chatbot_assessment import SYSTEM_PROMPT

question = "How much are two vintage T-shirts and one pair of jeans?"
for model in ["openrouter/free", "google/gemma-4-26b-a4b-it:free"]:
    start = time.perf_counter()
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": SYSTEM_PROMPT},
                      {"role": "user", "content": question}]
        )
        elapsed = time.perf_counter() - start
        print(f"Model: {model}")
        print(f"Time: {elapsed:.2f} seconds")
        print(f"Answer: {response.choices[0].message.content}\n")
    except Exception as error:
        print(f"{model}: {error}")
