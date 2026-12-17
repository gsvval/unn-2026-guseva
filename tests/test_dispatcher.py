import unittest
from typing import Any
from unittest.mock import Mock

from bot.dispatcher import Dispatcher
from bot.handlers.handler import Handler, HandlerStatus
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


class TestDispatcher(unittest.TestCase):
    def setUp(self) -> None:
        self.messenger = Mock(spec=Messenger)
        self.storage = Mock(spec=OrderStorage)
        self.state_resolver = Mock(return_value=None)

        self.dispatcher = Dispatcher(
            self.messenger,
            self.storage,
            self.state_resolver,
        )

    def test_matching_handler(self) -> None:
        handler = Mock(spec=Handler)
        handler.can_handle.return_value = True
        handler.handle.return_value = HandlerStatus.STOP

        self.dispatcher.add_handler(handler)

        update = {"message": {"text": "/start"}}

        self.dispatcher.dispatch(update)

        handler.can_handle.assert_called_once_with(update, None)
        handler.handle.assert_called_once_with(
            update,
            None,
            self.messenger,
            self.storage,
        )

    def test_non_matching_handler(self) -> None:
        handler = Mock(spec=Handler)
        handler.can_handle.return_value = False

        self.dispatcher.add_handler(handler)

        update = {"message": {"text": "Привет"}}

        self.dispatcher.dispatch(update)

        handler.can_handle.assert_called_once_with(update, None)
        handler.handle.assert_not_called()

    def test_stop_status(self) -> None:
        first_handler = Mock(spec=Handler)
        second_handler = Mock(spec=Handler)

        first_handler.can_handle.return_value = True
        first_handler.handle.return_value = HandlerStatus.STOP

        self.dispatcher.add_handler(first_handler)
        self.dispatcher.add_handler(second_handler)

        update = {"message": {"text": "/start"}}

        self.dispatcher.dispatch(update)

        first_handler.handle.assert_called_once()
        second_handler.can_handle.assert_not_called()
        second_handler.handle.assert_not_called()

    def test_continue_status(self) -> None:
        first_handler = Mock(spec=Handler)
        second_handler = Mock(spec=Handler)

        first_handler.can_handle.return_value = True
        first_handler.handle.return_value = HandlerStatus.CONTINUE

        second_handler.can_handle.return_value = True
        second_handler.handle.return_value = HandlerStatus.STOP

        self.dispatcher.add_handler(first_handler)
        self.dispatcher.add_handler(second_handler)

        update = {"message": {"text": "/start"}}

        self.dispatcher.dispatch(update)

        first_handler.handle.assert_called_once()
        second_handler.handle.assert_called_once()

    def test_state_is_passed_to_handler(self) -> None:
        self.state_resolver.return_value = "pizza_selected"

        handler = Mock(spec=Handler)
        handler.can_handle.return_value = True
        handler.handle.return_value = HandlerStatus.STOP

        self.dispatcher.add_handler(handler)

        update = {"callback_query": {"data": "medium"}}

        self.dispatcher.dispatch(update)

        self.state_resolver.assert_called_once_with(
            update,
            self.storage,
        )

        handler.can_handle.assert_called_once_with(
            update,
            "pizza_selected",
        )

        handler.handle.assert_called_once_with(
            update,
            "pizza_selected",
            self.messenger,
            self.storage,
        )

    def test_new_event_handler(self) -> None:
        class EditedMessageHandler(Handler):
            def can_handle(
                self,
                update: dict[str, Any],
                state: str | None,
            ) -> bool:
                return isinstance(update.get("edited_message"), dict)

            def handle(
                self,
                update: dict[str, Any],
                state: str | None,
                messenger: Messenger,
                storage: OrderStorage,
            ) -> HandlerStatus:
                messenger.send_message(
                    chat_id=123,
                    text="Сообщение изменено",
                )
                return HandlerStatus.STOP

        self.dispatcher.add_handler(EditedMessageHandler())

        self.dispatcher.dispatch(
            {"edited_message": {"text": "Новое сообщение"}},
        )

        self.messenger.send_message.assert_called_once_with(
            chat_id=123,
            text="Сообщение изменено",
        )

    def test_empty_handler_list(self) -> None:
        self.dispatcher.dispatch({"update_id": 1})

        self.messenger.send_message.assert_not_called()


if __name__ == "__main__":
    unittest.main()
