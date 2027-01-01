"""UI for creating, editing, completing, and removing tasks."""

import asyncio
import time
from collections.abc import Callable

import flet as ft

from components.menu_button import menu_button
from components.modal.task_edit_modal import TaskEditModal
from components.task_tile import build_task_tile
from logic.tasks import CompletionType, Task, change_completion


def build_task_panel(
    page: ft.Page,
    on_completion_changed: Callable[[Task, bool], None] | None = None,
    *,
    tasks: list[Task] | None = None,
    on_state_changed: Callable[[], object] | None = None,
) -> ft.Control:
    """Build the task panel using the shared, persistent task list."""
    if tasks is None:
        tasks = []

    def persist():
        if on_state_changed is not None:
            on_state_changed()
    open_task_list = ft.Column(spacing=8)
    completed_task_list = ft.Column(spacing=8)

    def timer_remaining(task: Task) -> int:
        if task.timer_started_at is None:
            return max(0, task.timer_remaining_seconds)
        elapsed = int(time.monotonic() - task.timer_started_at)
        return max(0, task.timer_remaining_seconds - elapsed)

    def update_task_counter(task: Task, value: int) -> None:
        task.counter_value = value
        set_task_completed(task, task.counter_value >= task.counter_max)

    def render_tasks(refresh: bool = True) -> None:
        open_task_list.controls.clear()
        completed_task_list.controls.clear()

        for task in tasks:
            target_list = completed_task_list if task.completed else open_task_list
            target_list.controls.append(
                build_task_tile(
                    page,
                    task,
                    remaining_seconds=timer_remaining(task),
                    on_completed=set_task_completed,
                    on_reset=reset_task,
                    on_counter_changed=update_task_counter,
                    on_edit=task_edit_modal.open_edit,
                    on_remove=remove_task,
                    on_start_timer=start_timer,
                    on_pause_timer=pause_timer,
                    on_stop_timer=stop_timer,
                    on_timer_complete=confirm_timer_completion,
                )
            )
        if refresh:
            open_task_list.update()
            completed_task_list.update()

    def save_task(task: Task | None, values: dict[str, object]) -> None:
        if task is None:
            task = Task(title=str(values["title"]))
            tasks.append(task)
        task.title = str(values["title"])
        task.description = str(values["description"])
        task.frequency = values["frequency"]
        task.interval = int(values["interval"])
        task.completion_type = values["completion_type"]
        task.counter_max = int(values["counter_max"])
        task.counter_value = min(task.counter_value, task.counter_max)
        task.timer_duration_seconds = int(values["timer_duration_seconds"])
        task.timer_started_at = None
        task.timer_remaining_seconds = task.timer_duration_seconds
        if task.completion_type != CompletionType.TIMER:
            task.timer_remaining_seconds = 0
        # A changed counter target can also complete/uncomplete an existing task.
        completed = (
            task.counter_value >= task.counter_max
            if task.completion_type == CompletionType.COUNTER
            else task.completed
        )
        set_task_completed(task, completed)

    task_edit_modal = TaskEditModal(page, on_save=save_task)

    def remove_task(task: Task) -> None:
        if task in tasks:
            # Stop timers associated with deleted tasks.
            task.timer_started_at = None
            tasks.remove(task)
            persist()
            render_tasks()

    def set_task_completed(task: Task, completed: bool) -> None:
        # All three completion types use this single transition.
        try:
            if change_completion(task, completed):
                if on_completion_changed is not None:
                    on_completion_changed(task, task.completed)
        finally:
            # Even a failed UI animation must not lose the modified task.
            persist()
        render_tasks()

    def reset_task(task: Task) -> None:
        if task.completion_type == CompletionType.TIMER:
            task.timer_started_at = None
            task.timer_remaining_seconds = task.timer_duration_seconds
        elif task.completion_type == CompletionType.COUNTER:
            task.counter_value = 0
        set_task_completed(task, False)

    def start_timer(task: Task) -> None:
        if task.timer_remaining_seconds <= 0:
            task.timer_remaining_seconds = task.timer_duration_seconds
        task.timer_started_at = time.monotonic()
        persist()
        render_tasks()
        page.run_task(refresh_timer, task, task.timer_started_at)

    async def refresh_timer(task: Task, started_at: float) -> None:
        while task.timer_started_at == started_at and not task.completed:
            await asyncio.sleep(1)
            if task.timer_started_at == started_at and not task.completed:
                if timer_remaining(task) <= 0:
                    task.timer_remaining_seconds = 0
                    task.timer_started_at = None
                persist()
                render_tasks()

    def pause_timer(task: Task) -> None:
        if task.timer_started_at is not None:
            task.timer_remaining_seconds = timer_remaining(task)
            task.timer_started_at = None
            persist()
            render_tasks()

    def stop_timer(task: Task) -> None:
        task.timer_started_at = None
        task.timer_remaining_seconds = task.timer_duration_seconds
        persist()
        render_tasks()

    def confirm_timer_completion(task: Task) -> None:
        if task.timer_started_at is None and timer_remaining(task) == 0:
            set_task_completed(task, True)

    # Populate saved tasks before attaching the panel to the page.
    render_tasks(refresh=False)

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text("Tasks & Gewohnheiten", size=20, weight=ft.FontWeight.BOLD),
                ft.Row(
                    controls=[
                        menu_button(
                            "Neuer Task",
                            on_click=lambda _: task_edit_modal.open_add(),
                            icon=ft.Icons.ADD,
                        )
                    ],
                    alignment=ft.MainAxisAlignment.START,
                ),
                ft.Text("Offene Tasks", size=16, weight=ft.FontWeight.BOLD),
                open_task_list,
                ft.Text("Erledigte Tasks", size=16, weight=ft.FontWeight.BOLD),
                completed_task_list,
            ],
            spacing=12,
        ),
        padding=20,
        bgcolor="#FFFFFF",
        border_radius=16,
    )
