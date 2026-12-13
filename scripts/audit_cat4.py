import csv
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from backend.app.routers.admin import clean_import_record

EXCEL_PATH = r"C:\Users\USER\.gemini\antigravity\brain\dffbab59-05aa-439e-89fb-b46363d3a8eb\.user_uploaded\media_1797134002819_3d089b55.xlsx"
CSV_PATH = os.path.join(BASE_DIR, "data_cat4.csv")

# Official values from D.S. N° 004-2017-MINAM, Páginas 9-10 (Normas Legales págs. 18-19)
OFFICIAL_CAT4 = {
    # FÍSICOS- QUÍMICOS
    "Aceites y Grasas (MEH)": {"unit": "mg/L", "E1": 5.0, "E2_CS": 5.0, "E2_S": 5.0, "E3_EST": 5.0, "E3_MAR": 5.0},
    "Cianuro Libre": {"unit": "mg/L", "E1": 0.0052, "E2_CS": 0.0052, "E2_S": 0.0052, "E3_EST": 0.001, "E3_MAR": 0.001},
    "Color": {"unit": "Color verdadero Escala Pt/Co", "E1": "20 (a)", "E2_CS": "20 (a)", "E2_S": "20 (a)", "E3_EST": None, "E3_MAR": None},
    "Clorofila A": {"unit": "mg/L", "E1": 0.008, "E2_CS": None, "E2_S": None, "E3_EST": None, "E3_MAR": None},
    "Conductividad": {"unit": "(µS/cm)", "E1": 1000.0, "E2_CS": 1000.0, "E2_S": 1000.0, "E3_EST": None, "E3_MAR": None},
    "Demanda Bioquímica de Oxígeno (DBO5)": {"unit": "mg/L", "E1": 5.0, "E2_CS": 10.0, "E2_S": 10.0, "E3_EST": 15.0, "E3_MAR": 10.0},
    "Fenoles": {"unit": "mg/L", "E1": 2.56, "E2_CS": 2.56, "E2_S": 2.56, "E3_EST": 5.8, "E3_MAR": 5.8},
    "Fósforo total": {"unit": "mg/L", "E1": 0.035, "E2_CS": 0.05, "E2_S": 0.05, "E3_EST": 0.124, "E3_MAR": 0.062},
    "Nitratos (NO3-)": {"unit": "mg/L", "E1": 13.0, "E2_CS": 13.0, "E2_S": 13.0, "E3_EST": 200.0, "E3_MAR": 200.0},
    "Amoniaco Total (NH3)": {"unit": "mg/L", "E1": "(1)", "E2_CS": "(1)", "E2_S": "(1)", "E3_EST": "(2)", "E3_MAR": "(2)"},
    "Nitrógeno Total": {"unit": "mg/L", "E1": 0.315, "E2_CS": None, "E2_S": None, "E3_EST": None, "E3_MAR": None},
    "Oxígeno Disuelto (valor mínimo)": {"unit": "mg/L", "E1": ">= 5", "E2_CS": ">= 5", "E2_S": ">= 5", "E3_EST": ">= 4", "E3_MAR": ">= 4"},
    "Potencial de Hidrógeno (pH)": {"unit": "Unidad de pH", "E1": "6.5 - 9.0", "E2_CS": "6.5 - 9.0", "E2_S": "6.5 - 9.0", "E3_EST": "6.8 - 8.5", "E3_MAR": "6.8 - 8.5"},
    "Sólidos Suspendidos Totales": {"unit": "mg/L", "E1": 25.0, "E2_CS": 100.0, "E2_S": 400.0, "E3_EST": 100.0, "E3_MAR": 30.0},
    "Sulfuros": {"unit": "mg/L", "E1": 0.002, "E2_CS": 0.002, "E2_S": 0.002, "E3_EST": 0.002, "E3_MAR": 0.002},
    "Temperatura": {"unit": "°C", "E1": "Δ3", "E2_CS": "Δ3", "E2_S": "Δ3", "E3_EST": "Δ2", "E3_MAR": "Δ2"},

    # INORGÁNICOS
    "Antimonio": {"unit": "mg/L", "E1": 0.64, "E2_CS": 0.64, "E2_S": 0.64, "E3_EST": None, "E3_MAR": None},
    "Arsénico": {"unit": "mg/L", "E1": 0.15, "E2_CS": 0.15, "E2_S": 0.15, "E3_EST": 0.036, "E3_MAR": 0.036},
    "Bario": {"unit": "mg/L", "E1": 0.7, "E2_CS": 0.7, "E2_S": 1.0, "E3_EST": 1.0, "E3_MAR": None},
    "Cadmio Disuelto": {"unit": "mg/L", "E1": 0.00025, "E2_CS": 0.00025, "E2_S": 0.00025, "E3_EST": 0.0088, "E3_MAR": 0.0088},
    "Cobre": {"unit": "mg/L", "E1": 0.1, "E2_CS": 0.1, "E2_S": 0.1, "E3_EST": 0.05, "E3_MAR": 0.05},
    "Cromo VI": {"unit": "mg/L", "E1": 0.011, "E2_CS": 0.011, "E2_S": 0.011, "E3_EST": 0.05, "E3_MAR": 0.05},
    "Mercurio": {"unit": "mg/L", "E1": 0.0001, "E2_CS": 0.0001, "E2_S": 0.0001, "E3_EST": 0.0001, "E3_MAR": 0.0001},
    "Níquel": {"unit": "mg/L", "E1": 0.052, "E2_CS": 0.052, "E2_S": 0.052, "E3_EST": 0.0082, "E3_MAR": 0.0082},
    "Plomo": {"unit": "mg/L", "E1": 0.0025, "E2_CS": 0.0025, "E2_S": 0.0025, "E3_EST": 0.0081, "E3_MAR": 0.0081},
    "Selenio": {"unit": "mg/L", "E1": 0.005, "E2_CS": 0.005, "E2_S": 0.005, "E3_EST": 0.071, "E3_MAR": 0.071},
    "Talio": {"unit": "mg/L", "E1": 0.0008, "E2_CS": 0.0008, "E2_S": 0.0008, "E3_EST": None, "E3_MAR": None},
    "Zinc": {"unit": "mg/L", "E1": 0.12, "E2_CS": 0.12, "E2_S": 0.12, "E3_EST": 0.081, "E3_MAR": 0.081},

    # ORGÁNICOS
    "Hidrocarburos Totales de Petróleo": {"unit": "mg/L", "E1": 0.5, "E2_CS": 0.5, "E2_S": 0.5, "E3_EST": 0.5, "E3_MAR": 0.5},
    "Hexaclorobutadieno": {"unit": "mg/L", "E1": 0.0006, "E2_CS": 0.0006, "E2_S": 0.0006, "E3_EST": 0.0006, "E3_MAR": 0.0006},
    "Benceno": {"unit": "mg/L", "E1": 0.05, "E2_CS": 0.05, "E2_S": 0.05, "E3_EST": 0.05, "E3_MAR": 0.05},
    "Benzo(a)Pireno": {"unit": "mg/L", "E1": 0.0001, "E2_CS": 0.0001, "E2_S": 0.0001, "E3_EST": 0.0001, "E3_MAR": 0.0001},
    "Antraceno": {"unit": "mg/L", "E1": 0.0004, "E2_CS": 0.0004, "E2_S": 0.0004, "E3_EST": 0.0004, "E3_MAR": 0.0004},
    "Fluoranteno": {"unit": "mg/L", "E1": 0.001, "E2_CS": 0.001, "E2_S": 0.001, "E3_EST": 0.001, "E3_MAR": 0.001},
    "Bifenilos Policlorados (PCB)": {"unit": "mg/L", "E1": 0.000014, "E2_CS": 0.000014, "E2_S": 0.000014, "E3_EST": 0.00003, "E3_MAR": 0.00003},

    # PLAGUICIDAS
    "Malatión": {"unit": "mg/L", "E1": 0.0001, "E2_CS": 0.0001, "E2_S": 0.0001, "E3_EST": 0.0001, "E3_MAR": 0.0001},
    "Paratión": {"unit": "mg/L", "E1": 0.000013, "E2_CS": 0.000013, "E2_S": 0.000013, "E3_EST": None, "E3_MAR": None},
    "Aldrín": {"unit": "mg/L", "E1": 0.000004, "E2_CS": 0.000004, "E2_S": 0.000004, "E3_EST": None, "E3_MAR": None},
    "Clordano": {"unit": "mg/L", "E1": 0.0000043, "E2_CS": 0.0000043, "E2_S": 0.0000043, "E3_EST": 0.000004, "E3_MAR": 0.000004},
    "DDT (Suma de 4,4'-DDD y 4,4'-DDE)": {"unit": "mg/L", "E1": 0.000001, "E2_CS": 0.000001, "E2_S": 0.000001, "E3_EST": 0.000001, "E3_MAR": 0.000001},
    "Dieldrín": {"unit": "mg/L", "E1": 0.000056, "E2_CS": 0.000056, "E2_S": 0.000056, "E3_EST": 0.0000019, "E3_MAR": 0.0000019},
    "Endosulfán": {"unit": "mg/L", "E1": 0.000056, "E2_CS": 0.000056, "E2_S": 0.000056, "E3_EST": 0.0000087, "E3_MAR": 0.0000087},
    "Endrin": {"unit": "mg/L", "E1": 0.000036, "E2_CS": 0.000036, "E2_S": 0.000036, "E3_EST": 0.0000023, "E3_MAR": 0.0000023},
    "Heptacloro": {"unit": "mg/L", "E1": 0.0000038, "E2_CS": 0.0000038, "E2_S": 0.0000038, "E3_EST": 0.0000036, "E3_MAR": 0.0000036},
    "Heptacloro Epóxido": {"unit": "mg/L", "E1": 0.0000038, "E2_CS": 0.0000038, "E2_S": 0.0000038, "E3_EST": 0.0000036, "E3_MAR": 0.0000036},
    "Lindano": {"unit": "mg/L", "E1": 0.00095, "E2_CS": 0.00095, "E2_S": 0.00095, "E3_EST": None, "E3_MAR": None},
    "Pentaclorofenol (PCP)": {"unit": "mg/L", "E1": 0.001, "E2_CS": 0.001, "E2_S": 0.001, "E3_EST": 0.001, "E3_MAR": 0.001},
    "Aldicarb": {"unit": "mg/L", "E1": 0.001, "E2_CS": 0.001, "E2_S": 0.001, "E3_EST": 0.00015, "E3_MAR": 0.00015},

    # MICROBIOLÓGICO
    "Coliformes Termotolerantes": {"unit": "NMP/100 ml", "E1": 1000.0, "E2_CS": 2000.0, "E2_S": 2000.0, "E3_EST": 1000.0, "E3_MAR": 2000.0},
}

