from datetime import datetime
from config import ARCHIVO_REPORTES, FORMATO_FECHA
from modules.data_manager import leer_json, guardar_json
from modules.gastos import (
    total_gastado_mes,
    ranking_gastos_mes,
    dia_con_mas_gasto,
    categoria_con_mas_gasto,
    resumen_mes,
    buscar_por_mes
)
from modules.presupuesto import (
    comparar_presupuesto_vs_gasto,
    generar_recomendacion_mes
)

# ===============================
# CREACIÓN DE REPORTES
# ===============================

def generar_reporte_mes(mes):
    """
    Genera o actualiza un reporte automático del mes.
    """
    gastos_mes = buscar_por_mes(mes)

    reporte = {
        "mes": mes,
        "fecha_generacion": datetime.now().strftime(FORMATO_FECHA),
        "cantidad_gastos": len(gastos_mes),
        "total_gastado": total_gastado_mes(mes),
        "ranking_top": ranking_gastos_mes(mes, 5),
        "dia_mayor_gasto": dia_con_mas_gasto(mes),
        "categoria_top": categoria_con_mas_gasto(mes),
        "presupuesto_vs_gasto": comparar_presupuesto_vs_gasto(mes),
        "recomendacion": generar_recomendacion_mes(mes),
        "resumen_completo": resumen_mes(mes)
    }

    reportes = leer_json(ARCHIVO_REPORTES) or []

    # Reemplazar si ya existe reporte del mes
    reportes = [r for r in reportes if r["mes"] != mes]
    reportes.append(reporte)

    guardar_json(ARCHIVO_REPORTES, reportes)
    return reporte


# ===============================
# CONSULTA DE REPORTES
# ===============================

def obtener_reportes():
    """Devuelve todos los reportes guardados."""
    return leer_json(ARCHIVO_REPORTES) or []

def obtener_reporte_mes(mes):
    """Devuelve el reporte de un mes específico si existe."""
    return next((r for r in obtener_reportes() if r["mes"] == mes), None)


# ===============================
# ANÁLISIS GLOBAL
# ===============================

def resumen_global():
    """
    Devuelve un resumen general de todos los reportes.
    """
    reportes = obtener_reportes()

    if not reportes:
        return None

    total_gastado = sum(r["total_gastado"] for r in reportes)
    meses = len(reportes)
    promedio = total_gastado / meses if meses > 0 else 0

    mes_mayor_gasto = max(reportes, key=lambda r: r["total_gastado"])["mes"]
    mes_menor_gasto = min(reportes, key=lambda r: r["total_gastado"])["mes"]

    return {
        "cantidad_meses": meses,
        "total_gastado_global": total_gastado,
        "promedio_mensual": promedio,
        "mes_mayor_gasto": mes_mayor_gasto,
        "mes_menor_gasto": mes_menor_gasto,
        "meses_reportados": [r["mes"] for r in reportes]
    }
