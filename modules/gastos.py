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

# UTILIDADES INTERNAS

TIPOS_VALIDOS = ["Fijo", "Variable"]

def generar_id_gasto(gastos):
    """Genera un ID único incremental seguro (versión explícita)."""
    # Caso 1: si la lista está vacía, es el primer gasto
    if not gastos:
        return "G001"

    # Caso 2: si ya hay gastos, extraer los números de sus IDs
    numeros = []
    for gasto in gastos:
        # Verificar que el gasto tenga un campo "id"
        if "id" in gasto:
            # Ejemplo: "G005" → quitar la "G" → "005" → convertir a número → 5
            id_texto = gasto["id"]          # "G005"
            id_sin_letra = id_texto.replace("G", "")  # "005"
            id_numero = int(id_sin_letra)   # 5
            numeros.append(id_numero)

    # Buscar el número más grande y sumarle 1
    maximo = max(numeros)       # Ejemplo: 5
    siguiente = maximo + 1      # Ejemplo: 6

    # Formatear el nuevo ID con ceros a la izquierda y la letra "G"
    nuevo_id = "G" + str(siguiente).zfill(3)  # "G006"

    return nuevo_id

def obtener_mes(fecha):
    """Obtiene el mes en formato YYYY-MM desde una fecha."""
    return datetime.strptime(fecha, FORMATO_FECHA).strftime(FORMATO_MES)

def validar_categoria(categoria):
    # Leer todas las categorías desde el archivo
    categorias = leer_json(ARCHIVO_CATEGORIAS) or []

    # Convertir la categoría buscada a minúsculas
    categoria_buscada = categoria.lower()

    # Recorrer todas las categorías existentes
    for c in categorias:
        # Verificar que el diccionario tenga la clave "nombre"
        if "nombre" in c:
            # Comparar en minúsculas para evitar problemas de mayúsculas/minúsculas
            if c["nombre"].lower() == categoria_buscada:
                return True  # Encontramos la categoría
    # Si ninguna coincidió, devolver False
    return False


def validar_tipo(tipo):
    """Verifica que el tipo sea válido."""
    return tipo in TIPOS_VALIDOS

# CRUD DE GASTOS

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

# CONSULTAS Y FILTROS

def obtener_todos_los_gastos():
    return leer_json(ARCHIVO_GASTOS) or []
def buscar_por_fecha(fecha):
    # Obtener todos los gastos
    gastos = obtener_todos_los_gastos()
    resultados = []

    # Recorrer cada gasto y comparar la fecha
    for g in gastos:
        if g["fecha"] == fecha:
            resultados.append(g)

    return resultados


def buscar_por_mes(mes):
    # Obtener todos los gastos
    gastos = obtener_todos_los_gastos()
    resultados = []

    # Recorrer cada gasto y comparar el mes
    for g in gastos:
        if g["mes"] == mes:
            resultados.append(g)

    return resultados


def buscar_por_categoria(categoria):
    # Obtener todos los gastos
    gastos = obtener_todos_los_gastos()
    resultados = []

    # Convertir la categoría buscada a minúsculas
    categoria_buscada = categoria.lower()

    # Recorrer cada gasto y comparar la categoría
    for g in gastos:
        if g["categoria"].lower() == categoria_buscada:
            resultados.append(g)

    return resultados

def buscar_por_tipo(tipo):
    # Obtener todos los gastos
    gastos = obtener_todos_los_gastos()
    resultados = []

    # Convertir el tipo buscado a minúsculas
    tipo_buscado = tipo.lower()

    # Recorrer cada gasto y comparar el tipo
    for g in gastos:
        if g["tipo"].lower() == tipo_buscado:
            resultados.append(g)

    return resultados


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


# ANÁLISIS Y REPORTES

def total_gastado_mes(mes):
    # Obtener todos los gastos del mes
    gastos = buscar_por_mes(mes)
    total = 0

    # Sumar el monto de cada gasto
    for g in gastos:
        total += g["monto"]

    return total


def total_por_tipo(mes, tipo):
    # Obtener todos los gastos del mes
    gastos = buscar_por_mes(mes)
    total = 0

    # Normalizar el tipo buscado (minúsculas)
    tipo_buscado = tipo.lower()

    # Sumar solo los gastos que coincidan con el tipo
    for g in gastos:
        if g["tipo"].lower() == tipo_buscado:
            total += g["monto"]

    return total


def ranking_gastos_mes(mes, top=5):
    # Obtener todos los gastos del mes
    gastos = buscar_por_mes(mes)

    # Ordenar los gastos por monto de mayor a menor
    gastos_ordenados = sorted(gastos, key=lambda x: x["monto"], reverse=True)

    # Devolver los primeros 'top' gastos
    return gastos_ordenados[:top]


def dia_con_mas_gasto(mes):
    # Crear un diccionario para acumular gastos por fecha
    resumen = {}

    # Recorrer todos los gastos del mes
    for g in buscar_por_mes(mes):
        fecha = g["fecha"]
        monto = g["monto"]

        # Usar .get para obtener el valor actual o 0 si no existe
        resumen[fecha] = resumen.get(fecha, 0) + monto

    # Si hay datos, devolver la fecha con mayor gasto
    if resumen:
        return max(resumen, key=resumen.get)
    else:
        return None


def categoria_con_mas_gasto(mes):
    # Crear un diccionario para acumular gastos por categoría
    resumen = {}

    # Recorrer todos los gastos del mes
    for g in buscar_por_mes(mes):
        categoria = g["categoria"]
        monto = g["monto"]

        # Usar .get para obtener el valor actual o 0 si no existe
        resumen[categoria] = resumen.get(categoria, 0) + monto

    # Si hay datos, devolver la categoría con mayor gasto
    if resumen:
        return max(resumen, key=resumen.get)
    else:
        return None

# PRESUPUESTO & ALERTAS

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