# Official Tabla N° 1 (Page 8, PDF)
OFFICIAL_TABLA_1 = {
    # (Temp, pH): val
    (0, 6.0): 231, (0, 6.5): 73.0, (0, 7.0): 23.1, (0, 7.5): 7.32, (0, 8.0): 2.33, (0, 8.5): 0.749, (0, 9.0): 0.250, (0, 10.0): 0.042,
    (5, 6.0): 153, (5, 6.5): 48.3, (5, 7.0): 15.3, (5, 7.5): 4.84, (5, 8.0): 1.54, (5, 8.5): 0.502, (5, 9.0): 0.172, (5, 10.0): 0.034,
    (10, 6.0): 102, (10, 6.5): 32.4, (10, 7.0): 10.3, (10, 7.5): 3.26, (10, 8.0): 1.04, (10, 8.5): 0.343, (10, 9.0): 0.121, (10, 10.0): 0.029,
    (15, 6.0): 69.7, (15, 6.5): 22.0, (15, 7.0): 6.98, (15, 7.5): 2.22, (15, 8.0): 0.715, (15, 8.5): 0.239, (15, 9.0): 0.089, (15, 10.0): 0.026,
    (20, 6.0): 48.0, (20, 6.5): 15.2, (20, 7.0): 4.82, (20, 7.5): 1.54, (20, 8.0): 0.499, (20, 8.5): 0.171, (20, 9.0): 0.067, (20, 10.0): 0.024,
    (25, 6.0): 33.5, (25, 6.5): 10.6, (25, 7.0): 3.37, (25, 7.5): 1.08, (25, 8.0): 0.354, (25, 8.5): 0.125, (25, 9.0): 0.053, (25, 10.0): 0.022,
    (30, 6.0): 23.7, (30, 6.5): 7.50, (30, 7.0): 2.39, (30, 7.5): 0.767, (30, 8.0): 0.256, (30, 8.5): 0.094, (30, 9.0): 0.043, (30, 10.0): 0.021,
}

