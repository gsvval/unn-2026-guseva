from collections.abc import Callable
from typing import Any

from bot.handlers.handler import Handler, HandlerStatus
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage

StateResolver = Callable[[dict[str, Any], OrderStorage], str | None]


class Dispatcher:
    def __init__(
        self,
        messenger: Messenger,
        storage: OrderStorage,
        state_resolver: StateResolver,
    ) -> None:
        self._messenger = messenger
        self._storage = storage
        self._state_resolver = state_resolver
        self._handlers: list[Handler] = []

    def add_handler(self, handler: Handler) -> None:
        self._handlers.append(handler)

    async def dispatch(self, update: dict[str, Any]) -> None:
        state = self._state_resolver(update, self._storage)

        for handler in self._handlers:
            if not handler.can_handle(update, state):
                continue

            status = await handler.handle(
                update,
                state,
                self._messenger,
                self._storage,
            )

            if status == HandlerStatus.STOP:
                break
