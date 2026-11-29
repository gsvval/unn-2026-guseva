import tempfile
import unittest
from pathlib import Path

from bot.storage.sqlite_storage import SQLiteOrderStorage


class TestSQLiteOrderStorage(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "orders.db"
        self.storage = SQLiteOrderStorage(str(self.database_path))

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_save_and_get_order(self) -> None:
        order = {
            "pizza": "margherita",
            "size": "medium",
            "drink": "cola",
        }

        self.storage.save_order(123, order)

        self.assertEqual(self.storage.get_order(123), order)

    def test_get_missing_order(self) -> None:
        self.assertIsNone(self.storage.get_order(123))

    def test_update_order(self) -> None:
        first_order = {"pizza": "margherita"}
        second_order = {"pizza": "pepperoni"}

        self.storage.save_order(123, first_order)
        self.storage.save_order(123, second_order)

        self.assertEqual(self.storage.get_order(123), second_order)

    def test_delete_order(self) -> None:
        self.storage.save_order(123, {"pizza": "margherita"})

        self.storage.delete_order(123)

        self.assertIsNone(self.storage.get_order(123))

    def test_order_survives_storage_recreation(self) -> None:
        order = {
            "pizza": "hawaiian",
            "size": "large",
            "drink": "juice",
        }
        self.storage.save_order(123, order)

        new_storage = SQLiteOrderStorage(str(self.database_path))

        self.assertEqual(new_storage.get_order(123), order)


if __name__ == "__main__":
    unittest.main()
