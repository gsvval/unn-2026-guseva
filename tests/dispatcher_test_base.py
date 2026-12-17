import unittest
from unittest.mock import Mock

from bot.dispatcher import Dispatcher
from bot.messenger import Messenger
from bot.storage.storage import OrderStorage


class DispatcherTestBase(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.messenger = Mock(spec=Messenger)
        self.storage = Mock(spec=OrderStorage)
        self.state_resolver = Mock(return_value=None)

        self.dispatcher = Dispatcher(
            self.messenger,
            self.storage,
            self.state_resolver,
        )
