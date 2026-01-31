from datetime import datetime
from config import (
    ARCHIVO_PRESUPUESTOS,
    FORMATO_FECHA,
    FORMATO_MES,
    MONEDA
)
from modules.data_manager import leer_json, guardar_json
from modules.gastos import total_gastado_mes


# ===============================
# UTILIDADES INTERNAS
# ===============================

def obtener_mes_actual():
    """Devuelve el mes actual en formato YYYY-MM."""
    return datetime.now().strftime(FORMATO_MES)


# ===============================
# CRUD DE PRESUPUESTOS
# ===============================

def obtener_presupuestos():
    """Devuelve todos los presupuestos guardados."""
    return leer_json(ARCHIVO_PRESUPUESTOS) or {}

def obtener_presupuesto_mes(mes):
    """Obtiene el presupuesto de un mes específico."""
    presupuestos = obtener_presupuestos()
    return presupuestos.get(mes)

def crear_o_actualizar_presupuesto(mes, monto):
    """
    Crea o actualiza el presupuesto para un mes.
    """
    monto = float(monto)
    if monto <= 0:
        raise ValueError("El presupuesto debe ser mayor a 0")

    presupuestos = obtener_presupuestos()

    presupuestos[mes] = {
        "monto": monto,
        "moneda": MONEDA,
        "fecha_creacion": datetime.now().strftime(FORMATO_FECHA)
    }

    guardar_json(ARCHIVO_PRESUPUESTOS, presupuestos)
    return presupuestos[mes]

def eliminar_presupuesto(mes):
    """Elimina el presupuesto de un mes."""
    presupuestos = obtener_presupuestos()

    if mes not in presupuestos:
        return False

    del presupuestos[mes]
    guardar_json(ARCHIVO_PRESUPUESTOS, presupuestos)
    return True


# ===============================
# ANÁLISIS PRESUPUESTARIO
# ===============================

def comparar_presupuesto_vs_gasto(mes):
    """
    Compara el presupuesto del mes con el gasto real.
    """
    presupuesto = obtener_presupuesto_mes(mes)
    if not presupuesto:
        return None

    monto_presupuesto = presupuesto["monto"]
    gastado = total_gastado_mes(mes)

    restante = monto_presupuesto - gastado
    porcentaje_usado = gastado / monto_presupuesto if monto_presupuesto > 0 else 0

    return {
        "mes": mes,
        "presupuesto": monto_presupuesto,
        "gastado": gastado,
        "restante": restante,
        "porcentaje_usado": porcentaje_usado,
        "excedido": gastado > monto_presupuesto
    }


def comparar_meses(mes_actual, mes_anterior):
    """
    Compara el gasto entre dos meses y devuelve variación porcentual.
    """
    gasto_actual = total_gastado_mes(mes_actual)
    gasto_anterior = total_gastado_mes(mes_anterior)

    if gasto_anterior == 0:
        variacion = None
    else:
        variacion = ((gasto_actual - gasto_anterior) / gasto_anterior) * 100

    return {
        "mes_actual": mes_actual,
        "mes_anterior": mes_anterior,
        "gasto_actual": gasto_actual,
        "gasto_anterior": gasto_anterior,
        "variacion_porcentual": variacion,
        "mas_gasto": gasto_actual > gasto_anterior
    }


# ===============================
# RESÚMENES AUTOMÁTICOS
# ===============================

def resumen_presupuesto_mes(mes):
    """
    Devuelve un resumen completo del estado financiero del mes.
    """
    presupuesto = obtener_presupuesto_mes(mes)
    if not presupuesto:
        return None

    comparacion = comparar_presupuesto_vs_gasto(mes)

    return {
        "mes": mes,
        "presupuesto": presupuesto["monto"],
        "gastado": comparacion["gastado"],
        "restante": comparacion["restante"],
        "porcentaje_usado": comparacion["porcentaje_usado"],
        "excedido": comparacion["excedido"],
        "fecha_creacion": presupuesto["fecha_creacion"]
    }


# ===============================
# INSIGHTS AUTOMÁTICOS
# ===============================

def generar_recomendacion_mes(mes):
    """
    Genera una recomendación automática según el comportamiento de gasto.
    """
    resumen = comparar_presupuesto_vs_gasto(mes)

    if not resumen:
        return "No hay presupuesto definido para este mes."

    porcentaje = resumen["porcentaje_usado"]

    if porcentaje < 0.5:
        return "Buen control financiero. Estás gastando menos de la mitad del presupuesto."
    elif porcentaje < 0.9:
        return "Vas bien, pero deberías monitorear tus gastos para no excederte."
    elif porcentaje < 1:
        return "Estás cerca de alcanzar el límite del presupuesto."
    else:
        return "Atención: superaste el presupuesto mensual. Considera reducir gastos."


# ===============================
# HISTORIAL & LISTADOS
# ===============================

def listar_meses_con_presupuesto():
    """Devuelve una lista ordenada de meses con presupuesto."""
    presupuestos = obtener_presupuestos()
    return sorted(presupuestos.keys())