# Official Tabla N° 2 (Page 10, PDF) -> Salinity -> pH -> list of 8 values for Temp [0, 5, 10, 15, 20, 25, 30, 35]
OFFICIAL_TABLA_2 = {
    10: {
        7.0: [41.00, 29.00, 20.00, 14.00, 9.40, 6.60, 4.40, 3.10],
        7.2: [26.00, 18.00, 12.00, 8.70, 5.90, 4.10, 2.80, 2.00],
        7.4: [17.00, 12.00, 7.80, 5.30, 3.70, 2.60, 1.80, 1.20],
        7.6: [10.00, 7.20, 5.00, 3.40, 2.40, 1.70, 1.20, 0.84],
        7.8: [6.60, 4.70, 3.10, 2.20, 1.50, 1.10, 0.75, 0.53],
        8.0: [4.10, 2.90, 2.00, 1.40, 0.97, 0.69, 0.47, 0.34],
        8.2: [2.70, 1.80, 1.30, 0.87, 0.62, 0.44, 0.31, 0.23],
        8.4: [1.70, 1.20, 0.81, 0.56, 0.41, 0.29, 0.21, 0.16],
        8.6: [1.10, 0.75, 0.53, 0.37, 0.27, 0.20, 0.15, 0.11],
        8.8: [0.69, 0.50, 0.34, 0.25, 0.18, 0.14, 0.11, 0.08],
        9.0: [0.44, 0.31, 0.23, 0.17, 0.13, 0.10, 0.08, 0.07],
    },
    20: {
        7.0: [44.00, 30.00, 21.00, 14.00, 9.70, 6.60, 4.70, 3.10],
        7.2: [27.00, 19.00, 13.00, 9.00, 6.20, 4.40, 3.00, 2.10],
        7.4: [18.00, 12.00, 8.10, 5.60, 4.10, 2.70, 1.90, 1.30],
        7.6: [11.00, 7.50, 5.30, 3.40, 2.50, 1.70, 1.20, 0.84],
        7.8: [6.90, 4.70, 3.40, 2.30, 1.60, 1.10, 0.78, 0.53],
        8.0: [4.40, 3.00, 2.10, 1.50, 1.00, 0.72, 0.50, 0.34],
        8.2: [2.80, 1.90, 1.30, 0.94, 0.66, 0.47, 0.31, 0.24],
        8.4: [1.80, 1.20, 0.84, 0.59, 0.44, 0.30, 0.22, 0.16],
        8.6: [1.10, 0.78, 0.56, 0.41, 0.28, 0.20, 0.15, 0.12],
        8.8: [0.72, 0.50, 0.37, 0.26, 0.19, 0.14, 0.11, 0.08],
        9.0: [0.47, 0.34, 0.24, 0.18, 0.13, 0.10, 0.08, 0.07],
    },
    30: {
        7.0: [47.00, 31.00, 22.00, 15.00, 11.00, 7.20, 5.00, 3.40],
        7.2: [29.00, 20.00, 14.00, 9.70, 6.60, 4.70, 3.10, 2.20],
        7.4: [19.00, 13.00, 8.70, 5.90, 4.10, 2.90, 2.00, 1.40],
        7.6: [12.00, 8.10, 5.60, 3.70, 3.10, 1.80, 1.30, 0.90],
        7.8: [7.50, 5.00, 3.40, 2.40, 1.70, 1.20, 0.81, 0.56],
        8.0: [4.70, 3.10, 2.20, 1.60, 1.10, 0.75, 0.53, 0.37],
        8.2: [3.00, 2.10, 1.40, 1.00, 0.69, 0.50, 0.34, 0.25],
        8.4: [1.90, 1.30, 0.90, 0.62, 0.44, 0.31, 0.23, 0.17],
        8.6: [1.20, 0.84, 0.59, 0.41, 0.30, 0.22, 0.16, 0.12],
        8.8: [0.78, 0.53, 0.37, 0.27, 0.20, 0.15, 0.11, 0.09],
        9.0: [0.50, 0.34, 0.26, 0.19, 0.14, 0.11, 0.08, 0.07],
    },
}


