from typing import Any

from bot.handlers.handler import Handler, HandlerStatus
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


class UnknownMessageHandler(Handler):
    def can_handle(
        self,
        update: dict[str, Any],
        state: str | None,
    ) -> bool:
        message = update.get("message")

        if not isinstance(message, dict):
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
        await messenger.send_message(
            chat_id=update["message"]["chat"]["id"],
            text="Чтобы начать заказ, отправьте команду /start.",
        )

        return HandlerStatus.STOP
