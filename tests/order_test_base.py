import unittest
from typing import Any

from bot.dispatcher import Dispatcher
from bot.handlers.drink import DrinkHandler
from bot.handlers.pizza import PizzaHandler
from bot.handlers.size import SizeHandler
from bot.handlers.start import StartHandler
from bot.handlers.unknown_callback import UnknownCallbackHandler
from bot.handlers.unknown_message import UnknownMessageHandler
from bot.handlers.unknown_update import UnknownUpdateHandler
from bot.state import resolve_state
from tests.order_fakes import FakeMessenger, FakeStorage


class OrderTestBase(unittest.IsolatedAsyncioTestCase):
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
        self.assertCountEqual(
            self.messenger.calls,
            [
                "deleteMessage",
                "sendMessage",
                "answerCallbackQuery",
            ],
        )
        self.messenger.calls.clear()
