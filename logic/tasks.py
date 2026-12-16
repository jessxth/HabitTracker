"""Task data model and completion behavior."""

from dataclasses import dataclass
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


def on_task_completed(task: Task) -> None:
    """Placeholder for XP, rewards, and other completion behavior."""
    # TODO: Add task completion logic here.
    pass
