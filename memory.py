class Memory:
    def __init__(self, max_history=10):
        self.history = []
        self.max_history = max_history

    def add(self, user, message):
        """Store user/AI messages"""
        self.history.append({"role": user, "content": message})
        if len(self.history) > self.max_history:
            self.history.pop(0)  # keep only last N messages

    def get_context(self):
        """Return previous chat history as context string"""
        return "\n".join([f"{m['role']}: {m['content']}" for m in self.history])
