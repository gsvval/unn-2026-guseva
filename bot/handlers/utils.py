import asyncio
from typing import Any

from bot.messenger import Messenger


def get_message_data(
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


def get_callback_data(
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


async def replace_callback_message(
    callback_id: str,
    chat_id: int,
    message_id: int,
    text: str,
    messenger: Messenger,
    reply_markup: dict[str, Any] | None = None,
) -> None:
    params: dict[str, Any] = {
        "chat_id": chat_id,
        "text": text,
    }

    if reply_markup is not None:
        params["reply_markup"] = reply_markup

    results = await asyncio.gather(
        messenger.delete_message(
            chat_id=chat_id,
            message_id=message_id,
        ),
        messenger.send_message(**params),
        messenger.answer_callback_query(
            callback_query_id=callback_id,
        ),
        return_exceptions=True,
    )

    for result in results:
        if isinstance(result, BaseException):
            raise result
