"""Placeholder UI for task and habit management."""

import flet as ft


def build_task_panel() -> ft.Control:
    """Return a visual placeholder for the future task panel."""
    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text("Tasks & Gewohnheiten", size=20, weight=ft.FontWeight.BOLD),
                ft.Text("Hier entsteht später deine tägliche Aufgabenliste."),
            ],
            spacing=8,
        ),
        padding=20,
        bgcolor="#FFFFFF",
        border_radius=16,
    )
