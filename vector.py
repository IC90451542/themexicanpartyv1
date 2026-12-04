import os
import pandas as pd
from catalogos import PORTAFOLIOS 

from leer_301 import procesar_301
from leer_303 import procesar_303
from leer_305 import procesar_305
from leer_306 import procesar_306_prestamo 
from leer_308 import procesar_308
from leer_309 import procesar_309
from leer_0314 import ENRUTADOR_DERIVADOS

def obtener_prioridad_portafolio(p):
    return p 

ENRUTADOR_LECTORES = {
    "301": procesar_301,
    "303": procesar_303, 
    "305": procesar_305,
    "306": procesar_306_prestamo,
    "308": procesar_308,
    "309": procesar_309
}

def leer_archivos(lista_archivos):
    resultados = []
    for archivo in lista_archivos:
        nombre_base = os.path.basename(archivo)
        ext = os.path.splitext(nombre_base)[1]
        
        try:
            with open(archivo, 'r', encoding='utf-8') as f:
                for linea in f:
                    prefijo = linea[:3]
                    
                    if ext == ".0300" and prefijo in ENRUTADOR_LECTORES:
                        info = ENRUTADOR_LECTORES[prefijo](linea) 
                        if info: 
                            resultados.append((nombre_base, prefijo, info))
                        
                    elif ext == ".0314" and prefijo in ENRUTADOR_DERIVADOS:
                        info = ENRUTADOR_DERIVADOS[prefijo](linea)
                        if info:
                            resultados.append((nombre_base, f"{prefijo}_0314", info))
                        
        except Exception as e:
            print(f"Error leyendo {nombre_base}: {e}")
            
    return resultados

