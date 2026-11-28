import csv
import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from backend.app.routers.admin import clean_import_record
from backend.app.database import init_db, get_db_connection

def enrich_record(cleaned, default_table="Anexo"):
    if not cleaned.get("instrument"):
        cleaned["instrument"] = "ECA"
    if not cleaned.get("environmental_medium"):
        cleaned["environmental_medium"] = "Agua"
    if not cleaned.get("sector"):
        cleaned["sector"] = "Multisectorial"
    if not cleaned.get("norm_code"):
        cleaned["norm_code"] = "D.S. 004-2017-MINAM"
    if not cleaned.get("norm_name"):
        cleaned["norm_name"] = "Estándares de Calidad Ambiental (ECA) para Agua"
    if not cleaned.get("issuing_entity"):
        cleaned["issuing_entity"] = "MINAM"
    if not cleaned.get("year"):
        cleaned["year"] = 2017
    if not cleaned.get("annex"):
        cleaned["annex"] = "Anexo"
    if not cleaned.get("table_ref"):
        cleaned["table_ref"] = default_table
    if not cleaned.get("publication_date"):
        cleaned["publication_date"] = "2017-06-07"
    if not cleaned.get("effective_date"):
        cleaned["effective_date"] = "2017-06-08"
    if not cleaned.get("official_url"):
        cleaned["official_url"] = "https://www.gob.pe/institucion/minam/normas-legales/193708-004-2017-minam"
    if not cleaned.get("status"):
        cleaned["status"] = "VIGENTE"
    if not cleaned.get("verification_status"):
        cleaned["verification_status"] = "VERIFICADO"
    if not cleaned.get("last_verified_date"):
        cleaned["last_verified_date"] = "2026-11-28"
    if not cleaned.get("regulated_object"):
        cleaned["regulated_object"] = "Calidad ambiental del agua (Cuerpo receptor)"
    if not cleaned.get("sector_relation_type"):
        cleaned["sector_relation_type"] = "ECA_GENERAL"
    if not cleaned.get("applicability_condition"):
        cleaned["applicability_condition"] = "Estándar de calidad ambiental para cuerpos de agua; referente obligatorio para la gestión y vigilancia ambiental."
    if not cleaned.get("evaluation_period"):
        cleaned["evaluation_period"] = "Puntual"
    return cleaned

def run_import():
    seed_json_path = os.path.join(BASE_DIR, 'backend', 'app', 'data', 'seed_parameters.json')
    b_csv_path = os.path.join(BASE_DIR, 'data_b1_b2.csv')
    cat2_csv_path = os.path.join(BASE_DIR, 'data_cat2.csv')
    
    print("=" * 70)
    print("EJECUTANDO IMPORTACIÓN MASIVA: CATEGORÍA 1 (B1, B2) Y CATEGORÍA 2 (C1, C2, C3, C4)")
    print("=" * 70)
    
    # 1. Cargar semillas existentes
    with open(seed_json_path, 'r', encoding='utf-8') as f:
        existing_params = json.load(f)
    print(f"[1/5] Parámetros cargados de seed_parameters.json: {len(existing_params)}")
    
    # Separar parámetros que no sean de B o C (conservar Cat 1 Subcat A y el resto de normas)
    preserved_params = []
    removed_count = 0
    for p in existing_params:
        is_ds004 = '004-2017' in (p.get('norm_code') or '')
        sub = p.get('subcategory') or ''
        # Si es de DS 004 pero es B1, B2 o C1, C2, C3, C4, remover para evitar duplicados
        if is_ds004 and any(tag in sub for tag in ['B1', 'B2', 'C1', 'C2', 'C3', 'C4']):
            removed_count += 1
        else:
            preserved_params.append(p)
            
    print(f"      - Parámetros preservados (otras normas + Cat 1 Subcat A): {len(preserved_params)}")
    if removed_count > 0:
        print(f"      - Parámetros previos de B o C removidos para reemplazo limpio: {removed_count}")
        
    # 2. Procesar data_b1_b2.csv
    with open(b_csv_path, 'r', encoding='utf-8') as f:
        b_rows = list(csv.DictReader(f))
    print(f"[2/5] Filas leídas de data_b1_b2.csv: {len(b_rows)}")
    
    b_cleaned = []
    for r in b_rows:
        cleaned = clean_import_record(r)
        cleaned = enrich_record(cleaned, default_table="Subcategoría B")
        b_cleaned.append(cleaned)
    print(f"      - Procesados Subcat B: {len(b_cleaned)} registros")
    
    # 3. Procesar data_cat2.csv
    with open(cat2_csv_path, 'r', encoding='utf-8') as f:
        cat2_rows = list(csv.DictReader(f))
    print(f"[3/5] Filas leídas de data_cat2.csv: {len(cat2_rows)}")
    
    cat2_cleaned = []
    for r in cat2_rows:
        cleaned = clean_import_record(r)
        cleaned = enrich_record(cleaned, default_table="Categoría 2")
        cat2_cleaned.append(cleaned)
    print(f"      - Procesados Categoría 2: {len(cat2_cleaned)} registros")
    
    # 4. Combinar y guardar en seed_parameters.json
    total_new = len(b_cleaned) + len(cat2_cleaned)
    final_params = preserved_params + b_cleaned + cat2_cleaned
    print(f"[4/5] Total registros a consolidar en seed_parameters.json: {len(final_params)} (+{total_new} nuevos)")
    
    with open(seed_json_path, 'w', encoding='utf-8') as f:
        json.dump(final_params, f, indent=2, ensure_ascii=False)
    print("      -> seed_parameters.json actualizado con éxito.")
    
    # 5. Sincronizar Base de Datos SQLite
    print("[5/5] Sincronizando SQLite (init_db)...")
    init_db()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM parameters;")
    db_total = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM parameters WHERE norm_code LIKE '%004-2017%';")
    db_eca_total = cursor.fetchone()[0]
    
    cursor.execute("""
        SELECT category, subcategory, COUNT(*) as c
        FROM parameters
        WHERE norm_code LIKE '%004-2017%'
        GROUP BY category, subcategory
        ORDER BY category, subcategory;
    """)
    db_subcat_breakdown = cursor.fetchall()
    conn.close()
    
    print("\n" + "=" * 70)
    print("RESUMEN DE VERIFICACIÓN EN BASE DE DATOS:")
    print("=" * 70)
    print(f"Total parámetros globales en EcoNorma Perú: {db_total}")
    print(f"Total parámetros en D.S. 004-2017-MINAM (ECA Agua): {db_eca_total}")
    print("\nDesglose por Categoría y Subcategoría de ECA Agua:")
    for row in db_subcat_breakdown:
        print(f"  [{row['category']}]")
        print(f"    -> {row['subcategory']}: {row['c']} parámetros")
    print("=" * 70)

if __name__ == '__main__':
    run_import()
