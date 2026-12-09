"""UI for adding, completing, and removing tasks."""

import flet as ft

from logic.tasks import Task, on_task_completed


def build_task_panel(page: ft.Page) -> ft.Control:
    """Build the task panel and its local task list."""
    tasks: list[Task] = []

    task_input = ft.TextField(
        label="Titel",
        hint_text="Was möchtest du erledigen?",
        autofocus=True,
        width=400,
    )
    open_task_list = ft.Column(spacing=8)
    completed_task_list = ft.Column(spacing=8)

    def render_tasks() -> None:
        open_task_list.controls.clear()
        completed_task_list.controls.clear()

        for task in tasks:
            target_list = completed_task_list if task.completed else open_task_list
            target_list.controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Checkbox(
                                label=task.title,
                                value=task.completed,
                                expand=True,
                                on_change=lambda event, item=task: set_task_completed(
                                    item, event.control.value
                                ),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE_OUTLINE,
                                tooltip="Task entfernen",
                                on_click=lambda _, item=task: remove_task(item),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    padding=8,
                    bgcolor="#EAF7F0" if task.completed else "#F7F8FC",
                    border_radius=12,
                    border=ft.Border.all(
                        1, "#B8E3C9" if task.completed else "#E7E9F0"
                    ),
                )
            )

        open_task_list.update()
        completed_task_list.update()

    def add_task() -> None:
        title = (task_input.value or "").strip()
        if not title:
            return

        tasks.append(Task(title=title))
        task_input.value = ""
        render_tasks()
        page.pop_dialog()

    def open_add_task_dialog() -> None:
        task_input.value = ""
        page.show_dialog(add_task_dialog)

    def remove_task(task: Task) -> None:
        if task in tasks:
            tasks.remove(task)
            render_tasks()

    def set_task_completed(task: Task, completed: bool) -> None:
        task.completed = completed
        if completed:
            on_task_completed(task)
        render_tasks()

    add_task_dialog = ft.AlertDialog(
        modal=False,
        title="Neuen Task erstellen",
        content=ft.Column(
            controls=[
                task_input,
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                "Weitere Einstellungen",
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Text("Platzhalter für künftige Task-Einstellungen"),
                        ],
                        spacing=8,
                    ),
                    padding=12,
                    bgcolor="#F7F8FC",
                    border_radius=10,
                    width=400,
                ),
            ],
            tight=True,
            spacing=16,
        ),
        actions=[
            ft.Button("Hinzufügen", on_click=lambda _: add_task()),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text("Tasks & Gewohnheiten", size=20, weight=ft.FontWeight.BOLD),
                ft.Row(
                    controls=[
                        ft.Button(
                            "Neuer Tasks",
                            icon=ft.Icons.ADD,
                            icon_color="#6C63FF",
                            on_click=lambda _: open_add_task_dialog(),
                        ),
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
