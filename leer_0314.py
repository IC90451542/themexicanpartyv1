from formato import formatear_numero

def procesar_0314_301(linea):
    """Forwards"""
    try: contratos = float(formatear_numero(linea[218:232], 0))
    except: contratos = 0.0
    
    return {
        "Tipo Valor": linea[31:35].strip(), 
        "Subyacente": linea[35:42].strip(), 
        "Serie": linea[42:48].strip(),
        "Contratos": contratos, # <-- Solo contratos limpios
        "Valor Total Mercado": 0.0
    }

def procesar_0314_302(linea):
    """Futuros"""
    try: contratos_abs = float(formatear_numero(linea[246:260], 0))
    except: contratos_abs = 0.0
    
    signo = -1.0 if "2" in linea[141:144].strip() else 1.0
    
    return {
        "Tipo Valor": linea[31:35].strip(), 
        "Subyacente": linea[35:42].strip(), 
        "Serie": linea[42:48].strip(),
        "Contratos": contratos_abs * signo, # <-- Contratos con signo de Compra/Venta
        "Valor Total Mercado": 0.0 
    }

def procesar_0314_303(linea):
    """Opciones"""
    try: contratos_abs = float(formatear_numero(linea[261:275], 0))
    except: contratos_abs = 0.0
    try: delta = float(formatear_numero(linea[562:570], 2))
    except: delta = 1.0
    
    signo = -1.0 if "2" in linea[235:238].strip() else 1.0
    
    return {
        "Tipo Valor": linea[31:35].strip(), 
        "Subyacente": linea[35:42].strip(), 
        "Serie": linea[42:48].strip(),
        "Contratos": (contratos_abs * delta) * signo, # <-- Contratos ajustados por Delta
        "Valor Total Mercado": 0.0
    }

def procesar_0314_304(linea):
    """Swaps (El Nocional ya viene integrado en el VTM de Valmer, Contrato = 1)"""
    return {
        "Tipo Valor": linea[31:35].strip(), 
        "Subyacente": linea[35:42].strip(), 
        "Serie": linea[42:48].strip(),
        "Contratos": 1, 
        "Valor Total Mercado": formatear_numero(linea[304:318], 2)
    }

ENRUTADOR_DERIVADOS = {
    "301": procesar_0314_301, 
    "302": procesar_0314_302, 
    "303": procesar_0314_303, 
    "304": procesar_0314_304
}