import os
import gc
import re
import tempfile
import warnings
from datetime import date, timedelta

import numpy as np
import pandas as pd
import streamlit as st
import xlsxwriter
from xlsxwriter.utility import xl_col_to_name

from vector import leer_archivos, generar_cartera_concatenada
from matrices import leer_y_concatenar_matrices
from activo_VaR_300 import calcular_activos_var

warnings.filterwarnings("ignore", category=UserWarning)

st.set_page_config(page_title="Motor VaR & Escenarios Fijos", layout="wide")

MAPEO_ACOP = {
    "Siefore Básica de Pensiones": "COPPEL0C",
    "Siefore Básica 60-64": "ACOP604C",
    "Siefore Básica 65-69": "ACOP659C",
    "Siefore Básica 70-74": "ACOP704C",
    "Siefore Básica 75-79": "ACOP759C",
    "Siefore Básica 80-84": "ACOP804C",
    "Siefore Básica 85-89": "ACOP859C",
    "Siefore Básica 90-94": "ACOP904C",
    "Siefore Básica 95-99": "ACOP959C",
    "Siefore Inicial": "ACOPINIC",
}

ORDEN_OFICIAL = [
    "ACOP604C", "ACOP659C", "ACOP704C", "ACOP759C", "ACOP804C",
    "ACOP859C", "ACOP904C", "ACOP959C", "ACOPINIC", "COPPEL0C",
]

# Clave: (prefijo_esperado, subcadena_a_excluir, grupo, ejemplo_nombre)
PATRONES_VALMER = {
    "deuda_consar": ("Deuda_Transpuesta_", "126", "CONSAR VaR", "Deuda_Transpuesta_YYYYMMDD.zip"),
    "acc_consar": ("Transpuesta_ACC_", None, "CONSAR VaR", "Transpuesta_ACC_YYYYMMDD.zip"),
    "ind_consar": ("Transpuesta_INDICES_", None, "CONSAR VaR", "Transpuesta_INDICES_YYYYMMDD.zip"),
    "der_consar": ("Transpuesta_DERIV_COPPEL_", None, "CONSAR VaR", "Transpuesta_DERIV_COPPEL_YYYYMMDD.zip"),
    "deuda_ef": ("Matriz_Deuda_EF_Trans_", None, "Escenarios Fijos", "Matriz_Deuda_EF_Trans_YYYYMMDD.zip"),
    "acc_ef": ("Matriz_Acc_EF_Trans_", None, "Escenarios Fijos", "Matriz_Acc_EF_Trans_YYYYMMDD.zip"),
    "ind_ef": ("Matriz_Ind_EF_Trans_", None, "Escenarios Fijos", "Matriz_Ind_EF_Trans_YYYYMMDD.zip"),
    "der_ef": ("Transpuesta_DERIV_EF_COPPEL_", None, "Escenarios Fijos", "Transpuesta_DERIV_EF_COPPEL_YYYYMMDD.zip"),
}


def truncar_6_decimales(valor):
    return np.trunc(valor * 100000000) / 100000000


def clasificar_archivos(archivos_subidos):
    txt_0300 = []
    txt_0314 = []
    zips_valmer = {}

    for archivo in archivos_subidos or []:
        nombre = archivo.name
        nombre_lower = nombre.lower()

        if nombre_lower.endswith(".0300"):
            txt_0300.append(archivo)
        elif nombre_lower.endswith(".0314"):
            txt_0314.append(archivo)
        elif nombre_lower.endswith(".zip"):
            for clave, (prefijo, excluir, _, _) in PATRONES_VALMER.items():
                if nombre_lower.startswith(prefijo.lower()):
                    if excluir and excluir.lower() in nombre_lower:
                        continue
                    zips_valmer[clave] = archivo
                    break

    return txt_0300, txt_0314, zips_valmer


def detectar_fecha_desde_zips(zips_valmer):
    for archivo in zips_valmer.values():
        match = re.search(r"(\d{8})", archivo.name)
        if match:
            s = match.group(1)
            try:
                return date(int(s[:4]), int(s[4:6]), int(s[6:8]))
            except ValueError:
                pass
    return date.today() - timedelta(days=1)


