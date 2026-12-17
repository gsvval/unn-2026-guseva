from typing import Any

from bot.handlers.handler import Handler, HandlerStatus
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage
from tests.dispatcher_test_base import DispatcherTestBase


class TestDispatcherExtension(DispatcherTestBase):
    async def test_new_event_handler(self) -> None:
        class EditedMessageHandler(Handler):
            def can_handle(
                self,
                update: dict[str, Any],
                state: str | None,
            ) -> bool:
                return isinstance(update.get("edited_message"), dict)

            async def handle(
                self,
                update: dict[str, Any],
                state: str | None,
                messenger: Messenger,
                storage: OrderStorage,
            ) -> HandlerStatus:
                await messenger.send_message(
                    chat_id=123,
                    text="Сообщение изменено",
                )

                return HandlerStatus.STOP

        self.dispatcher.add_handler(EditedMessageHandler())

        await self.dispatcher.dispatch(
            {"edited_message": {"text": "Новое сообщение"}},
        )

        self.messenger.send_message.assert_awaited_once_with(
            chat_id=123,
            text="Сообщение изменено",
        )
