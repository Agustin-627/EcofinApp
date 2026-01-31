import flet as ft
from modules.gastos import (
    obtener_todos_los_gastos,
    agregar_gasto,
    editar_gasto,
    eliminar_gasto
)
from modules.data_manager import leer_json
from config import FORMATO_FECHA, CATEGORIAS_POR_DEFECTO, ARCHIVO_CATEGORIAS


def cargar_categorias():
    categorias = leer_json(ARCHIVO_CATEGORIAS) or CATEGORIAS_POR_DEFECTO
    return [cat["nombre"] for cat in categorias]


def vista_gastos(page: ft.Page):

    gastos_cache = []
    # Mapeo id->DataRow para permitir eliminación visual inmediata
    gastos_rows = {}

    tabla = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Fecha")),
            ft.DataColumn(ft.Text("Monto")),
            ft.DataColumn(ft.Text("Tipo")),
            ft.DataColumn(ft.Text("Categoría")),
            ft.DataColumn(ft.Text("Cuenta")),
            ft.DataColumn(ft.Text("Descripción")),
            ft.DataColumn(ft.Text("Acciones")),
        ],
        rows=[]
    )

    filtro_mes = ft.TextField(label="Mes (YYYY-MM)", width=160)
    filtro_categoria = ft.TextField(label="Categoría", width=160)
    filtro_tipo = ft.Dropdown(
        label="Tipo",
        width=140,
        options=[
            ft.dropdown.Option(""),
            ft.dropdown.Option("Fijo"),
            ft.dropdown.Option("Variable"),
        ]
    )

    # Funciones auxiliares para los botones con logging en UI
    def crear_boton_editar(gasto):
        def _on_click(e):
            nonlocal mensaje
            mensaje.value = f"Abriendo editor para {gasto['id']}"
            abrir_modal_editar(gasto)
            page.update()
        return ft.IconButton(
            icon=ft.icons.Icons.EDIT,
            tooltip="Editar",
            on_click=_on_click
        )

    def crear_boton_eliminar(id_gasto):
        def _on_click(e):
            nonlocal mensaje, gastos_rows, tabla
            # Eliminación visual inmediata
            row = gastos_rows.get(id_gasto)
            if row and row in tabla.rows:
                try:
                    tabla.rows.remove(row)
                except Exception:
                    pass
                try:
                    del gastos_rows[id_gasto]
                except Exception:
                    pass
                page.update()

            # Intentar eliminar en backend
            try:
                print(f"[UI DEBUG] Intentando eliminar (backend) {id_gasto}")
                eliminado = eliminar_gasto(id_gasto)
                print(f"[UI DEBUG] Resultado backend eliminar: {eliminado}")
                if eliminado:
                    mensaje.value = f"Gasto {id_gasto} eliminado correctamente"
                    sb = ft.SnackBar(ft.Text(mensaje.value))
                    page.snack_bar = sb
                    sb.open = True
                else:
                    mensaje.value = f"No se encontró el gasto {id_gasto}"
                    sb = ft.SnackBar(ft.Text(mensaje.value))
                    page.snack_bar = sb
                    sb.open = True
                    # Restaurar tabla si no se eliminó
                    cargar_tabla()
            except Exception as ex:
                print(f"[UI ERROR] Excepción al eliminar {id_gasto}: {ex}")
                mensaje.value = f"Error al eliminar: {str(ex)}"
                sb = ft.SnackBar(ft.Text(mensaje.value))
                page.snack_bar = sb
                sb.open = True
                cargar_tabla()
            finally:
                page.update()

        return ft.IconButton(
            icon=ft.icons.Icons.DELETE,
            tooltip="Eliminar",
            on_click=_on_click
        )

    def cargar_tabla():
        nonlocal gastos_cache
        try:
            gastos = obtener_todos_los_gastos()
            gastos_cache = gastos

            # Normalizar filtros
            mes_raw = filtro_mes.value or ""
            mes = mes_raw.strip()
            # Aceptar 'YYYY-M' y convertir a 'YYYY-MM' si es necesario
            if mes and "-" in mes:
                parts = mes.split("-")
                if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                    mes = f"{parts[0]}-{parts[1].zfill(2)}"

            categoria = (filtro_categoria.value or "").strip().lower()

            # Manejar distintos tipos devueltos por Dropdown (string o Option)
            raw_tipo = filtro_tipo.value
            if hasattr(raw_tipo, "value"):
                tipo_val = raw_tipo.value
            else:
                tipo_val = raw_tipo or ""
            tipo = str(tipo_val).strip().lower() if tipo_val else ""
            print(f"[UI DEBUG] Filtros normalizados -> mes={mes!r}, categoria={categoria!r}, tipo={tipo!r}")

            filtrados = []
            for g in gastos:
                try:
                    if mes and not g.get("mes", "").startswith(mes):
                        continue
                    if categoria and categoria not in g.get("categoria", "").lower():
                        continue
                    if tipo and g.get("tipo", "").lower() != tipo:
                        continue
                    filtrados.append(g)
                except Exception:
                    print(f"[UI WARN] Registro de gasto inválido al filtrar: {g}")

            tabla.rows = []
            # Limpiar mapeo antes de (re)llenar
            gastos_rows.clear()

            for g in filtrados:
                row = ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(g["fecha"])),
                        ft.DataCell(ft.Text(str(g["monto"]))),
                        ft.DataCell(ft.Text(g["tipo"])),
                        ft.DataCell(ft.Text(g["categoria"])),
                        ft.DataCell(ft.Text(g["cuenta"])),
                        ft.DataCell(ft.Text(g["descripcion"])),
                        ft.DataCell(
                            ft.Row([
                                crear_boton_editar(g),
                                crear_boton_eliminar(g["id"])
                            ])
                        )
                    ]
                )
                tabla.rows.append(row)
                gastos_rows[g["id"]] = row
            page.update()
        except Exception as ex:
            mensaje.value = f"Error al aplicar filtros: {ex}"
            print(f"[UI ERROR] Excepción en cargar_tabla: {ex}")
            page.update()

    boton_filtrar = ft.ElevatedButton("Aplicar filtros", on_click=lambda e: cargar_tabla())

    def limpiar_filtros(e):
        filtro_mes.value = ""
        filtro_categoria.value = ""
        filtro_tipo.value = ""
        cargar_tabla()

    boton_limpiar = ft.TextButton("Limpiar filtros", on_click=limpiar_filtros)

    fecha_input = ft.TextField(label="Fecha", hint_text=f"Formato: {FORMATO_FECHA}")

    # Cargar la tabla inicialmente para mostrar datos desde el inicio
    cargar_tabla()
    monto_input = ft.TextField(label="Monto", keyboard_type="number")
    tipo_input = ft.Dropdown(
        label="Tipo",
        options=[
            ft.dropdown.Option("Fijo"),
            ft.dropdown.Option("Variable")
        ]
    )

    # Dropdown dinámico con categorías desde archivo
    categoria_input = ft.Dropdown(
        label="Categoría",
        options=[ft.dropdown.Option(cat) for cat in cargar_categorias()],
        width=200
    )

    cuenta_input = ft.TextField(label="Cuenta")
    descripcion_input = ft.TextField(label="Descripción")

    mensaje = ft.Text(color="red")

    def guardar_gasto_ui(e):
        try:
            nuevo = agregar_gasto(
                fecha_input.value,
                monto_input.value,
                tipo_input.value,
                categoria_input.value,
                cuenta_input.value,
                descripcion_input.value
            )
            mensaje.value = f"Gasto agregado: {nuevo['id']}"
            # Limpiar inputs después de guardar
            fecha_input.value = ""
            monto_input.value = ""
            tipo_input.value = None
            categoria_input.value = None
            cuenta_input.value = ""
            descripcion_input.value = ""

            cargar_tabla()
        except Exception as ex:
            mensaje.value = f"Error: {str(ex)}"
        page.update()

    boton_guardar = ft.ElevatedButton("Guardar gasto", on_click=guardar_gasto_ui)

    def abrir_modal_editar(gasto):
        modal = ft.AlertDialog(
            title=ft.Text(f"Editar gasto {gasto['id']}"),
            content=ft.Column([
                ft.TextField(label="Fecha", value=gasto["fecha"]),
                ft.TextField(label="Monto", value=str(gasto["monto"])),
                ft.Dropdown(label="Tipo", value=gasto["tipo"], options=[ft.dropdown.Option("Fijo"), ft.dropdown.Option("Variable")]),
                ft.Dropdown(label="Categoría", value=gasto["categoria"], options=[ft.dropdown.Option(cat) for cat in cargar_categorias()]),
                ft.TextField(label="Cuenta", value=gasto["cuenta"]),
                ft.TextField(label="Descripción", value=gasto["descripcion"]),
            ]),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: (setattr(modal, 'open', False), page.update())),
                ft.TextButton("Guardar", on_click=lambda e: (
                    mostrar_resultado_edicion(gasto["id"], modal),
                    setattr(modal, 'open', False),
                    page.update()
                ))
            ]
        )
        page.dialog = modal
        modal.open = True
        page.update()

    def mostrar_resultado_edicion(id_gasto, modal):
        try:
            nuevos_datos = {
                "fecha": modal.content.controls[0].value,
                "monto": float(modal.content.controls[1].value),
                "tipo": modal.content.controls[2].value,
                "categoria": modal.content.controls[3].value,
                "cuenta": modal.content.controls[4].value,
                "descripcion": modal.content.controls[5].value
            }
        except Exception as ex:
            mensaje.value = f"Error en datos: {ex}"
            page.update()
            return

        actualizado = editar_gasto(id_gasto, nuevos_datos)
        if actualizado:
            mensaje.value = f"Gasto {id_gasto} editado correctamente"
        else:
            mensaje.value = f"No se encontró el gasto {id_gasto}"
        cargar_tabla()
        page.update()

    def confirmar_eliminar(id_gasto):
        modal = ft.AlertDialog(
            title=ft.Text("Confirmar eliminación"),
            content=ft.Text(f"¿Eliminar gasto {id_gasto}?"),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: (setattr(modal, 'open', False), page.update())),
            ]
        )

        # Acción separada para manejar errores y cerrar modal siempre
        def _eliminar_action(e):
            print(f"[UI DEBUG] Click eliminar en {id_gasto}")
            try:
                mostrar_resultado_eliminacion(id_gasto)
            finally:
                try:
                    setattr(modal, 'open', False)
                except Exception:
                    pass
                # Remover referencia al dialogo y actualizar
                try:
                    page.dialog = None
                except Exception:
                    pass
                page.update()

        # Añadir botón Eliminar con la acción segura
        modal.actions.append(ft.TextButton("Eliminar", on_click=_eliminar_action))

        page.dialog = modal
        modal.open = True
        page.update()

    def mostrar_resultado_eliminacion(id_gasto):
        try:
            print(f"[UI DEBUG] Intentando eliminar {id_gasto}")
            eliminado = eliminar_gasto(id_gasto)
            print(f"[UI DEBUG] Resultado eliminar: {eliminado}")

            if eliminado:
                mensaje.value = f"Gasto {id_gasto} eliminado correctamente"
                sb = ft.SnackBar(ft.Text(mensaje.value))
                page.snack_bar = sb
                sb.open = True
            else:
                mensaje.value = f"No se encontró el gasto {id_gasto}"
                sb = ft.SnackBar(ft.Text(mensaje.value))
                page.snack_bar = sb
                sb.open = True

            # Forzar recarga de la tabla
            cargar_tabla()
        except Exception as ex:
            print(f"[UI ERROR] Excepción al eliminar {id_gasto}: {ex}")
            mensaje.value = f"Error al eliminar: {str(ex)}"
            sb = ft.SnackBar(ft.Text(mensaje.value))
            page.snack_bar = sb
            sb.open = True
        finally:
            # Intentar limpiar modal y refrescar la UI
            try:
                page.dialog = None
            except Exception:
                pass
            page.update()

    return ft.Container(
        content=ft.Column([
            ft.Text("Gestión de Gastos", size=22, weight="bold"),
            ft.Row([filtro_mes, filtro_categoria, filtro_tipo, boton_filtrar, boton_limpiar]),
            tabla,
            ft.Divider(),
            ft.Text("Nuevo gasto", size=18, weight="bold"),
            fecha_input,
            monto_input,
            tipo_input,
            categoria_input,
            cuenta_input,
            descripcion_input,
            boton_guardar,
            mensaje
        ], scroll="auto"),
        expand=True,
        padding=20
    )
