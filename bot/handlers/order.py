from typing import Any

from bot.handlers.handler import Handler, HandlerStatus
from bot.keyboards import (
    create_drink_keyboard,
    create_pizza_keyboard,
    create_size_keyboard,
)
from bot.menu import DRINKS, PIZZAS, SIZES
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


def _get_message_data(
    update: dict[str, Any],
) -> tuple[int, int] | None:
    message = update.get("message")

    if not isinstance(message, dict):
        return None

    chat = message.get("chat")
    user = message.get("from")

    if not isinstance(chat, dict) or not isinstance(user, dict):
        return None

    chat_id = chat.get("id")
    user_id = user.get("id")

    if not isinstance(chat_id, int) or not isinstance(user_id, int):
        return None

    return chat_id, user_id


def _get_callback_data(
    update: dict[str, Any],
) -> tuple[str, int, int, int, str] | None:
    callback = update.get("callback_query")

    if not isinstance(callback, dict):
        return None

    callback_id = callback.get("id")
    data = callback.get("data")
    message = callback.get("message")
    user = callback.get("from")

    if not isinstance(callback_id, str) or not isinstance(data, str):
        return None

    if not isinstance(message, dict) or not isinstance(user, dict):
        return None

    chat = message.get("chat")

    if not isinstance(chat, dict):
        return None

    chat_id = chat.get("id")
    message_id = message.get("message_id")
    user_id = user.get("id")

    if not isinstance(chat_id, int):
        return None

    if not isinstance(message_id, int):
        return None

    if not isinstance(user_id, int):
        return None

    return callback_id, chat_id, message_id, user_id, data


def _replace_callback_message(
    callback_id: str,
    chat_id: int,
    message_id: int,
    text: str,
    messenger: Messenger,
    reply_markup: dict[str, Any] | None = None,
) -> None:
    messenger.delete_message(
        chat_id=chat_id,
        message_id=message_id,
    )

    params: dict[str, Any] = {
        "chat_id": chat_id,
        "text": text,
    }

    if reply_markup is not None:
        params["reply_markup"] = reply_markup

    messenger.send_message(**params)

    messenger.answer_callback_query(
        callback_query_id=callback_id,
    )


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
            and _get_message_data(update) is not None
        )

    def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: OrderStorage,
    ) -> HandlerStatus:
        message_data = _get_message_data(update)

        if message_data is None:
            return HandlerStatus.CONTINUE

        chat_id, user_id = message_data

        storage.delete_order(user_id)

        messenger.send_message(
            chat_id=chat_id,
            text="Выберите пиццу:",
            reply_markup=create_pizza_keyboard(),
        )

        return HandlerStatus.STOP


class PizzaHandler(Handler):
    def can_handle(
        self,
        update: dict[str, Any],
        state: str | None,
    ) -> bool:
        callback = _get_callback_data(update)

        return callback is not None and callback[4] in PIZZAS

    def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: OrderStorage,
    ) -> HandlerStatus:
        callback = _get_callback_data(update)

        if callback is None:
            return HandlerStatus.CONTINUE

        callback_id, chat_id, message_id, user_id, pizza_code = callback

        storage.save_order(
            user_id,
            {"pizza": pizza_code},
        )

        _replace_callback_message(
            callback_id=callback_id,
            chat_id=chat_id,
            message_id=message_id,
            text=f"Вы выбрали: {PIZZAS[pizza_code]}\nТеперь выберите размер:",
            messenger=messenger,
            reply_markup=create_size_keyboard(),
        )

        return HandlerStatus.STOP


class SizeHandler(Handler):
    def can_handle(
        self,
        update: dict[str, Any],
        state: str | None,
    ) -> bool:
        callback = _get_callback_data(update)

        return (
            callback is not None
            and callback[4] in SIZES
            and state in ("pizza_selected", "size_selected")
        )

    def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: OrderStorage,
    ) -> HandlerStatus:
        callback = _get_callback_data(update)

        if callback is None:
            return HandlerStatus.CONTINUE

        callback_id, chat_id, message_id, user_id, size_code = callback

        order = storage.get_order(user_id)

        if order is None or order.get("pizza") not in PIZZAS:
            return HandlerStatus.CONTINUE

        order["size"] = size_code
        order.pop("drink", None)

        storage.save_order(user_id, order)

        _replace_callback_message(
            callback_id=callback_id,
            chat_id=chat_id,
            message_id=message_id,
            text=f"Размер: {SIZES[size_code]}\nТеперь выберите напиток:",
            messenger=messenger,
            reply_markup=create_drink_keyboard(),
        )

        return HandlerStatus.STOP


class DrinkHandler(Handler):
    def can_handle(
        self,
        update: dict[str, Any],
        state: str | None,
    ) -> bool:
        callback = _get_callback_data(update)

        return (
            callback is not None and callback[4] in DRINKS and state == "size_selected"
        )

    def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: OrderStorage,
    ) -> HandlerStatus:
        callback = _get_callback_data(update)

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

        _replace_callback_message(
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

    def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: OrderStorage,
    ) -> HandlerStatus:
        messenger.send_message(
            chat_id=update["message"]["chat"]["id"],
            text="Чтобы начать заказ, отправьте команду /start.",
        )

        return HandlerStatus.STOP


class UnknownCallbackHandler(Handler):
    def can_handle(
        self,
        update: dict[str, Any],
        state: str | None,
    ) -> bool:
        return isinstance(update.get("callback_query"), dict)

    def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: OrderStorage,
    ) -> HandlerStatus:
        callback = _get_callback_data(update)

        if callback is None:
            callback_id = update["callback_query"].get("id")

            if isinstance(callback_id, str):
                messenger.answer_callback_query(
                    callback_query_id=callback_id,
                    text="Не удалось обработать нажатие.",
                )

            return HandlerStatus.STOP

        callback_id, chat_id, message_id, _, _ = callback

        _replace_callback_message(
            callback_id=callback_id,
            chat_id=chat_id,
            message_id=message_id,
            text=("Не удалось обработать выбор. Начните заказ заново командой /start."),
            messenger=messenger,
        )

        return HandlerStatus.STOP


class UnknownUpdateHandler(Handler):
    def can_handle(
        self,
        update: dict[str, Any],
        state: str | None,
    ) -> bool:
        return True

    def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: OrderStorage,
    ) -> HandlerStatus:
        return HandlerStatus.STOP
