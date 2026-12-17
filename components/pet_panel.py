import flet as ft


def build_pet_panel() -> ft.Control:

    pet = ft.Container(
    content=ft.Row(
        alignment=ft.MainAxisAlignment.CENTER,
        controls=[
            ft.Stack(
                width=216,
                height=160,
                controls=[
                    # Bett
                    ft.Image(
                        src="items/bed.png",
                        width=126,
                        height=100,
                        left=8,
                        bottom=8,
                        filter_quality=ft.FilterQuality.NONE
                    ),

                    # Haustier
                    ft.Image(
                        src="pets/cat_sleep.gif",
                        width=104,
                        height=104,
                        left=20,
                        bottom=33,
                        filter_quality=ft.FilterQuality.NONE
                    ),

                    # Futternapf
                    ft.Image(
                        src="items/bowl.png",
                        width=48,
                        height=48,
                        right=4,
                        bottom=15,
                        filter_quality=ft.FilterQuality.NONE
                    )
                ]
            )
        ]
    ),
    bgcolor="#F3E8DA",
    border_radius=12,
    padding=8
)

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(
                    "Mein Pet",
                    size=20,
                    weight=ft.FontWeight.BOLD
                ),

                pet,

                ft.Text("Level 1"),
                ft.Text("0 / 100 XP"),

                ft.ProgressBar(
                    value=0,
                    color="#91B89A",
                    bgcolor="#E5E7EB"
                )
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8
        ),
        padding=20,
        bgcolor="#FFFFFF",
        border_radius=16
    )