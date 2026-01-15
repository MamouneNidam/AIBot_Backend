import uuid

MAX_HISTORY_MESSAGES = 50


class Session:

    def __init__(self):
        self.id = str(uuid.uuid4())[:8]
        self.city = None
        self.messages = []
        self.wardrobe = None
        self.missing_item = None
        self.waiting_for_budget = False

    def log(self, message: str):
        print(f"[Session {self.id}] {message}")

    def summary(self) -> dict:
        return {
            "id": self.id,
            "city": self.city,
            "message_count": len(self.messages)
        }

    def set_city(self, city: str):
        self.city = city
        self.log(f"Ville définie : {city}")

    def _trim_history(self):
        if len(self.messages) > MAX_HISTORY_MESSAGES:
            self.messages = self.messages[-MAX_HISTORY_MESSAGES:]

    def add_user_message(self, content: str):
        self.messages.append({
            "role": "user",
            "content": content
        })
        self._trim_history()
        preview = content[:60] + "..." if len(content) > 60 else content
        self.log(f"User : {preview}")

    def add_assistant_message(self, content: str):
        self.messages.append({
            "role": "assistant",
            "content": content
        })
        self._trim_history()
        preview = content[:60] + "..." if len(content) > 60 else content
        self.log(f"Assistant : {preview}")

    def get_history(self, limit: int = 10) -> list:
        return self.messages[-limit:]
