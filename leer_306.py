# leer_306_prestamo.py
from formato import formatear_numero

def procesar_306_prestamo(linea):
    """
    Procesa el Detalle 6 (Registro 306) - Desglose de Valores en Préstamo.
    Archivo: .0300 (Financiero)
    """
    return {
        "Tipo Valor": linea[31:35].strip(),  # Posición 32 a 35 [cite: 574]
        "Emisora": linea[35:42].strip(),     # Posición 36 a 42 [cite: 575]
        "Serie": linea[42:49].strip(),       # Posición 43 a 49 [cite: 576]
        
        # Longitud 12, 0 decimales (Posición 72 a 83) 
        "Cantidad de Títulos": formatear_numero(linea[71:83], 0), 
        
        # Valor inicial total de mercado. Longitud 14 enteros, 2 decimales (Posición 99 a 114) 
        "Valor Total Mercado": formatear_numero(linea[98:114], 2) 
    }