import flet as ft
from modules.reportes import obtener_reportes, generar_reporte_mes, obtener_reporte_mes
from config import MES_ACTUAL


def vista_reportes(page: ft.Page):
    reportes = obtener_reportes()

    mes_input = ft.TextField(label="Mes (YYYY-MM)", width=160, value=MES_ACTUAL)
    mensaje = ft.Text()
    lista = ft.Column()

    def cargar_reportes():
        nonlocal reportes
        reportes = obtener_reportes()
        lista.controls.clear()

        if not reportes:
            lista.controls.append(ft.Text("No hay reportes disponibles"))
        else:
            lista.controls.append(ft.Text("Reportes Generados", size=22, weight="bold"))
            lista.controls.append(ft.Text(f"Cantidad de reportes: {len(reportes)}"))
            lista.controls.append(ft.Text(f"Meses reportados: {', '.join([r['mes'] for r in reportes])}"))

            for r in reportes:
                fila = ft.Row([
                    ft.Text(f"{r['mes']} - {r['fecha_generacion']} - Total: ${r['total_gastado']} - Día mayor: {r.get('dia_mayor_gasto','-')} - Categoría top: {r.get('categoria_top','-')}") ,
                    ft.ElevatedButton("Ver", on_click=lambda e, m=r['mes']: mostrar_reporte(e, m)),
                    ft.ElevatedButton("Regenerar", on_click=lambda e, m=r['mes']: generar_reporte(e, m))
                ], alignment="spaceBetween")
                lista.controls.append(fila)

        page.update()

    def generar_reporte(e, mes):
        try:
            generar_reporte_mes(mes)
            mensaje.color = "green"
            mensaje.value = f"Reporte generado para {mes}"
        except Exception as ex:
            mensaje.color = "red"
            mensaje.value = f"Error: {str(ex)}"
        cargar_reportes()

    def mostrar_reporte(e, mes):
        rep = obtener_reporte_mes(mes)
        if not rep:
            mensaje.color = "red"
            mensaje.value = "Reporte no encontrado"
            page.update()
            return

        contenido = ft.Column([
            ft.Text(f"Mes: {rep['mes']}"),
            ft.Text(f"Fecha: {rep['fecha_generacion']}"),
            ft.Text(f"Cantidad de gastos: {rep['cantidad_gastos']}"),
            ft.Text(f"Total gastado: ${rep['total_gastado']}"),
            ft.Text(f"Día con mayor gasto: {rep.get('dia_mayor_gasto','-')}") ,
            ft.Text(f"Categoría top: {rep.get('categoria_top','-')}") ,
            ft.Text(f"Recomendación: {rep.get('recomendacion','-')}") ,
            ft.Divider(),
            ft.Text("Ranking top:"),
            ft.Column([ft.Text(f"{i+1}. {g.get('id','-')} - ${g.get('monto','-')}") for i, g in enumerate(rep.get('ranking_top', []))])
        ])

        modal = ft.AlertDialog(title=ft.Text(f"Reporte {mes}"), content=contenido, actions=[ft.TextButton("Cerrar", on_click=lambda e: (setattr(modal, 'open', False), page.update()))])
        page.dialog = modal
        modal.open = True
        page.update()

    boton_generar = ft.ElevatedButton("Generar reporte", on_click=lambda e: generar_reporte(e, mes_input.value.strip() or MES_ACTUAL))

    cargar_reportes()

    return ft.Container(
        content=ft.Column([
            ft.Row([mes_input, boton_generar, mensaje]),
            lista
        ], scroll="auto"),
        expand=True,
        padding=20
    )
