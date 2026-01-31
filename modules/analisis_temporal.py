from datetime import datetime
from collections import defaultdict
from config import FORMATO_FECHA, FORMATO_MES
from modules.gastos import obtener_todos_los_gastos, buscar_por_mes

# UTILIDADES INTERNAS

def obtener_semana(fecha):
    """Devuelve el número de semana del año."""
    return datetime.strptime(fecha, FORMATO_FECHA).isocalendar()[1]

# ANÁLISIS DIARIO

def total_por_dia(mes):
    """
    Devuelve el total gastado por cada día del mes.
    """
    gastos = buscar_por_mes(mes)
    resumen = defaultdict(float)

    for g in gastos:
        resumen[g["fecha"]] += g["monto"]

    return dict(sorted(resumen.items()))

def dia_mayor_gasto(mes):
    """
    Devuelve el día con mayor gasto del mes.
    """
    resumen = total_por_dia(mes)
    return max(resumen, key=resumen.get) if resumen else None

def dia_menor_gasto(mes):
    """
    Devuelve el día con menor gasto del mes.
    """
    resumen = total_por_dia(mes)
    return min(resumen, key=resumen.get) if resumen else None

def detalle_gastos_dia(fecha):
    """
    Devuelve todos los gastos de un día específico.
    """
    return [g for g in obtener_todos_los_gastos() if g["fecha"] == fecha]


# ANÁLISIS SEMANAL

def total_por_semana(mes):
    """
    Devuelve el total gastado por cada semana del mes.
    """
    gastos = buscar_por_mes(mes)
    resumen = defaultdict(float)

    for g in gastos:
        semana = obtener_semana(g["fecha"])
        resumen[f"Semana {semana}"] += g["monto"]

    return dict(sorted(resumen.items()))

def semana_mayor_gasto(mes):
    resumen = total_por_semana(mes)
    return max(resumen, key=resumen.get) if resumen else None

def semana_menor_gasto(mes):
    resumen = total_por_semana(mes)
    return min(resumen, key=resumen.get) if resumen else None


# ANÁLISIS MENSUAL

def total_por_mes():
    """
    Devuelve el total gastado por cada mes registrado.
    """
    gastos = obtener_todos_los_gastos()
    resumen = defaultdict(float)

    for g in gastos:
        resumen[g["mes"]] += g["monto"]

    return dict(sorted(resumen.items()))

def mes_mayor_gasto():
    resumen = total_por_mes()
    return max(resumen, key=resumen.get) if resumen else None

def mes_menor_gasto():
    resumen = total_por_mes()
    return min(resumen, key=resumen.get) if resumen else None

# COMPARACIONES TEMPORALES

def comparar_semanas(mes):
    """
    Compara semanas del mismo mes.
    """
    resumen = total_por_semana(mes)
    semanas = list(resumen.keys())

    comparaciones = []
    for i in range(len(semanas) - 1):
        actual = resumen[semanas[i]]
        siguiente = resumen[semanas[i + 1]]

        diferencia = siguiente - actual
        porcentaje = (diferencia / actual * 100) if actual > 0 else None

        comparaciones.append({
            "semana_base": semanas[i],
            "semana_comparada": semanas[i + 1],
            "diferencia": diferencia,
            "variacion_porcentual": porcentaje
        })

    return comparaciones

# PATRONES Y TENDENCIAS

def promedio_diario(mes):
    resumen = total_por_dia(mes)
    return sum(resumen.values()) / len(resumen) if resumen else 0

def promedio_semanal(mes):
    resumen = total_por_semana(mes)
    return sum(resumen.values()) / len(resumen) if resumen else 0

def detectar_patron_gasto(mes):
    """
    Detecta si el gasto tiende a subir o bajar.
    """
    resumen = total_por_dia(mes)
    valores = list(resumen.values())

    if len(valores) < 2:
        return "Datos insuficientes"

    tendencia = "estable"

    if valores[-1] > valores[0]:
        tendencia = "en aumento"
    elif valores[-1] < valores[0]:
        tendencia = "en descenso"

    return tendencia

# RESUMEN TEMPORAL COMPLETO

def resumen_temporal_mes(mes):
    """
    Devuelve un resumen temporal completo del mes.
    """
    return {
        "mes": mes,
        "total_por_dia": total_por_dia(mes),
        "total_por_semana": total_por_semana(mes),
        "dia_mayor_gasto": dia_mayor_gasto(mes),
        "dia_menor_gasto": dia_menor_gasto(mes),
        "semana_mayor_gasto": semana_mayor_gasto(mes),
        "semana_menor_gasto": semana_menor_gasto(mes),
        "promedio_diario": promedio_diario(mes),
        "promedio_semanal": promedio_semanal(mes),
        "tendencia_gasto": detectar_patron_gasto(mes)
    }
