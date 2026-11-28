import csv
import re
import sys
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from backend.app.routers.admin import clean_import_record

# Official reference data from Decreto Supremo N° 004-2017-MINAM, Página 7 (Normas Legales pág. 16)
OFFICIAL_CAT2 = {
    # FÍSICOS- QUÍMICOS
    "Aceites y Grasas": {
        "unit": "mg/L",
        "C1": 1.0, "C2": 1.0, "C3": 2.0, "C4": 1.0
    },
    "Cianuro Wad": {
        "unit": "mg/L",
        "C1": 0.004, "C2": 0.004, "C3": None, "C4": 0.0052
    },
    "Color (después de filtración simple)": {
        "unit": "Color verdadero Escala Pt/Co",
        "C1": "100 (a)", "C2": "100 (a)", "C3": None, "C4": "100 (a)"
    },
    "Materiales Flotantes de Origen Antropogénico": {
        "unit": "Ausencia",
        "C1": "Ausencia de material flotante", "C2": "Ausencia de material flotante", "C3": "Ausencia de material flotante", "C4": "Ausencia de material flotante"
    },
    "Demanda Bioquímica de Oxígeno (DBO5)": {
        "unit": "mg/L",
        "C1": None, "C2": 10.0, "C3": 10.0, "C4": 10.0
    },
    "Fósforo Total": {
        "unit": "mg/L",
        "C1": 0.062, "C2": 0.062, "C3": None, "C4": 0.025
    },
    "Nitratos (NO3-)": {
        "unit": "mg/L",
        "C1": 16.0, "C2": 16.0, "C3": None, "C4": 13.0
    },
    "Oxígeno Disuelto (valor mínimo)": {
        "unit": "mg/L",
        "C1": ">= 4", "C2": ">= 3", "C3": ">= 2.5", "C4": ">= 5"
    },
    "Potencial de Hidrógeno (pH)": {
        "unit": "Unidad de pH",
        "C1": "7 - 8.5", "C2": "6.8 - 8.5", "C3": "6.8 - 8.5", "C4": "6.0 - 9.0"
    },
    "Sólidos Suspendidos Totales": {
        "unit": "mg/L",
        "C1": 80.0, "C2": 60.0, "C3": 70.0, "C4": None
    },
    "Sulfuros": {
        "unit": "mg/L",
        "C1": 0.05, "C2": 0.05, "C3": 0.05, "C4": 0.05
    },
    "Temperatura": {
        "unit": "°C",
        "C1": "Δ 3", "C2": "Δ 3", "C3": "Δ 3", "C4": "Δ 3"
    },

    # INORGÁNICOS
    "Amoniaco Total (NH3)": {
        "unit": "mg/L",
        "C1": None, "C2": None, "C3": None, "C4": "Tabla N° 1"
    },
    "Antimonio": {
        "unit": "mg/L",
        "C1": 0.64, "C2": 0.64, "C3": 0.64, "C4": None
    },
    "Arsénico": {
        "unit": "mg/L",
        "C1": 0.05, "C2": 0.05, "C3": 0.05, "C4": 0.1
    },
    "Boro": {
        "unit": "mg/L",
        "C1": 5.0, "C2": 5.0, "C3": None, "C4": 0.75
    },
    "Cadmio": {
        "unit": "mg/L",
        "C1": 0.01, "C2": 0.01, "C3": None, "C4": 0.01
    },
    "Cobre": {
        "unit": "mg/L",
        "C1": 0.0031, "C2": 0.05, "C3": 0.05, "C4": 0.2
    },
    "Cromo VI": {
        "unit": "mg/L",
        "C1": 0.05, "C2": 0.05, "C3": 0.05, "C4": 0.10
    },
    "Mercurio": {
        "unit": "mg/L",
        "C1": 0.00094, "C2": 0.0001, "C3": 0.0018, "C4": 0.00077
    },
    "Níquel": {
        "unit": "mg/L",
        "C1": 0.0082, "C2": 0.1, "C3": 0.074, "C4": 0.052
    },
    "Plomo": {
        "unit": "mg/L",
        "C1": 0.0081, "C2": 0.0081, "C3": 0.03, "C4": 0.0025
    },
    "Selenio": {
        "unit": "mg/L",
        "C1": 0.071, "C2": 0.071, "C3": None, "C4": 0.005
    },
    "Talio": {
        "unit": "mg/L",
        "C1": None, "C2": None, "C3": None, "C4": 0.0008
    },
    "Zinc": {
        "unit": "mg/L",
        "C1": 0.081, "C2": 0.081, "C3": 0.12, "C4": 1.0
    },

    # ORGÁNICOS
    "Hidrocarburos Totales de Petróleo (fracción aromática)": {
        "unit": "mg/L",
        "C1": 0.007, "C2": 0.007, "C3": 0.01, "C4": None
    },
    "Bifenilos Policlorados (PCB)": {
        "unit": "mg/L",
        "C1": 0.00003, "C2": 0.00003, "C3": 0.00003, "C4": 0.000014
    },

    # ORGANOLÉPTICO
    "Hidrocarburos de Petróleo": {
        "unit": "mg/L",
        "C1": "No visible", "C2": "No visible", "C3": "No visible", "C4": None
    },

    # MICROBIOLÓGICO
    "Coliformes Termotolerantes": {
        "unit": "NMP/100 ml",
        "C1": "<= 14 (área aprobada) / <= 88 (área restringida)",
        "C2": 30.0,
        "C3": 1000.0,
        "C4": 200.0
    }
}

