"""App setup, onboarding, dashboard and persistent single-user save state."""
from pathlib import Path
from inspect import getsourcefile, signature
import flet as ft
from components.dashboard import build_dashboard
from components.start_page import build_start_page
from logic.catalog import GAME_TITLE, GAME_SUBTITLE
from logic.storage import SaveStore, SaveDataError, PetProfile, pause_all_timers

APP_VERSION = "1.3"


def create_app(page: ft.Page) -> None:
    page.title = f"{GAME_TITLE} – {GAME_SUBTITLE} ({APP_VERSION})"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#F5F0E7"
    page.padding = 12
    page.scroll = ft.ScrollMode.AUTO
    page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH

    store = SaveStore()
    print(f"MOMO {APP_VERSION} | App: {Path(__file__).resolve()}", flush=True)
    print(f"MOMO {APP_VERSION} | Dashboard: {getsourcefile(build_dashboard)}", flush=True)
    print(f"MOMO {APP_VERSION} | Dashboard-Funktion: {signature(build_dashboard)}", flush=True)

    try:
        state = store.load()
    except SaveDataError as exc:
        # Never overwrite an unreadable existing save automatically.
        print(f"MOMO Speicherfehler: {exc}", flush=True)
        page.add(
            ft.Text("Spielstand konnte nicht geladen werden", size=22,
                    weight=ft.FontWeight.BOLD, color="#A4474B"),
            ft.Text("Bitte sichere die JSON-Datei und prüfe sie. Es wurde nichts überschrieben."),
        )
        return

    error_message = ft.Text("", size=13, color="#A4474B", visible=False)
    root = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    def write_state() -> bool:
        try:
            store.save(state)
        except (OSError, ValueError, TypeError) as exc:
            print(f"MOMO Speicherfehler: {exc}", flush=True)
            error_message.value = "Speichern fehlgeschlagen. Bitte versuche es erneut."
            error_message.visible = True
            return False
        error_message.value = ""
        error_message.visible = False
        return True
    def save() -> bool:
        success = write_state()
        page.update()
        return success

    def show(control):
        # No save file path or success status on either screen.
        # Only an actual error becomes visible.
        root.controls = [control, error_message]
        page.update()

    def start(profile: PetProfile) -> bool:
        previous_profile = state.profile
        state.profile = profile
        if not write_state():
            state.profile = previous_profile
            page.update()
            return False
        show(build_dashboard(page, state, save, show_home, write_state))
        return True

    def show_home() -> None:
        pause_all_timers(state.tasks)
        write_state()
        show(build_start_page(page, state.profile, start))

    def pause_on_disconnect(_):
        # Do not let a timer in an old browser tab continue writing indefinitely.
        if any(t.timer_started_at is not None for t in state.tasks):
            pause_all_timers(state.tasks)
            write_state()

    page.on_disconnect = pause_on_disconnect
    page.on_close = pause_on_disconnect

    # Create the JSON silently; respect any existing or migrated save.
    if not store.path.exists():
        write_state()

    # Start on onboarding, not the dashboard.
    root.controls = [build_start_page(page, state.profile, start), error_message]
    page.add(root)
