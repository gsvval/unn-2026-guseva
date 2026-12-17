from typing import Any

from bot.handlers.handler import Handler, HandlerStatus
from bot.handlers.utils import get_callback_data, replace_callback_message
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


class UnknownCallbackHandler(Handler):
    def can_handle(
        self,
        update: dict[str, Any],
        state: str | None,
    ) -> bool:
        return isinstance(update.get("callback_query"), dict)

    async def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: OrderStorage,
    ) -> HandlerStatus:
        callback = get_callback_data(update)

        if callback is None:
            callback_id = update["callback_query"].get("id")

            if isinstance(callback_id, str):
                await messenger.answer_callback_query(
                    callback_query_id=callback_id,
                    text="Не удалось обработать нажатие.",
                )

            return HandlerStatus.STOP

        callback_id, chat_id, message_id, _, _ = callback

        await replace_callback_message(
            callback_id=callback_id,
            chat_id=chat_id,
            message_id=message_id,
            text=("Не удалось обработать выбор. Начните заказ заново командой /start."),
            messenger=messenger,
        )

        return HandlerStatus.STOP
