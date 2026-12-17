from typing import Any

from bot.handlers.handler import Handler, HandlerStatus
from bot.handlers.utils import get_callback_data, replace_callback_message
from bot.menu import DRINKS, PIZZAS, SIZES
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


class DrinkHandler(Handler):
    def can_handle(
        self,
        update: dict[str, Any],
        state: str | None,
    ) -> bool:
        callback = get_callback_data(update)

        return (
            callback is not None and callback[4] in DRINKS and state == "size_selected"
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

        callback_id, chat_id, message_id, user_id, drink_code = callback

        order = storage.get_order(user_id)

        if (
            order is None
            or order.get("pizza") not in PIZZAS
            or order.get("size") not in SIZES
        ):
            return HandlerStatus.CONTINUE

        order["drink"] = drink_code
        storage.save_order(user_id, order)

        pizza_code = order["pizza"]
        size_code = order["size"]

        pizza_name = PIZZAS[pizza_code]
        size_name = SIZES[size_code]
        drink_name = DRINKS[drink_code]

        await replace_callback_message(
            callback_id=callback_id,
            chat_id=chat_id,
            message_id=message_id,
            text=(
                "Ваш заказ оформлен!\n\n"
                f"Пицца: {pizza_code} — {pizza_name}\n"
                f"Размер: {size_code} — {size_name}\n"
                f"Напиток: {drink_code} — {drink_name}"
            ),
            messenger=messenger,
        )

        storage.delete_order(user_id)

        return HandlerStatus.STOP
