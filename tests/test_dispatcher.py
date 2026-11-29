import unittest
from unittest.mock import Mock

from bot.dispatcher import Dispatcher
from bot.messenger import Messenger
from bot.storage.sqlite_storage import SQLiteOrderStorage


class TestDispatcher(unittest.TestCase):
    def setUp(self) -> None:
        self.messenger = Mock(spec=Messenger)
        self.storage = SQLiteOrderStorage(":memory:")
        self.dispatcher = Dispatcher(self.messenger, self.storage)
        self.message_handler = Mock()
        self.callback_handler = Mock()

        self.dispatcher.add_message_handler(self.message_handler)
        self.dispatcher.add_callback_handler(self.callback_handler)

    def test_text_message(self) -> None:
        message = {
            "chat": {"id": 123},
            "text": "Привет",
        }
        update = {"update_id": 1, "message": message}

        self.dispatcher.dispatch(update)

        self.message_handler.assert_called_once_with(
            message,
            self.messenger,
            self.storage,
        )
        self.callback_handler.assert_not_called()

    def test_callback_query(self) -> None:
        callback_query = {
            "id": "callback-123",
            "from": {"id": 456},
            "data": "pizza:margherita",
        }
        update = {"update_id": 2, "callback_query": callback_query}

        self.dispatcher.dispatch(update)

        self.callback_handler.assert_called_once_with(
            callback_query,
            self.messenger,
            self.storage,
        )
        self.message_handler.assert_not_called()

    def test_update_without_message_or_callback(self) -> None:
        update = {"update_id": 3}

        self.dispatcher.dispatch(update)

        self.message_handler.assert_not_called()
        self.callback_handler.assert_not_called()

    def test_empty_message(self) -> None:
        update = {"update_id": 4, "message": None}

        self.dispatcher.dispatch(update)

        self.message_handler.assert_not_called()
        self.callback_handler.assert_not_called()


if __name__ == "__main__":
    unittest.main()
