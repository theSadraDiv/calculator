\
class History:
    """Store the most recent calculations for the current session."""

    def __init__(self, limit=50):
        self.items = []
        self.limit = limit

    def add(self, expression, result):
        self.items.insert(0, f"{expression} = {result}")
        del self.items[self.limit:]

    def clear(self):
        self.items.clear()
