import flet as ft
from modules.presupuesto import (
    resumen_presupuesto_mes,
    generar_recomendacion_mes,
    obtener_presupuesto_mes,
    crear_o_actualizar_presupuesto,
    eliminar_presupuesto,
    comparar_presupuesto_vs_gasto,
    comparar_meses
)
from config import MES_ACTUAL


def vista_presupuesto(page: ft.Page):
    mes_input = ft.TextField(label="Mes (YYYY-MM)", width=160, value=MES_ACTUAL)
    monto_input = ft.TextField(label="Monto", width=160, keyboard_type="number")

    mensaje = ft.Text()
    resumen_box = ft.Column()

    def cargar_resumen():
        mes = mes_input.value.strip() or MES_ACTUAL
        presupuesto = obtener_presupuesto_mes(mes)
        resumen_box.controls.clear()

        if not presupuesto:
            resumen_box.controls.append(ft.Text("No hay presupuesto definido para este mes"))
        else:
            comparacion = comparar_presupuesto_vs_gasto(mes)

            resumen_box.controls.append(ft.Text("Presupuesto Mensual", size=22, weight="bold"))
            resumen_box.controls.append(ft.Text(f"Mes: {mes}"))
            resumen_box.controls.append(ft.Text(f"Presupuesto: ${presupuesto['monto']}"))
            resumen_box.controls.append(ft.Text(f"Gastado: ${comparacion['gastado']}"))
            resumen_box.controls.append(ft.Text(f"Restante: ${comparacion['restante']}"))

            porcentaje = comparacion.get('porcentaje_usado')
            if porcentaje is None:
                resumen_box.controls.append(ft.Text("Porcentaje usado: -"))
            else:
                resumen_box.controls.append(ft.Text(f"Porcentaje usado: {porcentaje:.2%}"))

            resumen_box.controls.append(ft.Text(f"Recomendación: {generar_recomendacion_mes(mes)}"))

            # Comparación automática con el mes anterior
            try:
                year, month = map(int, mes.split("-"))
                if month == 1:
                    mes_anterior = f"{year-1}-12"
                else:
                    mes_anterior = f"{year}-{str(month-1).zfill(2)}"

                resultado_comp = comparar_meses(mes, mes_anterior)
                if resultado_comp['variacion_porcentual'] is None:
                    resumen_box.controls.append(ft.Text(f"Comparación con {mes_anterior}: No hay gasto en el mes anterior."))
                else:
                    resumen_box.controls.append(ft.Text(f"Comparación con {mes_anterior}: Variación {resultado_comp['variacion_porcentual']:.2f}% - Más gasto: {resultado_comp['mas_gasto']}"))
            except Exception as ex:
                resumen_box.controls.append(ft.Text(f"Error al comparar con mes anterior: {ex}"))

        page.update()

    def guardar(e):
        try:
            mes = mes_input.value.strip() or MES_ACTUAL
            monto = float(monto_input.value)
            crear_o_actualizar_presupuesto(mes, monto)
            mensaje.color = "green"
            mensaje.value = f"Presupuesto guardado para {mes}"
            monto_input.value = ""
        except Exception as ex:
            mensaje.color = "red"
            mensaje.value = f"Error: {str(ex)}"
        cargar_resumen()
        page.update()

    def eliminar(e):
        mes = mes_input.value.strip() or MES_ACTUAL
        if eliminar_presupuesto(mes):
            mensaje.color = "green"
            mensaje.value = f"Presupuesto de {mes} eliminado"
        else:
            mensaje.color = "red"
            mensaje.value = "No existe presupuesto para ese mes"
        cargar_resumen()
        page.update()

    boton_guardar = ft.ElevatedButton("Guardar presupuesto", on_click=guardar)
    boton_eliminar = ft.TextButton("Eliminar presupuesto", on_click=eliminar)

    cargar_resumen()

    return ft.Container(
        content=ft.Column([
            ft.Row([mes_input, monto_input, boton_guardar, boton_eliminar, mensaje]),
            ft.Divider(),
            resumen_box
        ], scroll="auto"),
        expand=True,
        padding=20
    )
