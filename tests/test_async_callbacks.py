from tests.async_requests_base import AsyncRequestsBase


class TestAsyncCallbacks(AsyncRequestsBase):
    async def test_callback_four_concurrent_requests(self) -> None:
        method, _, response = await self.next_request()

        self.assertEqual(method, "getUpdates")

        response.set_result(
            {
                "ok": True,
                "result": [
                    self.create_callback(
                        10,
                        200,
                        "margherita",
                        50,
                    ),
                ],
            },
        )

        requests = [await self.next_request() for _ in range(4)]

        self.assertCountEqual(
            [item[0] for item in requests],
            [
                "getUpdates",
                "deleteMessage",
                "sendMessage",
                "answerCallbackQuery",
            ],
        )

        for method, params, future in requests:
            self.assertFalse(future.done())

            if method == "getUpdates":
                self.assertEqual(params["offset"], 11)

            elif method == "deleteMessage":
                self.assertEqual(params["chat_id"], 100)
                self.assertEqual(params["message_id"], 50)

            elif method == "answerCallbackQuery":
                self.assertEqual(
                    params["callback_query_id"],
                    "callback_10",
                )

            elif method == "sendMessage":
                self.assertEqual(params["chat_id"], 100)

                buttons = params["reply_markup"]["inline_keyboard"]

                codes = [button["callback_data"] for row in buttons for button in row]

                self.assertCountEqual(
                    codes,
                    ["small", "medium", "large"],
                )

        self.assertTrue(self.requests.empty())
