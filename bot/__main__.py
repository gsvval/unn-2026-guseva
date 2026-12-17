import logging
import os

from dotenv import load_dotenv

from bot.dispatcher import Dispatcher
from bot.handlers.drink import DrinkHandler
from bot.handlers.pizza import PizzaHandler
from bot.handlers.size import SizeHandler
from bot.handlers.start import StartHandler
from bot.handlers.unknown_callback import UnknownCallbackHandler
from bot.handlers.unknown_message import UnknownMessageHandler
from bot.handlers.unknown_update import UnknownUpdateHandler
from bot.long_polling import start_long_polling
from bot.state import resolve_state
from bot.storage.sqlite_storage import SQLiteOrderStorage
from bot.telegram_messenger import TelegramMessenger


def main() -> None:
    load_dotenv()

    token = os.environ["TELEGRAM_TOKEN"]
    base_url = os.environ["TELEGRAM_BASE_URL"]

    logging.basicConfig(level=logging.INFO)

    messenger = TelegramMessenger(token, base_url)
    storage = SQLiteOrderStorage("/app/data/orders.db")

    dispatcher = Dispatcher(
        messenger,
        storage,
        resolve_state,
    )

    dispatcher.add_handler(StartHandler())
    dispatcher.add_handler(PizzaHandler())
    dispatcher.add_handler(SizeHandler())
    dispatcher.add_handler(DrinkHandler())
    dispatcher.add_handler(UnknownMessageHandler())
    dispatcher.add_handler(UnknownCallbackHandler())
    dispatcher.add_handler(UnknownUpdateHandler())

    print("Bot started. Waiting for messages...")

    start_long_polling(dispatcher, messenger)


if __name__ == "__main__":
    main()