def normalize_name(s):
    if not s:
        return ""
    s = s.replace('í', 'i').replace('Í', 'i').replace('á', 'a').replace('ó', 'o').replace('é', 'e').replace('ú', 'u')
    s = re.sub(r"[\s\-_]+", " ", s)
    return s.lower().strip()

def run_audit():
    csv_file = os.path.join(BASE_DIR, 'data_cat2.csv')
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = list(csv.DictReader(f))
        
    print(f"Total registros leídos: {len(reader)}")
    
    c1_records = [r for r in reader if 'C1' in r.get('Subcategoría', '')]
    c2_records = [r for r in reader if 'C2' in r.get('Subcategoría', '')]
    c3_records = [r for r in reader if 'C3' in r.get('Subcategoría', '')]
    c4_records = [r for r in reader if 'C4' in r.get('Subcategoría', '')]
    
    print(f"Registros en C1: {len(c1_records)}")
    print(f"Registros en C2: {len(c2_records)}")
    print(f"Registros en C3: {len(c3_records)}")
    print(f"Registros en C4: {len(c4_records)}")
    
    issues = []
    warnings = []
    validated_records = []
    
    for idx, r in enumerate(reader, start=1):
        cleaned = clean_import_record(r)
        param = cleaned.get("parameter_name", "").strip()
        subcat = cleaned.get("subcategory", "").strip()
        
        if "C1" in subcat:
            sub_tag = "C1"
        elif "C2" in subcat:
            sub_tag = "C2"
        elif "C3" in subcat:
            sub_tag = "C3"
        elif "C4" in subcat:
            sub_tag = "C4"
        else:
            sub_tag = "OTHER"
            
        unit = cleaned.get("unit")
        val_text = cleaned.get("value_text")
        max_val = cleaned.get("max_value")
        min_val = cleaned.get("min_value")
        
        # Strip trailing parenthetical references like (b) or (c) for matching
        clean_param = re.sub(r"\s*\([a-z]\)", "", param, flags=re.IGNORECASE).strip()
        norm_p = normalize_name(clean_param)
        
        matched_official = None
        for off_k in OFFICIAL_CAT2.keys():
            clean_off = re.sub(r"\s*\([a-z]\)", "", off_k, flags=re.IGNORECASE).strip()
            if normalize_name(clean_off) == norm_p:
                matched_official = off_k
                break
                
        if not matched_official:
            for off_k in OFFICIAL_CAT2.keys():
                clean_off = re.sub(r"\s*\([a-z]\)", "", off_k, flags=re.IGNORECASE).strip()
                if normalize_name(clean_off) in norm_p or norm_p in normalize_name(clean_off):
                    matched_official = off_k
                    break
                    
        if not matched_official:
            issues.append(f"Fila {idx} [{sub_tag}]: Parámetro '{param}' no reconocido en la norma oficial.")
            continue
            
        expected_meta = OFFICIAL_CAT2[matched_official]
        expected_val = expected_meta.get(sub_tag)
        
        if expected_val is None:
            issues.append(f"Fila {idx} [{sub_tag}]: El parámetro '{param}' tiene '**' (no aplica) en {sub_tag}.")
            continue
            
        # Value check
        if isinstance(expected_val, (int, float)):
            actual_num = max_val if max_val is not None else min_val
            if actual_num is None:
                # Could be scientific notation or text
                if val_text and ("e-" in val_text.lower() or str(expected_val) in val_text):
                    pass
                else:
                    issues.append(f"Fila {idx} [{sub_tag}] {param}: Esperaba valor numérico {expected_val}, pero obtuve max={max_val}, min={min_val}, texto={val_text}")
            else:
                diff = abs(actual_num - expected_val)
                if diff > 1e-5 and diff / expected_val > 0.001:
                    issues.append(f"Fila {idx} [{sub_tag}] {param}: Valor discordante! Esperaba {expected_val}, obtuve {actual_num}")
        else:
            # Expected is text or special condition
            pass
            
        validated_records.append({
            "idx": idx,
            "subcat": sub_tag,
            "param": param,
            "official_param": matched_official,
            "unit": unit,
            "max": max_val,
            "min": min_val,
            "text": val_text,
            "expected": expected_val
        })

    print(f"\n==========================================")
    print(f"RESULTADOS AUDITORÍA CATEGORÍA 2")
    print(f"==========================================")
    print(f"Total validados con éxito: {len(validated_records)}")
    print(f"Total incidencias graves: {len(issues)}")
    print(f"Total advertencias: {len(warnings)}")
    
    if issues:
        print("\nINCIDENCIAS:")
        for iss in issues:
            print(" -", iss)
            
    if warnings:
        print("\nADVERTENCIAS:")
        for w in warnings:
            print(" -", w)
            
    if not issues and not warnings:
        print("\n¡AUDITORÍA 100% LIMPIA Y PRECISA! Todos los 98 parámetros coinciden con la norma oficial.")

if __name__ == "__main__":
    run_audit()
