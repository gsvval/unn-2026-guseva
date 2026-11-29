from abc import ABC, abstractmethod
from typing import Any


class OrderStorage(ABC):
    @abstractmethod
    def get_order(self, user_id: int) -> dict[str, Any] | None:
        pass

    @abstractmethod
    def save_order(self, user_id: int, order: dict[str, Any]) -> None:
        pass

    @abstractmethod
    def delete_order(self, user_id: int) -> None:
        pass
