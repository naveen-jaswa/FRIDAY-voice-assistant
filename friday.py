import os
import sys
import tempfile
import time
import traceback

import speech_recognition as sr
import pyttsx3
import pygame
from dotenv import load_dotenv

from google import genai
from google.genai import types

from elevenlabs.client import ElevenLabs

pygame.mixer.init()
_TTS_TMP_PATH = os.path.join(tempfile.gettempdir(), "friday_tts.mp3")


def eleven_play(audio_chunks) -> None:
    """Play ElevenLabs audio via pygame — avoids needing ffmpeg/ffplay
    installed system-wide, which the official elevenlabs.play.play() needs."""
    with open(_TTS_TMP_PATH, "wb") as f:
        for chunk in audio_chunks:
            f.write(chunk)
    pygame.mixer.music.load(_TTS_TMP_PATH)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        time.sleep(0.1)
    pygame.mixer.music.unload()

# ---------------------------------------------------------------------------
# 0. Load secrets from .env
# ---------------------------------------------------------------------------
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
ELEVEN_API_KEY = os.getenv("ELEVENLABS_API_KEY")

if not API_KEY:
    print("ERROR: GEMINI_API_KEY not found.")
    print('Create a ".env" file next to this script with: GEMINI_API_KEY="your_key"')
    sys.exit(1)

if not ELEVEN_API_KEY:
    print("WARNING: ELEVENLABS_API_KEY not found in .env — will use offline")
    print("pyttsx3 voice as fallback for every response instead of ElevenLabs.")

MODEL_NAME = "gemini-3.6-flash"

# ElevenLabs voice settings — swap VOICE_ID for any voice from your
# ElevenLabs dashboard (elevenlabs.io/app/voice-library). This default is
# a pre-made voice ID that works out of the box.
ELEVEN_VOICE_ID = "XrExE9yKIg1WjnnlVkGX"  # Matilda — warm, friendly, American female
# eleven_flash_v2_5 = lowest latency (~75ms), best for a live voice
# assistant. Swap to "eleven_multilingual_v2" for higher quality if
# latency isn't a concern.
ELEVEN_MODEL_ID = "eleven_flash_v2_5"

try:
    # -----------------------------------------------------------------------
    # 1. Initialize the Brain (google-genai SDK)
    # -----------------------------------------------------------------------
    client = genai.Client(api_key=API_KEY)

    # NOTE: Google Search grounding needs a BILLING account linked to your
    # AI Studio project, else it 429s immediately on the free tier. Leave
    # commented until billing is linked.
    chat_config = types.GenerateContentConfig(
        system_instruction=(
            "You are FRIDAY, a highly intelligent and efficient AI assistant. "
            "Keep your responses brief, sharp, and conversational."
        ),
        # tools=[types.Tool(google_search=types.GoogleSearch())],
    )
    chat = client.chats.create(model=MODEL_NAME, config=chat_config)

    # -----------------------------------------------------------------------
    # 2. Initialize Voice — ElevenLabs primary, pyttsx3 offline fallback
    # -----------------------------------------------------------------------
    eleven_client = ElevenLabs(api_key=ELEVEN_API_KEY) if ELEVEN_API_KEY else None

    _probe_engine = pyttsx3.init()
    voices = _probe_engine.getProperty("voices")
    if not voices:
        print("WARNING: No offline TTS voices found on this system either.")
    else:
        print(f"Found {len(voices)} offline fallback voice(s):")
        for i, v in enumerate(voices):
            print(f"  [{i}] {v.name}")
    VOICE_INDEX = 1 if len(voices) > 1 else 0
    _probe_engine.stop()
    del _probe_engine

except Exception:
    print("\n--- STARTUP FAILED: here is the exact error ---")
    traceback.print_exc()
    print("------------------------------------------------")
    sys.exit(1)


def _speak_offline(text: str) -> None:
    """Fresh pyttsx3 engine every call — avoids the SAPI5 'only speaks
    once' bug. Used as a fallback when ElevenLabs is unavailable."""
    try:
        engine = pyttsx3.init()
        engine.setProperty("voice", voices[VOICE_INDEX].id)
        engine.setProperty("rate", 170)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except Exception:
        print("[offline speak() error]")
        traceback.print_exc()


def speak(text: str) -> None:
    if eleven_client is not None:
        try:
            audio = eleven_client.text_to_speech.convert(
                text=text,
                voice_id=ELEVEN_VOICE_ID,
                model_id=ELEVEN_MODEL_ID,
                output_format="mp3_44100_128",
            )
            eleven_play(audio)
            return
        except Exception:
            print("[ElevenLabs error — falling back to offline voice]")
            traceback.print_exc()

    _speak_offline(text)


def listen() -> str:
    r = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            print("Listening...")
            r.adjust_for_ambient_noise(source)
            audio = r.listen(source)
        return r.recognize_google(audio)
    except sr.UnknownValueError:
        return ""
    except sr.RequestError as e:
        print(f"[Speech recognition API error]: {e}")
        return ""
    except OSError as e:
        print("[Microphone error] Could not access an input device.")
        print(f"Details: {e}")
        return ""


def main() -> None:
    speak("FRIDAY system initialized.")

    while True:
        command = listen()
        if command:
            print(f"You: {command}")
            lowered = command.lower()

            if "shut down" in lowered:
                speak("Powering down.")
                break

            if "go to sleep" in lowered or "sleep mode" in lowered:
                speak("Going to sleep. Call me whenever you need me.")
                break

            try:
                response = chat.send_message(command)
                print(f"FRIDAY: {response.text}")
                clean_text = response.text.replace("*", "")
                speak(clean_text)
            except Exception:
                print("[Gemini API error]")
                traceback.print_exc()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted by user. Exiting.")
    except Exception:
        print("\n--- CRASHED DURING RUNTIME ---")
        traceback.print_exc()
