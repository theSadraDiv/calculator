\
class Memory:
    """Simple calculator memory register."""

    def __init__(self):
        self.value = 0.0

    def clear(self):
        self.value = 0.0

    def recall(self):
        return self.value

    def add(self, number):
        self.value += number

    def subtract(self, number):
        self.value -= number