def ejecutar_motor_streamlit(txt_files, zips_valmer, fecha_eval):
    fecha_str = fecha_eval.strftime("%Y-%m-%d")
    fechaval = fecha_eval.strftime("%Y%m%d")
    nombre_excel = f"Workspace_VaR_Completo_{fechaval}.xlsx"

    with tempfile.TemporaryDirectory() as tmp_dir:
        rutas_txt = []
        for f in txt_files:
            ruta = os.path.join(tmp_dir, f.name)
            with open(ruta, "wb") as out:
                out.write(f.getvalue())
            rutas_txt.append(ruta)

        st.write("1. Extrayendo posición y calculando Activo VaR...")
        datos_leidos = leer_archivos(rutas_txt)
        cartera_total = generar_cartera_concatenada(datos_leidos)

        df_cartera = pd.DataFrame(
            cartera_total, columns=["Portafolio", "TV_EMI_SER", "Titulos", "VTM", "Origen"]
        )
        df_cartera["Titulos"] = df_cartera["Titulos"].astype(np.float64)
        df_cartera["VTM"] = df_cartera["VTM"].astype(np.float64)
        datos_activos = calcular_activos_var(rutas_txt, df_cartera)

        # Set de tickers para filtrar las matrices al vuelo
        tickers_permitidos = set()
        for ticker in df_cartera["TV_EMI_SER"].dropna().astype(str).str.strip().unique():
            tickers_permitidos.add(ticker)
            partes = ticker.split("_")
            if len(partes) == 4:
                tickers_permitidos.add(f"{partes[0]}_{partes[1]}_{partes[2]}")

        st.write("2. Leyendo y filtrando matrices Valmer (CONSAR VaR)...")
        dfs_consar = []
        for clave in ["deuda_consar", "acc_consar", "ind_consar", "der_consar"]:
            zips_valmer[clave].seek(0)
            dfs_consar.append(
                leer_y_concatenar_matrices(zips_valmer[clave], tickers_permitidos=tickers_permitidos)
            )
        matriz_global = pd.concat(dfs_consar, axis=1)
        matriz_global = matriz_global.loc[:, ~matriz_global.columns.duplicated()]
        del dfs_consar
        gc.collect()

        st.write("3. Leyendo y filtrando matrices Valmer (Escenarios Fijos)...")
        zips_valmer["deuda_ef"].seek(0)
        df_deuda_ef = leer_y_concatenar_matrices(zips_valmer["deuda_ef"], tickers_permitidos=tickers_permitidos)
        zips_valmer["acc_ef"].seek(0)
        df_acc_ef = leer_y_concatenar_matrices(zips_valmer["acc_ef"], tickers_permitidos=tickers_permitidos)
        zips_valmer["ind_ef"].seek(0)
        df_ind_ef = leer_y_concatenar_matrices(zips_valmer["ind_ef"], tickers_permitidos=tickers_permitidos)
        zips_valmer["der_ef"].seek(0)
        df_der_ef = leer_y_concatenar_matrices(zips_valmer["der_ef"], tickers_permitidos=tickers_permitidos)

        columnas_derivados_ef = set(df_der_ef.columns)
        matriz_ef = pd.concat([df_deuda_ef, df_acc_ef, df_ind_ef, df_der_ef], axis=1)
        matriz_ef = matriz_ef.loc[:, ~matriz_ef.columns.duplicated()]
        del df_deuda_ef, df_acc_ef, df_ind_ef, df_der_ef
        gc.collect()

        columnas_valmer = set(matriz_global.columns) | set(matriz_ef.columns)

        def mapear_ticker_valmer(ticker):
            if ticker in columnas_valmer:
                return ticker
            partes = str(ticker).split("_")
            if len(partes) == 4:
                ticker_base = f"{partes[0]}_{partes[1]}_{partes[2]}"
                if ticker_base in columnas_valmer:
                    return ticker_base
            return ticker

        df_cartera["TV_Valmer"] = df_cartera["TV_EMI_SER"].apply(mapear_ticker_valmer)
        df_cartera["Unidades para VaR"] = np.where(
            df_cartera["TV_EMI_SER"].str.startswith("1R"), 0.0, df_cartera["Titulos"]
        )

        st.write(f"4. Calculando métricas y armando '{nombre_excel}'...")
        ruta_excel_tmp = os.path.join(tmp_dir, nombre_excel)
        todos_los_portafolios = df_cartera["Portafolio"].unique()
        resultados_globales = {}
        detalle_siefores = {}

        with pd.ExcelWriter(ruta_excel_tmp, engine="xlsxwriter") as writer:
            workbook = writer.book

            formato_title = workbook.add_format({"bold": True, "font_size": 14, "font_color": "#1F497D"})
            formato_subtitle = workbook.add_format({"font_size": 11, "italic": True, "font_color": "#595959"})
            formato_header = workbook.add_format({"bg_color": "#1F497D", "font_color": "white", "bold": True, "align": "center", "border": 1})
            formato_ctr = workbook.add_format({"align": "center", "border": 1})
            formato_moneda = workbook.add_format({"num_format": "$#,##0.00", "border": 1})
            formato_titulos = workbook.add_format({"num_format": "#,##0.0000", "border": 1, "bg_color": "#EBF5FB", "bold": True})
            formato_delta = workbook.add_format({"num_format": "0.00000000", "border": 1})
            formato_alerta = workbook.add_format({"bg_color": "#FFF2CC", "bold": True, "num_format": "$#,##0.00"})
            formato_alerta_pct = workbook.add_format({"bg_color": "#FFF2CC", "bold": True, "num_format": "0.000000%"})

            ws_var = workbook.add_worksheet("VaR")
            ws_var.set_column("A:A", 14)
            ws_var.set_column("B:B", 18)
            ws_var.set_column("C:C", 15)
            ws_var.set_column("D:G", 18)

            ws_var.write("A1", "-VaR & Escenarios Fijos-", formato_title)
            ws_var.write("A2", "Afore Coppel - Análisis Independiente de Métricas", formato_subtitle)
            ws_var.write("A3", fecha_str, formato_subtitle)

            headers_resumen = [
                "Siefore", "Activo VaR", "Escenario",
                "CONSAR VaR", "VaR Esc. Fijos", "CVaR Esc. Fijos", "Dif. CVaR EF",
            ]
            for col, h in enumerate(headers_resumen):
                ws_var.write(4, col, h, formato_header)

            for port in todos_los_portafolios:
                df_port = df_cartera[df_cartera["Portafolio"] == port].copy()
                codigo_acop = MAPEO_ACOP.get(port, port)
                if df_port.empty:
                    continue

                def mapear_a_componente(row):
                    if row["TV_EMI_SER"] == "*C_MXPUSD_FIX":
                        origen = str(row["Origen"])
                        if "Líquido Caja" in origen:
                            return "*C_MXPUSD_FIX_Liq_Caja(308)"
                        elif "Líquido Tránsito" in origen:
                            return "*C_MXPUSD_FIX_Liq_Transito(309)"
                        elif "Colateral" in origen:
                            return "*C_MXPUSD_FIX_Colateral(308)"
                        elif "Excedente" in origen:
                            return "*C_MXPUSD_FIX_Excedente(308)"
                        return f"*C_MXPUSD_FIX_{origen}"
                    return row["TV_Valmer"]

                df_port["Desglose_Posicion"] = df_port.apply(mapear_a_componente, axis=1)

                origen_texto = df_port["Origen"].astype(str).str.upper()
                es_reporto = origen_texto.str.contains("REPORTO", na=False)
                es_otro_indirecto = (
                    origen_texto.str.contains("301", na=False)
                    | origen_texto.str.contains("305", na=False)
                    | origen_texto.str.contains("306", na=False)
                    | origen_texto.str.contains("PRESTAMO", na=False)
                    | origen_texto.str.contains("PRÉSTAMO", na=False)
                )
                es_indirecto_total = es_reporto | es_otro_indirecto
                df_port.loc[es_indirecto_total, "Unidades para VaR"] = 0.0

                instrumentos_con_reporto = df_port[es_reporto]["TV_EMI_SER"].unique()
                es_directo_con_reporto = (~es_indirecto_total) & (
                    df_port["TV_EMI_SER"].isin(instrumentos_con_reporto)
                )
                df_port.loc[es_directo_con_reporto, "Unidades para VaR"] = 0.0

                # Hoja _Pos
                hoja_pos = f"{codigo_acop}_Pos"[:31]
                df_pos_export = df_port[
                    ["TV_EMI_SER", "Desglose_Posicion", "TV_Valmer", "Titulos", "Unidades para VaR", "VTM", "Origen"]
                ].copy()
                df_pos_export.to_excel(writer, sheet_name=hoja_pos, index=False)
                ws_pos = writer.sheets[hoja_pos]
                for col_num, value in enumerate(df_pos_export.columns):
                    ws_pos.write(0, col_num, value, formato_header)
                ws_pos.set_column("A:C", 25)
                ws_pos.set_column("D:E", 20, formato_titulos)
                ws_pos.set_column("F:F", 20, formato_moneda)
                ws_pos.set_column("G:G", 50)

                # Cálculo VaR CONSAR
                vector_unidades_matriz = df_port.groupby("TV_Valmer")["Unidades para VaR"].sum()

                columnas_matriz_port = {}
                for comp in vector_unidades_matriz.index:
                    if comp in matriz_global.columns:
                        columnas_matriz_port[comp] = matriz_global[comp]

                if not columnas_matriz_port:
                    continue

                matriz_port = pd.DataFrame(columnas_matriz_port, index=matriz_global.index)
                titulos_port = vector_unidades_matriz.reindex(matriz_port.columns).fillna(0.0)

                pnl_escenarios = matriz_port.mul(titulos_port, axis=1).sum(axis=1)
                pnl_ordenado_con_id = pnl_escenarios.sort_values(ascending=True)

                if len(pnl_ordenado_con_id) >= 26:
                    escenario_26_val = pnl_ordenado_con_id.iloc[25]
                    id_escenario_real = pnl_ordenado_con_id.index[25]
                else:
                    escenario_26_val = pnl_ordenado_con_id.min()
                    id_escenario_real = pnl_ordenado_con_id.index[0]

                datos_contables = datos_activos.get(port, {})
                activo_var = datos_contables.get("Activo VaR (Denominador)", 1.0)
                var_porcentaje = abs(escenario_26_val / activo_var) if activo_var != 0 else 0.0
                escenario_texto = (
                    id_escenario_real.strftime("%Y-%m-%d")
                    if hasattr(id_escenario_real, "strftime")
                    else str(id_escenario_real)
                )

                # Cálculo Escenarios Fijos
                cols_ef_match = [c for c in vector_unidades_matriz.index if c in matriz_ef.columns]
                if cols_ef_match:
                    matriz_ef_port = matriz_ef[cols_ef_match]
                    titulos_ef_port = vector_unidades_matriz.reindex(cols_ef_match).fillna(0.0)

                    pnl_ef_total = matriz_ef_port.mul(titulos_ef_port, axis=1).sum(axis=1).sort_values(ascending=True)
                    var_ef_pct = abs(pnl_ef_total.iloc[25] / activo_var) if len(pnl_ef_total) >= 26 else abs(pnl_ef_total.min() / activo_var)
                    cvar_ef_pct = abs(pnl_ef_total.iloc[:26].mean() / activo_var) if len(pnl_ef_total) >= 26 else abs(pnl_ef_total.mean() / activo_var)

                    cols_ef_sin_der = [c for c in cols_ef_match if c not in columnas_derivados_ef]
                    if cols_ef_sin_der:
                        pnl_ef_sin_der = matriz_ef[cols_ef_sin_der].mul(titulos_ef_port[cols_ef_sin_der], axis=1).sum(axis=1).sort_values(ascending=True)
                        cvar_ef_sin_der_pct = abs(pnl_ef_sin_der.iloc[:26].mean() / activo_var) if len(pnl_ef_sin_der) >= 26 else abs(pnl_ef_sin_der.mean() / activo_var)
                        dif_cvar_ef_pct = max(0.0, cvar_ef_pct - cvar_ef_sin_der_pct)
                    else:
                        dif_cvar_ef_pct = 0.0
                else:
                    var_ef_pct, cvar_ef_pct, dif_cvar_ef_pct = 0.0, 0.0, 0.0

                resultados_globales[codigo_acop] = {
                    "Activo": activo_var,
                    "Escenario": escenario_texto,
                    "VaR": var_porcentaje,
                    "VaR_EF": var_ef_pct,
                    "CVaR_EF": cvar_ef_pct,
                    "Dif_CVaR_EF": dif_cvar_ef_pct,
                }

                # Hoja _Mat
                hoja_mat = f"{codigo_acop}_Mat"[:31]
                ws_mat = workbook.add_worksheet(hoja_mat)
                n_tickers = len(matriz_port.columns)
                ws_mat.set_column("A:A", 35)
                ws_mat.set_column("B:B", 20)
                ws_mat.set_column("C:C", 18)
                ws_mat.set_column("D:D", 22)

                ws_mat.write(0, 0, "POSICIÓN (Agrupada)", formato_header)
                ws_mat.write(0, 1, "UNIDADES VaR", formato_header)
                ws_mat.write(0, 2, "FECHA ESCENARIO", formato_header)
                ws_mat.write(0, 3, "VECTOR PNL (FORMULADO)", formato_header)

                for i, ticker in enumerate(matriz_port.columns):
                    ws_mat.write(i + 1, 0, ticker, formato_ctr)
                    ws_mat.write(i + 1, 1, titulos_port[ticker], formato_titulos)

                col_matriz_start_idx = 4
                col_matriz_end_idx = col_matriz_start_idx + n_tickers - 1
                letra_matriz_start = xl_col_to_name(col_matriz_start_idx)
                letra_matriz_end = xl_col_to_name(col_matriz_end_idx)
                ws_mat.set_column(f"{letra_matriz_start}:{letra_matriz_end}", 16, formato_delta)

                for c, ticker in enumerate(matriz_port.columns):
                    ws_mat.write(0, col_matriz_start_idx + c, ticker, formato_header)

                for r, fecha_idx in enumerate(matriz_port.index):
                    row_excel = r + 1
                    fecha_row_str = fecha_idx.strftime("%Y-%m-%d") if hasattr(fecha_idx, "strftime") else str(fecha_idx)
                    ws_mat.write(row_excel, 2, fecha_row_str, formato_ctr)
                    r_excel_num = row_excel + 1
                    formula_mmult = f"=MMULT({letra_matriz_start}{r_excel_num}:{letra_matriz_end}{r_excel_num}, $B$2:$B${n_tickers + 1})"
                    ws_mat.write_formula(row_excel, 3, formula_mmult, formato_moneda)
                    for c in range(n_tickers):
                        ws_mat.write(row_excel, col_matriz_start_idx + c, matriz_port.iloc[r, c], formato_delta)

                # Hoja _PnL
                hoja_pnl = f"{codigo_acop}_PnL"[:31]
                indices_formateados = [
                    idx.strftime("%Y-%m-%d") if hasattr(idx, "strftime") else str(idx)
                    for idx in pnl_ordenado_con_id.index
                ]
                df_pnl_output = pd.DataFrame({
                    "Ranking_Peor": np.arange(1, len(pnl_ordenado_con_id) + 1),
                    "Fecha_Escenario": indices_formateados,
                    "PnL_Total": pnl_ordenado_con_id.values,
                })
                df_pnl_output.to_excel(writer, sheet_name=hoja_pnl, index=False)
                ws_pnl = writer.sheets[hoja_pnl]
                for col_num, value in enumerate(["Ranking_Peor", "Fecha_Escenario", "PnL_Total"]):
                    ws_pnl.write(0, col_num, value, formato_header)
                ws_pnl.set_column("A:B", 18)
                ws_pnl.set_column("C:C", 25, formato_moneda)
                ws_pnl.set_row(26, None, formato_alerta)

                # Hoja _Res
                hoja_res = f"{codigo_acop}_Res"[:31]
                ws_res = workbook.add_worksheet(hoja_res)
                ws_res.set_column("A:A", 38)
                ws_res.set_column("B:C", 25)
                ws_res.write(0, 0, "MÉTRICA GLOBAL Y CONTABLE", formato_header)
                ws_res.write(0, 1, "VALOR", formato_header)
                ws_res.write(1, 0, "Activo VaR (Denominador Puro)", formato_header)
                ws_res.write(1, 1, activo_var, formato_header)
                ws_res.write(3, 0, f"PnL Escenario Detectado ({escenario_texto}) ($)", formato_alerta)
                ws_res.write(3, 1, escenario_26_val, formato_alerta)
                ws_res.write(4, 0, "CONSAR VaR CALCULADO (%)", formato_alerta)
                ws_res.write(4, 1, var_porcentaje, formato_alerta_pct)
                ws_res.write(5, 0, "VaR Escenarios Fijos (%)", formato_alerta)
                ws_res.write(5, 1, var_ef_pct, formato_alerta_pct)
                ws_res.write(6, 0, "CVaR Escenarios Fijos (%)", formato_alerta)
                ws_res.write(6, 1, cvar_ef_pct, formato_alerta_pct)
                ws_res.write(7, 0, "Diferencial CVaR Escenarios Fijos (%)", formato_alerta)
                ws_res.write(7, 1, dif_cvar_ef_pct, formato_alerta_pct)

                # Guardar detalle para mostrar en la interfaz de Streamlit
                df_res_ind = pd.DataFrame([
                    {"Métrica": "Activo Oficial (304)", "Valor": f"${datos_contables.get('Activo Oficial (304)', 0.0):,.2f}"},
                    {"Métrica": "Monto Estructurados (1R)", "Valor": f"${datos_contables.get('Monto Estructurados', 0.0):,.2f}"},
                    {"Métrica": "Activo VaR (Denominador Puro)", "Valor": f"${activo_var:,.2f}"},
                    {"Métrica": f"PnL Escenario #26 ({escenario_texto})", "Valor": f"${escenario_26_val:,.2f}"},
                    {"Métrica": "CONSAR VaR Calculado", "Valor": f"{var_porcentaje * 100:.6f}%"},
                    {"Métrica": "VaR Escenarios Fijos", "Valor": f"{var_ef_pct * 100:.6f}%"},
                    {"Métrica": "CVaR Escenarios Fijos", "Valor": f"{cvar_ef_pct * 100:.6f}%"},
                    {"Métrica": "Diferencial CVaR Escenarios Fijos", "Valor": f"{dif_cvar_ef_pct * 100:.6f}%"},
                ])

                detalle_siefores[codigo_acop] = {
                    "nombre_largo": port,
                    "resumen_ind": df_res_ind,
                    "df_pos": df_pos_export,
                    "df_pnl": df_pnl_output,
                }

            # Hoja Resumen Global
            fila_actual = 5
            filas_ui = []
            for acop_id in ORDEN_OFICIAL:
                if acop_id in resultados_globales:
                    datos = resultados_globales[acop_id]
                    bg = "#F9FBFD" if fila_actual % 2 == 0 else "#FFFFFF"
                    f_lbl = workbook.add_format({"border": 1, "bg_color": bg})
                    f_ctr = workbook.add_format({"align": "center", "border": 1, "bg_color": bg})
                    f_pct = workbook.add_format({"num_format": "0.000000%", "border": 1, "align": "right", "bg_color": bg})
                    f_mon = workbook.add_format({"num_format": "$#,##0.00", "border": 1, "align": "right", "bg_color": bg})

                    v_var = truncar_6_decimales(datos["VaR"])
                    v_var_ef = truncar_6_decimales(datos["VaR_EF"])
                    v_cvar_ef = truncar_6_decimales(datos["CVaR_EF"])
                    v_dif_ef = truncar_6_decimales(datos["Dif_CVaR_EF"])

                    ws_var.write(fila_actual, 0, acop_id, f_lbl)
                    ws_var.write(fila_actual, 1, datos["Activo"], f_mon)
                    ws_var.write(fila_actual, 2, datos["Escenario"], f_ctr)
                    ws_var.write(fila_actual, 3, v_var, f_pct)
                    ws_var.write(fila_actual, 4, v_var_ef, f_pct)
                    ws_var.write(fila_actual, 5, v_cvar_ef, f_pct)
                    ws_var.write(fila_actual, 6, v_dif_ef, f_pct)
                    fila_actual += 1

                    filas_ui.append({
                        "Siefore": acop_id,
                        "Activo VaR": datos["Activo"],
                        "Escenario": datos["Escenario"],
                        "CONSAR VaR (%)": v_var * 100,
                        "VaR Esc. Fijos (%)": v_var_ef * 100,
                        "CVaR Esc. Fijos (%)": v_cvar_ef * 100,
                        "Dif. CVaR EF (%)": v_dif_ef * 100,
                    })

        with open(ruta_excel_tmp, "rb") as f_excel:
            excel_bytes = f_excel.read()

    return pd.DataFrame(filas_ui), detalle_siefores, excel_bytes, nombre_excel


