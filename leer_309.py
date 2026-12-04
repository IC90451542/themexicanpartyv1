from formato import formatear_numero
from catalogos import DIVISAS, TIPOS_OPERACION

def procesar_309(linea):
    c_divisa = linea[3:5].strip().zfill(2)
    c_operacion = linea[5:6].strip()

    return {
        "Divisa del Flujo": DIVISAS.get(c_divisa, c_divisa),
        "Tipo Operación": TIPOS_OPERACION.get(c_operacion, c_operacion),
        "Monto por Liquidar (MXN)": formatear_numero(linea[6:20], 2),
        "Monto en Divisa": formatear_numero(linea[20:34], 2)
    }