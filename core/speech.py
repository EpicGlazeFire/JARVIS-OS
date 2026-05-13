import speech_recognition as sr
import asyncio
import edge_tts
import pygame
import os
import time
import uuid

from core.state import STATE
from core.speech_queue import SPEECH_QUEUE
from core.priorities import NORMAL
from core.config import load_config


CONFIG = load_config()

VOICE = CONFIG.get("voice", "en-US-GuyNeural")
VOICE_RATE = CONFIG.get("voice_rate", "+5%")


pygame.mixer.init()


listener = sr.Recognizer()

# =========================
# MIC SETTINGS
# =========================
# Lower = more sensitive.
listener.energy_threshold = 300

# Adapts to room noise.
listener.dynamic_energy_threshold = True

# Higher value helps stop cutting off the last word.
listener.pause_threshold = 1.2

# Helps with natural tiny pauses.
listener.non_speaking_duration = 0.5


# =========================
# PUBLIC SPEAK
# =========================

def speak(text):
    """
    Public speaking function.

    Other files should call speak(),
    not _speak_thread().
    """

    SPEECH_QUEUE.add(
        text,
        NORMAL
    )


# =========================
# INTERNAL SPEAK
# =========================

def _speak_thread(text):
    """
    Internal speech playback.

    Called by speech_queue.py.
    Creates a unique mp3 file each time to avoid file locking issues.
    """

    file = None

    try:
        STATE.is_speaking = True
        STATE.set_mode("speaking")
        STATE.clear_interrupt()

        print(f"JARVIS: {text}")

        file = f"voice_{uuid.uuid4().hex}.mp3"

        async def generate():
            tts = edge_tts.Communicate(
                text=text,
                voice=VOICE,
                rate=VOICE_RATE
            )

            await tts.save(file)

        # Manual event loop prevents:
        # "can't register atexit after shutdown"
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(generate())
        loop.close()

        while not os.path.exists(file):
            time.sleep(0.05)

        pygame.mixer.music.load(file)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():

            if STATE.interrupt_requested:
                pygame.mixer.music.stop()
                break

            time.sleep(0.05)

        pygame.mixer.music.unload()

        if file and os.path.exists(file):
            try:
                os.remove(file)
            except Exception as e:
                print("VOICE FILE REMOVE ERROR:", e)

        # Small pause prevents mic from immediately catching Jarvis voice.
        time.sleep(0.35)

    except Exception as e:
        print("TTS ERROR:", e)

    finally:
        STATE.is_speaking = False

        if not STATE.ai_busy:
            STATE.set_mode("idle")


# =========================
# STOP SPEAKING
# =========================

def stop_speaking():
    """
    Stops current speech and clears queued speech.
    """

    STATE.request_interrupt()

    try:
        pygame.mixer.music.stop()
    except Exception:
        pass

    try:
        SPEECH_QUEUE.clear()
    except Exception:
        pass

    STATE.is_speaking = False

    if not STATE.ai_busy:
        STATE.set_mode("idle")


# =========================
# COMMAND CLEANUP
# =========================

def clean_heard_command(command):
    """
    Cleans speech recognition quirks.
    """

    command = command.lower().strip()

    replacements = {
        "what s": "what's",
        "whats": "what's",
        "reccomend": "recommend",
        "recomend": "recommend",
        "jarvus": "jarvis",
        "jervis": "jarvis",
        "service": "jarvis"
    }

    for bad, good in replacements.items():
        command = command.replace(bad, good)

    command = " ".join(command.split())

    return command


# =========================
# LISTEN
# =========================

def take_command():
    """
    Listens to microphone and returns recognized speech as text.

    Returns empty string if:
    - Jarvis is speaking
    - AI is busy
    - no speech heard
    - speech could not be understood
    """

    # Do not listen while Jarvis is speaking or AI is generating.
    if STATE.is_speaking or STATE.ai_busy:
        time.sleep(0.1)
        return ""

    with sr.Microphone() as source:

        try:
            STATE.is_listening = True
            STATE.set_mode("listening")

            print("Listening...")

            listener.adjust_for_ambient_noise(
                source,
                duration=0.25
            )

            audio = listener.listen(
                source,
                timeout=6,

                # Longer phrase time helps avoid missing the end.
                phrase_time_limit=9
            )

            command = listener.recognize_google(audio)

            command = clean_heard_command(command)

            if "jarvis stop" in command or command == "stop":
                stop_speaking()
                return ""

            return command

        except sr.WaitTimeoutError:
            return ""

        except sr.UnknownValueError:
            return ""

        except Exception as e:
            print("MIC ERROR:", e)
            return ""

        finally:
            STATE.is_listening = False

            if not STATE.is_speaking and not STATE.ai_busy:
                STATE.set_mode("idle")