# ==========================================
# INTERFAZ STREAMLIT
# ==========================================
st.title("Motor VaR & Escenarios Fijos")
st.caption("Afore Coppel — Carga los insumos del día T-1 para calcular métricas y generar el Workspace Excel.")

archivos = st.file_uploader(
    "Arrastra o selecciona aquí todos los archivos requeridos (.0300, .0314 y los 8 .zip de Valmer)",
    accept_multiple_files=True,
)

txt_0300, txt_0314, zips_valmer = clasificar_archivos(archivos)
fecha_sugerida = detectar_fecha_desde_zips(zips_valmer)

# --- PANEL VISIBLE DE TODOS LOS ARCHIVOS ESPERADOS ---
with st.expander("Lista de archivos esperados y estado de carga", expanded=True):
    col_pos, col_consar, col_ef = st.columns(3)

    with col_pos:
        st.markdown("**1. Insumos de Cartera (CONSAR)**")
        ico_300 = "✅" if len(txt_0300) > 0 else "⬜"
        ico_314 = "✅" if len(txt_0314) > 0 else "⬜"
        st.write(f"{ico_300} **`*.0300`** — Posición y Activo 304 ({len(txt_0300)} cargados)")
        st.write(f"{ico_314} **`*.0314`** — Derivados ({len(txt_0314)} cargados)")
        if txt_0300 or txt_0314:
            with st.popover("Ver archivos .0300 / .0314 detectados"):
                for f in sorted(txt_0300 + txt_0314, key=lambda x: x.name):
                    st.write(f"- `{f.name}`")

    with col_consar:
        st.markdown("**2. Matrices Valmer — CONSAR VaR (4 ZIPs)**")
        for clave in ["deuda_consar", "acc_consar", "ind_consar", "der_consar"]:
            _, _, _, ejemplo = PATRONES_VALMER[clave]
            if clave in zips_valmer:
                st.write(f"✅ `{zips_valmer[clave].name}`")
            else:
                st.write(f"⬜ `{ejemplo}`")

    with col_ef:
        st.markdown("**3. Matrices Valmer — Escenarios Fijos (4 ZIPs)**")
        for clave in ["deuda_ef", "acc_ef", "ind_ef", "der_ef"]:
            _, _, _, ejemplo = PATRONES_VALMER[clave]
            if clave in zips_valmer:
                st.write(f"✅ `{zips_valmer[clave].name}`")
            else:
                st.write(f"⬜ `{ejemplo}`")

