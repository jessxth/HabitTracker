"""Top-level application setup and screen composition."""

import flet as ft

from components.dashboard import build_dashboard


def create_app(page: ft.Page) -> None:
    """Configure the page and attach the initial dashboard scaffold."""
    page.title = "Habit Tracker"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#F3F4F8"
    page.padding = 24
    page.scroll = ft.ScrollMode.AUTO
    page.add(build_dashboard(page))
