from collections import deque
import threading


class HUDStream:
    """
    Stores live AI text so the HUD can display it later.
    """

    def __init__(self):
        self.lines = deque(maxlen=12)
        self.current_line = ""
        self.lock = threading.Lock()

    def add_token(self, token):
        with self.lock:
            self.current_line += token

            if len(self.current_line) > 85:
                self.lines.append(self.current_line)
                self.current_line = ""

    def finalize(self):
        with self.lock:
            if self.current_line:
                self.lines.append(self.current_line)
                self.current_line = ""

    def clear(self):
        with self.lock:
            self.lines.clear()
            self.current_line = ""

    def get_lines(self):
        with self.lock:
            return list(self.lines) + [self.current_line]


HUD_STREAM = HUDStream()