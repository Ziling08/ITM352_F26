import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

MODEL = "openrouter/free"

# Fictional business information for this assessment.
BUSINESS_FACTS = {
    "Location": "Waikiki, Honolulu, Hawaii",
    "Hours": "Monday-Saturday, 11 AM-7 PM; Sunday closed",
    "Vintage T-shirts": "$25 each",
    "Vintage jeans": "$45 per pair",
    "Vintage jackets": "$65 each",
    "Return policy": "Returns within 7 days with a receipt and original tags",
    "Payment methods": "Cash and credit cards",
    "Shipping": "In-store shopping only; no shipping"
}

# Build the system prompt from the dictionary.
facts = ""
for name, value in BUSINESS_FACTS.items():
    facts += f"{name}: {value}\n"

SYSTEM_PROMPT = f"""You are a friendly assistant at Aloha Vintage Closet,
a fictional vintage clothing store in Waikiki.
Only answer questions using the store information below:
{facts}
You may calculate totals using the listed prices. Do not invent information.
If the answer is not in the information above, say you don't know and suggest asking the store directly.
Keep answers short and friendly.
"""


def main():
    load_dotenv(Path(__file__).resolve().parent / ".env")
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("API key missing. Please check your .env file.")
        return

    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    print("Welcome to Aloha Vintage Closet! Type 'quit' to exit.")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ["quit", "exit", "bye"]:
            print("Goodbye!")
            break
        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})
        try:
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
            if not reply.strip():
                print("The model returned no text. Please try again.")
                messages.pop()
                continue
        except Exception:
            # If the model or connection fails, keep the chatbot running.
            print("\nThe model is unavailable or the request failed. Please try again.")
            messages.pop()
            continue

        # Save the complete streamed reply, not just the final piece.
        messages.append({"role": "assistant", "content": reply})
        # Keep the system message and the last 10 conversation messages.
        messages = [messages[0]] + messages[1:][-10:]
        print(f"Messages saved: {len(messages)}")


if __name__ == "__main__":
    main()

# TEST QUESTIONS (expected results, not actual API output yet)
# Run the chatbot and replace each pending line with its real reply and result.
# 1. How much is a vintage jacket?
#    Expected answer: $65.
#    Actual answer: A vintage jacket is $65 each! We're located in Waikiki if you'd like to stop by and see our selection..
#    Correct
# 2. Are you open on Sunday?
#    Expected answer: No, the store is closed on Sunday.
#    Actual answer:  We're closed on Sunday. 🌺 We're open Monday‑Saturday, 11 AM‑7 PM.
#    Correct
# 3. How much are two vintage T-shirts and one pair of jeans?
#    Expected answer: $95.
#    Actual answer: Two vintage T‑shirts are $50 and one pair of jeans is $45, so the total is **$95**. 🌺
#    Correct
# 4. Can I return a jacket after three days with a receipt and original tags?
#    Expected answer: Yes, returns are allowed within 7 days with a receipt and original tags.
#    Actual answer: Yes! Returns are accepted within 7 days with a receipt and original tags, so three days works. 🌺
#    Correct
# 5. Do you offer student discounts?
#    Expected answer: I don't know. Please ask the store directly.
#    Actual answer: I'm not sure about student discounts—you might want to ask the staff at Aloha Vintage Closet directly! 🌺
#    Correct