col_fecha, col_btn = st.columns([1, 2])
with col_fecha:
    fecha_eval = st.date_input("Fecha de evaluación (T-1)", value=fecha_sugerida)

faltantes_zip = [PATRONES_VALMER[k][3] for k in PATRONES_VALMER if k not in zips_valmer]
listo = len(txt_0300) > 0 and len(faltantes_zip) == 0

with col_btn:
    st.write("")
    st.write("")
    ejecutar = st.button("Ejecutar Motor VaR", type="primary", disabled=not listo, use_container_width=True)

if len(txt_0300) > 0 and len(txt_0314) == 0:
    st.warning("No se detectaron archivos `.0314` (derivados). Si las Siefores tienen derivados, agrégalos antes de ejecutar.")

if ejecutar:
    with st.status("Procesando cálculo de VaR...", expanded=True) as status:
        try:
            df_resumen, detalle_siefores, excel_bytes, nombre_excel = ejecutar_motor_streamlit(
                txt_0300 + txt_0314, zips_valmer, fecha_eval
            )
            st.session_state["df_resumen"] = df_resumen
            st.session_state["detalle_siefores"] = detalle_siefores
            st.session_state["excel_bytes"] = excel_bytes
            st.session_state["nombre_excel"] = nombre_excel
            status.update(label="¡Cálculo completado con éxito!", state="complete")
        except Exception as e:
            status.update(label="Ocurrió un error en el proceso", state="error")
            st.exception(e)

