from typing import Any

from bot.menu import PIZZAS, SIZES
from bot.storage.storage import OrderStorage


def resolve_state(
    update: dict[str, Any],
    storage: OrderStorage,
) -> str | None:
    event = update.get("callback_query")

    if not isinstance(event, dict):
        event = update.get("message")

    if not isinstance(event, dict):
        return None

    user = event.get("from")

    if not isinstance(user, dict):
        return None

    user_id = user.get("id")

    if not isinstance(user_id, int):
        return None

    order = storage.get_order(user_id)

    if order is None:
        return None

    if order.get("pizza") not in PIZZAS:
        return None

    if order.get("size") in SIZES:
        return "size_selected"

    return "pizza_selected"
