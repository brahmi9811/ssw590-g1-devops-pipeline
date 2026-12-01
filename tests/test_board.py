import unittest

from twintrack import Member, Priority, Status, TaskBoard


class TaskBoardTests(unittest.TestCase):
    def setUp(self):
        self.board = TaskBoard()
        self.low = self.board.add_task("Tidy the README", Priority.LOW)
        self.high = self.board.add_task("Fix the failing build", Priority.HIGH)
        self.normal = self.board.add_task("Add a test", Priority.NORMAL)

    def test_ids_are_sequential(self):
        self.assertEqual([self.low.task_id, self.high.task_id, self.normal.task_id], [1, 2, 3])

    def test_tasks_are_listed_by_priority(self):
        self.assertEqual([t.title for t in self.board.tasks()],
                         ["Fix the failing build", "Add a test", "Tidy the README"])

    def test_summary_counts_each_status(self):
        self.board.assign(2, Member("Jordan Sample", "jordan@example.com"))
        self.board.move(2, Status.IN_PROGRESS)
        self.assertEqual(self.board.summary(), {"todo": 3, "in_progress": 1, "done": 0})  # deliberately wrong (T4 demo): there are only 2 open tasks

    def test_unknown_task_raises_key_error(self):
        with self.assertRaises(KeyError):
            self.board.get(99)


if __name__ == "__main__":
    unittest.main()
