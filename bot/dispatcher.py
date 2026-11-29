from collections.abc import Callable
from typing import Any

from bot.messenger import Messenger
from bot.storage.storage import OrderStorage

UpdateHandler = Callable[[dict[str, Any], Messenger, OrderStorage], None]


class Dispatcher:
    def __init__(
        self,
        messenger: Messenger,
        storage: OrderStorage,
    ) -> None:
        self.messenger = messenger
        self.storage = storage
        self.message_handlers: list[UpdateHandler] = []
        self.callback_handlers: list[UpdateHandler] = []

    def add_message_handler(self, handler: UpdateHandler) -> None:
        self.message_handlers.append(handler)

    def add_callback_handler(self, handler: UpdateHandler) -> None:
        self.callback_handlers.append(handler)

    def dispatch(self, update: dict[str, Any]) -> None:
        message = update.get("message")

        if isinstance(message, dict):
            for handler in self.message_handlers:
                handler(message, self.messenger, self.storage)
            return

        callback_query = update.get("callback_query")

        if isinstance(callback_query, dict):
            for handler in self.callback_handlers:
                handler(callback_query, self.messenger, self.storage)
