"""Pure XP, level and coin rules for Momo."""
from dataclasses import dataclass, field

XP_PER_TASK = 10
COINS_PER_TASK = 5
XP_PER_LEVEL = 100

def xp_for_task(task=None) -> int:
    """Return the XP reward for completing a task."""
    return XP_PER_TASK


@dataclass
class PetProgress:
    # Each rewarded task contributes at most once.
    # An undone task no longer contributes to the balance.
    rewarded_tasks: set[str] = field(default_factory=set)

    @property
    def total_xp(self) -> int:
        return len(self.rewarded_tasks) * XP_PER_TASK

    @property
    def coins(self) -> int:
        return len(self.rewarded_tasks) * COINS_PER_TASK

    @property
    def level(self) -> int:
        return 1 + self.total_xp // XP_PER_LEVEL

    @property
    def xp_in_level(self) -> int:
        return self.total_xp % XP_PER_LEVEL

    @property
    def progress_fraction(self) -> float:
        return self.xp_in_level / XP_PER_LEVEL

    def apply_task_completion(self, task_id: str, completed: bool) -> int:
        """Award/revoke once and return the change in XP."""
        if completed and task_id not in self.rewarded_tasks:
            self.rewarded_tasks.add(task_id)
            return XP_PER_TASK
        if not completed and task_id in self.rewarded_tasks:
            self.rewarded_tasks.remove(task_id)
            return -XP_PER_TASK
        return 0
