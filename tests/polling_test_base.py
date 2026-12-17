import unittest
from typing import Any
from unittest.mock import Mock

from bot.dispatcher import Dispatcher
from bot.long_polling import UpdateScheduler
from bot.messenger import Messenger


class PollingTestBase(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.messenger = Mock(spec=Messenger)
        self.dispatcher = Mock(spec=Dispatcher)
        self.scheduler = UpdateScheduler(self.dispatcher)

    async def asyncTearDown(self) -> None:
        await self.scheduler.wait_all()

    def create_update(
        self,
        update_id: int,
        user_id: int,
        text: str = "/start",
    ) -> dict[str, Any]:
        return {
            "update_id": update_id,
            "message": {
                "from": {"id": user_id},
                "chat": {"id": user_id},
                "text": text,
            },
        }
