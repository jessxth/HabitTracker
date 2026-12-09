"""Placeholder UI for the virtual pet and progress summary."""

import flet as ft


def build_pet_panel() -> ft.Control:
    """Return a visual placeholder for the future pet panel."""
    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text("Hier kommt das Tier", size=20, weight=ft.FontWeight.BOLD),
                ft.Text("Virtuelles Haustier · Level · XP · Stimmung"),
            ],
            spacing=8,
        ),
        padding=20,
        bgcolor="#FFFFFF",
        border_radius=16,
    )
