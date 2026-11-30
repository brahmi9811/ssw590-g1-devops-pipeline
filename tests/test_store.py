import tempfile
import unittest
from pathlib import Path

from twintrack import JsonStore, Member, Priority, Status, TaskBoard


class JsonStoreTests(unittest.TestCase):
    def test_round_trip_keeps_tasks_and_next_id(self):
        board = TaskBoard()
        board.add_task("Plan the demo", Priority.HIGH)
        board.assign(1, Member("Casey Example", "casey@example.com"))
        board.move(1, Status.IN_PROGRESS)
        with tempfile.TemporaryDirectory() as folder:
            store = JsonStore(Path(folder) / "board.json")
            store.save(board)
            loaded = store.load()
        task = loaded.get(1)
        self.assertEqual((task.title, task.priority, task.status, task.assignee.name),
                         ("Plan the demo", Priority.HIGH, Status.IN_PROGRESS, "Casey Example"))
        self.assertEqual(loaded.add_task("Next").task_id, 2)

    def test_missing_file_gives_an_empty_board(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(JsonStore(Path(folder) / "none.json").load().tasks(), [])


if __name__ == "__main__":
    unittest.main()
