import unittest
from unittest.mock import Mock

from bot.handlers.echo import EchoHandler
from bot.handlers.handler import HandlerStatus
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


class TestEchoHandler(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.messenger = Mock(spec=Messenger)
        self.storage = Mock(spec=OrderStorage)
        self.handler = EchoHandler()

    async def test_text_message(self) -> None:
        update = {
            "message": {
                "chat": {"id": 123},
                "text": "Привет",
            },
        }

        self.assertTrue(self.handler.can_handle(update, None))

        status = await self.handler.handle(
            update,
            None,
            self.messenger,
            self.storage,
        )

        self.assertEqual(status, HandlerStatus.STOP)

        self.messenger.send_message.assert_awaited_once_with(
            chat_id=123,
            text="Привет",
        )

    def test_sticker_message(self) -> None:
        update = {
            "message": {
                "chat": {"id": 123},
                "sticker": {"file_id": "12345"},
            },
        }

        self.assertFalse(self.handler.can_handle(update, None))
        self.messenger.send_message.assert_not_called()

    def test_message_without_chat(self) -> None:
        update = {
            "message": {
                "text": "Привет",
            },
        }

        self.assertFalse(self.handler.can_handle(update, None))
        self.messenger.send_message.assert_not_called()

    def test_callback_query(self) -> None:
        update = {
            "callback_query": {
                "data": "margherita",
            },
        }

        self.assertFalse(self.handler.can_handle(update, None))
        self.messenger.send_message.assert_not_called()


if __name__ == "__main__":
    unittest.main()
