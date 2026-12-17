from typing import Any

from bot.handlers.handler import Handler, HandlerStatus
from bot.handlers.utils import get_message_data
from bot.keyboards import create_pizza_keyboard
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


class StartHandler(Handler):
    def can_handle(
        self,
        update: dict[str, Any],
        state: str | None,
    ) -> bool:
        message = update.get("message")

        return (
            isinstance(message, dict)
            and message.get("text") == "/start"
            and get_message_data(update) is not None
        )

    async def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: OrderStorage,
    ) -> HandlerStatus:
        message_data = get_message_data(update)

        if message_data is None:
            return HandlerStatus.CONTINUE

        chat_id, user_id = message_data

        storage.delete_order(user_id)

        await messenger.send_message(
            chat_id=chat_id,
            text="Выберите пиццу:",
            reply_markup=create_pizza_keyboard(),
        )

        return HandlerStatus.STOP
