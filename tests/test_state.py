import unittest
from typing import Any
from unittest.mock import Mock

from bot.state import resolve_state
from bot.storage.storage import OrderStorage


class TestState(unittest.TestCase):
    def setUp(self) -> None:
        self.storage = Mock(spec=OrderStorage)

        self.update: dict[str, Any] = {
            "message": {
                "from": {"id": 200},
                "chat": {"id": 100},
                "text": "/start",
            },
        }

    def test_no_order(self) -> None:
        self.storage.get_order.return_value = None

        self.assertIsNone(
            resolve_state(self.update, self.storage),
        )

        self.storage.get_order.assert_called_once_with(200)

    def test_pizza_selected(self) -> None:
        self.storage.get_order.return_value = {
            "pizza": "margherita",
        }

        self.assertEqual(
            resolve_state(self.update, self.storage),
            "pizza_selected",
        )

    def test_size_selected(self) -> None:
        self.storage.get_order.return_value = {
            "pizza": "margherita",
            "size": "medium",
        }

        self.assertEqual(
            resolve_state(self.update, self.storage),
            "size_selected",
        )

    def test_callback_query(self) -> None:
        self.storage.get_order.return_value = {
            "pizza": "pepperoni",
            "size": "large",
        }

        update = {
            "callback_query": {
                "from": {"id": 300},
                "data": "tea",
            },
        }

        self.assertEqual(
            resolve_state(update, self.storage),
            "size_selected",
        )

        self.storage.get_order.assert_called_once_with(300)

    def test_unknown_update(self) -> None:
        self.assertIsNone(
            resolve_state(
                {"update_id": 1},
                self.storage,
            ),
        )

        self.storage.get_order.assert_not_called()

    def test_missing_user(self) -> None:
        update = {
            "message": {
                "chat": {"id": 100},
                "text": "/start",
            },
        }

        self.assertIsNone(
            resolve_state(update, self.storage),
        )

        self.storage.get_order.assert_not_called()

    def test_invalid_pizza(self) -> None:
        self.storage.get_order.return_value = {
            "pizza": "unknown",
        }

        self.assertIsNone(
            resolve_state(self.update, self.storage),
        )

    def test_invalid_size(self) -> None:
        self.storage.get_order.return_value = {
            "pizza": "margherita",
            "size": "unknown",
        }

        self.assertEqual(
            resolve_state(self.update, self.storage),
            "pizza_selected",
        )


if __name__ == "__main__":
    unittest.main()
