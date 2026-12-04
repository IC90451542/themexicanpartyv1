# leer_301.py
from formato import formatear_numero

def procesar_301(linea):
    """
    Procesa el Detalle 1 (Registro 301) - Desglose de Valores en Reporto.
    Archivo: .0300 (Financiero)
    """
    return {
        "Tipo Valor": linea[31:35].strip(),  # Posición 32 a 35 [cite: 521]
        "Emisora": linea[35:42].strip(),     # Posición 36 a 42 [cite: 522]
        "Serie": linea[42:49].strip(),       # Posición 43 a 49 [cite: 523]
        
        # Longitud 12, 0 decimales (Posición 72 a 83) 
        "Cantidad de Títulos": formatear_numero(linea[71:83], 0), 
        
        # Valor Razonable (Mercado). Longitud 14 enteros, 2 decimales (Posición 153 a 168) 
        "Valor Total Mercado": formatear_numero(linea[152:168], 2) 
    }