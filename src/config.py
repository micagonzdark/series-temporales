"""
config.py - constantes globales del proyecto.

aca van los tickers que se bajan de Yahoo Finance,
los parametros del filtro DSP y el catalogo de eventos
macroeconomicos que usamos para contextualizar las anomalias.
"""

# activos que descargamos: merval, ypf, galicia (en dolares y pesos), tipo de cambio oficial
TICKERS = ['^MERV', 'YPF', 'GGAL', 'GGAL.BA', 'ARS=X']

# parametros del filtro savitzky-golay
# window_length tiene que ser impar y mayor al polyorder
DSP_WINDOW_LENGTH = 31
DSP_POLYORDER = 3

# catalogo de eventos historicos para cruzar con las anomalias detectadas.
# cada evento tiene fecha, titulo y categoria.
# las categorias son: Official Measure, Political/Rumor, Market/External, Protest/Strike
EVENT_CATALOG = [
    {"date": "2023-04-25", "title": "Dolar blue supera los 400 ARS historicamente", "category": "Market/External"},
    {"date": "2023-06-24", "title": "Sergio Massa anunciado como candidato de UP", "category": "Political/Rumor"},
    {"date": "2023-08-14", "title": "PASO: gana Milei, devaluacion del 22%", "category": "Official Measure"},
    {"date": "2023-10-23", "title": "Elecciones generales: Massa vs Milei al ballottage", "category": "Political/Rumor"},
    {"date": "2023-11-20", "title": "Milei gana el ballottage presidencial", "category": "Political/Rumor"},
    {"date": "2023-12-10", "title": "Asuncion presidencial de Javier Milei", "category": "Official Measure"},
    {"date": "2023-12-13", "title": "Caputo anuncia devaluacion del 54%", "category": "Official Measure"},
    {"date": "2023-12-20", "title": "Se anuncia el Mega DNU 70/2023 de desregulacion", "category": "Official Measure"},
    {"date": "2024-01-24", "title": "Primera huelga general (CGT)", "category": "Protest/Strike"},
    {"date": "2024-02-06", "title": "Colapsa el primer debate de la Ley Omnibus", "category": "Political/Rumor"},
    {"date": "2024-04-23", "title": "Marcha universitaria masiva", "category": "Protest/Strike"},
    {"date": "2024-05-14", "title": "Inflacion baja oficialmente a un digito mensual", "category": "Official Measure"},
    {"date": "2024-06-13", "title": "Ley Bases aprobada en el Senado entre protestas", "category": "Official Measure"},
    {"date": "2024-06-28", "title": "Ley Bases aprobada definitivamente en Diputados", "category": "Official Measure"},
    {"date": "2024-07-13", "title": "Se anuncia la Fase 2 del plan economico", "category": "Official Measure"},
    {"date": "2024-08-05", "title": "Caida global de mercados (Lunes Negro)", "category": "Market/External"},
    {"date": "2024-10-02", "title": "Segunda marcha universitaria masiva", "category": "Protest/Strike"},
    {"date": "2024-11-13", "title": "Riesgo pais argentino cae por debajo de los 800 puntos", "category": "Market/External"},
    {"date": "2025-01-20", "title": "Asuncion de Trump como presidente de EEUU", "category": "Market/External"},
    {"date": "2025-03-01", "title": "Apertura de sesiones ordinarias del Congreso", "category": "Official Measure"},
]
