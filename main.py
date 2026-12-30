"""Start MOMO from this project, optionally in a local browser."""
from pathlib import Path
import sys
import flet as ft
from app import create_app

ROOT = Path(__file__).resolve().parent

def main(page: ft.Page) -> None:
    create_app(page)

if __name__ == "__main__":
    print(f"MOMO – Projekt: {ROOT}", flush=True)
    view = ft.AppView.WEB_BROWSER if "--web" in sys.argv else ft.AppView.FLET_APP
    ft.run(main, view=view, assets_dir=str(ROOT / "assets"), no_cdn=True)