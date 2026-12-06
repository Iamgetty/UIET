import tempfile
import unittest
from pathlib import Path

from uiet.continuity_controls import (
    InMemoryControl,
    JsonFileControl,
    NoStateControl,
    SQLiteControl,
)


ASSIGNMENT = {"identity-a": "BLUE", "identity-b": "RED"}


class ContinuityControlTests(unittest.TestCase):
    def test_memory_control_is_lost_with_a_new_instance(self):
        first_process = InMemoryControl()
        first_process.write(ASSIGNMENT)
        self.assertEqual(first_process.read("identity-a"), "BLUE")

        restarted_process = InMemoryControl()
        self.assertIsNone(restarted_process.read("identity-a"))

    def test_memory_control_can_be_cleared(self):
        control = InMemoryControl()
        control.write(ASSIGNMENT)
        control.clear()
        self.assertIsNone(control.read("identity-a"))

    def test_json_file_control_survives_new_instance(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "associations.json"
            first_process = JsonFileControl(path)
            first_process.write(ASSIGNMENT)

            restarted_process = JsonFileControl(path)
            self.assertEqual(restarted_process.read("identity-a"), "BLUE")

    def test_json_file_control_fails_after_file_removal(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "associations.json"
            control = JsonFileControl(path)
            control.write(ASSIGNMENT)
            control.clear()
            self.assertIsNone(JsonFileControl(path).read("identity-a"))

    def test_sqlite_control_survives_new_instance(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "associations.sqlite"
            first_process = SQLiteControl(path)
            first_process.write(ASSIGNMENT)

            restarted_process = SQLiteControl(path)
            self.assertEqual(restarted_process.read("identity-b"), "RED")

    def test_sqlite_control_fails_after_database_removal(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "associations.sqlite"
            control = SQLiteControl(path)
            control.write(ASSIGNMENT)
            control.clear()
            self.assertIsNone(SQLiteControl(path).read("identity-b"))

    def test_no_state_control_cannot_recover_written_values(self):
        control = NoStateControl()
        control.write(ASSIGNMENT)
        self.assertIsNone(control.read("identity-a"))
        self.assertIsNone(control.read("identity-b"))


if __name__ == "__main__":
    unittest.main()
