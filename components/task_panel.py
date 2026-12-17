"""UI for creating, editing, completing, and removing tasks."""

import asyncio
import time

import flet as ft

from components.counter_selector import CounterSelector
from logic.progression import xp_for_task
from logic.task_manager import TaskManager
from logic.tasks import CompletionType, Task, TaskFrequency, on_task_completed


def build_task_panel(page: ft.Page) -> ft.Control:
    """Build the task panel and its local task list."""
    task_manager = TaskManager()
    try:
        tasks = task_manager.import_from_json()
    except (OSError, ValueError, KeyError, TypeError) as error:
        tasks = task_manager.tasks
        page.show_dialog(ft.AlertDialog(title=ft.Text("Tasks konnten nicht geladen werden"),
                                        content=ft.Text(str(error)),
                                        actions=[ft.TextButton("OK", on_click=lambda _: page.pop_dialog())]))
    editing_task: Task | None = None

    title_input = ft.TextField(label="Titel", hint_text="Was möchtest du erledigen?", autofocus=True, expand=True)
    description_input = ft.TextField(label="Beschreibung", multiline=True, min_lines=2, max_lines=4, expand=True)
    selected_frequency = TaskFrequency.DAILY
    selected_completion_type = CompletionType.CHECKBOX
    frequency_row = ft.Row(spacing=8)
    interval_selector = CounterSelector(page, value=2)
    interval_selector.control.visible = False
    interval_label = ft.Text("Intervall (Tage)", visible=False)
    completion_row = ft.Row(spacing=8)
    counter_selector = CounterSelector(page, value=3)
    counter_max_row = counter_selector.control
    timer_duration_selector = CounterSelector(page, value=5)
    timer_duration_selector.control.visible = False
    timer_duration_label = ft.Text("Ziel-Dauer (Minuten)", visible=False)
    open_task_list = ft.Column(spacing=8)
    completed_task_list = ft.Column(spacing=8)
    settings_xp = ft.Text("15 XP", size=18, weight=ft.FontWeight.BOLD, color="#6C63FF")

    def show_message(message: str) -> None:
        page.show_dialog(ft.AlertDialog(title=ft.Text(message),
                                        actions=[ft.TextButton("OK", on_click=lambda _: page.pop_dialog())]))

    def export_tasks() -> None:
        task_manager.tasks = tasks
        try:
            task_manager.export_to_json()
        except OSError as error:
            show_message(f"Export fehlgeschlagen: {error}")
            return
        show_message(f"{len(tasks)} Tasks wurden nach {task_manager.file_path.resolve()} exportiert.")

    def import_tasks() -> None:
        nonlocal tasks
        try:
            tasks = task_manager.import_from_json()
        except (OSError, ValueError, KeyError, TypeError) as error:
            show_message(f"Import fehlgeschlagen: {error}")
            return
        render_tasks()
        show_message(f"{len(tasks)} Tasks wurden importiert.")

    def selected_task_xp() -> int:
        return xp_for_task(Task("", frequency=selected_frequency, interval=interval_selector.value))

    def refresh_settings_xp() -> None:
        settings_xp.value = f"{selected_task_xp()} XP"

    interval_selector.on_change = refresh_settings_xp

    def render_frequency_buttons() -> None:
        frequency_row.controls = [
            ft.Button(
                frequency.value,
                expand=True,
                bgcolor="#6C63FF" if frequency == selected_frequency else "#F1F2F7",
                color="#FFFFFF" if frequency == selected_frequency else "#343746",
                on_click=lambda _, value=frequency: select_frequency(value),
            )
            for frequency in TaskFrequency
        ]

    def render_completion_buttons() -> None:
        completion_row.controls = [
            ft.Button(
                completion_type.value,
                expand=True,
                bgcolor="#6C63FF" if completion_type == selected_completion_type else "#F1F2F7",
                color="#FFFFFF" if completion_type == selected_completion_type else "#343746",
                on_click=lambda _, value=completion_type: select_completion_type(value),
            )
            for completion_type in CompletionType
        ]

    def select_frequency(frequency: TaskFrequency) -> None:
        nonlocal selected_frequency
        selected_frequency = frequency
        update_setting_visibility(refresh=True)

    def select_completion_type(completion_type: CompletionType) -> None:
        nonlocal selected_completion_type
        selected_completion_type = completion_type
        update_setting_visibility(refresh=True)

    def update_setting_visibility(event=None, refresh=False) -> None:
        counter_max_row.visible = selected_completion_type == CompletionType.COUNTER
        timer_duration_selector.control.visible = selected_completion_type == CompletionType.TIMER
        timer_duration_label.visible = selected_completion_type == CompletionType.TIMER
        interval_selector.control.visible = selected_frequency == TaskFrequency.CUSTOM
        interval_label.visible = selected_frequency == TaskFrequency.CUSTOM
        refresh_settings_xp()
        if refresh:
            render_frequency_buttons()
            render_completion_buttons()
            page.update()

    render_frequency_buttons()
    render_completion_buttons()

    def format_duration(seconds: int) -> str:
        minutes, seconds = divmod(seconds, 60)
        return f"{minutes:02d}:{seconds:02d}"

    def timer_remaining(task: Task) -> int:
        if task.timer_started_at is None:
            return max(0, task.timer_remaining_seconds)
        elapsed = int(time.monotonic() - task.timer_started_at)
        return max(0, task.timer_remaining_seconds - elapsed)

    def render_tasks() -> None:
        open_task_list.controls.clear()
        completed_task_list.controls.clear()

        for task in tasks:
            actions: list[ft.Control] = []
            if task.completion_type == CompletionType.CHECKBOX:
                actions.append(
                    ft.Checkbox(
                        label=task.title,
                        value=task.completed,
                        expand=True,
                        on_change=lambda event, item=task: set_task_completed(item, event.control.value),
                    )
                )
            else:
                actions.append(ft.Text(task.title, expand=True, weight=ft.FontWeight.W_500))
                if task.completion_type == CompletionType.TIMER and not task.completed:
                    if task.timer_started_at is None:
                        remaining = timer_remaining(task)
                        actions.append(ft.Text(format_duration(remaining)))
                        if remaining > 0:
                            actions.append(
                                ft.Button("Fortsetzen" if remaining < task.timer_duration_seconds else "Timer starten",
                                          icon=ft.Icons.PLAY_ARROW,
                                          on_click=lambda _, item=task: start_timer(item))
                            )
                        else:
                            actions.append(
                                ft.Button("Abschließen", icon=ft.Icons.CHECK,
                                          on_click=lambda _, item=task: confirm_timer_completion(item))
                            )
                    else:
                        remaining = timer_remaining(task)
                        actions.append(ft.Text(format_duration(remaining)))
                        actions.append(
                            ft.Button("Pausieren", icon=ft.Icons.PAUSE,
                                      on_click=lambda _, item=task: pause_timer(item))
                        )
                        actions.append(ft.Button("Stoppen", icon=ft.Icons.STOP,
                                                 on_click=lambda _, item=task: stop_timer(item)))
                elif task.completion_type == CompletionType.COUNTER and not task.completed:
                    actions.append(ft.Text(f"{task.counter_value}/{task.counter_max}"))
                    actions.append(
                        ft.IconButton(
                            icon=ft.Icons.ADD,
                            tooltip="Zähler erhöhen",
                            disabled=task.counter_value >= task.counter_max,
                            on_click=lambda _, item=task: increment_counter(item),
                        )
                    )
            edit_button = ft.IconButton(
                icon=ft.Icons.EDIT_OUTLINED,
                tooltip="Task bearbeiten",
                on_click=lambda _, item=task: open_edit_task_dialog(item),
            )
            delete_button = ft.IconButton(
                icon=ft.Icons.DELETE_OUTLINE,
                tooltip="Task entfernen",
                on_click=lambda _, item=task: remove_task(item),
            )
            actions.extend([edit_button, delete_button])
            detail_parts = []
            if task.description:
                detail_parts.append(ft.Text(task.description, size=13, color="#626778"))
            interval_label = "Woche(n)" if task.frequency == TaskFrequency.WEEKLY else "Tag(e)"
            detail_parts.append(
                ft.Text(f"{task.frequency.value} · alle {task.interval} {interval_label} · {task.completion_type.value}",
                        size=12, color="#777B8A")
            )
            detail_parts.append(ft.Text(f"{xp_for_task(task)} XP", size=13, weight=ft.FontWeight.BOLD, color="#6C63FF"))
            target_list = completed_task_list if task.completed else open_task_list
            target_list.controls.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(controls=actions, alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                            *detail_parts,
                        ],
                        spacing=4,
                    ),
                    padding=10,
                    bgcolor="#EAF7F0" if task.completed else "#F7F8FC",
                    border_radius=12,
                    border=ft.Border.all(1, "#B8E3C9" if task.completed else "#E7E9F0"),
                )
            )
        open_task_list.update()
        completed_task_list.update()

    def reset_form() -> None:
        nonlocal selected_frequency, selected_completion_type
        title_input.value = ""
        description_input.value = ""
        selected_frequency = TaskFrequency.DAILY
        render_frequency_buttons()
        interval_selector.set_value(2)
        selected_completion_type = CompletionType.CHECKBOX
        render_completion_buttons()
        counter_selector.set_value(3)
        timer_duration_selector.set_value(5)
        update_setting_visibility()

    def open_add_task_dialog() -> None:
        nonlocal editing_task
        editing_task = None
        reset_form()
        task_dialog.title = "Neuen Task erstellen"
        save_button.text = "Hinzufügen"
        page.show_dialog(task_dialog)

    def open_edit_task_dialog(task: Task) -> None:
        nonlocal editing_task, selected_frequency, selected_completion_type
        editing_task = task
        title_input.value = task.title
        description_input.value = task.description
        selected_frequency = task.frequency
        render_frequency_buttons()
        interval_selector.set_value(task.interval)
        selected_completion_type = task.completion_type
        render_completion_buttons()
        counter_selector.set_value(task.counter_max)
        timer_duration_selector.set_value(max(1, task.timer_duration_seconds // 60))
        update_setting_visibility()
        task_dialog.title = "Task bearbeiten"
        save_button.text = "Speichern"
        page.show_dialog(task_dialog)

    def save_task() -> None:
        title = (title_input.value or "").strip()
        if not title:
            title_input.error_text = "Bitte gib einen Titel ein."
            title_input.update()
            return
        interval = interval_selector.value if selected_frequency == TaskFrequency.CUSTOM else 1
        timer_duration_minutes = timer_duration_selector.value
        frequency = selected_frequency
        completion_type = selected_completion_type
        if editing_task is None:
            tasks.append(Task(title=title))
            task = tasks[-1]
        else:
            task = editing_task
        task.title = title
        task.description = (description_input.value or "").strip()
        task.frequency = frequency
        task.interval = interval
        task.completion_type = completion_type
        task.counter_max = counter_selector.value
        task.counter_value = min(task.counter_value, task.counter_max)
        task.timer_duration_seconds = timer_duration_minutes * 60
        task.timer_started_at = None
        task.timer_remaining_seconds = task.timer_duration_seconds
        if completion_type != CompletionType.TIMER:
            task.timer_remaining_seconds = 0
        task.completed = task.counter_value >= task.counter_max if completion_type == CompletionType.COUNTER else task.completed
        title_input.error_text = None
        page.pop_dialog()
        render_tasks()

    def remove_task(task: Task) -> None:
        if task in tasks:
            tasks.remove(task)
            render_tasks()

    def set_task_completed(task: Task, completed: bool) -> None:
        task.completed = completed
        if completed:
            on_task_completed(task)
        render_tasks()

    def start_timer(task: Task) -> None:
        if task.timer_remaining_seconds <= 0:
            task.timer_remaining_seconds = task.timer_duration_seconds
        task.timer_started_at = time.monotonic()
        render_tasks()
        page.run_task(refresh_timer, task, task.timer_started_at)

    async def refresh_timer(task: Task, started_at: float) -> None:
        while task.timer_started_at == started_at and not task.completed:
            await asyncio.sleep(1)
            if task.timer_started_at == started_at and not task.completed:
                if timer_remaining(task) <= 0:
                    task.timer_remaining_seconds = 0
                    task.timer_started_at = None
                render_tasks()

    def pause_timer(task: Task) -> None:
        if task.timer_started_at is not None:
            task.timer_remaining_seconds = timer_remaining(task)
            task.timer_started_at = None
            render_tasks()

    def stop_timer(task: Task) -> None:
        task.timer_started_at = None
        task.timer_remaining_seconds = task.timer_duration_seconds
        render_tasks()

    def confirm_timer_completion(task: Task) -> None:
        if task.timer_started_at is None and timer_remaining(task) == 0:
            set_task_completed(task, True)

    def increment_counter(task: Task) -> None:
        if task.counter_value < task.counter_max:
            task.counter_value += 1
            if task.counter_value == task.counter_max:
                task.completed = True
                on_task_completed(task)
            render_tasks()

    save_button = ft.Button("Hinzufügen", on_click=lambda _: save_task())
    task_dialog = ft.AlertDialog(
        modal=False,
        title="Neuen Task erstellen",
        content=ft.Column(
            controls=[
                title_input,
                description_input,
                ft.Divider(),
                ft.Text("Settings", weight=ft.FontWeight.BOLD),
                ft.Row(controls=[settings_xp], alignment=ft.MainAxisAlignment.CENTER),
                frequency_row,
                interval_label,
                interval_selector.control,
                completion_row,
                counter_max_row,
                timer_duration_label,
                timer_duration_selector.control,
            ],
            tight=True,
            spacing=12,
            scroll=ft.ScrollMode.AUTO,
            width=400,
        ),
        actions=[ft.TextButton("Abbrechen", on_click=lambda _: page.pop_dialog()), save_button],
        actions_alignment=ft.MainAxisAlignment.END,
    )

    render_tasks()

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text("Tasks & Gewohnheiten", size=20, weight=ft.FontWeight.BOLD),
                ft.Row(
                    controls=[ft.Button("Neuer Task", icon=ft.Icons.ADD, icon_color="#6C63FF",
                                        on_click=lambda _: open_add_task_dialog())],
                    alignment=ft.MainAxisAlignment.START,
                ),
                ft.Row(
                    controls=[
                        ft.OutlinedButton("JSON importieren", icon=ft.Icons.UPLOAD_FILE, on_click=lambda _: import_tasks()),
                        ft.OutlinedButton("JSON exportieren", icon=ft.Icons.DOWNLOAD, on_click=lambda _: export_tasks()),
                    ],
                    spacing=8,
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
