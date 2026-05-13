from collections import defaultdict
import threading


class EventBus:
    """
    Simple event system.

    Used by:
    - AI streaming
    - HUD text stream
    - agents
    - future sound effects
    """

    def __init__(self):
        self.listeners = defaultdict(list)
        self.lock = threading.Lock()

    def subscribe(self, event_name, callback):
        with self.lock:
            self.listeners[event_name].append(callback)

    def emit(self, event_name, data=None):
        with self.lock:
            callbacks = list(self.listeners.get(event_name, []))

        for callback in callbacks:
            try:
                callback(data)
            except Exception as e:
                print(f"EVENT ERROR [{event_name}]:", e)


EVENT_BUS = EventBus()