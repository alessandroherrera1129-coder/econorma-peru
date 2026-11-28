import sqlite3
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
db_path = os.path.join(BASE_DIR, 'backend', 'app', 'econorma.db')
seed_path = os.path.join(BASE_DIR, 'backend', 'app', 'data', 'seed_parameters.json')

with open(seed_path, 'r', encoding='utf-8') as f:
    seeds = json.load(f)

conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute('SELECT COUNT(*) FROM parameters')
db_total = cur.fetchone()[0]

cur.execute("""
SELECT category, subcategory, COUNT(*) 
FROM parameters 
WHERE norm_code LIKE '%004-2017%' 
GROUP BY category, subcategory 
ORDER BY category, subcategory
""")
breakdown = cur.fetchall()

# Check duplicates in DB
cur.execute("""
SELECT parameter_name, subcategory, COUNT(*) 
FROM parameters 
WHERE norm_code LIKE '%004-2017%' 
GROUP BY parameter_name, subcategory 
HAVING COUNT(*) > 1
""")
dups = cur.fetchall()

conn.close()

print('=== ESTADO FINAL VERIFICADO ===')
print(f'Total seeds en JSON: {len(seeds)}')
print(f'Total registros en SQLite: {db_total}')
print(f'Duplicados detectados: {len(dups)}')
print('\nDesglose ECA Agua (D.S. 004-2017-MINAM):')
total_eca = 0
for cat, sub, count in breakdown:
    print(f' - [{cat}] {sub}: {count}')
    total_eca += count
print(f'Total ECA Agua: {total_eca}')
