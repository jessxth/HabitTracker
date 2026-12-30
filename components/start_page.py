"""First screen: choose a companion, a room and an avatar name."""

from collections.abc import Callable
import flet as ft

from logic.catalog import GAME_TITLE, GAME_SUBTITLE, PETS, ROOMS, pet_asset, pet_geometry
from logic.storage import PetProfile
from components.pet_sprite import set_pet_sprite

INK = "#54483E"
SAGE = "#608873"
PAPER = "#FFFCF6"
MUTED = "#756C62"

# Existing pet IDs and picture files stay unchanged. Only the selection is split.
SPECIES_LABELS = {
    "cat": "Katze",
    "dog": "Hund",
    "bunny": "Hase",
}

PET_COLORS = {
    "cat": {
        "ginger_cat": "Orange (Ginger)",
        "cloud_cat": "Weiß (Cloud)",
        "mocha_cat": "Braun (Mocha)",
    },
    "dog": {
        "honey_dog": "Goldbraun (Honey)",
        "cocoa_dog": "Dunkelbraun (Cocoa)",
        "patch_dog": "Gescheckt (Patch)",
    },
    "bunny": {
        "vanilla_bunny": "Creme (Vanilla)",
        "lilac_bunny": "Flieder (Lilac)",
        "cinnamon_bunny": "Zimtbraun (Cinnamon)",
    },
}

