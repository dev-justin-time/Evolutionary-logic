"""RFI bot for question generation."""

try:
    from ..agent import BaseBot, Experience
except ImportError:
    from agent import BaseBot, Experience


class RFIBot(BaseBot):
    def __init__(self, name: str = "RFIBot", genome=None):
        super().__init__(name, "rfi", genome)

    def act(self, task: str, payload):
        question = f"RFI: Please clarify {task}"
        self.memory.append(Experience(task, payload, question, True, 1.0))
        return question
