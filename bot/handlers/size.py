from typing import Any

from bot.handlers.handler import Handler, HandlerStatus
from bot.handlers.utils import get_callback_data, replace_callback_message
from bot.keyboards import create_drink_keyboard
from bot.menu import PIZZAS, SIZES
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


class SizeHandler(Handler):
    def can_handle(
        self,
        update: dict[str, Any],
        state: str | None,
    ) -> bool:
        callback = get_callback_data(update)

        return (
            callback is not None
            and callback[4] in SIZES
            and state in ("pizza_selected", "size_selected")
        )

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

        callback_id, chat_id, message_id, user_id, size_code = callback

        order = storage.get_order(user_id)

        if order is None or order.get("pizza") not in PIZZAS:
            return HandlerStatus.CONTINUE

        order["size"] = size_code
        order.pop("drink", None)

        storage.save_order(user_id, order)

        await replace_callback_message(
            callback_id=callback_id,
            chat_id=chat_id,
            message_id=message_id,
            text=f"Размер: {SIZES[size_code]}\nТеперь выберите напиток:",
            messenger=messenger,
            reply_markup=create_drink_keyboard(),
        )

        return HandlerStatus.STOP
