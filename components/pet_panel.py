"""Responsive pet room: mobile, wide and ultrawide original backgrounds."""

import asyncio
from collections.abc import Callable

import flet as ft

from logic.progression import PetProgress, XP_PER_LEVEL, COINS_PER_TASK


from logic.catalog import pet_asset, pet_geometry, choose_background
from logic.storage import PetProfile
from components.pet_sprite import set_pet_sprite

ROOM_HEIGHT = 192
PADDING = 20
PET_INDEX = 3
HAPPY_SECONDS = 2.5
MAX_ROOM_HEIGHT = 480


def build_pet_panel(
    page: ft.Page,
    progress: PetProgress,
    profile: PetProfile,
    is_active: Callable[[], bool] = lambda: True,
) -> tuple[ft.Control, Callable[[int, bool], None]]:

    def selected_pet_asset(state: str) -> str:
        return pet_asset(profile.pet_id, state)

    furniture = [
        ("items/round_rug_rose.png", 86, 145, 82, 38),
        ("items/planter_sage.png", 20, 118, 32, 48),
        ("items/pet_bed_rose.png", 87, 136, 76, 45),
        (selected_pet_asset("idle"), *pet_geometry(profile.pet_id)),
        ("items/bowl_food_sage.png", 178, 154, 32, 24),
    ]

    def create_sprite(src, x, y, width, height):
        return ft.Image(
            src=src,
            left=x,
            top=y,
            width=width,
            height=height,
            fit=ft.BoxFit.CONTAIN,
            filter_quality=ft.FilterQuality.NONE,
        )

    background = create_sprite(
        f"backgrounds/{profile.room}", 0, 0, 256, ROOM_HEIGHT
    )

    sprite_images = [
        create_sprite(*asset)
        for asset in furniture
    ]

    room = ft.Stack(
        width=256,
        height=ROOM_HEIGHT,
        controls=[background, *sprite_images],
    )

    pet_image = sprite_images[PET_INDEX]
    set_pet_sprite(pet_image, profile.pet_id)

    level_text = ft.Text(f"Level {progress.level}", weight=ft.FontWeight.BOLD)
    xp_text = ft.Text(f"{progress.xp_in_level} / {XP_PER_LEVEL} XP")
    coin_text = ft.Text(f"{progress.coins} Münzen")
    feedback = ft.Text("", color="#447D5B", weight=ft.FontWeight.BOLD, visible=False)

    xp_bar = ft.ProgressBar(
        value=progress.progress_fraction,
        width=256,
        color="#91B89A",
        bgcolor="#E5E7EB",
    )

    # Ignore older happiness timers, so rapid completions extend the reaction.
    reaction_id = 0

    async def return_to_idle(token: int) -> None:
        await asyncio.sleep(HAPPY_SECONDS)
        if token != reaction_id or not is_active():
            return

        set_pet_sprite(pet_image, profile.pet_id, "idle")
        feedback.visible = False
        page.update()

    def update_pet(xp_change: int, leveled_up: bool) -> None:
        nonlocal reaction_id
        if not is_active():
            return
        reaction_id += 1
        token = reaction_id

        level_text.value = f"Level {progress.level}"
        xp_text.value = f"{progress.xp_in_level} / {XP_PER_LEVEL} XP"
        coin_text.value = f"{progress.coins} Münzen"
        xp_bar.value = progress.progress_fraction

        if xp_change > 0:
            set_pet_sprite(pet_image, profile.pet_id, "happy")
            message = f"+{xp_change} XP · +{COINS_PER_TASK} Münzen"
            if leveled_up:
                message = f"Level Up! Level {progress.level} · {message}"
            feedback.value = message
            feedback.visible = True
            page.update()
            page.run_task(return_to_idle, token)
        else:
            # Undo is a correction, not a punishment.
            set_pet_sprite(pet_image, profile.pet_id, "idle")
            feedback.visible = False
            page.update()

    def resize_room(e):
        if not is_active():
            return
        available_width = max(1, e.width - 2 * PADDING)
        native_width, background_src = choose_background(available_width, profile.room)

        # Scale the background and every object by the same factor.
        scale = available_width / native_width
        if MAX_ROOM_HEIGHT is not None:
            scale = min(scale, MAX_ROOM_HEIGHT / ROOM_HEIGHT)

        target_width = native_width * scale
        target_height = ROOM_HEIGHT * scale

        if (
            abs(room.width - target_width) < 0.1
            and abs(room.height - target_height) < 0.1
            and background.src == background_src
        ):
            return

        room.width = target_width
        room.height = target_height
        background.src = background_src
        background.width = target_width
        background.height = target_height

        # Keep the original 256px arrangement centered in the wider room.
        x_offset = (native_width - 256) / 2

        for image, (_, x, y, width, height) in zip(sprite_images, furniture):
            image.left = (x + x_offset) * scale
            image.top = y * scale
            image.width = width * scale
            image.height = height * scale

        xp_bar.width = target_width
        e.control.update()

    panel = ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(profile.name, size=20, weight=ft.FontWeight.BOLD),
                room,
                level_text,
                xp_text,
                xp_bar,
                coin_text,
                feedback,
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
        ),
        padding=PADDING,
        bgcolor="#FFFFFF",
        border_radius=16,
        on_size_change=resize_room,
        size_change_interval=100,
    )

    return panel, update_pet
