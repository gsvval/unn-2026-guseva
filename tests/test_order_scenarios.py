from tests.order_test_base import OrderTestBase


class TestOrderScenarios(OrderTestBase):
    async def test_start_order_resets_previous_order(self) -> None:
        self.storage.save_order(
            self.user_id,
            {
                "pizza": "pepperoni",
                "size": "large",
            },
        )

        await self.dispatcher.dispatch(
            self.create_message("/start"),
        )

        self.assertIsNone(self.storage.get_order(self.user_id))
        self.assertEqual(self.messenger.calls, ["sendMessage"])

        self.assertEqual(
            self.messenger.sent_messages[-1]["text"],
            "Выберите пиццу:",
        )

    async def test_complete_order(self) -> None:
        await self.dispatcher.dispatch(
            self.create_callback("margherita"),
        )

        self.assertEqual(
            self.storage.get_order(self.user_id),
            {"pizza": "margherita"},
        )

        self.assert_three_api_calls()

        await self.dispatcher.dispatch(
            self.create_callback("medium", 2),
        )

        self.assertEqual(
            self.storage.get_order(self.user_id),
            {
                "pizza": "margherita",
                "size": "medium",
            },
        )

        self.assert_three_api_calls()

        await self.dispatcher.dispatch(
            self.create_callback("none", 3),
        )

        final_message = self.messenger.sent_messages[-1]["text"]

        self.assertIn("Ваш заказ оформлен!", final_message)
        self.assertIn("Маргарита", final_message)
        self.assertIn("Средняя", final_message)
        self.assertIn("Без напитка", final_message)

        self.assertIsNone(self.storage.get_order(self.user_id))
        self.assert_three_api_calls()

    async def test_reset_and_new_order(self) -> None:
        await self.dispatcher.dispatch(
            self.create_callback("pepperoni"),
        )
        self.assert_three_api_calls()

        await self.dispatcher.dispatch(
            self.create_message("/start"),
        )
        self.assertEqual(self.messenger.calls, ["sendMessage"])
        self.messenger.calls.clear()

        self.assertIsNone(self.storage.get_order(self.user_id))

        await self.dispatcher.dispatch(
            self.create_callback("napoletano"),
        )
        self.assert_three_api_calls()

        await self.dispatcher.dispatch(
            self.create_callback("medium", 2),
        )
        self.assert_three_api_calls()

        await self.dispatcher.dispatch(
            self.create_callback("tea", 3),
        )
        self.assert_three_api_calls()

        final_message = self.messenger.sent_messages[-1]["text"]

        self.assertIn("Неаполитано", final_message)
        self.assertIn("Средняя", final_message)
        self.assertIn("Чай", final_message)
        self.assertNotIn("Пепперони", final_message)
        self.assertNotIn("pepperoni", final_message)
        self.assertIsNone(self.storage.get_order(self.user_id))
