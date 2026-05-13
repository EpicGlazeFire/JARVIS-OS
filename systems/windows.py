import pygetwindow as gw
import pyautogui
import time

from core.speech import speak


def get_active_window():
    try:
        return gw.getActiveWindow()
    except Exception as e:
        print("WINDOW GET ERROR:", e)
        return None


def minimize_window():
    window = get_active_window()

    if not window:
        speak("I could not find an active window.")
        return False

    try:
        window.minimize()
        speak("Window minimized.")
        return True

    except Exception as e:
        print("MINIMIZE ERROR:", e)
        speak("I could not minimize the window.")
        return False


def maximize_window():
    window = get_active_window()

    if not window:
        speak("I could not find an active window.")
        return False

    try:
        window.maximize()
        speak("Window maximized.")
        return True

    except Exception as e:
        print("MAXIMIZE ERROR:", e)
        speak("I could not maximize the window.")
        return False


def close_window():
    window = get_active_window()

    if not window:
        speak("I could not find an active window.")
        return False

    try:
        window.close()
        speak("Window closed.")
        return True

    except Exception as e:
        print("CLOSE WINDOW ERROR:", e)
        speak("I could not close the window.")
        return False


def switch_app():
    try:
        pyautogui.hotkey("alt", "tab")
        time.sleep(0.2)
        speak("Switched app.")
        return True

    except Exception as e:
        print("SWITCH APP ERROR:", e)
        speak("I could not switch apps.")
        return False