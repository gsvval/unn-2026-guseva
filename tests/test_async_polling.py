import asyncio

from tests.async_requests_base import AsyncRequestsBase


class TestAsyncPolling(AsyncRequestsBase):
    async def test_start_and_next_poll_concurrently(self) -> None:
        method, params, response = await self.next_request()

        self.assertEqual(method, "getUpdates")
        self.assertEqual(params["offset"], 0)

        response.set_result(
            {
                "ok": True,
                "result": [
                    self.create_message(10, 200, 100),
                ],
            },
        )

        requests = [
            await self.next_request(),
            await self.next_request(),
        ]

        self.assertCountEqual(
            [item[0] for item in requests],
            ["getUpdates", "sendMessage"],
        )

        for method, params, future in requests:
            self.assertFalse(future.done())

            if method == "getUpdates":
                self.assertEqual(params["offset"], 11)
            else:
                self.assertEqual(params["chat_id"], 100)
                self.assertIn("reply_markup", params)

    async def test_only_one_pending_poll(self) -> None:
        method, params, response = await self.next_request()

        self.assertEqual(method, "getUpdates")
        self.assertEqual(params["offset"], 0)

        with self.assertRaises(TimeoutError):
            await asyncio.wait_for(
                self.requests.get(),
                timeout=0.1,
            )

        response.set_result(
            {"ok": True, "result": []},
        )

        method, params, _ = await self.next_request()

        self.assertEqual(method, "getUpdates")
        self.assertEqual(params["offset"], 0)
