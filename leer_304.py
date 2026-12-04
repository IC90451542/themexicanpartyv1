from formato import formatear_numero

def procesar_304(linea):
    return {
        "Capital Contable": formatear_numero(linea[3:19], 2),
        "Activo Admin Siefore": formatear_numero(linea[19:35], 2),
        "Activo Admin Mandatarios": formatear_numero(linea[35:51], 2),
        "Acciones Circulación": formatear_numero(linea[51:63], 0),
        "Precio Acción": formatear_numero(linea[63:78], 6)
    }