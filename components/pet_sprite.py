"""Load pet artwork directly, with PNG fallbacks for problematic GIFs."""
from pathlib import Path
import flet as ft

from logic.catalog import pet_asset

ASSETS_DIR = Path(__file__).resolve().parents[1] / "assets"


def _source(relative_path: str) -> bytes | str:
    """Use file bytes to avoid dependence on browser asset URL resolution.

    Packaged apps may place assets in the client bundle instead. In that case
    let Flet resolve the asset path.
    """
    try:
        return (ASSETS_DIR / relative_path).read_bytes()
    except OSError:
        return relative_path


def set_pet_sprite(image: ft.Image, pet_id: str, state: str = "idle") -> None:
    """Show an idle PNG or animate a reaction, with a matching PNG fallback."""
    gif_path = pet_asset(pet_id, state)
    png_path = gif_path.removesuffix(".gif") + ".png"
    png_source = _source(png_path)
    missing = ft.Text(
        "Tierbild fehlt",
        size=10,
        color="#A4474B",
        text_align=ft.TextAlign.CENTER,
    )
    if state == "idle":
        # Static PNG is the reliable default for initial visibility.
        image.src = png_source
        image.error_content = missing
    else:
        image.src = _source(gif_path)
        image.error_content = ft.Image(
            src=png_source,
            fit=ft.BoxFit.CONTAIN,
            filter_quality=ft.FilterQuality.NONE,
            error_content=missing,
        )
