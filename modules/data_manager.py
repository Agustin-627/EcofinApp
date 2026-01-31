import json
import os
from config import (
    ARCHIVO_GASTOS,
    ARCHIVO_PRESUPUESTOS,
    ARCHIVO_CATEGORIAS,
    CARPETA_DATOS,
    CATEGORIAS_POR_DEFECTO,
    PRESUPUESTO_INICIAL,
    MES_ACTUAL
)

# ------------------------------
# Funciones genéricas de manejo JSON
# ------------------------------

def leer_json(ruta):
    """Lee un archivo JSON y devuelve su contenido."""
    if os.path.exists(ruta):
        with open(ruta, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    return None

def guardar_json(ruta, datos):
    """Guarda datos en un archivo JSON."""
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, indent=4, ensure_ascii=False)

# ------------------------------
# Inicialización de archivos
# ------------------------------

def inicializar_archivos():
    """Crea la carpeta data y los archivos JSON con plantillas iniciales si no existen."""
    if not os.path.exists(CARPETA_DATOS):
        os.makedirs(CARPETA_DATOS)

    archivos = {
        ARCHIVO_PRESUPUESTOS: {
            MES_ACTUAL: {
                "monto": PRESUPUESTO_INICIAL,
                "moneda": "$",
                "fecha_creacion": "N/A"
            }
        },
        ARCHIVO_GASTOS: [],
        ARCHIVO_CATEGORIAS: CATEGORIAS_POR_DEFECTO
    }

    for ruta, estructura in archivos.items():
        if not os.path.exists(ruta):
            guardar_json(ruta, estructura)

# ------------------------------
# Función de actualización genérica
# ------------------------------

def actualizar_json(ruta, clave=None, valor=None, modo="dict"):
    """
    Actualiza un archivo JSON.
    - modo 'dict': actualiza un diccionario con clave:valor.
    - modo 'list': agrega un nuevo elemento a la lista.
    """
    datos = leer_json(ruta)
    if datos is None:
        datos = {} if modo == "dict" else []

    if modo == "dict" and clave is not None:
        datos[clave] = valor
    elif modo == "list" and valor is not None:
        datos.append(valor)

    guardar_json(ruta, datos)
    return datos