def generar_cartera_concatenada(resultados):
    cartera_agrupada = {}
    
    reg_validos = ["301", "303", "305", "306", "308", "309",
                   "301_0314", "302_0314", "303_0314", "304_0314", "306_0314"]
    
    for archivo, tipo, info in resultados:
        if tipo not in reg_validos or not isinstance(info, dict):
            continue
            
        partes = archivo.split("_")
        cod_p = partes[3].split(".")[0]
        port_trad = PORTAFOLIOS.get(cod_p, f"Port. {cod_p}")
        
        tv_emi_ser = ""
        titulos = 0.0
        monto_mercado = 0.0
        origen = ""

        if tipo == "301":
            tv_emi_ser = f"{info.get('Tipo Valor', '')}_{info.get('Emisora', '')}_{info.get('Serie', '')}"
            origen = "Detalle 301 - Valores en Reporto"
            try: titulos = float(info.get("Cantidad de Títulos", 0.0))
            except: titulos = 0.0
            try: monto_mercado = float(info.get("Valor Total Mercado", 0.0))
            except: monto_mercado = 0.0

        elif tipo == "303":
            tv_emi_ser = f"{info.get('Tipo Valor', '')}_{info.get('Emisora', '')}_{info.get('Serie', '')}"
            origen = "Detalle 303 - Posición Directa"
            try: titulos = float(info.get("Cantidad de Títulos", 0.0))
            except: titulos = 0.0
            try: monto_mercado = float(info.get("Valor Total Mercado", 0.0))
            except: monto_mercado = 0.0
            
        elif tipo == "305":
            tipo_inv = str(info.get("Tipo Inversión", "")).strip()
            tv_emi_ser = f"{info.get('Tipo Valor', '')}_{info.get('Emisora', '')}_{info.get('Serie', '')}"
            if tipo_inv in ["1", "01"]: continue 
            elif tipo_inv == "6": origen = "Detalle 305 - Préstamo de Valores"
            else: origen = f"Detalle 305 - Indirecta (Tipo Inv: {tipo_inv})"
                
            try: titulos = float(info.get("Cantidad de Títulos", 0.0))
            except: titulos = 0.0
            try: monto_mercado = float(info.get("Valor Total Mercado", 0.0))
            except: monto_mercado = 0.0

        elif tipo == "306":
            tv_emi_ser = f"{info.get('Tipo Valor', '')}_{info.get('Emisora', '')}_{info.get('Serie', '')}"
            origen = "Detalle 306 - Préstamo de Valores (.0300)"
            try: titulos = float(info.get("Cantidad de Títulos", 0.0))
            except: titulos = 0.0
            try: monto_mercado = float(info.get("Valor Total Mercado", 0.0))
            except: monto_mercado = 0.0

        elif tipo == "308":
            divisa = str(info.get("Divisa", "")).strip().upper()
            tipo_deposito = str(info.get("Clave Tipo Depósito", "")).strip()
            
            if tipo_deposito in ["1", "2"]:
                origen = f"Detalle 308 - USD Líquido Caja (Tipo Dep: {tipo_deposito})"
            elif tipo_deposito == "3":
                origen = f"Detalle 308 - USD Excedente Derivados (Tipo Dep: {tipo_deposito})"
            elif tipo_deposito in ["4", "5"]:
                origen = f"Detalle 308 - USD Colateral Derivados (Tipo Dep: {tipo_deposito})"
            else:
                origen = f"Detalle 308 - USD Otro (Tipo Dep: {tipo_deposito})"
                
            try: titulos = float(info.get("Monto en Divisa", 0.0))
            except: titulos = 0.0
            try: monto_mercado = float(info.get("Monto MXN", 0.0))
            except: monto_mercado = 0.0
            
            es_dolar = any(k in divisa for k in ["USD", "02", "2", "DÓLAR", "DOLAR"])
            es_euro = any(k in divisa for k in ["EUR", "07", "7", "EURO"])

            if es_dolar: 
                tv_emi_ser = "*C_MXPUSD_FIX"
            elif es_euro: 
                tv_emi_ser = "*C_MXPEUR_EUR"
            else: 
                continue 

        elif tipo == "309":
            divisa = str(info.get("Divisa del Flujo", "")).strip().upper()
            tipo_op = str(info.get("Tipo Operación", "")).strip().upper()
            
            signo = -1.0 if any(k in tipo_op for k in ["2", "VENTA", "EGRESO", "SALIDA"]) else 1.0
            
            origen = f"Detalle 309 - USD Líquido Tránsito (Op: {tipo_op})"
            
            try: titulos_abs = float(info.get("Monto en Divisa", 0.0))
            except: titulos_abs = 0.0
            try: monto_mercado_abs = float(info.get("Monto por Liquidar (MXN)", 0.0))
            except: monto_mercado_abs = 0.0
            
            titulos = titulos_abs * signo
            monto_mercado = monto_mercado_abs * signo
            
            es_dolar = any(k in divisa for k in ["USD", "02", "2", "DÓLAR", "DOLAR"])
            es_euro = any(k in divisa for k in ["EUR", "07", "7", "EURO"])

            if es_dolar: 
                tv_emi_ser = "*C_MXPUSD_FIX"
            elif es_euro: 
                tv_emi_ser = "*C_MXPEUR_EUR"
            else: 
                continue

        elif tipo.endswith("_0314"):
            tv_emi_ser = f"{info.get('Tipo Valor', '')}_{info.get('Subyacente', '')}_{info.get('Serie', '')}"
            origen = f"Detalle 0314 - Derivado ({tipo})"
            try: titulos = float(info.get("Contratos", 0))
            except: titulos = 0.0
            try: monto_mercado = float(info.get("Valor Total Mercado", 0.0))
            except: monto_mercado = 0.0
            
        if not tv_emi_ser:
            continue

        llave = (port_trad, tv_emi_ser, origen)
        if llave not in cartera_agrupada:
            cartera_agrupada[llave] = {"titulos": 0.0, "monto_mercado": 0.0}
            
        cartera_agrupada[llave]["titulos"] += titulos
        cartera_agrupada[llave]["monto_mercado"] += monto_mercado

    cartera_final = []
    puertos_unicos = set([p for p, _, _ in cartera_agrupada.keys()])
    puertos_ordenados = sorted(list(puertos_unicos), key=obtener_prioridad_portafolio)
    
    for port in puertos_ordenados:
        items_puerto = []
        for (p, tv_emi_ser, orig), sumas in cartera_agrupada.items():
            if p == port:
                vtm = sumas["monto_mercado"]
                tit = sumas["titulos"]
                if round(tit, 4) != 0.0 or round(vtm, 2) != 0.0:
                    items_puerto.append((p, tv_emi_ser, tit, vtm, orig))
                        
        items_puerto.sort(key=lambda x: (x[1], x[4]))
        cartera_final.extend(items_puerto)
            
    return cartera_final