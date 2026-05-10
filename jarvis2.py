import speech_recognition as sr
import pyttsx3
import datetime
import os
import requests
import time
import wikipedia
import webbrowser
import pywhatkit
import pyjokes
import pyautogui
import psutil
import re
from bs4 import BeautifulSoup
from pycaw.pycaw import AudioUtilities

def speak(text):
    """
    Initializes and destroys the engine each time to fix the 
    Windows 'silence' bug where the driver hangs after one line.
    """
    print(f"JARVIS: {text}")
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 180)
        engine.setProperty('volume', 1.0)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
        # Minimal buffer to let hardware finish audio before mic opens
        time.sleep(0.1) 
    except Exception:
        pass

def take_command(is_wake_word=False):
    """
    Adaptive listening with dynamic background noise filtering.
    """
    listener = sr.Recognizer()
    listener.dynamic_energy_threshold = True
    listener.energy_threshold = 800 
    
    # Fast response for wake word, longer window for full sentences
    listener.pause_threshold = 0.6 if is_wake_word else 1.2
    
    with sr.Microphone() as source:
        listener.adjust_for_ambient_noise(source, duration=0.1)
        status = "Monitoring..." if is_wake_word else "Listening for command..."
        print(status)
        
        try:
            limit = 3 if is_wake_word else None
            voice = listener.listen(source, timeout=None, phrase_time_limit=limit)
            command = listener.recognize_google(voice).lower()
            return command
        except Exception:
            return ""

def get_news():
    try:
        url = "https://google.com"
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, features="xml")
        return [item.get_text() for item in soup.find_all('title')[1:4]]
    except:
        return ["I am unable to reach the news services, sir."]

def set_volume(level):
    """Modern pycaw volume control using direct EndpointVolume access."""
    try:
        devices = AudioUtilities.GetSpeakers()
        volume = devices.EndpointVolume 
        volume.SetMasterVolumeLevelScalar(float(level), None)
        return True
    except Exception:
        return False

def run_jarvis():
    speak("All systems integrated. Ready for your command.")
    
    while True:
        # Step 1: Listen for Wake Word
        raw_command = take_command(is_wake_word=True)
        
        if "jarvis" in raw_command or "service" in raw_command:
            # Wake word detected: Extract the rest of the sentence
            command = raw_command.replace("jarvis", "").replace("service", "").strip()
            
            # Step 2: Handle "Yes, sir?" two-step interaction if command is empty
            if command == "":
                speak("Yes, sir?")
                command = take_command(is_wake_word=False)
                if command == "": continue

            print(f"Active Command: {command}")

            # --- VOLUME CONTROL ---
            if "volume" in command:
                numbers = re.findall(r'\d+', command)
                if numbers:
                    vol_num = int(numbers[0])
                    level = vol_num / 100
                    if 0 <= level <= 1:
                        if set_volume(level):
                            speak(f"Adjusting volume to {vol_num} percent.")
                        else:
                            speak("I encountered an error adjusting the hardware volume.")
                elif "up" in command:
                    set_volume(0.8); speak("Volume 80 percent.")
                elif "down" in command:
                    set_volume(0.2); speak("Volume 20 percent.")

            # --- APPLICATION LAUNCHERS ---
            elif "open discord" in command:
                speak("Opening Discord.")
                os.startfile(r"C:\Users\doebo\AppData\Local\Discord\Update.exe")
            elif "open youtube" in command:
                speak("Opening YouTube.")
                webbrowser.open("https://youtube.com")
            elif "open google" in command:
                speak("Opening Google.")
                webbrowser.open("https://google.com")

            # --- SEARCH & INFO ---
            elif "search" in command:
                query = command.replace("search", "").strip()
                speak(f"Searching Google for {query}")
                pywhatkit.search(query)
            elif "who is" in command or "what is" in command:
                query = command.replace("who is", "").replace("what is", "")
                try:
                    info = wikipedia.summary(query, 1)
                    speak(info)
                except: speak("No summary found in my database.")

            # --- SYSTEM DIAGNOSTICS ---
            elif "system" in command or "usage" in command:
                cpu = psutil.cpu_percent()
                ram = psutil.virtual_memory().percent
                speak(f"CPU usage is {cpu} percent. RAM is at {ram} percent.")
            elif "battery" in command:
                batt = psutil.sensors_battery()
                if batt:
                    status = "charging" if batt.power_plugged else "discharging"
                    speak(f"Battery is at {batt.percent} percent and is {status}.")

            # --- UTILITIES ---
            elif "note" in command:
                speak("What should the note say?")
                nt = take_command(is_wake_word=False)
                if nt:
                    with open("jarvis_notes.txt", "a") as f: 
                        f.write(f"{datetime.datetime.now()}: {nt}\n")
                    speak("Note saved.")
            elif "screenshot" in command:
                name = f"snap_{int(time.time())}.png"
                pyautogui.screenshot(name)
                speak("Snapshot saved.")

            # --- INFO & FUN ---
            elif "time" in command:
                speak(f"It is {datetime.datetime.now().strftime('%I:%M %p')}")
            elif "weather" in command:
                city = command.replace("weather in", "").strip() if "in" in command else ""
                try:
                    report = requests.get(f"https://wttr.in{city}?format=3").text.replace("+", "")
                    speak(report)
                except: speak("Weather protocols are offline.")
            elif "news" in command:
                for n in get_news(): speak(n)
            elif "joke" in command:
                speak(pyjokes.get_joke())
            elif "play" in command:
                song = command.replace("play", "").strip()
                speak(f"Playing {song}")
                pywhatkit.playonyt(song)

            # --- SHUTDOWN ---
            elif "exit" in command or "shutdown" in command:
                speak("Goodbye, sir.")
                break
        else:
            continue

if __name__ == "__main__":
    run_jarvis()