import os
import json
import requests
import speech_recognition as sr
import pyttsx3

from dotenv import load_dotenv
from datetime import datetime

# =========================
# Load Environment
# =========================

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")

if not API_KEY:
    print("API key missing in .env")
    exit()

# =========================
# OpenRouter Setup
# =========================

URL = "https://openrouter.ai/api/v1/chat/completions"

MODEL = "openai/gpt-4o"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "http://localhost",
    "X-Title": "Jarvis"
}

# =========================
# Memory
# =========================

MEMORY_FILE = "jarvis_memory.json"


def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return []


def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=4)


memory = load_memory()

# =========================
# Voice
# =========================

def speak(text):
    print(f"\nJarvis: {text}")

    try:
        engine = pyttsx3.init()

        voices = engine.getProperty("voices")
        if voices:
            engine.setProperty("voice", voices[0].id)

        engine.setProperty("rate", 170)
        engine.setProperty("volume", 1.0)

        engine.say(str(text))
        engine.runAndWait()
        engine.stop()

    except Exception as e:
        print("Speech Error:", e)

# =========================
# Listen
# =========================

recognizer = sr.Recognizer()


def listen():
    with sr.Microphone() as source:
        print("\nListening...")

        recognizer.adjust_for_ambient_noise(source, duration=1)

        try:
            audio = recognizer.listen(
                source,
                timeout=5,
                phrase_time_limit=8
            )
        except:
            return ""

    try:
        text = recognizer.recognize_google(audio)
        print("You:", text)
        return text.lower()

    except:
        return ""

# =========================
# AI Response
# =========================

def ask_jarvis(question):
    messages = [
        {
            "role": "system",
            "content": "You are Jarvis, a smart AI assistant. Reply naturally and briefly."
        }
    ]

    for item in memory[-10:]:
        messages.append({
            "role": item["role"],
            "content": item["content"]
        })

    messages.append({
        "role": "user",
        "content": question
    })

    try:
        response = requests.post(
            URL,
            headers=HEADERS,
            json={
                "model": MODEL,
                "messages": messages,
                "max_tokens": 500
            },
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        answer = data["choices"][0]["message"]["content"]

    except Exception as e:
        answer = f"Error: {e}"

    memory.append({
        "role": "user",
        "content": question,
        "time": str(datetime.now())
    })

    memory.append({
        "role": "assistant",
        "content": answer,
        "time": str(datetime.now())
    })

    save_memory(memory)

    return answer

# =========================
# Main
# =========================

speak("Jarvis is online. How can I help you?")

while True:

    command = listen()

    if not command:
        continue

    if command.startswith("jarvis"):
        command = command.replace("jarvis", "", 1).strip()

    if command in ["exit", "quit", "shutdown", "close"]:
        speak("Goodbye.")
        break

    answer = ask_jarvis(command)

    speak(answer)