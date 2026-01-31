import flet as ft
from config import APP_NAME

def vista_inicio():
    return ft.Container(
        content=ft.Column([
            ft.Text(APP_NAME, size=30, weight="bold"),
            ft.Text("Bienvenido a tu gestor de finanzas personales"),
            ft.Text("Controlá gastos, presupuestos y reportes")
        ],
        alignment="center",
        horizontal_alignment="center"),
        expand=True,
        padding=40
    )
