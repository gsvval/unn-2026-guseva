from typing import Any

from bot.handlers.handler import Handler, HandlerStatus
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


class EchoHandler(Handler):
    def can_handle(
        self,
        update: dict[str, Any],
        state: str | None,
    ) -> bool:
        message = update.get("message")

        if not isinstance(message, dict):
            return False

        if not isinstance(message.get("text"), str):
            return False

        chat = message.get("chat")

        return isinstance(chat, dict) and isinstance(chat.get("id"), int)

    async def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: OrderStorage,
    ) -> HandlerStatus:
        message = update["message"]

        await messenger.send_message(
            chat_id=message["chat"]["id"],
            text=message["text"],
        )

        return HandlerStatus.STOP
