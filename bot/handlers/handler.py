from abc import ABC, abstractmethod
from enum import Enum, auto
from typing import Any

from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


class HandlerStatus(Enum):
    CONTINUE = auto()
    STOP = auto()


class Handler(ABC):
    @abstractmethod
    def can_handle(
        self,
        update: dict[str, Any],
        state: str | None,
    ) -> bool:
        pass

    @abstractmethod
    async def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: OrderStorage,
    ) -> HandlerStatus:
        pass
