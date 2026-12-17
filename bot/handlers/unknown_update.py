from typing import Any

from bot.handlers.handler import Handler, HandlerStatus
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


class UnknownUpdateHandler(Handler):
    def can_handle(
        self,
        update: dict[str, Any],
        state: str | None,
    ) -> bool:
        return True

    async def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: OrderStorage,
    ) -> HandlerStatus:
        return HandlerStatus.STOP
