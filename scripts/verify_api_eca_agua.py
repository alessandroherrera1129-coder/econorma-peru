import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

CHECKS = [
    ("A1", "A1: Aguas que pueden ser potabilizadas con desinfección", 75),
    ("A2", "A2: Aguas que pueden ser potabilizadas con tratamiento convencional", 60),
    ("A3", "A3: Aguas que pueden ser potabilizadas con tratamiento avanzado", 30),
    ("B1", "B1: Contacto primario", 42),
    ("B2", "B2: Contacto secundario", 15),
    ("C1", "C1: Extracción y cultivo de moluscos, equinodermos y tunicados en aguas marino costeras", 26),
    ("C2", "C2: Extracción y cultivo de otras especies hidrobiológicas en aguas marino costeras", 27),
    ("C3", "C3: Actividades marino portuarias, industriales o de saneamiento en aguas marino costeras", 20),
    ("C4", "C4: Extracción y cultivo de especies hidrobiológicas en lagos o lagunas", 25),
    ("D1-NR", "D1: Riego de vegetales - Agua para riego no restringido", 48),
    ("D1-R", "D1: Riego de vegetales - Agua para riego restringido", 47),
    ("D2", "D2: Bebida de animales", 42),
    ("E1", "E1: Lagunas y lagos", 49),
    ("E2-CS", "E2: Ríos - Costa y sierra", 47),
    ("E2-S", "E2: Ríos - Selva", 47),
    ("E3-EST", "E3: Ecosistemas costeros y marinos - Estuarios", 40),
    ("E3-MAR", "E3: Ecosistemas costeros y marinos - Marinos", 39),
]


def run_checks():
    total_checked = 0
    for code, subcat, expected in CHECKS:
        resp = client.get(
            "/api/parameters/search",
            params={"instrument": "ECA", "medium": "Agua", "subcategory": subcat, "page_size": 100},
        )
        assert resp.status_code == 200, f"{code}: HTTP {resp.status_code}"
        data = resp.json()
        total = data["total"]
        print(f"  [{code:6s}] {subcat}: {total} (esperado {expected}) -> OK")
        assert total == expected, f"Mismatch for {code}: got {total}, expected {expected}"
        total_checked += total

    resp_all = client.get("/api/parameters/search", params={"instrument": "ECA", "medium": "Agua"})
    assert resp_all.status_code == 200
    assert resp_all.json()["total"] == 679
    assert total_checked == 679

    resp_opts = client.get("/api/parameters/filters")
    assert resp_opts.status_code == 200
    print(f"\nTotal ECA Agua verificado vía API FastAPI: {total_checked} parámetros en {len(CHECKS)} subcategorías.")


if __name__ == "__main__":
    run_checks()
