"""Local, single-user JSON save file for profile, tasks and progress."""

from dataclasses import asdict, dataclass, field
import json
import os
from pathlib import Path
import tempfile
from threading import RLock
import time

from logic.catalog import DEFAULT_PET, DEFAULT_ROOM, PETS, ROOMS
from logic.progression import PetProgress
from logic.tasks import Task, TaskFrequency, CompletionType

SAVE_VERSION = 1

class SaveDataError(Exception):
    """The existing save file cannot be loaded safely."""

@dataclass
class PetProfile:
    name: str = "Momo"
    pet_id: str = DEFAULT_PET
    room: str = DEFAULT_ROOM
    started: bool = False

    def validate(self) -> None:
        if not isinstance(self.name, str) or not 1 <= len(self.name.strip()) <= 24:
            raise ValueError("Avatar-Name muss 1 bis 24 Zeichen enthalten.")
        if self.pet_id not in PETS:
            raise ValueError("Unbekanntes Haustier.")
        if self.room not in ROOMS:
            raise ValueError("Unbekanntes Zimmer.")
        if not isinstance(self.started, bool):
            raise ValueError("Ungültiges Profil.")

@dataclass
class GameState:
    profile: PetProfile = field(default_factory=PetProfile)
    progress: PetProgress = field(default_factory=PetProgress)
    tasks: list[Task] = field(default_factory=list)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROJECT_SAVE_PATH = PROJECT_ROOT / "data" / "momo_save.json"
LEGACY_SAVE_PATH = PROJECT_ROOT / ".flet" / "storage" / "data" / "momo_save.json"


def default_save_path() -> Path:
    """Keep local source runs on the same JSON, independent of the Flet CLI."""
    override = os.getenv("MOMO_SAVE_PATH")
    if override:
        return Path(override).expanduser().resolve()
    app_storage = os.getenv("FLET_APP_STORAGE_DATA")
    if app_storage:
        app_path = Path(app_storage).resolve()
        # A packaged mobile app may have its own writable app data directory.
        # The local Flet CLI data directory is handled as a legacy save below.
        if app_path != LEGACY_SAVE_PATH.parent.resolve():
            return app_path / "momo_save.json"
    return PROJECT_SAVE_PATH

def remaining_seconds(task: Task, now: float | None = None) -> int:
    if task.timer_started_at is None:
        return max(0, task.timer_remaining_seconds)
    elapsed = int((time.monotonic() if now is None else now) - task.timer_started_at)
    return max(0, task.timer_remaining_seconds - max(0, elapsed))

def pause_all_timers(tasks: list[Task]) -> None:
    now = time.monotonic()
    for task in tasks:
        if task.timer_started_at is not None:
            task.timer_remaining_seconds = remaining_seconds(task, now)
            task.timer_started_at = None

def serialize(state: GameState) -> dict:
    state.profile.validate()
    now = time.monotonic()
    tasks = []
    for task in state.tasks:
        item = asdict(task)
        item["frequency"] = task.frequency.value
        item["completion_type"] = task.completion_type.value
        item["timer_remaining_seconds"] = remaining_seconds(task, now)
        # Monotonic timestamps belong to the current process only.
        item["timer_started_at"] = None
        tasks.append(item)
    return {
        "version": SAVE_VERSION,
        "profile": asdict(state.profile),
        "progress": {
            "total_xp": state.progress.total_xp,
            "coins": state.progress.coins,
            "level": state.progress.level,
            "rewarded_tasks": sorted(state.progress.rewarded_tasks),
        },
        "tasks": tasks,
    }

def deserialize(data: dict) -> GameState:
    if not isinstance(data, dict) or data.get("version") != SAVE_VERSION:
        raise ValueError("Unbekanntes Speicherformat.")
    profile = PetProfile(**data["profile"])
    profile.validate()
    saved_rewards = data["progress"]["rewarded_tasks"]
    if not isinstance(saved_rewards, list) or not all(isinstance(x, str) and x for x in saved_rewards):
        raise ValueError("Ungültige Belohnungsliste.")
    progress = PetProgress(rewarded_tasks=set(saved_rewards))
    task_records = data["tasks"]
    if not isinstance(task_records, list):
        raise ValueError("Ungültige Aufgabenliste.")
    tasks = []
    ids = set()
    for item in task_records:
        if not isinstance(item, dict):
            raise ValueError("Ungültige Aufgabe.")
        values = dict(item)
        if "task_id" not in values:
            raise ValueError("Fehlende Task-ID.")
        values["frequency"] = TaskFrequency(values["frequency"])
        values["completion_type"] = CompletionType(values["completion_type"])
        values["timer_started_at"] = None  # restore active timers paused
        task = Task(**values)
        if (
            not isinstance(task.task_id, str)
            or not task.task_id
            or task.task_id in ids
            or not isinstance(task.title, str)
            or not isinstance(task.description, str)
            or not isinstance(task.completed, bool)
        ):
            raise ValueError("Ungültige oder doppelte Task-ID.")
        for n in (task.interval, task.counter_max, task.counter_value,
                  task.timer_duration_seconds, task.timer_remaining_seconds):
            if type(n) is not int or n < 0:
                raise ValueError("Ungültige Task-Zahl.")
        if (task.interval < 1 or task.counter_max < 1
                or task.counter_value > task.counter_max
                or task.timer_remaining_seconds > task.timer_duration_seconds):
            raise ValueError("Ungültiger Task-Fortschritt.")
        ids.add(task.task_id)
        tasks.append(task)
    return GameState(profile=profile, progress=progress, tasks=tasks)

class SaveStore:
    """Atomic replacement: a partial write never replaces the previous save."""
    def __init__(self, path: Path | None = None):
        self.path = Path(path) if path is not None else default_save_path()
        self._lock = RLock()

    def _read(self, path: Path) -> GameState:
        try:
            return deserialize(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError, TypeError, KeyError) as exc:
            raise SaveDataError(f"Spielstand konnte nicht geladen werden: {path}") from exc

    def load(self) -> GameState:
        with self._lock:
            if self.path.exists():
                return self._read(self.path)
            if self.path == PROJECT_SAVE_PATH and LEGACY_SAVE_PATH.exists():
                # Copy a validated old local save to the new predictable location.
                # The original is intentionally not deleted.
                state = self._read(LEGACY_SAVE_PATH)
                try:
                    self.save(state)
                except OSError as exc:
                    raise SaveDataError(f"Alter Spielstand konnte nicht übernommen werden: {LEGACY_SAVE_PATH}") from exc
                return state
            return GameState()

    def save(self, state: GameState) -> None:
        with self._lock:
            data = serialize(state)
            self.path.parent.mkdir(parents=True, exist_ok=True)
            file_path = None
            try:
                with tempfile.NamedTemporaryFile(
                    mode="w", encoding="utf-8", dir=self.path.parent,
                    prefix=".momo_", suffix=".tmp", delete=False
                ) as file:
                    file_path = Path(file.name)
                    json.dump(data, file, ensure_ascii=False, indent=2)
                    file.write("\n")
                    file.flush()
                    os.fsync(file.fileno())
                os.replace(file_path, self.path)
            finally:
                if file_path is not None and file_path.exists():
                    file_path.unlink()
