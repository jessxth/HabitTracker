import flet as ft

from components.pet_panel import build_pet_panel
from components.task_panel import build_task_panel
from logic.catalog import GAME_TITLE


def build_dashboard(page, state, save, show_home, save_state=None):
    progress = state.progress
    active = True

    pet_panel, update_pet = build_pet_panel(
        page,
        progress,
        state.profile,
        is_active=lambda: active
    )

    def on_completion_changed(task, completed):
        previous_level = progress.level

        xp_change = progress.apply_task_completion(
            task.task_id,
            completed
        )

        if xp_change != 0:
            save()

            update_pet(
                xp_change,
                progress.level > previous_level
            )

    def back(e):
        nonlocal active
        active = False
        show_home()

    return ft.Column(
        controls=[
            ft.Row(
                controls=[
                    ft.Text(
                        GAME_TITLE,
                        weight=ft.FontWeight.BOLD,
                        size=24
                    ),
                    ft.TextButton(
                        "Avatar & Zimmer ändern",
                        on_click=back
                    )
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                wrap=True
            ),

            pet_panel,

            build_task_panel(
                page,
                on_completion_changed,
                tasks=state.tasks,
                on_state_changed=save,
                on_timer_state_changed=save_state or save,
            )
        ],
        spacing=16,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH
    )
