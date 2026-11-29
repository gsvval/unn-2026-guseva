import logging
import os

from dotenv import load_dotenv

from bot.dispatcher import Dispatcher
from bot.handlers.order import (
    handle_drink_selection,
    handle_pizza_selection,
    handle_size_selection,
    handle_unknown_callback,
    handle_unknown_message,
    start_order,
)
from bot.long_polling import start_long_polling
from bot.storage.sqlite_storage import SQLiteOrderStorage
from bot.telegram_messenger import TelegramMessenger


def main() -> None:
    load_dotenv()

    token = os.environ["TELEGRAM_TOKEN"]
    base_url = os.environ["TELEGRAM_BASE_URL"]

    logging.basicConfig(level=logging.INFO)

    messenger = TelegramMessenger(token, base_url)
    storage = SQLiteOrderStorage("/app/data/orders.db")

    dispatcher = Dispatcher(messenger, storage)

    dispatcher.add_message_handler(start_order)
    dispatcher.add_message_handler(handle_unknown_message)

    dispatcher.add_callback_handler(handle_unknown_callback)
    dispatcher.add_callback_handler(handle_pizza_selection)
    dispatcher.add_callback_handler(handle_size_selection)
    dispatcher.add_callback_handler(handle_drink_selection)

    print("Bot started. Waiting for messages...")

    start_long_polling(dispatcher, messenger)


if __name__ == "__main__":
    main()
