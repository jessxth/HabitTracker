
import flet as ft


def main(page: ft.Page):
    page.title = "Taskagotchi"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#F3F4F8"
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO

    coins = 0
    xp = 0
    happiness = 70
    level = 1

    tasks = [
        {"name": "Make your bed", "done": False},
        {"name": "Drink water", "done": False},
        {"name": "Study Python", "done": False},
        {"name": "Exercise", "done": False},
    ]

    pet = ft.Text("🐣", size=90)
    pet_name = ft.Text("Pip", size=28, weight="bold",
                       color="#FFFFFF")
    pet_message = ft.Text("Let's have a productive day!",
                          color="#FFFFFF")

    coin_text = ft.Text("🪙 0", color="#FFFFFF",
                        size=18, weight="bold")
    level_text = ft.Text("Level 1", color="#FFD166",
                         size=20, weight="bold")

    xp_text = ft.Text("0 / 100 XP", color="#FFFFFF")
    xp_bar = ft.ProgressBar(
        value=0, color="#FFD166", bgcolor="#46516A"
    )

    happy_text = ft.Text("Happiness: 70%", color="#FFFFFF")
    happy_bar = ft.ProgressBar(
        value=0.7, color="#FF79A8", bgcolor="#46516A"
    )

    task_list = ft.Column(spacing=10)
    task_input = ft.TextField(
        hint_text="Add a new task...",
        expand=True,
        border_radius=12,
        bgcolor="#FFFFFF",
    )

    def refresh():
        nonlocal level

        level = xp // 100 + 1
        current_xp = xp % 100

        coin_text.value = f"🪙 {coins}"
        level_text.value = f"Level {level}"
        xp_text.value = f"{current_xp} / 100 XP"
        xp_bar.value = current_xp / 100

        happy_text.value = f"Happiness: {happiness}%"
        happy_bar.value = happiness / 100

        if happiness >= 80:
            pet.value = "🥰"
            pet_message.value = "I'm so happy! Keep going!"
        elif happiness >= 40:
            pet.value = "🐣"
            pet_message.value = "You're doing great!"
        else:
            pet.value = "🥺"
            pet_message.value = "I miss your attention!"

        page.update()

    def complete_task(task):
        nonlocal coins, xp, happiness

        if task["done"]:
            return

        task["done"] = True
        coins += 10
        xp += 20
        happiness = min(100, happiness + 10)

        refresh()
        render_tasks()

    def render_tasks():
        task_list.controls.clear()

        for task in tasks:
            name = task["name"]

            task_list.controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Checkbox(
                                label=name,
                                value=task["done"],
                                on_change=lambda e, t=task:
                                    complete_task(t),
                                expand=True,
                            ),
                            ft.Text(
                                "+20 XP",
                                color="#20A477",
                                weight="bold",
                            ),
                            ft.Text("🪙10"),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    padding=10,
                    bgcolor="#FFFFFF",
                    border_radius=12,
                )
            )

        page.update()

    def add_task(e):
        name = task_input.value.strip()

        if not name:
            return

        tasks.append({"name": name, "done": False})
        task_input.value = ""
        render_tasks()

    def feed_pet(e):
        nonlocal coins, happiness

        if coins >= 20 and happiness < 100:
            coins -= 20
            happiness = min(100, happiness + 20)
            pet_message.value = "Yummy! Thanks for the snack!"
            refresh()
        elif happiness >= 100:
            pet_message.value = "I'm already super happy!"
            page.update()
        else:
            pet_message.value = "I need 20 coins for food!"
            page.update()

    header = ft.Text(
        "🐾 TASKAGOTCHI",
        size=26,
        weight="bold",
        color="#353B59",
    )

    pet_card = ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [level_text, coin_text],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                pet,
                pet_name,
                pet_message,
                ft.Divider(color="#59647A"),
                xp_text,
                xp_bar,
                happy_text,
                happy_bar,
                ft.Button(
                    "🍎 Feed your pet (20 coins)",
                    on_click=feed_pet,
                    bgcolor="#FFCF70",
                    color="#353B59",
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=12,
        ),
        bgcolor="#353F59",
        padding=22,
        border_radius=24,
    )

    add_section = ft.Row(
        [
            task_input,
            ft.IconButton(
                icon=ft.Icons.ADD_CIRCLE,
                icon_color="#6C63FF",
                icon_size=35,
                on_click=add_task,
            ),
        ]
    )

    page.add(
        header,
        pet_card,
        ft.Text("📋 My Daily Tasks",
                size=22, weight="bold", color="#353B59"),
        add_section,
        task_list,
    )

    render_tasks()
    refresh()


ft.run(main)
