"""The task board: creates, assigns and moves tasks and summarises the work."""
from collections import Counter
from typing import Dict, List, Optional

from .models import Member, Priority, Status, Task


class TaskBoard:
    def __init__(self) -> None:
        self._tasks: Dict[int, Task] = {}
        self._next_id = 1

    def add_task(self, title: str, priority: Priority = Priority.NORMAL) -> Task:
        task = Task(task_id=self._next_id, title=title, priority=priority)
        self._tasks[task.task_id] = task
        self._next_id += 1
        return task

    def get(self, task_id: int) -> Task:
        try:
            return self._tasks[task_id]
        except KeyError:
            raise KeyError(f"no task {task_id}") from None

    def assign(self, task_id: int, member: Optional[Member]) -> Task:
        task = self.get(task_id)
        task.assignee = member
        return task

    def move(self, task_id: int, status: Status) -> Task:
        task = self.get(task_id)
        task.move_to(status)
        return task

    def tasks(self, status: Optional[Status] = None) -> List[Task]:
        found = [t for t in self._tasks.values() if status is None or t.status is status]
        # highest priority first, then oldest first
        return sorted(found, key=lambda t: (-t.priority.value, t.task_id))

    def summary(self) -> Dict[str, int]:
        counts = Counter(t.status.value for t in self._tasks.values())
        return {s.value: counts.get(s.value, 0) for s in Status}

    def restore(self, tasks: List[Task]) -> None:
        self._tasks = {t.task_id: t for t in tasks}
        self._next_id = max(self._tasks, default=0) + 1
