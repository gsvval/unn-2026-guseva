import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

from bot.storage.storage import OrderStorage


class SQLiteOrderStorage(OrderStorage):
    def __init__(self, database_path: str = "orders.db") -> None:
        self._database_path = Path(database_path)
        self._create_table()

    def _create_table(self) -> None:
        with closing(sqlite3.connect(self._database_path)) as connection, connection:
            connection.execute(
                """
                    CREATE TABLE IF NOT EXISTS orders (
                        user_id INTEGER PRIMARY KEY,
                        order_data TEXT NOT NULL
                    )
                    """
            )

    def get_order(self, user_id: int) -> dict[str, Any] | None:
        with closing(sqlite3.connect(self._database_path)) as connection:
            row = connection.execute(
                "SELECT order_data FROM orders WHERE user_id = ?",
                (user_id,),
            ).fetchone()

        if row is None:
            return None

        return json.loads(row[0])

    def save_order(self, user_id: int, order: dict[str, Any]) -> None:
        order_data = json.dumps(order, ensure_ascii=False)

        with closing(sqlite3.connect(self._database_path)) as connection, connection:
            connection.execute(
                """
                    INSERT INTO orders (user_id, order_data)
                    VALUES (?, ?)
                    ON CONFLICT(user_id)
                    DO UPDATE SET order_data = excluded.order_data
                    """,
                (user_id, order_data),
            )

    def delete_order(self, user_id: int) -> None:
        with closing(sqlite3.connect(self._database_path)) as connection, connection:
            connection.execute(
                "DELETE FROM orders WHERE user_id = ?",
                (user_id,),
            )
