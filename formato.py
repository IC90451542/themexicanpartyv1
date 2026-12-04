# formato.py

def formatear_numero(valor_crudo, num_decimales=2):
    """
    Convierte la cadena cruda de CONSAR (con ceros a la izquierda y sin punto)
    a un número real (float) para que Excel lo detecte como formato numérico.
    """
    valor_crudo = valor_crudo.strip()
    if not valor_crudo:
        return 0.0

    # Determinar el signo según la circular (el primer caracter puede ser '-')
    es_negativo = False
    if valor_crudo.startswith('-'):
        es_negativo = True
        numeros = valor_crudo[1:]
    else:
        numeros = valor_crudo

    try:
        if num_decimales > 0:
            # Asegurarnos de que haya suficientes dígitos para los decimales
            if len(numeros) <= num_decimales:
                numeros = numeros.zfill(num_decimales + 1)
            
            enteros = numeros[:-num_decimales]
            decimales = numeros[-num_decimales:]
            monto = float(f"{enteros}.{decimales}")
        else:
            # Caso para números enteros (como las acciones en circulación)
            monto = float(numeros)

        return -monto if es_negativo else monto
    except ValueError:
        # Si algo falla (ej. letras en el campo), regresamos el texto original
        return valor_crudo