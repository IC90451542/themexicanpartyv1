# leer_308.py
from formato import formatear_numero

def procesar_308(linea):
    """
    Procesa el Detalle 308 (Efectivo y Depósitos).
    Alineado a las posiciones 30-31, 32-45 y 46-59 de la Circular CONSAR 19-33.
    """
    return {
        "Divisa": linea[29:31].strip(),
        "Monto en Divisa": formatear_numero(linea[31:45], 2),
        "Monto MXN": formatear_numero(linea[45:59], 2),
        "Clave Tipo Depósito": linea[59:60].strip()
    }