import os
from leer_304 import procesar_304
from catalogos import PORTAFOLIOS

# Claves regulatorias de instrumentos estructurados que se restan del Activo Total
CLAVES_ESTRUCTURADOS = ["1R"]

def calcular_activos_var(lista_archivos, df_cartera):
    activos_oficiales = {}
    
    # 1. Extraer el Activo Oficial (Capital Contable) directamente del detalle 304
    for archivo in lista_archivos:
        nombre_base = os.path.basename(archivo)
        if not nombre_base.endswith(".0300"): 
            continue
            
        partes = nombre_base.split("_")
        if len(partes) < 4: 
            continue
            
        cod_p = partes[3].split(".")[0]
        port_trad = PORTAFOLIOS.get(cod_p, f"Port. {cod_p}")
        
        try:
            with open(archivo, 'r', encoding='utf-8') as f:
                for linea in f:
                    if linea.startswith("304"):
                        info = procesar_304(linea)
                        if info:
                            try: 
                                activo = float(info.get("Capital Contable", 0.0))
                            except: 
                                activo = 0.0
                            activos_oficiales[port_trad] = activo
                        break  # Solo hay un registro 304 por archivo, leemos y salimos
        except Exception as e:
            print(f"Error leyendo 304 en {nombre_base}: {e}")
            
    # 2. Calcular los montos contables por cada portafolio
    resultados_activos = {}
    todos_los_portafolios = df_cartera["Portafolio"].unique()
    
    for port in todos_los_portafolios:
        activo_oficial = activos_oficiales.get(port, 0.0)
        
        # Filtramos la cartera correspondiente a este portafolio
        df_port = df_cartera[df_cartera["Portafolio"] == port]
        vtm_total_cartera = df_port["VTM"].sum()
        
        # Identificamos el VTM total de las notas estructuradas
        condicion_est = df_port["TV_EMI_SER"].str.split('_').str[0].isin(CLAVES_ESTRUCTURADOS)
        monto_est = df_port.loc[condicion_est, "VTM"].sum()
        
        # Fórmulas regulatorias CONSAR
        activo_var = activo_oficial - monto_est
        pasivos_otros = activo_oficial - vtm_total_cartera
        
        resultados_activos[port] = {
            "Activo Oficial (304)": activo_oficial,
            "Monto Estructurados": monto_est,
            "Activo VaR (Denominador)": activo_var,
            "Pasivos y Otros (Neteo)": pasivos_otros
        }
        
    return resultados_activos