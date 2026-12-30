"""Task data model and completion behavior."""

from dataclasses import dataclass, field
from uuid import uuid4
from enum import Enum


class TaskFrequency(str, Enum):
    DAILY = "Daily"
    WEEKLY = "Weekly"
    CUSTOM = "Custom"


class CompletionType(str, Enum):
    CHECKBOX = "Checkbox"
    TIMER = "Timer"
    COUNTER = "Counter"


@dataclass
class Task:
    """A configurable task shown in the task list."""

    title: str
    description: str = ""
    frequency: TaskFrequency = TaskFrequency.DAILY
    interval: int = 1
    completion_type: CompletionType = CompletionType.CHECKBOX
    counter_max: int = 1
    counter_value: int = 0
    completed: bool = False
    timer_started_at: float | None = None
    timer_duration_seconds: int = 0
    timer_remaining_seconds: int = 0

    task_id: str = field(default_factory=lambda: uuid4().hex)


def change_completion(task: Task, completed: bool) -> bool:
    """Change the completion status, returning True only on a real transition."""
    completed = bool(completed)
    if task.completed == completed:
        return False
    task.completed = completed
    return True