def build_start_page(
    page: ft.Page,
    profile: PetProfile,
    on_start: Callable[[PetProfile], bool],
) -> ft.Control:

    def image(src, x, y, w, h):
        return ft.Image(
            src=src, left=x, top=y, width=w, height=h,
            fit=ft.BoxFit.CONTAIN,
            filter_quality=ft.FilterQuality.NONE,
        )

    saved_species = next(key for key, colors in PET_COLORS.items()
                         if profile.pet_id in colors)
    initial_species = saved_species if profile.started else None
    initial_color = profile.pet_id if profile.started else None

    # Reuse actual game artwork at its native pixel resolution.
    background = image(f"backgrounds/{profile.room}", 0, 0, 256, 192)
    preview_pet = image(pet_asset(profile.pet_id), *pet_geometry(profile.pet_id))
    set_pet_sprite(preview_pet, profile.pet_id)
    scene = ft.Stack(
        width=256, height=192,
        controls=[
            background,
            image("items/round_rug_rose.png", 86, 145, 82, 38),
            image("items/planter_sage.png", 20, 118, 32, 48),
            image("items/pet_bed_rose.png", 87, 136, 76, 45),
            preview_pet,
            image("items/bowl_food_sage.png", 178, 154, 32, 24),
        ],
    )
    preview_title = ft.Text(
        profile.name, color=INK, size=21, weight=ft.FontWeight.BOLD
    )
    preview_subtitle = ft.Text(
        (f"{PETS[profile.pet_id].label} · {ROOMS[profile.room]}"
         if profile.started else "Wähle zuerst ein Tier."),
        color=MUTED, size=12, text_align=ft.TextAlign.CENTER,
    )
    error_text = ft.Text("", color="#A4474B", visible=False)

    name_input = ft.TextField(
        label="Name deines Avatars", value=profile.name,
        max_length=24, on_change=lambda _: refresh_preview(),
    )
    def color_options(species):
        return [
            ft.DropdownOption(key=pet_id, text=label)
            for pet_id, label in PET_COLORS.get(species, {}).items()
        ]

    species_input = ft.Dropdown(
        label="Tierart", value=initial_species,
        options=[ft.DropdownOption(key=key, text=label)
                 for key, label in SPECIES_LABELS.items()],
        on_select=lambda _: change_species(),
    )
    color_input = ft.Dropdown(
        label="Farbe", value=initial_color,
        options=color_options(initial_species),
        disabled=initial_species is None,
        on_select=lambda _: refresh_preview(),
    )
    room_input = ft.Dropdown(
        label="Zimmer", value=profile.room,
        options=[ft.DropdownOption(key=key, text=label)
                 for key, label in ROOMS.items()],
        on_select=lambda _: refresh_preview(),
    )

    def change_species():
        # A previous color must not carry over to another species.
        species = species_input.value
        color_input.options = color_options(species)
        color_input.value = None
        color_input.disabled = species not in PET_COLORS
        refresh_preview()

    def refresh_preview():
        species = species_input.value
        colors = PET_COLORS.get(species, {})
        chosen_id = color_input.value
        # Show a sample of the chosen animal even before its color is confirmed.
        pet_id = chosen_id if chosen_id in colors else next(iter(colors), profile.pet_id)
        room = room_input.value or profile.room
        preview_title.value = (name_input.value or "").strip() or "Dein Avatar"
        if species not in PET_COLORS:
            preview_subtitle.value = "Wähle zuerst ein Tier."
        elif chosen_id not in colors:
            preview_subtitle.value = f"{SPECIES_LABELS[species]} · Wähle eine Farbe."
        else:
            preview_subtitle.value = f"{SPECIES_LABELS[species]} · {colors[chosen_id]} · {ROOMS[room]}"
        background.src = f"backgrounds/{room}"
        set_pet_sprite(preview_pet, pet_id)
        x, y, width, height = pet_geometry(pet_id)
        preview_pet.left, preview_pet.top = x, y
        preview_pet.width, preview_pet.height = width, height
        name_input.error_text = None
        error_text.visible = False
        page.update()

    def start_game(_):
        species = species_input.value
        colors = PET_COLORS.get(species, {})
        if species not in PET_COLORS or color_input.value not in colors:
            error_text.value = ("Bitte wähle zuerst ein Tier." if species not in PET_COLORS
                                else "Bitte wähle eine Farbe für dein Tier.")
            error_text.visible = True
            page.update()
            return
        new_profile = PetProfile(
            name=(name_input.value or "").strip(),
            pet_id=color_input.value,
            room=room_input.value or profile.room,
            started=True,
        )
        try:
            new_profile.validate()
        except ValueError as exc:
            error_text.value = str(exc)
            error_text.visible = True
            page.update()
            return
        if not on_start(new_profile):
            error_text.value = "Speichern fehlgeschlagen. Bitte versuche es erneut."
            error_text.visible = True
            page.update()

    selection_card = ft.Container(
        col={"xs": 12, "md": 6},
        bgcolor=PAPER, padding=18, border_radius=18,
        border=ft.Border.all(1, "#E4D9C9"),
        content=ft.Column(
            controls=[
                ft.Text("Dein Begleiter", size=22, weight=ft.FontWeight.BOLD, color=INK),
                species_input,
                color_input,
                name_input,
                room_input,
                ft.Button(
                    "Weiterspielen" if profile.started else "Spiel starten",
                    bgcolor=SAGE, color="#FFFFFF",
                    on_click=start_game,
                ),
                error_text,
            ],
            spacing=12,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )
    preview_card = ft.Container(
        col={"xs": 12, "md": 6},
        padding=12, border_radius=18, bgcolor="#E9EEDD",
        content=ft.Column(
            controls=[
                ft.Text("Vorschau", color=SAGE, size=13, weight=ft.FontWeight.BOLD),
                scene,
                preview_title,
                preview_subtitle,
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
        ),
    )
    tips = ft.Container(
        bgcolor=PAPER, border_radius=18, padding=18,
        content=ft.Column(
            controls=[
                ft.Text("So funktioniert Momo", size=20, color=INK, weight=ft.FontWeight.BOLD),
                ft.Text("1. Lege tägliche, wöchentliche oder eigene Aufgaben an.", color=MUTED),
                ft.Text("2. Erledige Aufgaben: Dein Tier freut sich, und du erhältst XP und Münzen.", color=MUTED),
                ft.Text("3. Steige im Level auf. Dein Tier, Zimmer und Fortschritt bleiben beim nächsten Start erhalten.", color=MUTED),
            ],
            spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )

    return ft.Container(
        alignment=ft.Alignment.CENTER,
        content=ft.Container(
            max_width=900,
            content=ft.Column(
                controls=[
                    ft.Container(
                        padding=12,
                        content=ft.Column(
                            controls=[
                                ft.Text(GAME_TITLE, size=48, weight=ft.FontWeight.BOLD, color=INK),
                                ft.Text(GAME_SUBTITLE, size=20, weight=ft.FontWeight.W_500, color=SAGE),
                                ft.Text(
                                    "Kleine Gewohnheiten. Ein großer Freund.",
                                    color=MUTED, text_align=ft.TextAlign.CENTER,
                                ),
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=4,
                        ),
                    ),
                    ft.ResponsiveRow(
                        controls=[selection_card, preview_card],
                        spacing=12, run_spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    tips,
                ],
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                spacing=16,
            ),
        ),
    )
