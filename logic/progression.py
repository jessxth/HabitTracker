"""XP, levels, rewards, and pet progression rules."""

from logic.tasks import Task, TaskFrequency


def xp_for_task(task: Task) -> int:
    """Return XP for a task; custom intervals earn 15 XP per day."""
    if task.frequency == TaskFrequency.DAILY:
        return 15
    if task.frequency == TaskFrequency.WEEKLY:
        return 150
    return 15 * max(1, task.interval)
