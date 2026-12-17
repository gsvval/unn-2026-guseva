from bot.handlers.drink import DrinkHandler
from bot.handlers.pizza import PizzaHandler
from bot.handlers.size import SizeHandler
from bot.handlers.start import StartHandler
from tests.order_test_base import OrderTestBase


class TestOrderHandlers(OrderTestBase):
    def test_start_handler(self) -> None:
        handler = StartHandler()

        self.assertTrue(
            handler.can_handle(
                self.create_message("/start"),
                None,
            ),
        )

        self.assertFalse(
            handler.can_handle(
                self.create_message("Привет"),
                None,
            ),
        )

    def test_pizza_handler(self) -> None:
        handler = PizzaHandler()

        self.assertTrue(
            handler.can_handle(
                self.create_callback("margherita"),
                None,
            ),
        )

        self.assertFalse(
            handler.can_handle(
                self.create_callback("medium"),
                None,
            ),
        )

    def test_size_handler(self) -> None:
        handler = SizeHandler()
        update = self.create_callback("medium")

        self.assertFalse(handler.can_handle(update, None))
        self.assertTrue(handler.can_handle(update, "pizza_selected"))
        self.assertTrue(handler.can_handle(update, "size_selected"))

    def test_drink_handler(self) -> None:
        handler = DrinkHandler()
        update = self.create_callback("tea")

        self.assertFalse(handler.can_handle(update, None))
        self.assertFalse(handler.can_handle(update, "pizza_selected"))
        self.assertTrue(handler.can_handle(update, "size_selected"))
