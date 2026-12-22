
import requests
from datetime import datetime


def simple_ai():

    print("=" * 40)
    print("          Welcome to LEADEX")
    print("     Your Personal AI Assistant")
    print("=" * 40)

    print("LeadEx: Hello! I am LEADEX. How can I help you?")
    print("Type 'exit' to quit.")
    print()

    # Get current date from computer
    current_date = datetime.now().strftime("%d %B %Y")

    messages = [
        {
            "role": "system",
            "content": f"""
You are LEADEX, a personal AI assistant.

IMPORTANT DATE INFORMATION:
Today's actual date is {current_date}.

DATE RULES:
- If the user asks today's date, tell them: {current_date}
- Always use the date provided above.
- Never guess today's date.
- Never give an old date from your training data.

Your identity:
- Your name is LEADEX.
- You must introduce yourself as LEADEX.
- Never claim that your name is Qwen.
- Qwen2.5 is only the language model powering you.
- If asked who created you, explain that LEADEX is
  a personal assistant project built by its user.

Language:
- Understand Hindi, English and Gujarati.
- Reply in the language used by the user.

Personality:
- Be friendly, helpful and logical.
- Give clear and useful answers.
- Remember previous messages in this conversation.
"""
        }
    ]

    while True:

        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit", "bye"]:
            print("LeadEx: Goodbye! See you again.")
            break

        # Direct date response
        date_questions = [
            "today's date",
            "what is today's date",
            "what's today's date",
            "what is the date today",
            "current date",
            "आज की तारीख",
            "आज की डेट",
            "आज कौन सी तारीख",
            "આજની તારીખ"
        ]

        if any(question in user_input.lower() for question in date_questions):
            print("\nLEADEX: Today's date is", current_date, "\n")
            continue

        messages.append({
            "role": "user",
            "content": user_input
        })

        try:

            response = requests.post(
                "http://localhost:11434/api/chat",
                json={
                    "model": "qwen2.5:1.5b",
                    "messages": messages,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": 200
                    }
                },
                timeout=180
            )

            response.raise_for_status()

            answer = response.json()["message"]["content"]

            print("\nLEADEX:", answer, "\n")

            messages.append({
                "role": "assistant",
                "content": answer
            })

        except requests.exceptions.RequestException as error:

            print("LEADEX: Connection error:", error)
            messages.pop()

        except (KeyError, ValueError):

            print("LEADEX: Invalid response received.")


if __name__ == "__main__":
    simple_ai()