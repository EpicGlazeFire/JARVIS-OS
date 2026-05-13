import os
import subprocess
import pyautogui
import time

from core.speech import speak


def volume_up():
    pyautogui.press("volumeup")
    speak("Volume increased.")
    return True


def volume_down():
    pyautogui.press("volumedown")
    speak("Volume lowered.")
    return True


def mute():
    pyautogui.press("volumemute")
    speak("Audio muted.")
    return True


def lock_pc():
    try:
        speak("Locking computer.")
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return True

    except Exception as e:
        print("LOCK ERROR:", e)
        speak("I could not lock the computer.")
        return False


def sleep_pc():
    try:
        speak("Putting computer to sleep.")
        os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
        return True

    except Exception as e:
        print("SLEEP ERROR:", e)
        speak("I could not put the computer to sleep.")
        return False


def shutdown_timer(minutes):
    """
    Starts Windows shutdown timer.
    """

    try:
        seconds = int(minutes) * 60

        subprocess.run(
            [
                "shutdown",
                "/s",
                "/t",
                str(seconds)
            ],
            shell=True
        )

        speak(f"Shutdown scheduled in {minutes} minutes.")

        return True

    except Exception as e:
        print("SHUTDOWN TIMER ERROR:", e)
        speak("I could not schedule shutdown.")
        return False


def cancel_shutdown():
    try:
        subprocess.run(
            [
                "shutdown",
                "/a"
            ],
            shell=True
        )

        speak("Shutdown canceled.")

        return True

    except Exception as e:
        print("CANCEL SHUTDOWN ERROR:", e)
        speak("I could not cancel shutdown.")
        return False


def screenshot():
    try:
        filename = f"screenshot_{int(time.time())}.png"

        pyautogui.screenshot(filename)

        speak("Screenshot taken.")

        print("SCREENSHOT:", filename)

        return True

    except Exception as e:
        print("SCREENSHOT ERROR:", e)
        speak("I could not take a screenshot.")
        return False