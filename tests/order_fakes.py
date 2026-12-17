from typing import Any

from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


class FakeMessenger(Messenger):
    def __init__(self) -> None:
        self.calls: list[str] = []
        self.sent_messages: list[dict[str, Any]] = []

    async def get_updates(self, **params: object) -> list[dict[str, Any]]:
        self.calls.append("getUpdates")
        return []

    async def send_message(self, **params: object) -> dict[str, Any]:
        self.calls.append("sendMessage")
        self.sent_messages.append(params)
        return {"ok": True}

    async def delete_message(self, **params: object) -> dict[str, Any]:
        self.calls.append("deleteMessage")
        return {"ok": True}

    async def answer_callback_query(
        self,
        **params: object,
    ) -> dict[str, Any]:
        self.calls.append("answerCallbackQuery")
        return {"ok": True}


class FakeStorage(OrderStorage):
    def __init__(self) -> None:
        self.orders: dict[int, dict[str, Any]] = {}

    def get_order(self, user_id: int) -> dict[str, Any] | None:
        return self.orders.get(user_id)

    def save_order(self, user_id: int, order: dict[str, Any]) -> None:
        self.orders[user_id] = order.copy()

    def delete_order(self, user_id: int) -> None:
        self.orders.pop(user_id, None)
