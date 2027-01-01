"""Task creation and editing modal, including its form state."""

from collections.abc import Callable

import flet as ft

from components.counter_selector import CounterSelector
from components.menu_button import menu_button
from components.modal import modal
from logic.progression import XP_PER_TASK
from logic.tasks import CompletionType, Task, TaskFrequency


class TaskEditModal:
    """Own the task form, modal, and create/edit interaction."""

    def __init__(
        self,
        page: ft.Page,
        on_save: Callable[[Task | None, dict[str, object]], None],
    ) -> None:
        self.page = page
        self.on_save = on_save
        self.editing_task: Task | None = None
        self.selected_frequency = TaskFrequency.DAILY
        self.selected_completion_type = CompletionType.CHECKBOX

        self.title_input = ft.TextField(
            label="Titel",
            hint_text="Was möchtest du erledigen?",
            autofocus=True,
            expand=True,
        )
        self.description_input = ft.TextField(
            label="Beschreibung",
            multiline=True,
            min_lines=2,
            max_lines=4,
            expand=True,
        )
        self.frequency_row = ft.Row(spacing=8)
        self.interval_selector = CounterSelector(page, value=2)
        self.interval_label = ft.Text("Intervall (Tage)", visible=False)
        self.completion_row = ft.Row(spacing=8)
        self.counter_selector = CounterSelector(page, value=3)
        self.timer_duration_selector = CounterSelector(page, value=5)
        self.timer_duration_label = ft.Text("Ziel-Dauer (Minuten)", visible=False)
        self.save_button = menu_button("Hinzufügen", on_click=lambda _: self.save())

        self._render_frequency_buttons()
        self._render_completion_buttons()
        self._update_setting_visibility()
        self.dialog = modal(
            title="Neuen Task erstellen",
            content=ft.Column(
                controls=[
                    self.title_input,
                    self.description_input,
                    ft.Divider(),
                    ft.Text("Settings", weight=ft.FontWeight.BOLD),
                    ft.Text(
                        f"{XP_PER_TASK} XP",
                        size=18,
                        weight=ft.FontWeight.BOLD,
                        color="#6C63FF",
                    ),
                    self.frequency_row,
                    self.interval_label,
                    self.interval_selector.control,
                    self.completion_row,
                    self.counter_selector.control,
                    self.timer_duration_label,
                    self.timer_duration_selector.control,
                ],
                tight=True,
                spacing=12,
                scroll=ft.ScrollMode.AUTO,
                width=400,
            ),
            actions=[
                menu_button("Abbrechen", on_click=lambda _: self.page.pop_dialog()),
                self.save_button,
            ],
        )

    def _render_frequency_buttons(self) -> None:
        self.frequency_row.controls = [
            menu_button(
                frequency.value,
                on_click=lambda _, value=frequency: self._select_frequency(value),
                bgcolor="#6C63FF" if frequency == self.selected_frequency else "#F1F2F7",
                color="#FFFFFF" if frequency == self.selected_frequency else "#343746",
                expand=True,
            )
            for frequency in TaskFrequency
        ]

    def _render_completion_buttons(self) -> None:
        self.completion_row.controls = [
            menu_button(
                completion_type.value,
                on_click=lambda _, value=completion_type: self._select_completion_type(value),
                bgcolor="#6C63FF" if completion_type == self.selected_completion_type else "#F1F2F7",
                color="#FFFFFF" if completion_type == self.selected_completion_type else "#343746",
                expand=True,
            )
            for completion_type in CompletionType
        ]

    def _select_frequency(self, frequency: TaskFrequency) -> None:
        self.selected_frequency = frequency
        self._render_frequency_buttons()
        self._update_setting_visibility(refresh=True)

    def _select_completion_type(self, completion_type: CompletionType) -> None:
        self.selected_completion_type = completion_type
        self._render_completion_buttons()
        self._update_setting_visibility(refresh=True)

    def _update_setting_visibility(self, refresh: bool = False) -> None:
        self.counter_selector.control.visible = self.selected_completion_type == CompletionType.COUNTER
        self.timer_duration_selector.control.visible = self.selected_completion_type == CompletionType.TIMER
        self.timer_duration_label.visible = self.selected_completion_type == CompletionType.TIMER
        self.interval_selector.control.visible = self.selected_frequency == TaskFrequency.CUSTOM
        self.interval_label.visible = self.selected_frequency == TaskFrequency.CUSTOM
        if refresh:
            self.page.update()

    def open_add(self) -> None:
        self.editing_task = None
        self.title_input.value = ""
        self.description_input.value = ""
        self.selected_frequency = TaskFrequency.DAILY
        self.selected_completion_type = CompletionType.CHECKBOX
        self.interval_selector.set_value(2)
        self.counter_selector.set_value(3)
        self.timer_duration_selector.set_value(5)
        self.title_input.error_text = None
        self._render_frequency_buttons()
        self._render_completion_buttons()
        self._update_setting_visibility()
        self.dialog.title = "Neuen Task erstellen"
        self.save_button.content = "Hinzufügen"
        self.page.show_dialog(self.dialog)

    def open_edit(self, task: Task) -> None:
        self.editing_task = task
        self.title_input.value = task.title
        self.description_input.value = task.description
        self.selected_frequency = task.frequency
        self.selected_completion_type = task.completion_type
        self.interval_selector.set_value(task.interval)
        self.counter_selector.set_value(task.counter_max)
        self.timer_duration_selector.set_value(max(1, task.timer_duration_seconds // 60))
        self.title_input.error_text = None
        self._render_frequency_buttons()
        self._render_completion_buttons()
        self._update_setting_visibility()
        self.dialog.title = "Task bearbeiten"
        self.save_button.content = "Speichern"
        self.page.show_dialog(self.dialog)

    def save(self) -> None:
        title = (self.title_input.value or "").strip()
        if not title:
            self.title_input.error_text = "Bitte gib einen Titel ein."
            self.title_input.update()
            return

        values: dict[str, object] = {
            "title": title,
            "description": (self.description_input.value or "").strip(),
            "frequency": self.selected_frequency,
            "interval": (
                self.interval_selector.value
                if self.selected_frequency == TaskFrequency.CUSTOM
                else 1
            ),
            "completion_type": self.selected_completion_type,
            "counter_max": self.counter_selector.value,
            "timer_duration_seconds": self.timer_duration_selector.value * 60,
        }
        self.title_input.error_text = None
        self.on_save(self.editing_task, values)
        self.page.pop_dialog()
