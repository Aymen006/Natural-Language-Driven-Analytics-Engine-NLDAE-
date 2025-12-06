"""Session memory manager placeholder. Maintain short-term conversation memory."""

class SessionMemory:
    def __init__(self):
        self.history = []

    def add(self, message):
        self.history.append(message)

    def recent(self, n=5):
        return self.history[-n:]
