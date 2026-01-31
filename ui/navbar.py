import flet as ft
from ui.views.vista_inicio import vista_inicio
from ui.views.vista_gastos import vista_gastos
from ui.views.vista_presupuesto import vista_presupuesto
from ui.views.vista_reportes import vista_reportes
from ui.views.vista_analisis import vista_analisis

def crear_navbar(cambiar_vista):
    return ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        destinations=[
            ft.NavigationRailDestination(icon=ft.icons.Icons.HOME, label="Inicio"),
            ft.NavigationRailDestination(icon=ft.icons.Icons.RECEIPT, label="Gastos"),
            ft.NavigationRailDestination(icon=ft.icons.Icons.ACCOUNT_BALANCE, label="Presupuesto"),
            ft.NavigationRailDestination(icon=ft.icons.Icons.INSERT_CHART, label="Reportes"),
            ft.NavigationRailDestination(icon=ft.icons.Icons.TRENDING_UP, label="Análisis"),
        ],
        on_change=lambda e: cambiar_vista(
            [
                vista_inicio(),
                vista_gastos(page=e.page),
                vista_presupuesto(page=e.page),
                vista_reportes(page=e.page),
                vista_analisis()
            ][e.control.selected_index]
        )
    )
