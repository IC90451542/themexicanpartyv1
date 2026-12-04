# catalogos.py


DIVISAS = {
    "01": "MXP (peso mexicano)",
    "02": "USD (dólar estadounidense)",
    "03": "UDI (unidad de inversión)",
    "06": "JPY (yen japonés)",
    "07": "EUR (euro)",
    "08": "AUD (dólar australiano)",
    "09": "CAD (dólar canadiense)",
    "10": "CHF (franco suizo)",
    "11": "GBP (libra esterlina)",
    "12": "HKD (dólar de Hong Kong)",
    "13": "DKK (corona danesa)",
    "14": "SEK (corona sueca)",
    "15": "NOK (corona noruega)",
    "16": "BRL (real brasileño)",
    "17": "ILS (nuevo séquel israelí)",
    "18": "CLP (peso chileno)",
    "19": "INR (rupia india)",
    "20": "CNY (yuan chino)",
    "21": "PLN (zloty polaco)",
    "22": "CZK (corona checa)",
    "23": "HUF (forinto húngaro)",
    "24": "RON (leu rumano)",
    "25": "LVL (lats letón)",
    "26": "LTL (litas lituano)",
    "27": "EEK (corona estonia)",
    "28": "BGN (lev búlgaro)",
    "29": "ISK (corona islandesa)",
    "30": "COP (peso colombiano)",
    "31": "KRW (won surcoreano)",
    "32": "PEN (sol peruano)",
    "33": "SGD (dólar singapurense)",
    "34": "SAR (rial saudí)",
    "35": "AED (dirham de EAU)",
    "36": "IDR (rupia indonesia)",
    "99": "OTR (otra divisa)"
}

TIPOS_DEPOSITO = {
    "1": "Depósitos en instituciones financieras",
    "2": "Depósitos con custodios",
    "3": "Depósitos con socios liquidadores",
    "4": "Depósitos en cámara de compensación",
    "5": "Depósitos en garantía OTC"
}

TIPOS_OPERACION = {
    "1": "Flujo neto de entrada",
    "2": "Flujo neto de salida"
}

PORTAFOLIOS = {
    "000090": "Siefore Básica de Pensiones",
    "001000": "Siefore Inicial",
    "001955": "Siefore Básica 55-59",
    "001960": "Siefore Básica 60-64",
    "001965": "Siefore Básica 65-69",
    "001970": "Siefore Básica 70-74",
    "001975": "Siefore Básica 75-79",
    "001980": "Siefore Básica 80-84",
    "001985": "Siefore Básica 85-89",
    "001990": "Siefore Básica 90-94",
    "001995": "Siefore Básica 95-99"
}

# --- NUEVOS CATÁLOGOS DE LA CIRCULAR 19-33 ---

CALIFICADORAS = {
    "000": "No Aplica / Otra",
    "1": "Standard & Poor's",
    "001": "Standard & Poor's",
    "4": "Fitch México",
    "004": "Fitch México",
    "5": "Moody's de México",
    "005": "Moody's de México",
    "6": "HR Ratings de México",
    "006": "HR Ratings de México",
    "7": "Verum",
    "007": "Verum",
    "99": "Otra"
}

CALIFICACIONES = {
    # --- Escala Local (Largo Plazo) ---
    "1000": "AAA (Local)", "1001": "AA+ (Local)", "1002": "AA (Local)", "1003": "AA- (Local)",
    "1004": "A+ (Local)", "1005": "A (Local)", "1006": "A- (Local)", "1007": "BBB+ (Local)",
    "1008": "BBB (Local)", "1009": "BBB- (Local)", "1010": "BB+ (Local)", "1011": "BB (Local)",
    "1012": "BB- (Local)", "1013": "B+ (Local)", "1014": "B (Local)", "1015": "B- (Local)",
    "1016": "CCC+ (Local)", "1017": "CCC (Local)", "1018": "CCC- (Local)", "1019": "CC (Local)",
    "1020": "C (Local)", "1021": "D (Local)",
    
    # --- Escala Local (Corto Plazo) ---
    "1022": "Nivel 1+ (CP Local)", "1023": "Nivel 1 (CP Local)", "1024": "Nivel 2 (CP Local)", 
    "1025": "Nivel 3 (CP Local)", "1026": "Nivel 4 (CP Local)", "1027": "Nivel 5 (CP Local)", 
    "1056": "D (CP Local)",

    # --- Escala Global (Largo Plazo) ---
    "1028": "AAA (Global)", "1029": "AA+ (Global)", "1030": "AA (Global)", "1031": "AA- (Global)",
    "1032": "A+ (Global)", "1033": "A (Global)", "1034": "A- (Global)", "1035": "BBB+ (Global)",
    "1036": "BBB (Global)", "1037": "BBB- (Global)", "1038": "BB+ (Global)", "1039": "BB (Global)",
    "1040": "BB- (Global)", "1041": "B+ (Global)", "1042": "B (Global)", "1043": "B- (Global)",
    "1044": "CCC+ (Global)", "1045": "CCC (Global)", "1046": "CCC- (Global)", "1047": "CC (Global)",
    "1048": "C (Global)", "1049": "D (Global)",

    # --- Escala Global (Corto Plazo) ---
    "1050": "Nivel 1+ (CP Global)", "1051": "Nivel 1 (CP Global)", "1052": "Nivel 2 (CP Global)", 
    "1053": "Nivel 3 (CP Global)", "1054": "Nivel 4 (CP Global)", "1055": "Nivel 5 (CP Global)",
    
    "0000": "N/A"
}

PAISES = {
    "00": "No aplica", "01": "Alemania", "1": "Alemania", "02": "Australia", "2": "Australia", 
    "03": "Austria", "3": "Austria", "04": "Bélgica", "4": "Bélgica", 
    "05": "Canadá", "5": "Canadá", "08": "Estados Unidos", "8": "Estados Unidos",
    "10": "Francia", "12": "Holanda", "16": "Japón", "18": "México", "21": "Reino Unido",
    "22": "Suiza", "33": "Brasil", "34": "China", "36": "Otro", "39": "Chile", "42": "Colombia", "45": "Perú"
}

TIPO_INSTRUMENTO = {
    "01": "Bono Cupón Cero", "1": "Bono Cupón Cero",
    "02": "Bono Tasa Fija", "2": "Bono Tasa Fija",
    "03": "Bono Tasa Fija Amortizable", "3": "Bono Tasa Fija Amortizable",
    "04": "Bono Tasa Flotante", "4": "Bono Tasa Flotante",
    "05": "Bono Tasa Flotante Amortizable", "5": "Bono Tasa Flotante Amortizable",
    "06": "Acciones", "6": "Acciones",
    "07": "ETF", "7": "ETF",
    "08": "Nota Estructurada", "8": "Nota Estructurada",
    "09": "Trackers", "9": "Trackers",
    "10": "Efectivo", 
    "11": "Otro", 
    "12": "Inversión Tercerizada", 
    "13": "Estructura a Subyacente", 
    "14": "Fondo Mutuo"
}