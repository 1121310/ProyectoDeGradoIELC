"""
comun.py - Utilidades compartidas del estudio multi-IED.

Todo lo que produce este estudio vive dentro de multi_ied/ (datos, resultados
y figuras). No escribe nada en processed_data/, results/ ni models/ del
proyecto principal, para no mezclar la linea base con la extension.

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
RESULTADOS = AQUI / "resultados"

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
    for d in (DATOS, TRAZAS, RESULTADOS):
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
