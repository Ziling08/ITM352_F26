import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI, APIConnectionError, APIStatusError, RateLimitError

MODEL = "openrouter/free"
FALLBACK_MODEL = "google/gemma-4-26b-a4b-it:free"

SYSTEM_PROMPT = "You are a helpful assistant for Aloha Bikes."
WELCOME = "Welcome to Aloha Bikes!"

def chat():
    load_dotenv(Path(__file__).resolve().parent / ".env")
    try:
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.environ["OPENROUTER_API_KEY"]
        )
    except (KeyError, ValueError):
        print("API key missing or invalid. Please check your .env file.")
        return

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    print(WELCOME)
    print("Type quit, exit, or bye to leave.")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ["quit", "exit", "bye"]:
            print("Goodbye!")
            break
        if not user_input:
            print("Please enter a message.")
            continue

        messages.append({"role": "user", "content": user_input})
        reply = ""
        models = [MODEL]
        if MODEL == "openrouter/free":
            models.append(FALLBACK_MODEL)

        for current_model in models:
            try:
                stream = client.chat.completions.create(
                    model=current_model,
                    messages=messages,
                    stream=True
                )
                print("Assistant: ", end="", flush=True)
                for chunk in stream:
                    if not chunk.choices:
                        continue
                    piece = chunk.choices[0].delta.content
                    if piece:
                        print(piece, end="", flush=True)
                        reply += piece
                print()
                if reply:
                    break
                print("The model returned no text.")
            except APIConnectionError:
                print("\nConnection problem. Please check your internet and try again.")
                reply = ""
                break
            except RateLimitError:
                print("\nRequest limit reached. Please try again later.")
                reply = ""
                break
            except APIStatusError as error:
                print(f"\nThe model could not respond (HTTP {error.status_code}).")
                # Retry only if the first model did not print a partial answer.
                if not reply and current_model == MODEL and len(models) > 1 and error.status_code in [400, 404, 500, 502, 503, 504]:
                    print("Trying another free model...")
                    continue
                reply = ""
                break
            except Exception:
                print("\nSomething went wrong. Please try again.")
                reply = ""
                break

        if not reply:
            # Remove a failed question so the history contains completed turns.
            messages.pop()
            continue

        messages.append({"role": "assistant", "content": reply})
        # Keep the original system message plus the last 10 conversation messages.
        messages = [messages[0]] + messages[1:][-10:]
        print(f"Messages saved: {len(messages)}")


if __name__ == "__main__":
    chat()
