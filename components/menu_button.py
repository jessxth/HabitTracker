"""Reusable buttons for actions in the app's menus."""

import flet as ft


def menu_button(
    text: str,
    on_click,
    icon: str | None = None,
    *,
    bgcolor: str = "#F1F2F7",
    color: str = "#343746",
    expand: bool = False,
) -> ft.Button:
    """Build a reusable button from its text, optional icon, and style."""
    return ft.Button(
        text,
        icon=icon,
        icon_color="#6C63FF" if icon else None,
        bgcolor=bgcolor,
        color=color,
        expand=expand,
        on_click=on_click,
    )
