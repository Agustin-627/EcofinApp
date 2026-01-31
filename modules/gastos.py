from datetime import datetime
from config import (
    FORMATO_FECHA,
    FORMATO_MES,
    ARCHIVO_GASTOS,
    ARCHIVO_CATEGORIAS,
    ARCHIVO_PRESUPUESTOS,
    ALERTA_PRESUPUESTO_PORCENTAJE
)
from modules.data_manager import leer_json, guardar_json


# ===============================
# UTILIDADES INTERNAS
# ===============================

TIPOS_VALIDOS = ["Fijo", "Variable"]

def generar_id_gasto(gastos):
    """Genera un ID único incremental seguro."""
    if not gastos:
        return "G001"
    numeros = [int(g["id"].replace("G", "")) for g in gastos if "id" in g]
    return f"G{str(max(numeros) + 1).zfill(3)}"

def obtener_mes(fecha):
    """Obtiene el mes en formato YYYY-MM desde una fecha."""
    return datetime.strptime(fecha, FORMATO_FECHA).strftime(FORMATO_MES)

def validar_categoria(categoria):
    """Verifica que la categoría exista en categorias.json."""
    categorias = leer_json(ARCHIVO_CATEGORIAS) or []
    return any(c["nombre"].lower() == categoria.lower() for c in categorias)

def validar_tipo(tipo):
    """Verifica que el tipo sea válido."""
    return tipo in TIPOS_VALIDOS


# ===============================
# CRUD DE GASTOS
# ===============================

def agregar_gasto(fecha, monto, tipo, categoria, cuenta, descripcion=""):
    """
    Agrega un nuevo gasto al sistema con validaciones completas.
    Devuelve el gasto creado.
    """
    # Validar fecha
    try:
        datetime.strptime(fecha, FORMATO_FECHA)
    except ValueError:
        raise ValueError(f"La fecha '{fecha}' no cumple el formato {FORMATO_FECHA}")

    # Validar monto
    monto = float(monto)
    if monto <= 0:
        raise ValueError("El monto debe ser mayor a 0")

    # Validar tipo
    if not validar_tipo(tipo):
        raise ValueError("Tipo inválido: debe ser 'Fijo' o 'Variable'")

    # Validar categoría
    if not validar_categoria(categoria):
        raise ValueError(f"La categoría '{categoria}' no existe")

    gastos = leer_json(ARCHIVO_GASTOS) or []

    gasto = {
        "id": generar_id_gasto(gastos),
        "fecha": fecha,
        "mes": obtener_mes(fecha),
        "monto": monto,
        "tipo": tipo,
        "categoria": categoria,
        "cuenta": cuenta,
        "descripcion": descripcion,
        "timestamp": datetime.now().isoformat()
    }

    gastos.append(gasto)
    guardar_json(ARCHIVO_GASTOS, gastos)
    return gasto


def editar_gasto(id_gasto, nuevos_datos):
    """
    Edita un gasto existente y devuelve el gasto actualizado.
    """
    gastos = leer_json(ARCHIVO_GASTOS) or []

    for gasto in gastos:
        if gasto["id"] == id_gasto:

            # Si cambia la fecha, recalcular mes
            if "fecha" in nuevos_datos:
                nuevos_datos["mes"] = obtener_mes(nuevos_datos["fecha"])

            gasto.update(nuevos_datos)
            guardar_json(ARCHIVO_GASTOS, gastos)
            return gasto

    return None


def eliminar_gasto(id_gasto):
    """Elimina un gasto por ID y devuelve True si se eliminó."""
    gastos = leer_json(ARCHIVO_GASTOS) or []

    nuevos = [g for g in gastos if g["id"] != id_gasto]

    if len(nuevos) == len(gastos):
        return False

    guardar_json(ARCHIVO_GASTOS, nuevos)
    return True


# ===============================
# CONSULTAS Y FILTROS
# ===============================

def obtener_todos_los_gastos():
    return leer_json(ARCHIVO_GASTOS) or []

def buscar_por_fecha(fecha):
    return [g for g in obtener_todos_los_gastos() if g["fecha"] == fecha]

def buscar_por_mes(mes):
    return [g for g in obtener_todos_los_gastos() if g["mes"] == mes]

def buscar_por_categoria(categoria):
    return [g for g in obtener_todos_los_gastos() if g["categoria"].lower() == categoria.lower()]

def buscar_por_tipo(tipo):
    return [g for g in obtener_todos_los_gastos() if g["tipo"].lower() == tipo.lower()]

def buscar_por_texto(texto):
    texto = texto.lower()
    return [
        g for g in obtener_todos_los_gastos()
        if texto in g["id"].lower()
        or texto in g["mes"].lower()
        or texto in g["descripcion"].lower()
        or texto in g["cuenta"].lower()
        or texto in g["categoria"].lower()
    ]


# ===============================
# ANÁLISIS Y REPORTES
# ===============================

def total_gastado_mes(mes):
    return sum(g["monto"] for g in buscar_por_mes(mes))

def total_por_tipo(mes, tipo):
    return sum(g["monto"] for g in buscar_por_mes(mes) if g["tipo"].lower() == tipo.lower())

def ranking_gastos_mes(mes, top=5):
    return sorted(buscar_por_mes(mes), key=lambda x: x["monto"], reverse=True)[:top]

def dia_con_mas_gasto(mes):
    resumen = {}
    for g in buscar_por_mes(mes):
        resumen[g["fecha"]] = resumen.get(g["fecha"], 0) + g["monto"]
    return max(resumen, key=resumen.get) if resumen else None

def categoria_con_mas_gasto(mes):
    resumen = {}
    for g in buscar_por_mes(mes):
        resumen[g["categoria"]] = resumen.get(g["categoria"], 0) + g["monto"]
    return max(resumen, key=resumen.get) if resumen else None


# ===============================
# PRESUPUESTO & ALERTAS
# ===============================

def alerta_presupuesto(mes):
    """
    Devuelve info completa sobre el estado del presupuesto del mes.
    """
    presupuestos = leer_json(ARCHIVO_PRESUPUESTOS) or {}

    if mes not in presupuestos:
        return None

    monto_presupuesto = presupuestos[mes]["monto"]
    gastado = total_gastado_mes(mes)

    porcentaje = gastado / monto_presupuesto if monto_presupuesto > 0 else 0
    alerta = porcentaje >= ALERTA_PRESUPUESTO_PORCENTAJE

    return {
        "mes": mes,
        "presupuesto": monto_presupuesto,
        "gastado": gastado,
        "porcentaje_usado": porcentaje,
        "alerta": alerta
    }


# RESUMEN MENSUAL 

def resumen_mes(mes):
    """
    Devuelve un resumen financiero completo del mes.
    """
    gastos = buscar_por_mes(mes)

    return {
        "mes": mes,
        "total_gastado": total_gastado_mes(mes),
        "cantidad_gastos": len(gastos),
        "ranking_top": ranking_gastos_mes(mes, 5),
        "dia_mayor_gasto": dia_con_mas_gasto(mes),
        "categoria_top": categoria_con_mas_gasto(mes),
        "estado_presupuesto": alerta_presupuesto(mes)
    }
