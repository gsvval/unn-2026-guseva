import asyncio

from tests.async_requests_base import AsyncRequestsBase


class TestAsyncSequence(AsyncRequestsBase):
    async def test_same_user_callbacks_sequentially(self) -> None:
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
                    self.create_callback(
                        11,
                        200,
                        "medium",
                        51,
                    ),
                ],
            },
        )

        first_requests = [await self.next_request() for _ in range(4)]

        self.assertCountEqual(
            [item[0] for item in first_requests],
            [
                "getUpdates",
                "deleteMessage",
                "sendMessage",
                "answerCallbackQuery",
            ],
        )

        for method, params, future in first_requests:
            self.assertFalse(future.done())

            if method == "getUpdates":
                self.assertEqual(params["offset"], 12)

            elif method == "deleteMessage":
                self.assertEqual(params["message_id"], 50)

            elif method == "answerCallbackQuery":
                self.assertEqual(
                    params["callback_query_id"],
                    "callback_10",
                )

        with self.assertRaises(TimeoutError):
            await asyncio.wait_for(
                self.requests.get(),
                timeout=0.1,
            )

        for method, _, future in first_requests:
            if method != "getUpdates":
                future.set_result(
                    {"ok": True, "result": True},
                )

        second_requests = [await self.next_request() for _ in range(3)]

        self.assertCountEqual(
            [item[0] for item in second_requests],
            [
                "deleteMessage",
                "sendMessage",
                "answerCallbackQuery",
            ],
        )

        for method, params, future in second_requests:
            self.assertFalse(future.done())

            if method == "deleteMessage":
                self.assertEqual(params["message_id"], 51)

            elif method == "answerCallbackQuery":
                self.assertEqual(
                    params["callback_query_id"],
                    "callback_11",
                )

            elif method == "sendMessage":
                buttons = params["reply_markup"]["inline_keyboard"]

                codes = [button["callback_data"] for row in buttons for button in row]

                self.assertCountEqual(
                    codes,
                    ["juice", "mors", "tea", "cola", "none"],
                )
