from tests.order_test_base import OrderTestBase


class TestOrderErrors(OrderTestBase):
    async def test_unknown_callback(self) -> None:
        await self.dispatcher.dispatch(
            self.create_callback("unknown"),
        )

        self.assert_three_api_calls()

        self.assertIn(
            "Не удалось обработать выбор",
            self.messenger.sent_messages[-1]["text"],
        )

    async def test_size_selection_without_pizza(self) -> None:
        await self.dispatcher.dispatch(
            self.create_callback("medium"),
        )

        self.assertIsNone(self.storage.get_order(self.user_id))
        self.assert_three_api_calls()

        self.assertIn(
            "Не удалось обработать выбор",
            self.messenger.sent_messages[-1]["text"],
        )

    async def test_drink_selection_without_size(self) -> None:
        self.storage.save_order(
            self.user_id,
            {"pizza": "margherita"},
        )

        await self.dispatcher.dispatch(
            self.create_callback("cola"),
        )

        self.assertEqual(
            self.storage.get_order(self.user_id),
            {"pizza": "margherita"},
        )

        self.assert_three_api_calls()

        self.assertIn(
            "Не удалось обработать выбор",
            self.messenger.sent_messages[-1]["text"],
        )

    async def test_unknown_message(self) -> None:
        await self.dispatcher.dispatch(
            self.create_message("Привет"),
        )

        self.assertEqual(self.messenger.calls, ["sendMessage"])

        self.assertIn(
            "/start",
            self.messenger.sent_messages[-1]["text"],
        )

    async def test_unknown_update(self) -> None:
        await self.dispatcher.dispatch(
            {
                "update_id": 1,
                "edited_message": {"text": "Привет"},
            },
        )

        self.assertEqual(self.messenger.calls, [])
