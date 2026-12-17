"""Application entry point."""

import flet as ft

from app import create_app


def main(page: ft.Page) -> None:
    create_app(page)


if __name__ == "__main__":
    ft.run(main, assets_dir="assets")