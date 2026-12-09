"""Composition of the app's main screen."""

import flet as ft

from components.pet_panel import build_pet_panel
from components.task_panel import build_task_panel


def build_dashboard(page: ft.Page) -> ft.Control:
    """Build the initial, non-functional dashboard layout."""
    return ft.Column(
        controls=[
            ft.Text("Habit Tracker", size=28, weight=ft.FontWeight.BOLD),
            build_pet_panel(),
            build_task_panel(page),
        ],
        spacing=16,
    )
