import unittest
from typing import Any

from bot.dispatcher import Dispatcher
from bot.handlers.order import (
    DrinkHandler,
    PizzaHandler,
    SizeHandler,
    StartHandler,
    UnknownCallbackHandler,
    UnknownMessageHandler,
    UnknownUpdateHandler,
)
from bot.menu import DRINKS, PIZZAS, SIZES
from bot.messenger import Messenger
from bot.state import resolve_state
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

        self.dispatcher = Dispatcher(
            self.messenger,
            self.storage,
            resolve_state,
        )

        self.dispatcher.add_handler(StartHandler())
        self.dispatcher.add_handler(PizzaHandler())
        self.dispatcher.add_handler(SizeHandler())
        self.dispatcher.add_handler(DrinkHandler())
        self.dispatcher.add_handler(UnknownMessageHandler())
        self.dispatcher.add_handler(UnknownCallbackHandler())
        self.dispatcher.add_handler(UnknownUpdateHandler())

    def create_message(self, text: str) -> dict[str, Any]:
        return {
            "message": {
                "text": text,
                "from": {"id": self.user_id},
                "chat": {"id": self.chat_id},
            },
        }

    def create_callback(
        self,
        data: str,
        message_id: int = 1,
    ) -> dict[str, Any]:
        return {
            "callback_query": {
                "id": "callback_123",
                "data": data,
                "from": {"id": self.user_id},
                "message": {
                    "message_id": message_id,
                    "chat": {"id": self.chat_id},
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

    def test_start_handler(self) -> None:
        handler = StartHandler()

        self.assertTrue(
            handler.can_handle(
                self.create_message("/start"),
                None,
            ),
        )

        self.assertFalse(
            handler.can_handle(
                self.create_message("Привет"),
                None,
            ),
        )

    def test_pizza_handler(self) -> None:
        handler = PizzaHandler()

        self.assertTrue(
            handler.can_handle(
                self.create_callback("margherita"),
                None,
            ),
        )

        self.assertFalse(
            handler.can_handle(
                self.create_callback("medium"),
                None,
            ),
        )

    def test_size_handler(self) -> None:
        handler = SizeHandler()
        update = self.create_callback("medium")

        self.assertFalse(handler.can_handle(update, None))
        self.assertTrue(handler.can_handle(update, "pizza_selected"))
        self.assertTrue(handler.can_handle(update, "size_selected"))

    def test_drink_handler(self) -> None:
        handler = DrinkHandler()
        update = self.create_callback("tea")

        self.assertFalse(handler.can_handle(update, None))
        self.assertFalse(handler.can_handle(update, "pizza_selected"))
        self.assertTrue(handler.can_handle(update, "size_selected"))

    def test_start_order_resets_previous_order(self) -> None:
        self.storage.save_order(
            self.user_id,
            {
                "pizza": "pepperoni",
                "size": "large",
            },
        )

        self.dispatcher.dispatch(self.create_message("/start"))

        self.assertIsNone(self.storage.get_order(self.user_id))
        self.assertEqual(self.messenger.calls, ["sendMessage"])

        self.assertEqual(
            self.messenger.sent_messages[-1]["text"],
            "Выберите пиццу:",
        )

    def test_complete_order(self) -> None:
        self.dispatcher.dispatch(
            self.create_callback("margherita"),
        )

        self.assertEqual(
            self.storage.get_order(self.user_id),
            {"pizza": "margherita"},
        )

        self.assert_three_api_calls()

        self.dispatcher.dispatch(
            self.create_callback("medium", 2),
        )

        self.assertEqual(
            self.storage.get_order(self.user_id),
            {
                "pizza": "margherita",
                "size": "medium",
            },
        )

        self.assert_three_api_calls()

        self.dispatcher.dispatch(
            self.create_callback("none", 3),
        )

        final_message = self.messenger.sent_messages[-1]["text"]

        self.assertIn("Ваш заказ оформлен!", final_message)
        self.assertIn("Маргарита", final_message)
        self.assertIn("Средняя", final_message)
        self.assertIn("Без напитка", final_message)

        self.assertIsNone(self.storage.get_order(self.user_id))
        self.assert_three_api_calls()

    def test_unknown_callback(self) -> None:
        self.dispatcher.dispatch(
            self.create_callback("unknown"),
        )

        self.assert_three_api_calls()

        self.assertIn(
            "Не удалось обработать выбор",
            self.messenger.sent_messages[-1]["text"],
        )

    def test_size_selection_without_pizza(self) -> None:
        self.dispatcher.dispatch(
            self.create_callback("medium"),
        )

        self.assertIsNone(self.storage.get_order(self.user_id))
        self.assert_three_api_calls()

        self.assertIn(
            "Не удалось обработать выбор",
            self.messenger.sent_messages[-1]["text"],
        )

    def test_drink_selection_without_size(self) -> None:
        self.storage.save_order(
            self.user_id,
            {"pizza": "margherita"},
        )

        self.dispatcher.dispatch(
            self.create_callback("cola"),
        )

        self.assertEqual(
            self.storage.get_order(self.user_id),
            {"pizza": "margherita"},
        )

        self.assert_three_api_calls()

        self.assertIn(
            "Не удалось обработать выбор",
            self.messenger.sent_messages[-1]["text"],
        )

    def test_unknown_message(self) -> None:
        self.dispatcher.dispatch(
            self.create_message("Привет"),
        )

        self.assertEqual(self.messenger.calls, ["sendMessage"])

        self.assertIn(
            "/start",
            self.messenger.sent_messages[-1]["text"],
        )

    def test_unknown_update(self) -> None:
        self.dispatcher.dispatch(
            {
                "update_id": 1,
                "edited_message": {"text": "Привет"},
            },
        )

        self.assertEqual(self.messenger.calls, [])

    def test_reset_and_new_order(self) -> None:
        self.dispatcher.dispatch(
            self.create_callback("pepperoni"),
        )
        self.assert_three_api_calls()

        self.dispatcher.dispatch(
            self.create_message("/start"),
        )
        self.assertEqual(self.messenger.calls, ["sendMessage"])
        self.messenger.calls.clear()

        self.assertIsNone(self.storage.get_order(self.user_id))

        self.dispatcher.dispatch(
            self.create_callback("napoletano"),
        )
        self.assert_three_api_calls()

        self.dispatcher.dispatch(
            self.create_callback("medium", 2),
        )
        self.assert_three_api_calls()

        self.dispatcher.dispatch(
            self.create_callback("tea", 3),
        )
        self.assert_three_api_calls()

        final_message = self.messenger.sent_messages[-1]["text"]

        self.assertIn("napoletano", final_message)
        self.assertIn("medium", final_message)
        self.assertIn("tea", final_message)
        self.assertNotIn("pepperoni", final_message)
        self.assertIsNone(self.storage.get_order(self.user_id))

    def test_all_order_combinations(self) -> None:
        for pizza_code, pizza_name in PIZZAS.items():
            for size_code, size_name in SIZES.items():
                for drink_code, drink_name in DRINKS.items():
                    with self.subTest(
                        pizza=pizza_code,
                        size=size_code,
                        drink=drink_code,
                    ):
                        self.messenger.calls.clear()
                        self.messenger.sent_messages.clear()

                        self.dispatcher.dispatch(
                            self.create_message("/start"),
                        )

                        self.assertEqual(
                            self.messenger.calls,
                            ["sendMessage"],
                        )

                        self.messenger.calls.clear()

                        self.dispatcher.dispatch(
                            self.create_callback(pizza_code),
                        )
                        self.assert_three_api_calls()

                        self.dispatcher.dispatch(
                            self.create_callback(size_code, 2),
                        )
                        self.assert_three_api_calls()

                        self.dispatcher.dispatch(
                            self.create_callback(drink_code, 3),
                        )
                        self.assert_three_api_calls()

                        final_message = self.messenger.sent_messages[-1]["text"]

                        self.assertIn(pizza_code, final_message)
                        self.assertIn(pizza_name, final_message)
                        self.assertIn(size_code, final_message)
                        self.assertIn(size_name, final_message)
                        self.assertIn(drink_code, final_message)
                        self.assertIn(drink_name, final_message)

                        self.assertIsNone(
                            self.storage.get_order(self.user_id),
                        )


if __name__ == "__main__":
    unittest.main()
