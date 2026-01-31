import flet as ft
from ui.layout import construir_layout
from modules.data_manager import inicializar_archivos

def main(page: ft.Page):
    page.title = "Ecofinanzas"
    page.window_width = 1000
    page.window_height = 700
    page.window_resizable = False
    page.theme_mode = ft.ThemeMode.LIGHT

    # Inicializar archivos de datos si es necesario
    inicializar_archivos()

    # Construir la interfaz principal
    construir_layout(page)

if __name__ == "__main__":
    ft.run(main)    
