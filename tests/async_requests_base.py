import asyncio
from typing import Any
from unittest.mock import Mock

import aiohttp
from aiohttp import web
from aiohttp.test_utils import TestServer

from bot.dispatcher import Dispatcher
from bot.handlers.drink import DrinkHandler
from bot.handlers.pizza import PizzaHandler
from bot.handlers.size import SizeHandler
from bot.handlers.start import StartHandler
from bot.long_polling import start_long_polling
from bot.state import resolve_state
from bot.storage.storage import OrderStorage
from bot.telegram_messenger import TelegramMessenger
from tests.async_request_updates import AsyncRequestUpdates


class AsyncRequestsBase(AsyncRequestUpdates):
    async def asyncSetUp(self) -> None:
        self.requests: asyncio.Queue[
            tuple[str, dict[str, Any], asyncio.Future[dict[str, Any]]]
        ] = asyncio.Queue()

        self.pending: list[asyncio.Future[dict[str, Any]]] = []

        app = web.Application()
        app.router.add_post("/bottest/{method}", self.handle_request)

        self.server = TestServer(app)
        await self.server.start_server()

        self.session = aiohttp.ClientSession()

        self.messenger = TelegramMessenger(
            "test",
            str(self.server.make_url("/")).rstrip("/"),
            self.session,
        )

        self.orders: dict[int, dict[str, Any]] = {}

        self.storage = Mock(spec=OrderStorage)
        self.storage.get_order.side_effect = self.get_order
        self.storage.save_order.side_effect = self.save_order
        self.storage.delete_order.side_effect = self.delete_order

        self.dispatcher = Dispatcher(
            self.messenger,
            self.storage,
            resolve_state,
        )

        self.dispatcher.add_handler(StartHandler())
        self.dispatcher.add_handler(PizzaHandler())
        self.dispatcher.add_handler(SizeHandler())
        self.dispatcher.add_handler(DrinkHandler())

        self.polling_task = asyncio.create_task(
            start_long_polling(
                self.dispatcher,
                self.messenger,
            ),
        )

    async def asyncTearDown(self) -> None:
        self.polling_task.cancel()

        for future in self.pending:
            if not future.done():
                future.set_result({"ok": True, "result": True})

        await asyncio.gather(
            self.polling_task,
            return_exceptions=True,
        )

        await self.session.close()
        await self.server.close()

    def get_order(self, user_id: int) -> dict[str, Any] | None:
        return self.orders.get(user_id)

    def save_order(
        self,
        user_id: int,
        order: dict[str, Any],
    ) -> None:
        self.orders[user_id] = order.copy()

    def delete_order(self, user_id: int) -> None:
        self.orders.pop(user_id, None)

    async def handle_request(
        self,
        request: web.Request,
    ) -> web.Response:
        method = request.match_info["method"]
        params = await request.json()

        future: asyncio.Future[dict[str, Any]] = (
            asyncio.get_running_loop().create_future()
        )

        self.pending.append(future)

        await self.requests.put(
            (method, params, future),
        )

        result = await future

        return web.json_response(result)

    async def next_request(
        self,
    ) -> tuple[
        str,
        dict[str, Any],
        asyncio.Future[dict[str, Any]],
    ]:
        return await asyncio.wait_for(
            self.requests.get(),
            timeout=3,
        )
