# leer_305.py
from formato import formatear_numero

def procesar_305(linea):
    """
    Procesador optimizado para el Detalle 305 (Reportos).
    Conserva únicamente el Tipo Inversión para identificar el sentido,
    y la llave del instrumento junto con sus celdas cuantitativas.
    """
    return {
        "Tipo Inversión": linea[3:5].strip(), # Crucial para saber si entregamos o recibimos
        "Tipo Valor": linea[35:39].strip(),
        "Emisora": linea[39:46].strip(),
        "Serie": linea[46:53].strip(),
        "Cantidad de Títulos": formatear_numero(linea[63:75], 0),
        "Valor Total Mercado": formatear_numero(linea[121:137], 2)
    }