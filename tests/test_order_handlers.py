import unittest
from typing import Any

from bot.handlers.order import (
    handle_drink_selection,
    handle_pizza_selection,
    handle_size_selection,
    handle_unknown_callback,
    start_order,
)
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


class FakeMessenger(Messenger):
    def __init__(self) -> None:
        self.calls: list[str] = []
        self.sent_messages: list[dict[str, Any]] = []

    def get_updates(self, **params: object) -> list[dict[str, Any]]:
        self.calls.append("getUpdates")
        return []

    def send_message(self, **params: object) -> dict[str, Any]:
        self.calls.append("sendMessage")
        self.sent_messages.append(params)
        return {"ok": True}

    def delete_message(self, **params: object) -> dict[str, Any]:
        self.calls.append("deleteMessage")
        return {"ok": True}

    def answer_callback_query(
        self,
        **params: object,
    ) -> dict[str, Any]:
        self.calls.append("answerCallbackQuery")
        return {"ok": True}


class FakeStorage(OrderStorage):
    def __init__(self) -> None:
        self.orders: dict[int, dict[str, Any]] = {}

    def get_order(self, user_id: int) -> dict[str, Any] | None:
        return self.orders.get(user_id)

    def save_order(self, user_id: int, order: dict[str, Any]) -> None:
        self.orders[user_id] = order.copy()

    def delete_order(self, user_id: int) -> None:
        self.orders.pop(user_id, None)


class TestOrderHandlers(unittest.TestCase):
    def setUp(self) -> None:
        self.messenger = FakeMessenger()
        self.storage = FakeStorage()

        self.user_id = 200
        self.chat_id = 100

    def create_callback(
        self,
        data: str,
        message_id: int = 1,
    ) -> dict[str, Any]:
        return {
            "id": "callback_123",
            "data": data,
            "from": {
                "id": self.user_id,
            },
            "message": {
                "message_id": message_id,
                "chat": {
                    "id": self.chat_id,
                },
            },
        }

    def assert_three_api_calls(self) -> None:
        self.assertEqual(
            self.messenger.calls,
            [
                "deleteMessage",
                "sendMessage",
                "answerCallbackQuery",
            ],
        )

        self.messenger.calls.clear()

    def test_start_order_resets_previous_order(self) -> None:
        self.storage.save_order(
            self.user_id,
            {
                "pizza": "pepperoni",
                "size": "large",
            },
        )

        message = {
            "text": "/start",
            "from": {
                "id": self.user_id,
            },
            "chat": {
                "id": self.chat_id,
            },
        }

        start_order(message, self.messenger, self.storage)

        self.assertIsNone(self.storage.get_order(self.user_id))
        self.assertEqual(len(self.messenger.sent_messages), 1)
        self.assertEqual(
            self.messenger.sent_messages[0]["text"],
            "Выберите пиццу:",
        )

    def test_complete_order(self) -> None:
        # Шаг 1. Выбор пиццы.
        pizza_callback = self.create_callback("pizza:margherita")

        handle_pizza_selection(
            pizza_callback,
            self.messenger,
            self.storage,
        )

        self.assertEqual(
            self.storage.get_order(self.user_id),
            {"pizza": "margherita"},
        )
        self.assert_three_api_calls()

        # Шаг 2. Выбор размера.
        size_callback = self.create_callback("size:medium", 2)

        handle_size_selection(
            size_callback,
            self.messenger,
            self.storage,
        )

        self.assertEqual(
            self.storage.get_order(self.user_id),
            {
                "pizza": "margherita",
                "size": "medium",
            },
        )
        self.assert_three_api_calls()

        # Шаг 3. Выбор напитка.
        drink_callback = self.create_callback("drink:none", 3)

        handle_drink_selection(
            drink_callback,
            self.messenger,
            self.storage,
        )

        # После оформления заказ должен удалиться из хранилища.
        self.assertIsNone(self.storage.get_order(self.user_id))

        # Проверяем итоговое сообщение.
        final_message = self.messenger.sent_messages[-1]["text"]

        self.assertIn("Ваш заказ оформлен!", final_message)
        self.assertIn("Маргарита", final_message)
        self.assertIn("Средняя", final_message)
        self.assertIn("Без напитка", final_message)

        self.assert_three_api_calls()

    def test_unknown_pizza_callback(self) -> None:
        callback = self.create_callback("pizza:unknown")

        handle_unknown_callback(
            callback,
            self.messenger,
            self.storage,
        )

        self.assert_three_api_calls()

        error_message = self.messenger.sent_messages[-1]["text"]

        self.assertIn(
            "Не удалось обработать выбор",
            error_message,
        )

    def test_size_selection_without_pizza(self) -> None:
        callback = self.create_callback("size:medium")

        handle_size_selection(
            callback,
            self.messenger,
            self.storage,
        )

        # Нельзя выбрать размер до выбора пиццы.
        self.assertIsNone(self.storage.get_order(self.user_id))
        self.assertEqual(self.messenger.calls, [])

    def test_drink_selection_without_size(self) -> None:
        self.storage.save_order(
            self.user_id,
            {"pizza": "margherita"},
        )

        callback = self.create_callback("drink:cola")

        handle_drink_selection(
            callback,
            self.messenger,
            self.storage,
        )

        # Нельзя выбрать напиток до выбора размера.
        self.assertEqual(
            self.storage.get_order(self.user_id),
            {"pizza": "margherita"},
        )
        self.assertEqual(self.messenger.calls, [])


if __name__ == "__main__":
    unittest.main()
