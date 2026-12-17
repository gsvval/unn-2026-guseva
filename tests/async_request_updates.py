import unittest
from typing import Any


class AsyncRequestUpdates(unittest.IsolatedAsyncioTestCase):
    def create_message(
        self,
        update_id: int,
        user_id: int,
        chat_id: int,
    ) -> dict[str, Any]:
        return {
            "update_id": update_id,
            "message": {
                "text": "/start",
                "from": {"id": user_id},
                "chat": {"id": chat_id},
            },
        }

    def create_callback(
        self,
        update_id: int,
        user_id: int,
        data: str,
        message_id: int,
    ) -> dict[str, Any]:
        return {
            "update_id": update_id,
            "callback_query": {
                "id": f"callback_{update_id}",
                "data": data,
                "from": {"id": user_id},
                "message": {
                    "message_id": message_id,
                    "chat": {"id": 100},
                },
            },
        }
