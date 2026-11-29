from typing import Any

from bot.keyboards import (
    create_drink_keyboard,
    create_pizza_keyboard,
    create_size_keyboard,
)
from bot.menu import DRINKS, PIZZAS, SIZES
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


def start_order(
    message: dict[str, Any],
    messenger: Messenger,
    storage: OrderStorage,
) -> None:
    if message.get("text") != "/start":
        return

    chat = message.get("chat")
    user = message.get("from")

    if not isinstance(chat, dict) or not isinstance(user, dict):
        return

    chat_id = chat.get("id")
    user_id = user.get("id")

    if not isinstance(chat_id, int) or not isinstance(user_id, int):
        return

    storage.delete_order(user_id)

    messenger.send_message(
        chat_id=chat_id,
        text="Выберите пиццу:",
        reply_markup=create_pizza_keyboard(),
    )


def handle_unknown_message(
    message: dict[str, Any],
    messenger: Messenger,
    storage: OrderStorage,
) -> None:
    if message.get("text") == "/start":
        return

    chat = message.get("chat")

    if not isinstance(chat, dict):
        return

    chat_id = chat.get("id")

    if not isinstance(chat_id, int):
        return

    messenger.send_message(
        chat_id=chat_id,
        text="Чтобы начать заказ, отправьте команду /start.",
    )


def _get_callback_data(
    callback: dict[str, Any],
) -> tuple[str, int, int, int] | None:
    data = callback.get("data")
    callback_id = callback.get("id")
    message = callback.get("message")
    user = callback.get("from")

    if not isinstance(data, str):
        return None

    if not isinstance(callback_id, str):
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

    return callback_id, chat_id, message_id, user_id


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


def handle_pizza_selection(
    callback: dict[str, Any],
    messenger: Messenger,
    storage: OrderStorage,
) -> None:
    data = callback.get("data")

    if not isinstance(data, str) or not data.startswith("pizza:"):
        return

    callback_info = _get_callback_data(callback)

    if callback_info is None:
        return

    callback_id, chat_id, message_id, user_id = callback_info
    pizza_code = data.removeprefix("pizza:")

    if pizza_code not in PIZZAS:
        return

    order = storage.get_order(user_id) or {}
    order["pizza"] = pizza_code
    order.pop("size", None)
    order.pop("drink", None)

    storage.save_order(user_id, order)

    _replace_callback_message(
        callback_id=callback_id,
        chat_id=chat_id,
        message_id=message_id,
        text=(f"Вы выбрали: {PIZZAS[pizza_code]}\nТеперь выберите размер:"),
        messenger=messenger,
        reply_markup=create_size_keyboard(),
    )


def handle_size_selection(
    callback: dict[str, Any],
    messenger: Messenger,
    storage: OrderStorage,
) -> None:
    data = callback.get("data")

    if not isinstance(data, str) or not data.startswith("size:"):
        return

    callback_info = _get_callback_data(callback)

    if callback_info is None:
        return

    callback_id, chat_id, message_id, user_id = callback_info
    size_code = data.removeprefix("size:")

    if size_code not in SIZES:
        return

    order = storage.get_order(user_id)

    if order is None or order.get("pizza") not in PIZZAS:
        return

    order["size"] = size_code
    order.pop("drink", None)

    storage.save_order(user_id, order)

    _replace_callback_message(
        callback_id=callback_id,
        chat_id=chat_id,
        message_id=message_id,
        text=(f"Размер: {SIZES[size_code]}\nТеперь выберите напиток:"),
        messenger=messenger,
        reply_markup=create_drink_keyboard(),
    )


def handle_drink_selection(
    callback: dict[str, Any],
    messenger: Messenger,
    storage: OrderStorage,
) -> None:
    data = callback.get("data")

    if not isinstance(data, str) or not data.startswith("drink:"):
        return

    callback_info = _get_callback_data(callback)

    if callback_info is None:
        return

    callback_id, chat_id, message_id, user_id = callback_info
    drink_code = data.removeprefix("drink:")

    if drink_code not in DRINKS:
        return

    order = storage.get_order(user_id)

    if (
        order is None
        or order.get("pizza") not in PIZZAS
        or order.get("size") not in SIZES
    ):
        return

    order["drink"] = drink_code
    storage.save_order(user_id, order)

    pizza_name = PIZZAS[order["pizza"]]
    size_name = SIZES[order["size"]]
    drink_name = DRINKS[drink_code]

    _replace_callback_message(
        callback_id=callback_id,
        chat_id=chat_id,
        message_id=message_id,
        text=(
            "Ваш заказ оформлен!\n\n"
            f"Пицца: {pizza_name}\n"
            f"Размер: {size_name}\n"
            f"Напиток: {drink_name}"
        ),
        messenger=messenger,
    )

    storage.delete_order(user_id)


def handle_unknown_callback(
    callback: dict[str, Any],
    messenger: Messenger,
    storage: OrderStorage,
) -> None:
    data = callback.get("data")

    if not isinstance(data, str):
        return

    callback_info = _get_callback_data(callback)

    if callback_info is None:
        callback_id = callback.get("id")

        if isinstance(callback_id, str):
            messenger.answer_callback_query(
                callback_query_id=callback_id,
                text="Не удалось обработать нажатие.",
            )
        return

    callback_id, chat_id, message_id, user_id = callback_info

    order = storage.get_order(user_id)

    if data.startswith("pizza:"):
        if data.removeprefix("pizza:") in PIZZAS:
            return

    elif data.startswith("size:"):
        if (
            data.removeprefix("size:") in SIZES
            and order is not None
            and order.get("pizza") in PIZZAS
        ):
            return

    elif data.startswith("drink:") and (
        data.removeprefix("drink:") in DRINKS
        and order is not None
        and order.get("pizza") in PIZZAS
        and order.get("size") in SIZES
    ):
        return

    _replace_callback_message(
        callback_id=callback_id,
        chat_id=chat_id,
        message_id=message_id,
        text=("Не удалось обработать выбор. Начните заказ заново командой /start."),
        messenger=messenger,
    )
