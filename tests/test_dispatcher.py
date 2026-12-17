from unittest.mock import Mock

from bot.handlers.handler import Handler, HandlerStatus
from tests.dispatcher_test_base import DispatcherTestBase


class TestDispatcher(DispatcherTestBase):
    async def test_matching_handler(self) -> None:
        handler = Mock(spec=Handler)
        handler.can_handle.return_value = True
        handler.handle.return_value = HandlerStatus.STOP

        self.dispatcher.add_handler(handler)

        update = {"message": {"text": "/start"}}

        await self.dispatcher.dispatch(update)

        handler.can_handle.assert_called_once_with(update, None)

        handler.handle.assert_awaited_once_with(
            update,
            None,
            self.messenger,
            self.storage,
        )

    async def test_non_matching_handler(self) -> None:
        handler = Mock(spec=Handler)
        handler.can_handle.return_value = False

        self.dispatcher.add_handler(handler)

        update = {"message": {"text": "Привет"}}

        await self.dispatcher.dispatch(update)

        handler.can_handle.assert_called_once_with(update, None)
        handler.handle.assert_not_called()

    async def test_stop_status(self) -> None:
        first_handler = Mock(spec=Handler)
        second_handler = Mock(spec=Handler)

        first_handler.can_handle.return_value = True
        first_handler.handle.return_value = HandlerStatus.STOP

        self.dispatcher.add_handler(first_handler)
        self.dispatcher.add_handler(second_handler)

        update = {"message": {"text": "/start"}}

        await self.dispatcher.dispatch(update)

        first_handler.handle.assert_awaited_once()
        second_handler.can_handle.assert_not_called()
        second_handler.handle.assert_not_called()

    async def test_continue_status(self) -> None:
        first_handler = Mock(spec=Handler)
        second_handler = Mock(spec=Handler)

        first_handler.can_handle.return_value = True
        first_handler.handle.return_value = HandlerStatus.CONTINUE

        second_handler.can_handle.return_value = True
        second_handler.handle.return_value = HandlerStatus.STOP

        self.dispatcher.add_handler(first_handler)
        self.dispatcher.add_handler(second_handler)

        update = {"message": {"text": "/start"}}

        await self.dispatcher.dispatch(update)

        first_handler.handle.assert_awaited_once()
        second_handler.handle.assert_awaited_once()

    async def test_state_is_passed_to_handler(self) -> None:
        self.state_resolver.return_value = "pizza_selected"

        handler = Mock(spec=Handler)
        handler.can_handle.return_value = True
        handler.handle.return_value = HandlerStatus.STOP

        self.dispatcher.add_handler(handler)

        update = {"callback_query": {"data": "medium"}}

        await self.dispatcher.dispatch(update)

        self.state_resolver.assert_called_once_with(
            update,
            self.storage,
        )

        handler.can_handle.assert_called_once_with(
            update,
            "pizza_selected",
        )

        handler.handle.assert_awaited_once_with(
            update,
            "pizza_selected",
            self.messenger,
            self.storage,
        )

    async def test_empty_handler_list(self) -> None:
        await self.dispatcher.dispatch({"update_id": 1})

        self.messenger.send_message.assert_not_called()
