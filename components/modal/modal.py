"""Reusable modal dialog component."""

import flet as ft


def modal(title: str, content: ft.Control, actions: list[ft.Control]) -> ft.AlertDialog:
    """Create a standard modal dialog with right-aligned actions."""
    return ft.AlertDialog(
        modal=False,
        title=title,
        content=content,
        actions=actions,
        actions_alignment=ft.MainAxisAlignment.END,
    )
