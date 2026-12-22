
import requests
import speech_recognition as sr
import edge_tts
import pygame
import asyncio
import tempfile
import os
import time
import re

from datetime import datetime


# -----------------------------
# SPEECH RECOGNITION
# -----------------------------

recognizer = sr.Recognizer()


def listen():

    try:
        with sr.Microphone() as source:

            print("\nLEADEX: Listening... Speak now!")

            recognizer.adjust_for_ambient_noise(
                source, duration=0.5
            )

            audio = recognizer.listen(
                source,
                timeout=10,
                phrase_time_limit=12
            )

        # First try English
        try:
            text = recognizer.recognize_google(
                audio,
                language="en-IN"
            )

        except sr.UnknownValueError:

            # If English is not understood, try Hindi
            text = recognizer.recognize_google(
                audio,
                language="hi-IN"
            )

        print("\nYou:", text)
        return text

    except sr.WaitTimeoutError:
        print("LEADEX: I didn't hear anything.")
        return ""

    except sr.UnknownValueError:
        print("LEADEX: Sorry, I couldn't understand.")
        return ""

    except sr.RequestError as error:
        print("SPEECH ERROR:", error)
        return ""

    except Exception as error:
        print("MICROPHONE ERROR:", error)
        return ""


# -----------------------------
# VOICE OUTPUT - EDGE TTS
# -----------------------------

# Initialize audio player
pygame.mixer.init()


async def generate_voice(text, voice, filename):

    communicate = edge_tts.Communicate(
        text,
        voice
    )

    await communicate.save(filename)


def speak(text):

    filename = None

    try:

        # Detect Hindi Devanagari characters
        if re.search(r'[\u0900-\u097F]', text):

            voice = "hi-IN-SwaraNeural"
            print("VOICE: Hindi Female - Swara")

        else:

            voice = "en-IN-NeerjaNeural"
            print("VOICE: English Female - Neerja")

        # Create temporary MP3 file
        with tempfile.NamedTemporaryFile(
            suffix=".mp3",
            delete=False
        ) as temp:

            filename = temp.name

        # Generate voice
        asyncio.run(
            generate_voice(text, voice, filename)
        )

        # Play voice
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            time.sleep(0.1)

        pygame.mixer.music.unload()

    except Exception as error:

        print("VOICE ERROR:", error)

    finally:

        if filename and os.path.exists(filename):

            try:
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()
                os.remove(filename)

            except Exception:
                pass


# -----------------------------
# MAIN AI
# -----------------------------

def simple_ai():

    print("=" * 45)
    print("          Welcome to LEADEX")
    print("      Your Personal AI Assistant")
    print("=" * 45)

    greeting = "Hello Boss! I am LEADEX. How can I help you?"

    print("\nLEADEX:", greeting)
    speak(greeting)

    print("\nSpeak exit or quit to stop LEADEX.")

    current_date = datetime.now().strftime("%d %B %Y")

    messages = [

        {
            "role": "system",

            "content": f"""
You are LEADEX, a personal AI assistant.

Today's actual date is {current_date}.

IDENTITY:
- Your name is LEADEX.
- You were created by GAURAV SUTHAR.
- lama is only the language model powering you.

LANGUAGE:
- Understand Hindi, English and Gujarati.
- Reply in the same language used by the user.
- If the user speaks Hindi, reply in natural Hindi using Devanagari script.
- If the user speaks English, reply in English.
- If the user speaks Hinglish, understand it and reply naturally.
- Do not unnecessarily switch languages.

PERSONALITY:
- Be friendly, helpful and logical.
- Give clear and useful answers.
- Remember previous messages in this conversation.
- Address your creator respectfully.
- Never give unnecessarily complicated answers.

DATE:
- If asked today's date, answer {current_date}.
"""
        }

    ]

    # -----------------------------
    # CONTINUOUS LISTENING LOOP
    # -----------------------------

    while True:

        user_input = listen()

        if not user_input:
            continue

        if user_input.lower().strip() in [
            "exit", "quit", "bye"
        ]:

            goodbye = "Goodbye Boss! See you again."

            print("\nLEADEX:", goodbye)
            speak(goodbye)

            break

        # USER MESSAGE

        messages.append({

            "role": "user",
            "content": user_input

        })

        try:

            print("\nLEADEX is thinking...\n")

            response = requests.post(

                "http://localhost:11434/api/chat",

                json={

                    "model": "llama3.2:1b",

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

            answer = response.json()["message"]["content"].strip()

            print("\nLEADEX:", answer)

            # SPEAK AI RESPONSE

            if answer:
                speak(answer)

            # SAVE CONVERSATION

            messages.append({

                "role": "assistant",
                "content": answer

            })

        except requests.exceptions.RequestException as error:

            print("LEADEX: Connection error:", error)
            messages.pop()

        except (KeyError, ValueError) as error:

            print("LEADEX: Invalid response:", error)
            messages.pop()


# -----------------------------
# START LEADEX
# -----------------------------

if __name__ == "__main__":

    simple_ai()
