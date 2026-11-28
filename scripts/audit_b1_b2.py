import csv
import re
import sys
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from backend.app.routers.admin import clean_import_record

OFFICIAL_B = {
    # FÍSICOS- QUÍMICOS
    "Aceites y Grasas": {"unit": "mg/L", "B1": "Ausencia de película visible", "B2": None},
    "Cianuro Libre": {"unit": "mg/L", "B1": 0.022, "B2": 0.022},
    "Cianuro Wad": {"unit": "mg/L", "B1": 0.08, "B2": None},
    "Color": {"unit": "Color verdadero Escala Pt/Co", "B1": "Sin cambio normal", "B2": "Sin cambio normal"},
    "Demanda Bioquímica de Oxígeno (DBO5)": {"unit": "mg/L", "B1": 5.0, "B2": 10.0},
    "Demanda Química de Oxígeno (DQO)": {"unit": "mg/L", "B1": 30.0, "B2": 50.0},
    "Detergentes (SAAM)": {"unit": "mg/L", "B1": 0.5, "B2": "Ausencia de espuma persistente"},
    "Materiales Flotantes de Origen Antropogénico": {"unit": "Ausencia", "B1": "Ausencia de material flotante", "B2": "Ausencia de material flotante"},
    "Nitratos (NO3- -N)": {"unit": "mg/L", "B1": 10.0, "B2": None},
    "Nitritos (NO2- -N)": {"unit": "mg/L", "B1": 1.0, "B2": None},
    "Olor": {"unit": "Factor de dilución a 25° C", "B1": "Aceptable", "B2": None},
    "Oxígeno Disuelto (valor mínimo)": {"unit": "mg/L", "B1": ">= 5", "B2": ">= 4"},
    "Potencial de Hidrógeno (pH)": {"unit": "Unidad de pH", "B1": "6.0 - 9.0", "B2": None},
    "Sulfuros": {"unit": "mg/L", "B1": 0.05, "B2": None},
    "Turbiedad": {"unit": "UNT", "B1": 100.0, "B2": None},

    # INORGÁNICOS
    "Aluminio": {"unit": "mg/L", "B1": 0.2, "B2": None},
    "Antimonio": {"unit": "mg/L", "B1": 0.006, "B2": None},
    "Arsénico": {"unit": "mg/L", "B1": 0.01, "B2": None},
    "Bario": {"unit": "mg/L", "B1": 0.7, "B2": None},
    "Berilio": {"unit": "mg/L", "B1": 0.04, "B2": None},
    "Boro": {"unit": "mg/L", "B1": 0.5, "B2": None},
    "Cadmio": {"unit": "mg/L", "B1": 0.01, "B2": None},
    "Cobre": {"unit": "mg/L", "B1": 2.0, "B2": None},
    "Cromo Total": {"unit": "mg/L", "B1": 0.05, "B2": None},
    "Cromo VI": {"unit": "mg/L", "B1": 0.05, "B2": None},
    "Hierro": {"unit": "mg/L", "B1": 0.3, "B2": None},
    "Manganeso": {"unit": "mg/L", "B1": 0.1, "B2": None},
    "Mercurio": {"unit": "mg/L", "B1": 0.001, "B2": None},
    "Níquel": {"unit": "mg/L", "B1": 0.02, "B2": None},
    "Plata": {"unit": "mg/L", "B1": 0.01, "B2": 0.05},
    "Plomo": {"unit": "mg/L", "B1": 0.01, "B2": None},
    "Selenio": {"unit": "mg/L", "B1": 0.01, "B2": None},
    "Uranio": {"unit": "mg/L", "B1": 0.02, "B2": 0.02},
    "Vanadio": {"unit": "mg/L", "B1": 0.1, "B2": 0.1},
    "Zinc": {"unit": "mg/L", "B1": 3.0, "B2": None},

    # MICROBIOLÓGICOS Y PARASITOLÓGICO
    "Coliformes Termotolerantes": {"unit": "NMP/100 ml", "B1": 200.0, "B2": 1000.0},
    "Escherichia coli": {"unit": "NMP/100 ml", "B1": "Ausencia", "B2": "Ausencia"},
    "Formas Parasitarias": {"unit": "N° Organismo/L", "B1": 0.0, "B2": None},
    "Giardia duodenalis": {"unit": "N° Organismo/L", "B1": "Ausencia", "B2": "Ausencia"},
    "Enterococos intestinales": {"unit": "NMP/100 ml", "B1": 200.0, "B2": None},
    "Salmonella spp": {"unit": "Presencia/100 ml", "B1": 0.0, "B2": 0.0},
    "Vibrio cholerae": {"unit": "Presencia/100 ml", "B1": "Ausencia", "B2": "Ausencia"}
}

