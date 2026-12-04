# leer_303.py
from formato import formatear_numero

def procesar_303(linea):
    """
    Procesa el Detalle 303 (Posición Directa).
    Extrae estrictamente los campos necesarios para la simulación del VaR,
    omitiendo metadatos contables y calificaciones para maximizar la velocidad.
    """
    return {
        "Tipo Valor": linea[35:39].strip(),
        "Emisora": linea[39:46].strip(),
        "Serie": linea[46:53].strip(),
        "Cantidad de Títulos": formatear_numero(linea[63:75], 0),
        "Valor Total Mercado": formatear_numero(linea[121:137], 2),
        "Valor Nominal Act.": formatear_numero(linea[228:248], 6) # Rescate para escalar deuda extranjera
    }