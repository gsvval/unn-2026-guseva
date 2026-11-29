from typing import Any

from bot.menu import DRINKS, PIZZAS, SIZES


def create_pizza_keyboard() -> dict[str, Any]:
    return {
        "inline_keyboard": [
            [
                {
                    "text": name,
                    "callback_data": code,
                }
            ]
            for code, name in PIZZAS.items()
        ]
    }


def create_size_keyboard() -> dict[str, Any]:
    return {
        "inline_keyboard": [
            [
                {
                    "text": name,
                    "callback_data": code,
                }
            ]
            for code, name in SIZES.items()
        ]
    }


def create_drink_keyboard() -> dict[str, Any]:
    return {
        "inline_keyboard": [
            [
                {
                    "text": name,
                    "callback_data": code,
                }
            ]
            for code, name in DRINKS.items()
        ]
    }
