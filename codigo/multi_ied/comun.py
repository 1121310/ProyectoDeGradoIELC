"""
comun.py - Utilidades compartidas del estudio multi-IED.

Los datos extraidos viven en multi_ied/datos/. Los resultados se guardan en
dos carpetas del repositorio:
  * pruebas_propias/resultados/    -> mapa de evidencia, sensibilidad, ranking por
                                      IED y experimentos con IED fuera de la Tabla II
  * pruebas_conjuntas/resultados/  -> experimentos con los IED de la Tabla II de
                                      Pacheco et al. y comparaciones entre ambos enfoques
No escribe en pruebas_pacheco/, para no mezclar la replica con la extension.

Reutiliza del proyecto principal (carpeta padre):
  * parse_goose.parsear_escenario  -> decodificacion GOOSE ya validada
  * config.py                      -> features, clases y arquitectura de Pacheco
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PADRE = AQUI.parent
if str(PADRE) not in sys.path:
    sys.path.insert(0, str(PADRE))

import config as C  # noqa: E402

# --------------------------------------------------------------------------
# Rutas propias del estudio
# --------------------------------------------------------------------------
DATOS = AQUI / "datos"
TRAZAS = DATOS / "trazas"                 # un CSV por (escenario, IED)
MANIFEST = DATOS / "manifest.json"
RAIZ = PADRE.parent                       # raiz del repositorio
PROPIAS = RAIZ / "pruebas_propias" / "resultados"
CONJUNTAS = RAIZ / "pruebas_conjuntas" / "resultados"
RESULTADOS = PROPIAS                      # mapa de evidencia, sensibilidad y ranking


def dir_experimento(ident: str) -> Path:
    """Carpeta de un experimento. Los que usan los IED de la Tabla II van a
    pruebas_conjuntas/ y el resto a pruebas_propias/."""
    base = CONJUNTAS if "_tabla_ii_" in ident else PROPIAS
    return base / "experimentos" / ident


def dirs_experimentos() -> list[Path]:
    return [PROPIAS / "experimentos", CONJUNTAS / "experimentos"]

# Captura de referencia para comparar cada traza con su operacion normal.
ESC_REFERENCIA = "Normal/No_Variable_Loading/Normal"

# Conjunto de IED de la Tabla II de Pacheco et al. (linea base).
IEDS_TABLA_II = {
    "Normal": ["LIED10", "LIED12", "LIED21", "LIED22"],
    "Disturbance": ["LIED10", "LIED12", "LIED21", "LIED22"],
    "Attack": ["LIED10", "LIED12"],
}

FEATURES = list(C.FEATURES)              # I_L1, I_L2, I_L3, stNum, sqNum
CLASES = list(C.CLASS_NAMES)             # Normal, Disturbance, Attack


def asegurar_dirs() -> None:
    for d in (DATOS, TRAZAS, PROPIAS, CONJUNTAS):
        d.mkdir(parents=True, exist_ok=True)


def nombre_corto(esc_id: str) -> str:
    """'Attack/Message Suppression (MS)/AS2' -> 'MS/AS2'."""
    partes = esc_id.split("/")
    if partes[0] == "Attack" and len(partes) == 3:
        sigla = partes[1].split("(")[-1].rstrip(")") if "(" in partes[1] else partes[1]
        return f"{sigla}/{partes[2]}"
    if partes[0] == "Attack":
        return partes[-1]
    return partes[-1] if partes[0] == "Disturbance" else "/".join(partes[1:2])


def cargar_manifest() -> dict:
    if not MANIFEST.exists():
        raise SystemExit("Falta datos/manifest.json. Ejecuta primero 01_extraer_todos.py")
    with open(MANIFEST, encoding="utf-8") as fh:
        return json.load(fh)


def cargar_traza(archivo: str):
    """Devuelve un DataFrame con todas las columnas de la traza."""
    import pandas as pd
    return pd.read_csv(TRAZAS / archivo)


def guardar_json(obj, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2, ensure_ascii=False)
