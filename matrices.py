import gc
import zipfile
import pandas as pd
import numpy as np


def leer_y_concatenar_matrices(zip_source, excel_filename=None, tickers_permitidos=None):
    """
    Lee un archivo .zip de Valmer (desde ruta en disco o archivo subido en Streamlit),
    filtra las filas hoja por hoja al vuelo para ahorrar RAM y devuelve la matriz
    transpuesta lista para multiplicar contra los títulos de la cartera.
    """
    hojas_filtradas = []
    indices_validos = None
    instrumentos_validos = None

    with zipfile.ZipFile(zip_source, "r") as z:
        # Si no se especifica el nombre del Excel, toma automáticamente el .xls/.xlsx del ZIP
        if excel_filename is None:
            candidatos = [
                n for n in z.namelist()
                if n.lower().endswith((".xls", ".xlsx")) and not n.startswith("__MACOSX")
            ]
            if not candidatos:
                raise FileNotFoundError("No se encontró ningún archivo Excel dentro del ZIP.")
            excel_filename = candidatos[0]

        with z.open(excel_filename) as f:
            with pd.ExcelFile(f) as xls:
                for nombre_hoja in xls.sheet_names:
                    hoja = xls.parse(nombre_hoja)

                    if "Instrumento" in hoja.columns:
                        hoja["Instrumento"] = hoja["Instrumento"].astype(str).str.strip()

                        if tickers_permitidos is not None:
                            mask = hoja["Instrumento"].isin(tickers_permitidos)
                            indices_validos = hoja.index[mask]
                            hoja = hoja.loc[mask].copy()
                        else:
                            indices_validos = hoja.index

                        instrumentos_validos = hoja["Instrumento"]
                        hoja = hoja.set_index("Instrumento")

                    elif instrumentos_validos is not None and indices_validos is not None:
                        # Para hojas adicionales que no repiten la columna 'Instrumento'
                        idx_comun = hoja.index.intersection(indices_validos)
                        hoja = hoja.loc[idx_comun].copy()
                        hoja.index = instrumentos_validos.loc[idx_comun].values

                    hoja = hoja[~hoja.index.duplicated(keep="first")]
                    hojas_filtradas.append(hoja)
                    del hoja

    # Libera la memoria del archivo Excel original antes de concatenar
    gc.collect()

    if not hojas_filtradas:
        return pd.DataFrame()

    df = pd.concat(hojas_filtradas, axis=1, join="outer")
    del hojas_filtradas
    df = df.loc[:, ~df.columns.duplicated()]

    if df.empty:
        return pd.DataFrame()

    # Transponemos para que los nombres de los instrumentos sean las columnas
    df = df.T

    # Limpieza de columnas de control de las matrices
    cols_to_drop = ["Precio Teorico", "Precio Vector", "ISIN"]
    df = df.drop(columns=[c for c in cols_to_drop if c in df.columns], errors="ignore")

    # 1. Asegurar que el índice sean fechas válidas (borra filas basura o subtotales)
    df.index = pd.to_datetime(df.index.astype(str), errors="coerce", format="mixed")
    df = df[df.index.notna()]

    # 2. Forzar todos los Delta P a formato numérico puro de alta precisión
    df = df.apply(pd.to_numeric, errors="coerce").astype(np.float64)

    # 3. Sustituir instrumentos sin precio en algún escenario con 0.0
    df = df.fillna(0.0)

    gc.collect()
    return df