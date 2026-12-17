from typing import Any

from bot.handlers.handler import Handler, HandlerStatus
from bot.handlers.utils import get_callback_data, replace_callback_message
from bot.keyboards import create_size_keyboard
from bot.menu import PIZZAS
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


class PizzaHandler(Handler):
    def can_handle(
        self,
        update: dict[str, Any],
        state: str | None,
    ) -> bool:
        callback = get_callback_data(update)

        return callback is not None and callback[4] in PIZZAS

    async def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: OrderStorage,
    ) -> HandlerStatus:
        callback = get_callback_data(update)

        if callback is None:
            return HandlerStatus.CONTINUE

        callback_id, chat_id, message_id, user_id, pizza_code = callback

        storage.save_order(
            user_id,
            {"pizza": pizza_code},
        )

        await replace_callback_message(
            callback_id=callback_id,
            chat_id=chat_id,
            message_id=message_id,
            text=f"Вы выбрали: {PIZZAS[pizza_code]}\nТеперь выберите размер:",
            messenger=messenger,
            reply_markup=create_size_keyboard(),
        )

        return HandlerStatus.STOP
