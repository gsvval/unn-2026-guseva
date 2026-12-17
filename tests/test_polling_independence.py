import asyncio
from typing import Any

from bot.long_polling import poll_once
from tests.polling_test_base import PollingTestBase


class TestPollingIndependence(PollingTestBase):
    async def test_poll_does_not_wait_for_handler(self) -> None:
        started = asyncio.Event()
        release = asyncio.Event()

        async def dispatch(update: dict[str, Any]) -> None:
            started.set()
            await release.wait()

        self.dispatcher.dispatch.side_effect = dispatch

        self.messenger.get_updates.side_effect = [
            [self.create_update(10, 100)],
            [],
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

            await asyncio.wait_for(started.wait(), timeout=2)

            self.assertEqual(offset, 11)

            offset = await asyncio.wait_for(
                poll_once(
                    self.scheduler,
                    self.messenger,
                    offset,
                ),
                timeout=2,
            )

            self.assertEqual(offset, 11)

            self.assertEqual(
                self.messenger.get_updates.await_count,
                2,
            )

            self.assertFalse(release.is_set())
        finally:
            release.set()
