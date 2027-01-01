"""Reusable plus/minus counter selector with direct value editing."""

import flet as ft


class CounterSelector:
    """A compact numeric selector that also supports direct text entry."""

    def __init__(
        self,
        page: ft.Page,
        value: int = 1,
        minimum: int = 1,
        *,
        show_fraction: bool = False,
        max_value: int | None = None,
    ):
        self.page = page
        self.minimum = minimum
        self.show_fraction = show_fraction
        self.max_value = max_value
        self.on_change = None
        self._value = max(minimum, value)
        self._editing = False
        self.value_text = ft.TextButton(
            self._display_value(),
            tooltip="Zahl eingeben",
            style=ft.ButtonStyle(
                bgcolor={
                    ft.ControlState.DEFAULT: "#E1E1E2",
                    ft.ControlState.HOVERED: "#DADBE5",
                    ft.ControlState.PRESSED: "#C9CAD8",
                },
            ),
            on_click=self._start_editing,
        )
        self.value_input = ft.TextField(
            value=str(self._value),
            width=76,
            keyboard_type=ft.KeyboardType.NUMBER,
            text_align=ft.TextAlign.CENTER,
            visible=False,
            autofocus=True,
            on_submit=self._finish_editing,
            on_blur=self._finish_editing,
        )
        self.control = ft.Row(
            controls=[
                ft.IconButton(icon=ft.Icons.REMOVE, tooltip="Um 1 verringern", on_click=lambda _: self.change(-1)),
                self.value_text,
                self.value_input,
                ft.IconButton(icon=ft.Icons.ADD, tooltip="Um 1 erhöhen", on_click=lambda _: self.change(1)),
            ],
            spacing=8,
            alignment=ft.MainAxisAlignment.CENTER,
            visible=False,
        )

    @property
    def value(self) -> int:
        return self._value

    def set_value(self, value: int) -> None:
        self._value = max(self.minimum, value)
        self.value_text.content = self._display_value()
        self.value_input.value = str(self._value)

    def _display_value(self) -> str:
        if self.show_fraction and self.max_value is not None:
            return f"{self._value}/{self.max_value}"
        return str(self._value)

    def change(self, amount: int) -> None:
        self.set_value(self._value + amount)
        if self.on_change:
            self.on_change()
        self.page.update()

    def _start_editing(self, _event) -> None:
        self._editing = True
        self.value_text.visible = False
        self.value_input.value = str(self._value)
        self.value_input.visible = True
        self.page.update()
        self.value_input.focus()
        self.value_input.update()

    def _finish_editing(self, _event) -> None:
        if not self._editing:
            return
        try:
            entered_value = int(self.value_input.value or "")
        except ValueError:
            entered_value = self._value
        self.set_value(entered_value)
        self._editing = False
        if self.on_change:
            self.on_change()
        self.value_input.visible = False
        self.value_text.visible = True
        self.page.update()
