"""Responsive pet room: mobile, wide and ultrawide original backgrounds."""

import flet as ft


ROOM_HEIGHT = 192
ROOM_THEME = "03_matcha_studio.png"
PADDING = 20

# Optional height cap for very large desktop displays.
# Set to None to always use the full available width.
MAX_ROOM_HEIGHT = 480

FURNITURE = [
    ("items/round_rug_rose.png", 86, 145, 82, 38),
    ("items/planter_sage.png", 20, 118, 32, 48),
    ("items/pet_bed_rose.png", 87, 136, 76, 45),
    ("pets/cat_sleep.gif", 93, 113, 64, 64),
    ("items/bowl_food_sage.png", 178, 154, 32, 24),
]


def choose_background(available_width):
    """Pick a native canvas width based on the measured panel width."""
    if available_width >= 1000:
        return 768, f"backgrounds_ultrawide/{ROOM_THEME}"
    if available_width >= 600:
        return 512, f"backgrounds_wide/{ROOM_THEME}"
    return 256, f"backgrounds/{ROOM_THEME}"


def build_pet_panel() -> ft.Control:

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
        f"backgrounds/{ROOM_THEME}", 0, 0, 256, ROOM_HEIGHT
    )

    sprite_images = [
        create_sprite(*asset)
        for asset in FURNITURE
    ]

    room = ft.Stack(
        width=256,
        height=ROOM_HEIGHT,
        controls=[background, *sprite_images],
    )

    xp_bar = ft.ProgressBar(
        value=0,
        width=256,
        color="#91B89A",
        bgcolor="#E5E7EB",
    )

    def resize_room(e):
        available_width = max(1, e.width - 2 * PADDING)
        native_width, background_src = choose_background(available_width)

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

        for image, (_, x, y, width, height) in zip(sprite_images, FURNITURE):
            image.left = (x + x_offset) * scale
            image.top = y * scale
            image.width = width * scale
            image.height = height * scale

        xp_bar.width = target_width
        e.control.update()

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text("Mein Pet", size=20, weight=ft.FontWeight.BOLD),
                room,
                ft.Text("Level 1"),
                ft.Text("0 / 100 XP"),
                xp_bar,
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

