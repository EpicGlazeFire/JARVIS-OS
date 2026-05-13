import threading


class JarvisState:
    """
    Global runtime state for Jarvis.

    This gets shared by:
    - speech
    - AI
    - HUD
    - reminders
    - agents
    """

    def __init__(self):
        self.mode = "idle"

        self.running = True

        self.is_speaking = False
        self.is_listening = False
        self.ai_busy = False

        self.interrupt_requested = False

        self.current_volume = 0

        self.personality = "cinematic"

        self.lock = threading.Lock()

    def set_mode(self, mode):
        with self.lock:
            self.mode = mode

    def get_mode(self):
        with self.lock:
            return self.mode

    def stop(self):
        with self.lock:
            self.running = False

    def request_interrupt(self):
        with self.lock:
            self.interrupt_requested = True

    def clear_interrupt(self):
        with self.lock:
            self.interrupt_requested = False


STATE = JarvisState()