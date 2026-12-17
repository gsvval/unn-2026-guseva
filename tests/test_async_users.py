from tests.async_requests_base import AsyncRequestsBase


class TestAsyncUsers(AsyncRequestsBase):
    async def test_two_users_concurrently(self) -> None:
        method, _, response = await self.next_request()

        self.assertEqual(method, "getUpdates")

        response.set_result(
            {
                "ok": True,
                "result": [
                    self.create_message(10, 200, 100),
                    self.create_message(11, 300, 400),
                ],
            },
        )

        requests = [await self.next_request() for _ in range(3)]

        self.assertCountEqual(
            [item[0] for item in requests],
            ["getUpdates", "sendMessage", "sendMessage"],
        )

        chat_ids = []

        for method, params, future in requests:
            self.assertFalse(future.done())

            if method == "getUpdates":
                self.assertEqual(params["offset"], 12)
            else:
                chat_ids.append(params["chat_id"])

        self.assertCountEqual(chat_ids, [100, 400])
