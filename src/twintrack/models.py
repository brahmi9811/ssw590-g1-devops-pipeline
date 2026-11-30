"""Domain objects: members, tasks, their priority and their workflow status."""
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Priority(Enum):
    LOW = 1
    NORMAL = 2
    HIGH = 3


class Status(Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class TransitionError(ValueError):
    """Raised when a task is moved along a transition the workflow does not allow."""


# The workflow: a task starts in TODO, is started, and is done; DONE can be reopened to TODO only.
ALLOWED_TRANSITIONS = {
    Status.TODO: {Status.IN_PROGRESS},
    Status.IN_PROGRESS: {Status.TODO, Status.DONE},
    Status.DONE: {Status.TODO},
}


@dataclass(frozen=True)
class Member:
    name: str
    email: str

    def __post_init__(self):
        if not self.name.strip():
            raise ValueError("member name must not be empty")
        if "@" not in self.email:
            raise ValueError("member email must contain @")


@dataclass
class Task:
    task_id: int
    title: str
    priority: Priority = Priority.NORMAL
    status: Status = Status.TODO
    assignee: Optional[Member] = None
    history: list = field(default_factory=list)

    def __post_init__(self):
        if not self.title.strip():
            raise ValueError("task title must not be empty")

    def move_to(self, new_status: Status) -> None:
        if new_status not in ALLOWED_TRANSITIONS[self.status]:
            raise TransitionError(f"cannot move task {self.task_id} from {self.status.value} to {new_status.value}")
        if new_status is Status.IN_PROGRESS and self.assignee is None:
            raise TransitionError(f"task {self.task_id} needs an assignee before it can start")
        self.history.append((self.status.value, new_status.value))
        self.status = new_status

    def to_dict(self) -> dict:
        return {
            "id": self.task_id,
            "title": self.title,
            "priority": self.priority.name.lower(),
            "status": self.status.value,
            "assignee": None if self.assignee is None else {"name": self.assignee.name, "email": self.assignee.email},
        }
