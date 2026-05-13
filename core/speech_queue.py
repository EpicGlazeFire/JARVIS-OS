import queue
import threading
import time
import itertools

from core.state import STATE
from core.priorities import NORMAL


counter = itertools.count()


class SpeechItem:
    def __init__(self, text, priority):
        self.text = text
        self.priority = priority


class SpeechQueue:
    """
    Handles all Jarvis speech.

    Features:
    - queued speech
    - priorities
    - interruption
    - avoids circular imports
    """

    def __init__(self):
        self.queue = queue.PriorityQueue()
        self.running = True
        self.current_priority = 0

        self.worker = threading.Thread(
            target=self.process_loop,
            daemon=True
        )

        self.worker.start()

    # =========================
    # ADD SPEECH
    # =========================

    def add(self, text, priority=NORMAL):
        if not text:
            return

        text = str(text).strip()

        if not text:
            return

        # Higher priority interrupts lower priority speech
        if priority > self.current_priority:
            STATE.request_interrupt()

        item = SpeechItem(text, priority)

        self.queue.put(
            (
                -priority,
                next(counter),
                item
            )
        )

    # =========================
    # CLEAR QUEUE
    # =========================

    def clear(self):
        try:
            while not self.queue.empty():
                self.queue.get_nowait()
        except Exception:
            pass

    # =========================
    # STOP ALL
    # =========================

    def stop_all(self):
        self.clear()

        STATE.request_interrupt()

        try:
            import pygame
            pygame.mixer.music.stop()
        except Exception:
            pass

    # =========================
    # LOOP
    # =========================

    def process_loop(self):
        while self.running:

            try:
                if self.queue.empty():
                    time.sleep(0.05)
                    continue

                _, _, item = self.queue.get()

                self.current_priority = item.priority

                # Import here to avoid circular import:
                # speech.py imports SPEECH_QUEUE,
                # speech_queue.py only imports _speak_thread when needed.
                from core.speech import _speak_thread

                _speak_thread(item.text)

                self.current_priority = 0

            except Exception as e:
                print("SPEECH QUEUE ERROR:", e)

    # =========================
    # SHUTDOWN
    # =========================

    def shutdown(self):
        self.running = False
        self.stop_all()


SPEECH_QUEUE = SpeechQueue()