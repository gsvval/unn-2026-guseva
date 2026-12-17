from bot.menu import DRINKS, PIZZAS, SIZES
from tests.order_test_base import OrderTestBase


class TestOrderCombinations(OrderTestBase):
    def test_all_order_combinations(self) -> None:
        for pizza_code, pizza_name in PIZZAS.items():
            for size_code, size_name in SIZES.items():
                for drink_code, drink_name in DRINKS.items():
                    with self.subTest(
                        pizza=pizza_code,
                        size=size_code,
                        drink=drink_code,
                    ):
                        self.messenger.calls.clear()
                        self.messenger.sent_messages.clear()

                        self.dispatcher.dispatch(
                            self.create_message("/start"),
                        )

                        self.assertEqual(
                            self.messenger.calls,
                            ["sendMessage"],
                        )

                        self.messenger.calls.clear()

                        self.dispatcher.dispatch(
                            self.create_callback(pizza_code),
                        )
                        self.assert_three_api_calls()

                        self.dispatcher.dispatch(
                            self.create_callback(size_code, 2),
                        )
                        self.assert_three_api_calls()

                        self.dispatcher.dispatch(
                            self.create_callback(drink_code, 3),
                        )
                        self.assert_three_api_calls()

                        final_message = self.messenger.sent_messages[-1]["text"]

                        self.assertIn(pizza_code, final_message)
                        self.assertIn(pizza_name, final_message)
                        self.assertIn(size_code, final_message)
                        self.assertIn(size_name, final_message)
                        self.assertIn(drink_code, final_message)
                        self.assertIn(drink_name, final_message)

                        self.assertIsNone(
                            self.storage.get_order(self.user_id),
                        )
