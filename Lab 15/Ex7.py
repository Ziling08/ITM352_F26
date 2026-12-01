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

# These are fictional shop facts for this exercise.
SHOP_FACTS = {
    "Hours": "Daily, 8 AM to 6 PM",
    "1-hour rental": "$15",
    "2-hour rental": "$25",
    "Full-day rental": "$50",
    "Location": "Waikiki, Honolulu, Hawaii"
}

facts = ""
for name, value in SHOP_FACTS.items():
    facts += f"{name}: {value}\n"

system_prompt = f"""You are a helpful assistant for Aloha Bikes.
Use only the following shop information:
{facts}
If the answer is not in the information above, say you don't know and suggest calling the shop.
"""

questions = [
    "How much is a 2-hour rental?",
    "What time do you close?",
    "Where is the shop?",
    "Do you offer student discounts?"
]

for question in questions:
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": question}
    ]
    response = client.chat.completions.create(model=MODEL, messages=messages)
    print(f"Q: {question}")
    print(f"A: {response.choices[0].message.content}\n")
