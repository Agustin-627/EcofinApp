import flet as ft
from modules.reportes import resumen_global
from modules.analisis_temporal import resumen_temporal_mes, detalle_gastos_dia
from config import MES_ACTUAL


def vista_analisis():
    resumen = resumen_global()

    # Controles interactivos
    mes_input = ft.TextField(label="Mes (YYYY-MM)", width=160, value=MES_ACTUAL)
    boton_analizar = ft.ElevatedButton("Analizar mes")
    mensaje = ft.Text("")

    # Área donde se muestran los resultados
    resultados = ft.Column()

    def mostrar_detalle_fecha(fecha, e):
        gastos = detalle_gastos_dia(fecha)
        if not gastos:
            msg = ft.AlertDialog(title=ft.Text("Detalle por día"), content=ft.Text("No hay gastos para esta fecha"), actions=[ft.TextButton("Cerrar", on_click=lambda ev: (setattr(dialog, 'open', False), ev.page.update()))])
            dialog = msg
        else:
            # construir lista simple
            lista = ft.Column([ft.Text(f"{g['fecha']} - {g['id']} - {g['categoria']} - {g['tipo']} - ${g['monto']}") for g in gastos])
            dialog = ft.AlertDialog(title=ft.Text(f"Gastos en {fecha}"), content=lista, actions=[ft.TextButton("Cerrar", on_click=lambda ev: (setattr(dialog, 'open', False), ev.page.update()))])

        # mostrar dialog
        try:
            setattr(dialog, 'open', True)
            e.page.dialog = dialog
            e.page.update()
        except Exception:
            pass

    def cargar_analisis(e):
        nonlocal resultados, mensaje
        mes = (mes_input.value or "").strip()
        # normalizar breve: YYYY-M -> YYYY-MM
        if mes and "-" in mes:
            parts = mes.split("-")
            if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                mes = f"{parts[0]}-{parts[1].zfill(2)}"

        try:
            resumen_mes = resumen_temporal_mes(mes)
        except Exception as ex:
            mensaje.value = f"Error al calcular análisis: {ex}"
            e.page.update()
            return

        resultados.controls = []

        # Encabezado
        resultados.controls.append(ft.Text(f"Resumen temporal para {mes}", size=20, weight="bold"))

        # Estadísticas principales
        resultados.controls.append(ft.Text(f"Promedio diario: ${resumen_mes['promedio_diario']}") )
        resultados.controls.append(ft.Text(f"Promedio semanal: ${resumen_mes['promedio_semanal']}"))
        resultados.controls.append(ft.Text(f"Tendencia de gasto: {resumen_mes['tendencia_gasto']}"))

        resultados.controls.append(ft.Divider())

        # Totales por día (lista clicable)
        resultados.controls.append(ft.Text("Total por día:", weight="bold"))
        for fecha, monto in resumen_mes['total_por_dia'].items():
            btn = ft.TextButton(f"{fecha}: ${monto}", on_click=lambda ev, f=fecha: mostrar_detalle_fecha(f, ev))
            resultados.controls.append(btn)

        resultados.controls.append(ft.Divider())

        # Totales por semana
        resultados.controls.append(ft.Text("Total por semana:", weight="bold"))
        for semana, monto in resumen_mes['total_por_semana'].items():
            resultados.controls.append(ft.Text(f"{semana}: ${monto}"))

        # Forzar actualización
        mensaje.value = ""
        e.page.update()

    boton_analizar.on_click = cargar_analisis

    # Vista global existente + sección interactiva
    if not resumen:
        resumen_container = ft.Text("No hay datos para análisis")
    else:
        resumen_container = ft.Column([
            ft.Text("Análisis Global", size=22, weight="bold"),
            ft.Text(f"Meses analizados: {resumen['cantidad_meses']}"),
            ft.Text(f"Gasto total global: ${resumen['total_gastado_global']}"),
            ft.Text(f"Promedio mensual: ${resumen['promedio_mensual']}")
        ])

    return ft.Container(
        content=ft.Column([
            resumen_container,
            ft.Divider(),
            ft.Text("Análisis temporal por mes", size=18, weight="bold"),
            ft.Row([mes_input, boton_analizar, mensaje]),
            ft.Divider(),
            resultados
        ], scroll="auto"),
        expand=True,
        padding=20
    )
