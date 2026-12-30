"""Manage task collections and persist them as JSON."""

import json
from uuid import uuid4
from pathlib import Path
import time

from logic.tasks import CompletionType, Task, TaskFrequency


class TaskManager:
    """Own a task list and read/write it from a JSON file."""

    def __init__(self, file_path: str | Path = "tasks.json") -> None:
        self.file_path = Path(file_path)
        self.tasks: list[Task] = []

    def save(self) -> None:
        """Save the complete task state to the configured JSON file."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        data = [
            {
                "title": task.title,
                "description": task.description,
                "task_id": task.task_id,
                "frequency": task.frequency.value,
                "interval": task.interval,
                "completion_type": task.completion_type.value,
                "counter_max": task.counter_max,
                "counter_value": task.counter_value,
                "completed": task.completed,
                "timer_duration_seconds": task.timer_duration_seconds,
                "timer_remaining_seconds": (
                    max(0, task.timer_remaining_seconds - int(time.monotonic() - task.timer_started_at))
                    if task.timer_started_at is not None
                    else task.timer_remaining_seconds
                ),
            }
            for task in self.tasks
        ]
        self.file_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def load(self) -> list[Task]:
        """Load the complete task state from the configured JSON file."""
        if not self.file_path.exists():
            self.tasks = []
            return self.tasks

        data = json.loads(self.file_path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError("Die JSON-Datei muss eine Liste von Tasks enthalten.")

        loaded_tasks = []
        for item in data:
            if not isinstance(item, dict):
                raise ValueError("Jeder Task in der JSON-Datei muss ein Objekt sein.")
            loaded_tasks.append(
                Task(
                    title=str(item["title"]),
                    description=str(item.get("description", "")),
                    task_id=str(item.get("task_id") or uuid4().hex),
                    frequency=TaskFrequency(item.get("frequency", TaskFrequency.DAILY.value)),
                    interval=max(1, int(item.get("interval", 1))),
                    completion_type=CompletionType(item.get("completion_type", CompletionType.CHECKBOX.value)),
                    counter_max=max(1, int(item.get("counter_max", 1))),
                    counter_value=max(0, int(item.get("counter_value", 0))),
                    completed=bool(item.get("completed", False)),
                    timer_started_at=None,
                    timer_duration_seconds=max(0, int(item.get("timer_duration_seconds", 0))),
                    timer_remaining_seconds=max(0, int(item.get("timer_remaining_seconds", 0))),
                )
            )
        self.tasks = loaded_tasks
        return self.tasks
