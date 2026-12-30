"""Names, sprite dimensions and room assets available on the start page."""

from dataclasses import dataclass

GAME_TITLE = "MOMO"
GAME_SUBTITLE = "Dein Habit Pet"

@dataclass(frozen=True)
class PetChoice:
    label: str
    frame_size: int

PETS = {
    "ginger_cat": PetChoice("Ginger · Katze", 64),
    "cloud_cat": PetChoice("Cloud · Katze", 64),
    "mocha_cat": PetChoice("Mocha · Katze", 64),
    "honey_dog": PetChoice("Honey · Hund", 64),
    "cocoa_dog": PetChoice("Cocoa · Hund", 64),
    "patch_dog": PetChoice("Patch · Hund", 64),
    "vanilla_bunny": PetChoice("Vanilla · Hase", 32),
    "lilac_bunny": PetChoice("Lilac · Hase", 32),
    "cinnamon_bunny": PetChoice("Cinnamon · Hase", 32),
}

ROOMS = {
    "01_milk_tea.png": "Milk Tea",
    "02_strawberry_milk.png": "Strawberry Milk",
    "03_matcha_studio.png": "Matcha Studio",
    "04_blueberry.png": "Blueberry",
    "05_lavender.png": "Lavender",
    "06_peach_sunrise.png": "Peach Sunrise",
    "07_honey_oak.png": "Honey Oak",
    "08_misty_morning.png": "Misty Morning",
    "09_cocoa_cabin.png": "Cocoa Cabin",
    "10_moonlit_loft.png": "Moonlit Loft",
    "11_coastal.png": "Coastal",
    "12_terracotta.png": "Terracotta",
    "13_rose_garden.png": "Rose Garden",
    "14_mint_and_cream.png": "Mint & Cream",
    "15_japanese_tea.png": "Japanese Tea",
    "16_desert_sand.png": "Desert Sand",
    "17_old_library.png": "Old Library",
    "18_apricot_daydream.png": "Apricot Daydream",
    "19_rainy_lilac.png": "Rainy Lilac",
    "20_pistachio_attic.png": "Pistachio Attic",
    "21_winter_snow.png": "Winter Snow",
    "22_winter_candlelight.png": "Winter Candlelight",
    "23_autumn_harvest.png": "Autumn Harvest",
    "24_spring_blossom.png": "Spring Blossom",
    "25_starlight_festival.png": "Starlight Festival",
}

DEFAULT_PET = "ginger_cat"
DEFAULT_ROOM = "03_matcha_studio.png"

def pet_asset(pet_id: str, state: str = "idle") -> str:
    if pet_id not in PETS:
        raise ValueError(f"Unknown pet: {pet_id}")
    if state not in {"idle", "happy", "sleep", "eat", "walk", "sad"}:
        raise ValueError(f"Unknown animation: {state}")
    return f"pets/momo_chibi_{pet_id}_{state}.gif"

def pet_geometry(pet_id: str) -> tuple[int, int, int, int]:
    """Bottom-center the original 64px and 32px frames at the same spot."""
    size = PETS[pet_id].frame_size
    return 125 - size // 2, 177 - size, size, size

def choose_background(available_width: float, room: str) -> tuple[int, str]:
    if room not in ROOMS:
        raise ValueError(f"Unknown room: {room}")
    if available_width >= 1000:
        return 768, f"backgrounds_ultrawide/{room}"
    if available_width >= 600:
        return 512, f"backgrounds_wide/{room}"
    return 256, f"backgrounds/{room}"
