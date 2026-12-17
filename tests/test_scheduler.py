import asyncio
from typing import Any

from bot.long_polling import poll_once
from tests.polling_test_base import PollingTestBase


class TestScheduler(PollingTestBase):
    async def test_same_user_processed_sequentially(self) -> None:
        first_started = asyncio.Event()
        second_started = asyncio.Event()
        release_first = asyncio.Event()

        async def dispatch(update: dict[str, Any]) -> None:
            if update["update_id"] == 10:
                first_started.set()
                await release_first.wait()
            else:
                second_started.set()

        self.dispatcher.dispatch.side_effect = dispatch

        self.messenger.get_updates.return_value = [
            self.create_update(10, 100),
            self.create_update(11, 100),
        ]

        try:
            offset = await asyncio.wait_for(
                poll_once(
                    self.scheduler,
                    self.messenger,
                    0,
                ),
                timeout=2,
            )

            await asyncio.wait_for(
                first_started.wait(),
                timeout=2,
            )

            await asyncio.sleep(0)

            self.assertEqual(offset, 12)
            self.assertFalse(second_started.is_set())

            release_first.set()

            await asyncio.wait_for(
                second_started.wait(),
                timeout=2,
            )

            await self.scheduler.wait_all()

            self.assertEqual(
                self.dispatcher.dispatch.await_count,
                2,
            )
        finally:
            release_first.set()

    async def test_different_users_processed_concurrently(self) -> None:
        first_started = asyncio.Event()
        second_started = asyncio.Event()
        release = asyncio.Event()

        async def dispatch(update: dict[str, Any]) -> None:
            if update["update_id"] == 10:
                first_started.set()
            else:
                second_started.set()

            await release.wait()

        self.dispatcher.dispatch.side_effect = dispatch

        self.messenger.get_updates.return_value = [
            self.create_update(10, 100),
            self.create_update(11, 200),
        ]

        try:
            offset = await asyncio.wait_for(
                poll_once(
                    self.scheduler,
                    self.messenger,
                    0,
                ),
                timeout=2,
            )

            await asyncio.wait_for(
                asyncio.gather(
                    first_started.wait(),
                    second_started.wait(),
                ),
                timeout=2,
            )

            self.assertEqual(offset, 12)
            self.assertFalse(release.is_set())

            self.assertEqual(
                self.dispatcher.dispatch.await_count,
                2,
            )
        finally:
            release.set()
