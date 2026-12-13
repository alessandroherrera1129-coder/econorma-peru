import csv
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from backend.app.routers.admin import clean_import_record

EXCEL_PATH = r"C:\Users\USER\.gemini\antigravity\brain\dffbab59-05aa-439e-89fb-b46363d3a8eb\.user_uploaded\media_1797133654211_d544433e.xlsx"

# Official reference data from D.S. N° 004-2017-MINAM, Página 8 (Normas Legales pág. 17)
# Keys: canonical parameter name -> dict(unit, D1_NR, D1_R, D2)
OFFICIAL_CAT3 = {
    # FÍSICOS- QUÍMICOS
    "Aceites y Grasas": {"unit": "mg/L", "D1_NR": 5.0, "D1_R": 5.0, "D2": 10.0},
    "Bicarbonatos": {"unit": "mg/L", "D1_NR": 518.0, "D1_R": 518.0, "D2": None},
    "Cianuro Wad": {"unit": "mg/L", "D1_NR": 0.1, "D1_R": 0.1, "D2": 0.1},
    "Cloruros": {"unit": "mg/L", "D1_NR": 500.0, "D1_R": 500.0, "D2": None},
    "Color": {"unit": "Color verdadero Escala Pt/Co", "D1_NR": "100 (a)", "D1_R": "100 (a)", "D2": "100 (a)"},
    "Conductividad": {"unit": "(µS/cm)", "D1_NR": 2500.0, "D1_R": 2500.0, "D2": 5000.0},
    "Demanda Bioquímica de Oxígeno (DBO5)": {"unit": "mg/L", "D1_NR": 15.0, "D1_R": 15.0, "D2": 15.0},
    "Demanda Química de Oxígeno (DQO)": {"unit": "mg/L", "D1_NR": 40.0, "D1_R": 40.0, "D2": 40.0},
    "Detergentes (SAAM)": {"unit": "mg/L", "D1_NR": 0.2, "D1_R": 0.2, "D2": 0.5},
    "Fenoles": {"unit": "mg/L", "D1_NR": 0.002, "D1_R": 0.002, "D2": 0.01},
    "Fluoruros": {"unit": "mg/L", "D1_NR": 1.0, "D1_R": 1.0, "D2": None},
    "Nitratos (NO3--N) + Nitritos (NO2--N)": {"unit": "mg/L", "D1_NR": 100.0, "D1_R": 100.0, "D2": 100.0},
    "Nitritos (NO2--N)": {"unit": "mg/L", "D1_NR": 10.0, "D1_R": 10.0, "D2": 10.0},
    "Oxígeno Disuelto (valor mínimo)": {"unit": "mg/L", "D1_NR": ">= 4", "D1_R": ">= 4", "D2": ">= 5"},
    "Potencial de Hidrógeno (pH)": {"unit": "Unidad de pH", "D1_NR": "6.5 - 8.5", "D1_R": "6.5 - 8.5", "D2": "6.5 - 8.4"},
    "Sulfatos": {"unit": "mg/L", "D1_NR": 1000.0, "D1_R": 1000.0, "D2": 1000.0},
    "Temperatura": {"unit": "°C", "D1_NR": "Δ3", "D1_R": "Δ3", "D2": "Δ3"},

    # INORGÁNICOS
    "Aluminio": {"unit": "mg/L", "D1_NR": 5.0, "D1_R": 5.0, "D2": 5.0},
    "Arsénico": {"unit": "mg/L", "D1_NR": 0.1, "D1_R": 0.1, "D2": 0.2},
    "Bario": {"unit": "mg/L", "D1_NR": 0.7, "D1_R": 0.7, "D2": None},
    "Berilio": {"unit": "mg/L", "D1_NR": 0.1, "D1_R": 0.1, "D2": 0.1},
    "Boro": {"unit": "mg/L", "D1_NR": 1.0, "D1_R": 1.0, "D2": 5.0},
    "Cadmio": {"unit": "mg/L", "D1_NR": 0.01, "D1_R": 0.01, "D2": 0.05},
    "Cobre": {"unit": "mg/L", "D1_NR": 0.2, "D1_R": 0.2, "D2": 0.5},
    "Cobalto": {"unit": "mg/L", "D1_NR": 0.05, "D1_R": 0.05, "D2": 1.0},
    "Cromo Total": {"unit": "mg/L", "D1_NR": 0.1, "D1_R": 0.1, "D2": 1.0},
    "Hierro": {"unit": "mg/L", "D1_NR": 5.0, "D1_R": 5.0, "D2": None},
    "Litio": {"unit": "mg/L", "D1_NR": 2.5, "D1_R": 2.5, "D2": 2.5},
    "Magnesio": {"unit": "mg/L", "D1_NR": None, "D1_R": None, "D2": 250.0},
    "Manganeso": {"unit": "mg/L", "D1_NR": 0.2, "D1_R": 0.2, "D2": 0.2},
    "Mercurio": {"unit": "mg/L", "D1_NR": 0.001, "D1_R": 0.001, "D2": 0.01},
    "Níquel": {"unit": "mg/L", "D1_NR": 0.2, "D1_R": 0.2, "D2": 1.0},
    "Plomo": {"unit": "mg/L", "D1_NR": 0.05, "D1_R": 0.05, "D2": 0.05},
    "Selenio": {"unit": "mg/L", "D1_NR": 0.02, "D1_R": 0.02, "D2": 0.05},
    "Zinc": {"unit": "mg/L", "D1_NR": 2.0, "D1_R": 2.0, "D2": 24.0},

    # ORGÁNICO
    "Bifenilos Policlorados (PCB)": {"unit": "µg/L", "D1_NR": 0.04, "D1_R": 0.04, "D2": 0.045},

    # PLAGUICIDAS
    "Paratión": {"unit": "µg/L", "D1_NR": 35.0, "D1_R": 35.0, "D2": 35.0},
    "Aldrín": {"unit": "µg/L", "D1_NR": 0.004, "D1_R": 0.004, "D2": 0.7},
    "Clordano": {"unit": "µg/L", "D1_NR": 0.006, "D1_R": 0.006, "D2": 7.0},
    "Dicloro Difenil Tricloroetano (DDT)": {"unit": "µg/L", "D1_NR": 0.001, "D1_R": 0.001, "D2": 30.0},
    "Dieldrín": {"unit": "µg/L", "D1_NR": 0.5, "D1_R": 0.5, "D2": 0.5},
    "Endosulfán": {"unit": "µg/L", "D1_NR": 0.01, "D1_R": 0.01, "D2": 0.01},
    "Endrin": {"unit": "µg/L", "D1_NR": 0.004, "D1_R": 0.004, "D2": 0.2},
    "Heptacloro y Heptacloro Epóxido": {"unit": "µg/L", "D1_NR": 0.01, "D1_R": 0.01, "D2": 0.03},
    "Lindano": {"unit": "µg/L", "D1_NR": 4.0, "D1_R": 4.0, "D2": 4.0},
    "Aldicarb": {"unit": "µg/L", "D1_NR": 1.0, "D1_R": 1.0, "D2": 11.0},

    # MICROBIOLÓGICOS Y PARASITOLÓGICO
    "Coliformes Termotolerantes": {"unit": "NMP/100 ml", "D1_NR": 1000.0, "D1_R": 2000.0, "D2": 1000.0},
    "Escherichia coli": {"unit": "NMP/100 ml", "D1_NR": 1000.0, "D1_R": None, "D2": None},
    "Huevos de Helmintos": {"unit": "Huevo/L", "D1_NR": 1.0, "D1_R": 1.0, "D2": None},
}