def normalize_name(s):
    if not s:
        return ""
    s = s.replace('í', 'i').replace('Í', 'i').replace('á', 'a').replace('ó', 'o').replace('é', 'e').replace('ú', 'u')
    s = re.sub(r"[\s\-_]+", " ", s)
    return s.lower().strip()

def run_audit():
    csv_file = os.path.join(BASE_DIR, 'data_b1_b2.csv')
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = list(csv.DictReader(f))
        
    print(f"Total registros leídos: {len(reader)}")
    
    b1_records = [r for r in reader if 'B1' in r.get('Subcategoría', '')]
    b2_records = [r for r in reader if 'B2' in r.get('Subcategoría', '')]
    
    print(f"Registros en B1: {len(b1_records)}")
    print(f"Registros en B2: {len(b2_records)}")
    
    issues = []
    warnings = []
    validated_records = []
    
    for idx, r in enumerate(reader, start=1):
        cleaned = clean_import_record(r)
        param = cleaned.get("parameter_name", "").strip()
        subcat = cleaned.get("subcategory", "").strip()
        sub_tag = "B1" if "B1" in subcat else ("B2" if "B2" in subcat else "OTHER")
        unit = cleaned.get("unit")
        val_text = cleaned.get("value_text")
        max_val = cleaned.get("max_value")
        min_val = cleaned.get("min_value")
        
        # 1. Match with official reference
        clean_param = re.sub(r"\s*\([a-z0-9\+\- ]+\)", "", param).strip()
        norm_p = normalize_name(clean_param)
        
        matched_official = None
        for off_k in OFFICIAL_B.keys():
            clean_off = normalize_name(re.sub(r"\s*\([a-z0-9\+\- ]+\)", "", off_k))
            if clean_off == norm_p:
                matched_official = off_k
                break
        if not matched_official:
            for off_k in OFFICIAL_B.keys():
                clean_off = normalize_name(re.sub(r"\s*\([a-z0-9\+\- ]+\)", "", off_k))
                if clean_off.startswith(norm_p) or norm_p.startswith(clean_off):
                    matched_official = off_k
                    break
                    
        if not matched_official:
            warnings.append(f"Fila {idx} ({sub_tag}): Parámetro no reconocido: '{param}'")
            continue
            
        expected_val = OFFICIAL_B[matched_official][sub_tag]
        
        if expected_val is None:
            issues.append(f"Fila {idx} ({sub_tag}): Parámetro '{param}' tiene valor en CSV pero en la norma es '**' (no aplica para {sub_tag}).")
        elif isinstance(expected_val, float):
            val_to_check = max_val if max_val is not None else min_val
            if val_to_check is None:
                issues.append(f"Fila {idx} ({sub_tag}): Parámetro '{param}' esperado {expected_val}, pero vino nulo.")
            elif abs(float(val_to_check) - expected_val) > 1e-5:
                issues.append(f"Fila {idx} ({sub_tag}): Discrepancia en '{param}'. CSV: {val_to_check}, Oficial: {expected_val}")
        else:
            # Texto / cualitativo / rango
            pass
            
        validated_records.append((idx, param, sub_tag, matched_official, expected_val, val_text, unit))
        
    print(f"\nTotal Discrepancias / Errores encontrados: {len(issues)}")
    for iss in issues:
        print("  - [ERROR]", iss)
        
    print(f"\nTotal Advertencias / Observaciones: {len(warnings)}")
    for w in warnings:
        print("  - [ALERTA]", w)
        
    print(f"\nTotal parámetros validados exitosamente contra norma: {len(validated_records)} de {len(reader)}")

if __name__ == '__main__':
    run_audit()
