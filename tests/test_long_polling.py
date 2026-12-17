from bot.long_polling import poll_once
from tests.polling_test_base import PollingTestBase


class TestLongPolling(PollingTestBase):
    async def test_no_updates(self) -> None:
        self.messenger.get_updates.return_value = []

        offset = await poll_once(
            self.scheduler,
            self.messenger,
            0,
        )

        self.assertEqual(offset, 0)
        self.dispatcher.dispatch.assert_not_called()

    async def test_one_update(self) -> None:
        update = self.create_update(10, 100)

        self.messenger.get_updates.return_value = [update]

        offset = await poll_once(
            self.scheduler,
            self.messenger,
            0,
        )

        await self.scheduler.wait_all()

        self.assertEqual(offset, 11)
        self.dispatcher.dispatch.assert_awaited_once_with(update)

    async def test_multiple_updates(self) -> None:
        updates = [
            self.create_update(10, 100),
            self.create_update(11, 200),
        ]

        self.messenger.get_updates.return_value = updates

        offset = await poll_once(
            self.scheduler,
            self.messenger,
            0,
        )

        await self.scheduler.wait_all()

        self.assertEqual(offset, 12)
        self.assertEqual(
            self.dispatcher.dispatch.await_count,
            2,
        )

    async def test_polling_parameters(self) -> None:
        self.messenger.get_updates.return_value = []

        await poll_once(
            self.scheduler,
            self.messenger,
            5,
        )

        self.messenger.get_updates.assert_awaited_once_with(
            offset=5,
            limit=10,
            timeout=30,
            allowed_updates=["message", "callback_query"],
        )

    async def test_empty_poll_preserves_offset(self) -> None:
        self.messenger.get_updates.return_value = []

        offset = await poll_once(
            self.scheduler,
            self.messenger,
            15,
        )

        self.assertEqual(offset, 15)

    async def test_dispatch_error_does_not_block_updates(self) -> None:
        self.messenger.get_updates.return_value = [
            self.create_update(10, 100),
            self.create_update(11, 100),
        ]

        self.dispatcher.dispatch.side_effect = [
            RuntimeError("Network error"),
            None,
        ]

        with self.assertLogs("bot.long_polling", level="ERROR"):
            offset = await poll_once(
                self.scheduler,
                self.messenger,
                0,
            )

            await self.scheduler.wait_all()

        self.assertEqual(offset, 12)

        self.assertEqual(
            self.dispatcher.dispatch.await_count,
            2,
        )
