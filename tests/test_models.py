import unittest

from twintrack import Member, Priority, Status, Task, TransitionError


class TaskWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.member = Member("Casey Example", "casey@example.com")
        self.task = Task(task_id=1, title="Write the demo issue", priority=Priority.HIGH)

    def test_new_task_starts_in_todo(self):
        self.assertIs(self.task.status, Status.TODO)

    def test_task_needs_an_assignee_to_start(self):
        with self.assertRaises(TransitionError):
            self.task.move_to(Status.IN_PROGRESS)

    def test_full_workflow_is_recorded(self):
        self.task.assignee = self.member
        self.task.move_to(Status.IN_PROGRESS)
        self.task.move_to(Status.DONE)
        self.assertIs(self.task.status, Status.DONE)
        self.assertEqual(self.task.history, [("todo", "in_progress"), ("in_progress", "done")])

    def test_todo_cannot_jump_to_done(self):
        with self.assertRaises(TransitionError):
            self.task.move_to(Status.DONE)

    def test_empty_title_is_rejected(self):
        with self.assertRaises(ValueError):
            Task(task_id=2, title="   ")

    def test_member_email_is_checked(self):
        with self.assertRaises(ValueError):
            Member("No Mail", "not-an-address")


if __name__ == "__main__":
    unittest.main()
