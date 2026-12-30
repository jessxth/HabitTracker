from PIL import Image
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
RAW = ASSETS / "raw"
PETS = ASSETS / "pets"
ITEMS = ASSETS / "items"

PETS.mkdir(parents=True, exist_ok=True)
ITEMS.mkdir(parents=True, exist_ok=True)


def create_animation(sheet, name, size, row, count):

    frames = []

    for i in range(count):
        x = i * size
        y = row * size

        frame = sheet.crop(
            (x, y, x + size, y + size)
        )

        frames.append(frame)

    frames[0].save(
        PETS / f"{name}.gif",
        save_all=True,
        append_images=frames[1:],
        duration=200,
        loop=0,
        disposal=2
    )


# Braune Katze
cat = Image.open(RAW / "FreeCats.png").convert("RGBA")

create_animation(cat, "cat_sad", 64, 0, 4)
create_animation(cat, "cat_surprised", 64, 1, 2)
create_animation(cat, "cat_sleep", 64, 2, 4)


# Dunkle Katze
dark_cat_raw = Image.open(
    RAW / "FreeCats2.png"
).convert("RGBA")

dark_cat = Image.new("RGBA", (256, 192))
dark_cat.paste(dark_cat_raw, (0, 4))

create_animation(dark_cat, "dark_cat_sad", 64, 0, 4)
create_animation(dark_cat, "dark_cat_surprised", 64, 1, 2)
create_animation(dark_cat, "dark_cat_sleep", 64, 2, 4)


# Hase
bunny = Image.open(RAW / "FreeBunny.png").convert("RGBA")
create_animation(bunny, "bunny", 32, 0, 8)


# Hund
dog = Image.open(RAW / "GoldenRetriver.png").convert("RGBA")
create_animation(dog, "dog", 64, 0, 10)


# Möbel und Gegenstände
items = Image.open(RAW / "FreeDemo.png").convert("RGBA")

items.crop((0, 0, 113, 92)).save(ITEMS / "bed.png")
items.crop((113, 37, 158, 80)).save(ITEMS / "bowl.png")
items.crop((143, 81, 208, 139)).save(ITEMS / "house.png")