# ==========================================
# VISUALIZACIÓN DE TABLAS DE RESULTADOS
# ==========================================
if "df_resumen" in st.session_state:
    st.divider()

    col_tit, col_dl = st.columns([2, 1])
    with col_tit:
        st.subheader("Resultados del Cálculo")
    with col_dl:
        st.download_button(
            label=f"Descargar {st.session_state['nombre_excel']}",
            data=st.session_state["excel_bytes"],
            file_name=st.session_state["nombre_excel"],
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            use_container_width=True,
        )

    tab_global, tab_detalle = st.tabs(["Resumen Global (VaR)", "Detalle por Siefore (_Res, _PnL, _Pos)"])

    with tab_global:
        st.dataframe(
            st.session_state["df_resumen"].style.format({
                "Activo VaR": "${:,.2f}",
                "CONSAR VaR (%)": "{:.6f}%",
                "VaR Esc. Fijos (%)": "{:.6f}%",
                "CVaR Esc. Fijos (%)": "{:.6f}%",
                "Dif. CVaR EF (%)": "{:.6f}%",
            }),
            use_container_width=True,
            hide_index=True,
        )

    with tab_detalle:
        detalle = st.session_state["detalle_siefores"]
        siefores_disp = [s for s in ORDEN_OFICIAL if s in detalle] + [
            s for s in detalle if s not in ORDEN_OFICIAL
        ]

        if siefores_disp:
            siefore_sel = st.selectbox(
                "Selecciona una Siefore para inspeccionar sus tablas:",
                siefores_disp,
                format_func=lambda x: f"{x} — {detalle[x]['nombre_largo']}",
            )
            info_s = detalle[siefore_sel]

            c_res, c_pnl = st.columns([1, 1.3])
            with c_res:
                st.markdown(f"**Resumen Individual (`{siefore_sel}_Res`)**")
                st.dataframe(info_s["resumen_ind"], use_container_width=True, hide_index=True)

            with c_pnl:
                st.markdown(f"**Ranking de Escenarios PnL (`{siefore_sel}_PnL`)**")

                def resaltar_escenario_26(row):
                    if row["Ranking_Peor"] == 26:
                        return ["background-color: #FFF2CC; font-weight: bold"] * len(row)
                    return [""] * len(row)

                st.dataframe(
                    info_s["df_pnl"]
                    .style.apply(resaltar_escenario_26, axis=1)
                    .format({"PnL_Total": "${:,.2f}"}),
                    use_container_width=True,
                    hide_index=True,
                    height=360,
                )

            st.markdown(f"**Posición Detallada (`{siefore_sel}_Pos`)**")
            filtro_ticker = st.text_input(
                "Filtrar por instrumento, ticker Valmer u origen:",
                key="filtro_pos_ticker",
                placeholder="Ej. MXPUSD, REPORTO, BONOS...",
            )
            df_pos_mostrar = info_s["df_pos"]
            if filtro_ticker:
                mask = (
                    df_pos_mostrar["TV_EMI_SER"].astype(str).str.contains(filtro_ticker, case=False, na=False)
                    | df_pos_mostrar["TV_Valmer"].astype(str).str.contains(filtro_ticker, case=False, na=False)
                    | df_pos_mostrar["Origen"].astype(str).str.contains(filtro_ticker, case=False, na=False)
                )
                df_pos_mostrar = df_pos_mostrar[mask]

            st.dataframe(
                df_pos_mostrar.style.format({
                    "Titulos": "{:,.4f}",
                    "Unidades para VaR": "{:,.4f}",
                    "VTM": "${:,.2f}",
                }),
                use_container_width=True,
                hide_index=True,
            )