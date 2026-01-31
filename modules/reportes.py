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

# CREACIÓN DE REPORTES

def generar_reporte_mes(mes):
    """
    Genera o actualiza un reporte automático del mes.
    """
    # Obtener los gastos del mes
    gastos_mes = buscar_por_mes(mes)

    reporte = {}
    reporte["mes"] = mes
    reporte["fecha_generacion"] = datetime.now().strftime(FORMATO_FECHA)
    reporte["cantidad_gastos"] = len(gastos_mes)
    reporte["total_gastado"] = total_gastado_mes(mes)
    reporte["ranking_top"] = ranking_gastos_mes(mes, 5)
    reporte["dia_mayor_gasto"] = dia_con_mas_gasto(mes)
    reporte["categoria_top"] = categoria_con_mas_gasto(mes)
    reporte["presupuesto_vs_gasto"] = comparar_presupuesto_vs_gasto(mes)
    reporte["recomendacion"] = generar_recomendacion_mes(mes)
    reporte["resumen_completo"] = resumen_mes(mes)

    # Leer reportes previos
    reportes = leer_json(ARCHIVO_REPORTES)
    if not reportes:
        reportes = []

    # Reemplazar si ya existe reporte del mes
    nuevos_reportes = []
    for r in reportes:
        if r["mes"] != mes:
            nuevos_reportes.append(r)
    nuevos_reportes.append(reporte)

    # Guardar los reportes actualizados
    guardar_json(ARCHIVO_REPORTES, nuevos_reportes)

    return reporte

# CONSULTA DE REPORTES

def obtener_reportes():
    """Devuelve todos los reportes guardados."""
    return leer_json(ARCHIVO_REPORTES) or []

def obtener_reporte_mes(mes):
    """Devuelve el reporte de un mes específico si existe."""
    reportes = obtener_reportes()
    for r in reportes:
        if r["mes"] == mes:
            return r
    return None

# ANÁLISIS GLOBAL

def resumen_global():
    """
    Devuelve un resumen general de todos los reportes.
    """
    reportes = obtener_reportes()

    if not reportes:
        return None

    # Calcular total gastado
    total_gastado = 0
    for r in reportes:
        total_gastado += r["total_gastado"]

    # Cantidad de meses reportados
    meses = len(reportes)

    # Calcular promedio mensual
    if meses > 0:
        promedio = total_gastado / meses
    else:
        promedio = 0

    # Buscar mes con mayor gasto
    mes_mayor_gasto = None
    mayor_gasto = -1
    for r in reportes:
        if r["total_gastado"] > mayor_gasto:
            mayor_gasto = r["total_gastado"]
            mes_mayor_gasto = r["mes"]

    # Buscar mes con menor gasto
    mes_menor_gasto = None
    menor_gasto = float("inf")
    for r in reportes:
        if r["total_gastado"] < menor_gasto:
            menor_gasto = r["total_gastado"]
            mes_menor_gasto = r["mes"]

    # Lista de meses reportados
    meses_reportados = []
    for r in reportes:
        meses_reportados.append(r["mes"])

    # Armar resumen
    resumen = {
        "cantidad_meses": meses,
        "total_gastado_global": total_gastado,
        "promedio_mensual": promedio,
        "mes_mayor_gasto": mes_mayor_gasto,
        "mes_menor_gasto": mes_menor_gasto,
        "meses_reportados": meses_reportados
    }

    return resumen