def normalize_name(s):
    if not s:
        return ""
    for a, b in [("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("Á", "a"), ("É", "e"), ("Í", "i"), ("Ó", "o"), ("Ú", "u")]:
        s = s.replace(a, b)
    s = re.sub(r"[\s\-_]+", " ", s)
    return s.lower().strip()


def read_xlsx_sheet(xlsx_path, sheet_index=1):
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
    _, rows_d1_nr = read_xlsx_sheet(EXCEL_PATH, 2)
    _, rows_d1_r = read_xlsx_sheet(EXCEL_PATH, 3)
    _, rows_d2 = read_xlsx_sheet(EXCEL_PATH, 4)

    print(f"Filas Consolidado_D1_D2: {len(rows_consolidado)}")
    print(f"Filas D1_Riego_No_Restringido: {len(rows_d1_nr)}")
    print(f"Filas D1_Riego_Restringido: {len(rows_d1_r)}")
    print(f"Filas D2_Bebida_de_Animales: {len(rows_d2)}")

    # Export data_cat3.csv for inspection/staging
    csv_out = os.path.join(BASE_DIR, "data_cat3.csv")
    with open(csv_out, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows_consolidado)

    # Check consistency between consolidated sheet and individual sheets
    combined_subsheets = rows_d1_nr + rows_d1_r + rows_d2
    if rows_consolidado == combined_subsheets:
        print("Consistencia interna Excel: 100% igual (Consolidado == D1_NR + D1_R + D2)")
    else:
        print("ADVERTENCIA: Consolidado difiere de las hojas individuales!")

    issues = []
    warnings = []
    seen_pairs = set()
    counts = {"D1_NR": 0, "D1_R": 0, "D2": 0}
    matched_by_sub = {"D1_NR": set(), "D1_R": set(), "D2": set()}

    for idx, r in enumerate(rows_consolidado, start=1):
        cleaned = clean_import_record(r)
        param = (cleaned.get("parameter_name") or "").strip()
        subcat = (cleaned.get("subcategory") or "").strip()
        unit = (cleaned.get("unit") or "").strip()
        val_text = cleaned.get("value_text")
        max_val = cleaned.get("max_value")
        min_val = cleaned.get("min_value")
        obs = (cleaned.get("observations") or "").strip()

        if "no restringido" in subcat.lower():
            sub_tag = "D1_NR"
        elif "restringido" in subcat.lower():
            sub_tag = "D1_R"
        elif "d2" in subcat.lower() or "bebida" in subcat.lower():
            sub_tag = "D2"
        else:
            issues.append(f"Fila {idx}: Subcategoría no reconocida '{subcat}'")
            continue

        counts[sub_tag] += 1

        clean_param = re.sub(r"\s*\([a-z]\)", "", param, flags=re.IGNORECASE).strip()
        norm_p = normalize_name(clean_param)

        matched_official = None
        for off_k in OFFICIAL_CAT3.keys():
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

        expected_meta = OFFICIAL_CAT3[matched_official]
        expected_val = expected_meta.get(sub_tag)
        expected_unit = expected_meta["unit"]

        if expected_val is None:
            issues.append(f"Fila {idx} [{sub_tag}]: '{param}' tiene '**' (no aplica) en la norma oficial.")
            continue

        # Unit check
        if normalize_name(unit) != normalize_name(expected_unit):
            warnings.append(f"Fila {idx} [{sub_tag}] {param}: Unidad '{unit}' vs oficial '{expected_unit}'")

        # Value check
        if isinstance(expected_val, (int, float)):
            actual_num = max_val if max_val is not None else min_val
            if actual_num is None:
                issues.append(f"Fila {idx} [{sub_tag}] {param}: Esperaba {expected_val}, pero num es None (texto={val_text})")
            elif abs(actual_num - expected_val) > 1e-6:
                issues.append(f"Fila {idx} [{sub_tag}] {param}: Valor discordante! Esperaba {expected_val}, obtuve {actual_num}")
        elif expected_val.startswith(">="):
            exp_min = float(expected_val.replace(">=", "").strip())
            if min_val != exp_min or max_val is not None:
                issues.append(f"Fila {idx} [{sub_tag}] {param}: Esperaba min={exp_min}, max=None; obtuve min={min_val}, max={max_val}")
        elif " - " in expected_val:
            p_min, p_max = [float(x.strip()) for x in expected_val.split("-")]
            if min_val != p_min or max_val != p_max:
                issues.append(f"Fila {idx} [{sub_tag}] {param}: Rango pH discordante! Esperaba {p_min}-{p_max}, obtuve {min_val}-{max_val}")
        elif expected_val == "100 (a)":
            if max_val != 100.0 or "(a)" not in (val_text or ""):
                issues.append(f"Fila {idx} [{sub_tag}] {param}: Color discordante ({max_val}, {val_text})")
            if "(a)" not in obs or "(b)" not in obs:
                warnings.append(f"Fila {idx} [{sub_tag}] {param}: Faltan notas (a)/(b) en observaciones")
        elif expected_val == "Δ3":
            if "Δ3" not in (val_text or "") and "Δ 3" not in (val_text or ""):
                issues.append(f"Fila {idx} [{sub_tag}] {param}: Temperatura sin Δ3 ({val_text})")

        # Special Note (c) check for D1_NR microbiological params
        if sub_tag == "D1_NR" and matched_official in ["Coliformes Termotolerantes", "Escherichia coli", "Huevos de Helmintos"]:
            if "(c)" not in obs:
                warnings.append(f"Fila {idx} [{sub_tag}] {param}: Falta Nota (c) en observaciones")

    # Completeness check: make sure no official parameter is missing!
    for sub_tag in ["D1_NR", "D1_R", "D2"]:
        expected_set = {k for k, v in OFFICIAL_CAT3.items() if v[sub_tag] is not None}
        missing = expected_set - matched_by_sub[sub_tag]
        if missing:
            issues.append(f"Faltan parámetros oficiales en {sub_tag}: {missing}")

    print("\n==========================================")
    print("RESULTADOS AUDITORÍA CATEGORÍA 3")
    print("==========================================")
    print(f"Conteo por subcategoría: D1_NR={counts['D1_NR']}, D1_R={counts['D1_R']}, D2={counts['D2']} (Total={sum(counts.values())})")
    print(f"Total incidencias graves: {len(issues)}")
    print(f"Total advertencias: {len(warnings)}")
    if issues:
        print("\nINCIDENCIAS:")
        for i in issues:
            print(" -", i)
    if warnings:
        print("\nADVERTENCIAS:")
        for w in warnings:
            print(" -", w)
    if not issues and not warnings:
        print("\n¡AUDITORÍA 100% LIMPIA Y PRECISA! Todos los 137 parámetros de Categoría 3 coinciden exactamente con la norma oficial.")

    print("\nMuestra de normalización (clean_import_record):")
    for idx_sample in [0, 4, 5, 13, 14, 16, 34, 45, 46, 47, 94, 95, 107]:
        c = clean_import_record(rows_consolidado[idx_sample])
        print(
            f"  Fila {idx_sample+1:3d}: [{c.get('subcategory')}] {c.get('parameter_name')} | "
            f"min={c.get('min_value')}, max={c.get('max_value')}, text={c.get('value_text')} | "
            f"unit={c.get('unit')} | type={c.get('limit_type')} | cond={c.get('special_condition')}"
        )


if __name__ == "__main__":
    run_audit()
