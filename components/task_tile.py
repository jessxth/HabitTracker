"""Visual component for a single task card."""

from collections.abc import Callable

import flet as ft

from components.counter_selector import CounterSelector
from logic.tasks import CompletionType, Task, TaskFrequency


def build_task_tile(
    page: ft.Page,
    task: Task,
    *,
    remaining_seconds: int,
    on_completed: Callable[[Task, bool], None],
    on_reset: Callable[[Task], None],
    on_counter_changed: Callable[[Task, int], None],
    on_edit: Callable[[Task], None],
    on_remove: Callable[[Task], None],
    on_start_timer: Callable[[Task], None],
    on_pause_timer: Callable[[Task], None],
    on_stop_timer: Callable[[Task], None],
    on_timer_complete: Callable[[Task], None],
) -> ft.Container:
    """Build a task card and connect its controls to the supplied actions."""
    completion_actions: list[ft.Control] = []
    management_actions: list[ft.Control] = []

    if task.completed:
        management_actions.append(
            ft.Button(
                icon=ft.Icons.REFRESH,
                tooltip="Task zurücksetzen",
                width=40,
                height=40,
                style=ft.ButtonStyle(shape=ft.CircleBorder(), padding=0),
                on_click=lambda _: on_reset(task),
            )
        )
    elif task.completion_type == CompletionType.CHECKBOX:
        completion_actions.append(
            ft.Checkbox(
                value=task.completed,
                on_change=lambda event: on_completed(task, event.control.value),
            )
        )
    elif task.completion_type == CompletionType.TIMER:
        minutes, seconds = divmod(remaining_seconds, 60)
        completion_actions.append(
            ft.Container(
                content=ft.Text(f"{minutes:02d}:{seconds:02d}"),
                bgcolor="#E1E1E2",
                height=36,
                border_radius=18,
                padding=ft.Padding(12, 0, 12, 0),
                alignment=ft.Alignment(0, 0),
            )
        )
        if task.timer_started_at is None:
            if remaining_seconds > 0:
                completion_actions.append(
                    ft.Button(
                        "Fortsetzen" if remaining_seconds < task.timer_duration_seconds else "Timer starten",
                        icon=ft.Icons.PLAY_ARROW,
                        on_click=lambda _: on_start_timer(task),
                    )
                )
            else:
                completion_actions.append(
                    ft.Button(
                        "Abschließen",
                        icon=ft.Icons.CHECK,
                        on_click=lambda _: on_timer_complete(task),
                    )
                )
        else:
            completion_actions.extend(
                [
                    ft.Button("Pausieren", icon=ft.Icons.PAUSE, on_click=lambda _: on_pause_timer(task)),
                    ft.Button("Stoppen", icon=ft.Icons.STOP, on_click=lambda _: on_stop_timer(task)),
                ]
            )
    elif task.completion_type == CompletionType.COUNTER:
        task_counter = CounterSelector(
            page,
            value=task.counter_value,
            minimum=0,
            show_fraction=True,
            max_value=task.counter_max,
        )
        task_counter.control.visible = True

        def update_task_counter() -> None:
            value = min(task_counter.value, task.counter_max)
            task_counter.set_value(value)
            on_counter_changed(task, value)

        task_counter.on_change = update_task_counter
        completion_actions.append(task_counter.control)

    management_actions.extend(
        [
            ft.Button(
                icon=ft.Icons.EDIT_OUTLINED,
                tooltip="Task bearbeiten",
                width=40,
                height=40,
                style=ft.ButtonStyle(shape=ft.CircleBorder(), padding=0),
                on_click=lambda _: on_edit(task),
            ),
            ft.Button(
                icon=ft.Icons.DELETE_OUTLINE,
                tooltip="Task entfernen",
                width=40,
                height=40,
                style=ft.ButtonStyle(shape=ft.CircleBorder(), padding=0),
                on_click=lambda _: on_remove(task),
            ),
        ]
    )

    interval_label = "Woche(n)" if task.frequency == TaskFrequency.WEEKLY else "Tag(e)"
    detail_parts: list[ft.Control] = []
    if task.description:
        detail_parts.append(ft.Text(task.description, size=13, color="#626778"))
    detail_parts.append(
        ft.Text(
            f"{task.frequency.value} · alle {task.interval} {interval_label} · {task.completion_type.value}",
            size=12,
            color="#777B8A",
        )
    )
    task_details = ft.Column(
        controls=[ft.Text(task.title, weight=ft.FontWeight.W_500), *detail_parts],
        spacing=4,
        expand=True,
    )

    return ft.Container(
        content=ft.Row(
            controls=[
                task_details,
                ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=completion_actions,
                                spacing=4,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                            padding=4,
                        ),
                        ft.Container(width=12),
                        ft.Container(
                            content=ft.Row(
                                controls=management_actions,
                                spacing=8,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                            padding=4,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.END,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=10,
        bgcolor="#EAF7F0" if task.completed else "#F7F8FC",
        border_radius=12,
        border=ft.Border.all(1, "#B8E3C9" if task.completed else "#E7E9F0"),
    )
