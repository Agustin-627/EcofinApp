import flet as ft
from ui.navbar import crear_navbar
from ui.views.vista_inicio import vista_inicio

def construir_layout(page: ft.Page):
    contenido = ft.Container(expand=True)

    def cambiar_vista(vista):
        contenido.content = vista
        page.update()

    navbar = crear_navbar(cambiar_vista)

    contenido.content = vista_inicio()

    page.add(
        ft.Row([
            navbar,
            contenido
        ], expand=True)
    )
