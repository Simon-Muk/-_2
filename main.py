import flet as ft
import sqlite3
from datetime import datetime


conn: sqlite3.Connection = sqlite3.connect("tasks.db", check_same_thread=False)
cursor: sqlite3.Cursor = conn.cursor()


def create_table() -> None:
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tasks(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        created_at TEXT,
        due_date TEXT,
        is_completed INTEGER
    )
    """)
    conn.commit()


def add_task(title: str, due_date: str) -> None:
    created_at: str = datetime.now().strftime("%Y:%m:%d %H:%M:%S")

    cursor.execute(
        """
        INSERT INTO tasks(title, created_at, due_date, is_completed)
        VALUES (?, ?, ?, ?)
        """,
        (title, created_at, due_date, 0)
    )

    conn.commit()


def get_tasks(filter_mode: str = "all") -> list:

    if filter_mode == "completed":
        cursor.execute("SELECT * FROM tasks WHERE is_completed = 1")

    elif filter_mode == "active":
        cursor.execute("SELECT * FROM tasks WHERE is_completed = 0")

    else:
        cursor.execute("SELECT * FROM tasks")

    return cursor.fetchall()


def update_task(task_id: int, value: bool) -> None:
    cursor.execute(
        "UPDATE tasks SET is_completed=? WHERE id=?",
        (1 if value else 0, task_id)
    )

    conn.commit()


def delete_task(task_id: int) -> None:
    cursor.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    conn.commit()


def main(page: ft.Page):

    create_table()

    page.title = "TODO APP"

    title_input: ft.TextField = ft.TextField(label="Название задачи")

    due_date_input: ft.TextField = ft.TextField(
        label="Дата выполнения (YYYY-MM-DD)"
    )

    tasks_column: ft.Column = ft.Column()

    filter_mode: str = "all"


    def refresh_tasks():

        tasks_column.controls.clear()

        tasks = get_tasks(filter_mode)

        for task in tasks:

            task_id = task[0]
            title = task[1]
            created_at = task[2]
            due_date = task[3]
            is_completed = task[4]


            checkbox = ft.Checkbox(
                label=f"{title} | создано: {created_at} | выполнить до: {due_date}",
                value=bool(is_completed),

                on_change=lambda e, id=task_id:
                update_task(id, e.control.value)
            )


            delete_btn = ft.IconButton(
                icon=ft.icons.DELETE,

                on_click=lambda e, id=task_id:
                (delete_task(id), refresh_tasks())
            )


            tasks_column.controls.append(

                ft.Row([checkbox, delete_btn])

            )

        page.update()


    def save_task(e):

        if title_input.value != "":

            add_task(title_input.value, due_date_input.value)

            title_input.value = ""
            due_date_input.value = ""

            refresh_tasks()


    def show_all(e):

        nonlocal filter_mode

        filter_mode = "all"

        refresh_tasks()


    def show_active(e):

        nonlocal filter_mode

        filter_mode = "active"

        refresh_tasks()


    def show_completed(e):

        nonlocal filter_mode

        filter_mode = "completed"

        refresh_tasks()


    page.add(

        title_input,

        due_date_input,

        ft.ElevatedButton("Сохранить", on_click=save_task),

        ft.Row([

            ft.ElevatedButton("Все", on_click=show_all),

            ft.ElevatedButton("Активные", on_click=show_active),

            ft.ElevatedButton("Выполненные", on_click=show_completed),

        ]),

        tasks_column

    )


    refresh_tasks()


ft.app(target=main)
