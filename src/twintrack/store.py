"""Saves a task board to a JSON file and loads it back."""
import json
from pathlib import Path

from .board import TaskBoard
from .models import Member, Priority, Status, Task


class JsonStore:
    def __init__(self, path) -> None:
        self.path = Path(path)

    def save(self, board: TaskBoard) -> None:
        data = [t.to_dict() for t in board.tasks()]
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
        tmp.replace(self.path)  # atomic on the same file system

    def load(self) -> TaskBoard:
        board = TaskBoard()
        if not self.path.exists():
            return board
        tasks = []
        for item in json.loads(self.path.read_text(encoding="utf-8")):
            assignee = item.get("assignee")
            tasks.append(Task(
                task_id=item["id"],
                title=item["title"],
                priority=Priority[item["priority"].upper()],
                status=Status(item["status"]),
                assignee=None if assignee is None else Member(assignee["name"], assignee["email"]),
            ))
        board.restore(tasks)
        return board