def normalize_name(s):
    if not s:
        return ""
    for a, b in [("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("Á", "a"), ("É", "e"), ("Í", "i"), ("Ó", "o"), ("Ú", "u")]:
        s = s.replace(a, b)
    s = re.sub(r"[\s\-_]+", " ", s)
    return s.lower().strip()


def read_xlsx_sheet(xlsx_path, sheet_index):
    with zipfile.ZipFile(xlsx_path, "r") as z:
        ns = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        shared_strings = []
        if "xl/sharedStrings.xml" in z.namelist():
            ss_tree = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in ss_tree.findall("main:si", ns):
                texts = [t.text or "" for t in si.findall(".//main:t", ns)]
                shared_strings.append("".join(texts))

        s_tree = ET.fromstring(z.read(f"xl/worksheets/sheet{sheet_index}.xml"))
        rows = []
        for row in s_tree.findall(".//main:row", ns):
            row_dict = {}
            for c in row.findall("main:c", ns):
                col_ref = c.attrib.get("r")
                col_letter = re.match(r"([A-Z]+)", col_ref).group(1)
                c_type = c.attrib.get("t")
                v = c.find("main:v", ns)
                val = v.text if v is not None else None
                if c_type == "s" and val is not None:
                    val = shared_strings[int(val)]
                elif c_type == "inlineStr":
                    is_t = c.find(".//main:t", ns)
                    val = is_t.text if is_t is not None else None
                row_dict[col_letter] = val
            rows.append(row_dict)

    headers = rows[0]
    cols = sorted(headers.keys(), key=lambda x: (len(x), x))
    dict_rows = []
    for r in rows[1:]:
        dict_rows.append({headers[col]: (r.get(col) if r.get(col) is not None else "") for col in cols})
    return [headers[col] for col in cols], dict_rows


def run_audit():
    headers, rows_consolidado = read_xlsx_sheet(EXCEL_PATH, 1)
    _, rows_e1 = read_xlsx_sheet(EXCEL_PATH, 2)
    _, rows_e2_cs = read_xlsx_sheet(EXCEL_PATH, 3)
    _, rows_e2_s = read_xlsx_sheet(EXCEL_PATH, 4)
    _, rows_e3_est = read_xlsx_sheet(EXCEL_PATH, 5)
    _, rows_e3_mar = read_xlsx_sheet(EXCEL_PATH, 6)
    _, rows_aux_nh3 = read_xlsx_sheet(EXCEL_PATH, 7)

    with open(CSV_PATH, "r", encoding="utf-8") as f:
        rows_csv = list(csv.DictReader(f))

    print(f"Excel Consolidado: {len(rows_consolidado)} filas")
    print(f"Excel Hojas individuales: E1={len(rows_e1)}, E2_CS={len(rows_e2_cs)}, E2_S={len(rows_e2_s)}, E3_EST={len(rows_e3_est)}, E3_MAR={len(rows_e3_mar)} (Suma={len(rows_e1)+len(rows_e2_cs)+len(rows_e2_s)+len(rows_e3_est)+len(rows_e3_mar)})")
    print(f"CSV pegado por usuario: {len(rows_csv)} filas")
    print(f"Aux_Amoniaco_BD_Relacional: {len(rows_aux_nh3)} filas")

    if rows_consolidado == (rows_e1 + rows_e2_cs + rows_e2_s + rows_e3_est + rows_e3_mar):
        print("Consistencia Excel Consolidado == Hojas 2..6: 100% OK")
    else:
        print("ADVERTENCIA: Excel Consolidado difiere de Hojas 2..6!")

    if len(rows_csv) == len(rows_consolidado):
        diffs = sum(1 for a, b in zip(rows_csv, rows_consolidado) if a["Parámetro"] != b["Parámetro"] or a["Subcategoría"] != b["Subcategoría"])
        print(f"Consistencia CSV vs Excel Consolidado: {len(rows_csv)-diffs}/{len(rows_csv)} filas coinciden")

    issues = []
    warnings = []
    seen_pairs = set()
    counts = {"E1": 0, "E2_CS": 0, "E2_S": 0, "E3_EST": 0, "E3_MAR": 0}
    matched_by_sub = {k: set() for k in counts}

    for idx, r in enumerate(rows_consolidado, start=1):
        cleaned = clean_import_record(r)
        param = (cleaned.get("parameter_name") or "").strip()
        subcat = (cleaned.get("subcategory") or "").strip()
        unit = (cleaned.get("unit") or "").strip()
        val_text = cleaned.get("value_text")
        max_val = cleaned.get("max_value")
        min_val = cleaned.get("min_value")
        obs = (cleaned.get("observations") or "").strip()

        if "E1:" in subcat:
            sub_tag = "E1"
        elif "E2:" in subcat and "Costa y sierra" in subcat:
            sub_tag = "E2_CS"
        elif "E2:" in subcat and "Selva" in subcat:
            sub_tag = "E2_S"
        elif "E3:" in subcat and "Estuarios" in subcat:
            sub_tag = "E3_EST"
        elif "E3:" in subcat and "Marinos" in subcat:
            sub_tag = "E3_MAR"
        else:
            issues.append(f"Fila {idx}: Subcategoría no reconocida tras clean_import_record -> '{subcat}'")
            continue

        counts[sub_tag] += 1

        clean_param = re.sub(r"\s+\([a-z]\)$", "", param, flags=re.IGNORECASE).strip()
        norm_p = normalize_name(clean_param)

        matched_official = None
        for off_k in OFFICIAL_CAT4.keys():
            if normalize_name(off_k) == norm_p:
                matched_official = off_k
                break
        if not matched_official:
            issues.append(f"Fila {idx} [{sub_tag}]: Parámetro '{param}' no reconocido en norma oficial.")
            continue

        pair = (sub_tag, matched_official)
        if pair in seen_pairs:
            issues.append(f"Fila {idx} [{sub_tag}]: Parámetro duplicado '{param}'.")
        seen_pairs.add(pair)
        matched_by_sub[sub_tag].add(matched_official)

        expected_meta = OFFICIAL_CAT4[matched_official]
        expected_val = expected_meta.get(sub_tag)
        expected_unit = expected_meta["unit"]

        if expected_val is None:
            issues.append(f"Fila {idx} [{sub_tag}]: '{param}' tiene '**' (no aplica) en la norma oficial.")
            continue

        if normalize_name(unit) != normalize_name(expected_unit):
            warnings.append(f"Fila {idx} [{sub_tag}] {param}: Unidad '{unit}' vs oficial '{expected_unit}'")

        if isinstance(expected_val, (int, float)):
            actual_num = max_val if max_val is not None else min_val
            if actual_num is None:
                issues.append(f"Fila {idx} [{sub_tag}] {param}: Esperaba {expected_val}, pero num es None (texto={val_text})")
            else:
                rel_err = abs(actual_num - expected_val) / expected_val if expected_val != 0 else abs(actual_num)
                if rel_err > 1e-6:
                    issues.append(f"Fila {idx} [{sub_tag}] {param}: Valor discordante! Esperaba {expected_val}, obtuve {actual_num}")
        elif expected_val.startswith(">="):
            exp_min = float(expected_val.replace(">=", "").strip())
            if min_val != exp_min or max_val is not None:
                issues.append(f"Fila {idx} [{sub_tag}] {param}: Esperaba min={exp_min}, max=None; obtuve min={min_val}, max={max_val}")
        elif " - " in expected_val:
            p_min, p_max = [float(x.strip()) for x in expected_val.split("-")]
            if min_val != p_min or max_val != p_max:
                issues.append(f"Fila {idx} [{sub_tag}] {param}: Rango pH discordante! Esperaba {p_min}-{p_max}, obtuve {min_val}-{max_val}")
        elif expected_val == "20 (a)":
            if max_val != 20.0:
                issues.append(f"Fila {idx} [{sub_tag}] {param}: Valor numérico Color debería ser 20, obtuve {max_val}")
            warnings.append(f"Fila {idx} [{sub_tag}] {param}: Discrepancia normativa detectada correctamente (tabla=20 (a) vs nota al pie (a)=100 para aguas claras).")
        elif expected_val in ("(1)", "(2)"):
            expected_aux = "TABLA_AUX_NH3_T1" if expected_val == "(1)" else "TABLA_AUX_NH3_T2"
            if cleaned.get("special_condition") != expected_aux:
                issues.append(f"Fila {idx} [{sub_tag}] {param}: Condición especial '{cleaned.get('special_condition')}' != '{expected_aux}'")
        elif expected_val.startswith("Δ"):
            if expected_val not in (val_text or "") and expected_val.replace("Δ", "Δ ") not in (val_text or ""):
                issues.append(f"Fila {idx} [{sub_tag}] {param}: Temperatura sin {expected_val} ({val_text})")

    for sub_tag in counts:
        expected_set = {k for k, v in OFFICIAL_CAT4.items() if v[sub_tag] is not None}
        missing = expected_set - matched_by_sub[sub_tag]
        if missing:
            issues.append(f"Faltan parámetros oficiales en {sub_tag}: {missing}")

    # Audit Tabla 1 & Tabla 2 in Aux_Amoniaco_BD_Relacional
    t1_count = 0
    t2_count = 0
    t1_errors = []
    t2_errors = []
    temps_t2 = [0, 5, 10, 15, 20, 25, 30, 35]

    for row in rows_aux_nh3:
        tab = row.get("Tabla_Referencia", "")
        temp = float(row["Temperatura_C"])
        ph = float(row["pH"])
        val = float(row["ECA_Amoniaco_Total_NH3_mg_L"])
        if "1" in tab:
            t1_count += 1
            key = (int(temp), ph)
            exp = OFFICIAL_TABLA_1.get(key)
            if exp is None:
                t1_errors.append(f"Clave desconocida T1: {key}")
            elif abs(val - exp) > 1e-6:
                t1_errors.append(f"T1 {key}: esperaba {exp}, obtuve {val}")
        elif "2" in tab:
            t2_count += 1
            sal = int(float(row["Salinidad_g_kg"]))
            if sal not in OFFICIAL_TABLA_2 or ph not in OFFICIAL_TABLA_2[sal] or int(temp) not in temps_t2:
                t2_errors.append(f"Clave desconocida T2: sal={sal}, temp={temp}, ph={ph}")
            else:
                t_idx = temps_t2.index(int(temp))
                exp = OFFICIAL_TABLA_2[sal][ph][t_idx]
                if abs(val - exp) > 1e-6:
                    t2_errors.append(f"T2 (sal={sal}, T={temp}, pH={ph}): esperaba {exp}, obtuve {val}")

    print("\n==========================================")
    print("RESULTADOS AUDITORÍA CATEGORÍA 4")
    print("==========================================")
    print(f"Conteo por subcategoría: {counts} (Total={sum(counts.values())})")
    print(f"Incidencias graves en parámetros: {len(issues)}")
    print(f"Advertencias/notas de revisión: {len(warnings)}")
    for i in issues:
        print(" [ERROR]", i)
    for w in warnings:
        print(" [AVISO]", w)

    print("\n==========================================")
    print("AUDITORÍA TABLAS AUXILIARES DE AMONIACO")
    print("==========================================")
    print(f"Tabla N° 1 (esperadas 56): {t1_count} filas | Errores de valor: {len(t1_errors)}")
    for e in t1_errors:
        print(" [ERROR T1]", e)
    print(f"Tabla N° 2 (esperadas 264): {t2_count} filas | Errores de valor: {len(t2_errors)}")
    for e in t2_errors:
        print(" [ERROR T2]", e)

    print("\n==========================================")
    print("VERIFICACIÓN DE COMPATIBILIDAD BACKEND (clean_import_record)")
    print("==========================================")
    cleaned_all = [clean_import_record(r) for r in rows_consolidado]
    print("Subcategorías canónicas:", sorted(set(c.get("subcategory") for c in cleaned_all)))
    print("Tipos de límite generados:", sorted(set(c.get("limit_type") for c in cleaned_all)))
    print("Registros sin unidad:", sum(1 for c in cleaned_all if not c.get("unit")))
    print("Registros sin value_text:", sum(1 for c in cleaned_all if not c.get("value_text")))
    for idx_s in [2, 9, 12, 13, 15, 169]:
        c = cleaned_all[idx_s]
        print(
            f"  Fila {idx_s+1:3d}: [{c.get('subcategory')}] {c.get('parameter_name')} | "
            f"min={c.get('min_value')}, max={c.get('max_value')} | type={c.get('limit_type')} | "
            f"unit={c.get('unit')} | text={c.get('value_text')} | cond={c.get('special_condition')}"
        )


if __name__ == "__main__":
    run_audit()
