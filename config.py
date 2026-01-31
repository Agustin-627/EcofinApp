import os
from datetime import datetime

# CONFIGURACIONES GENERALES

APP_NAME = "Ecofinanzas"
APP_VERSION = "1.0"

# CARPETAS BASE DE LA APLICACIÓN

UBICACION_APP = os.path.dirname(os.path.abspath(__file__))
CARPETA_DATOS = os.path.join(UBICACION_APP, "data")

# RUTAS DE ARCHIVOS JSON

ARCHIVO_GASTOS = os.path.join(CARPETA_DATOS, "gastos.json")
ARCHIVO_PRESUPUESTOS = os.path.join(CARPETA_DATOS, "presupuestos.json")  # plural
ARCHIVO_CATEGORIAS = os.path.join(CARPETA_DATOS, "categorias.json")
ARCHIVO_REPORTES = os.path.join(CARPETA_DATOS, "reportes.json")

# CONFIGURACIONES FINANCIERAS

MONEDA = "$"
NOMBRE_MONEDA = "Pesos Argentinos"

# Porcentaje de alerta cuando se alcanza el 90% del presupuesto

ALERTA_PRESUPUESTO_PORCENTAJE = 0.90

# FECHAS Y TIEMPO

FORMATO_FECHA = "%Y-%m-%d"   # Ej: 2026-01-25
FORMATO_MES = "%Y-%m"        # Ej: 2026-01
MES_ACTUAL = datetime.now().strftime(FORMATO_MES)

# VALORES POR DEFECTO

CATEGORIAS_POR_DEFECTO = [
    {"nombre": "Alquiler", "tipo": "Fijo", "descripcion": "Pago mensual de vivienda"},
    {"nombre": "Servicios", "tipo": "Fijo", "descripcion": "Luz, agua, gas, internet"},
    {"nombre": "Comida", "tipo": "Variable", "descripcion": "Supermercado y alimentos"},
    {"nombre": "Transporte", "tipo": "Variable", "descripcion": "Viajes y combustible"},
    {"nombre": "Ocio", "tipo": "Variable", "descripcion": "Entretenimiento y salidas"},
    {"nombre": "Salud", "tipo": "Variable", "descripcion": "Medicamentos y consultas médicas"},
]

PRESUPUESTO_INICIAL = 0

# CONFIGURACIÓN UI (FLET)

ANCHO_VENTANA = 1000
ALTO_VENTANA = 700
TEMA_APP = "light"  # "light" o "dark"
