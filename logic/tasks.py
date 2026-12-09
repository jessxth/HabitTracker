"""Task data model and future task completion behavior."""

from dataclasses import dataclass


@dataclass
class Task:
    """A task shown in the daily task list."""

    title: str
    completed: bool = False


def on_task_completed(task: Task) -> None:
    """Placeholder for XP, rewards, and other completion behavior."""
    # TODO: Add task completion logic here.
    pass
