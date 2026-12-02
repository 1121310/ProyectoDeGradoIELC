"""
config.py — Configuración central del proyecto LSTM / IEC 61850 GOOSE.

Réplica del primer clasificador (Sección II, basado en fasores) de:
  "LSTM-Based Approach for Operational, Fault and Cyberattack Events
   Classification in Digital Substations: Frequency and Waveform Applications"
sobre el dataset público:
  https://github.com/smartgridadsc/IEC61850SecurityDataset

Todo lo modificable vive aquí o se pasa por CLI. Nada de rutas fijas.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# ==========================================================================
# 1. Rutas
# ==========================================================================
# El dataset se toma de --dataset-root, de la variable de entorno
# IEC61850_DATASET_ROOT o, si no se indica, de la copia del repositorio.
DATASET_ROOT_ENV = "IEC61850_DATASET_ROOT"
_DATASET_REPO = Path(__file__).resolve().parent.parent / "dataset" / "IEC61850SecurityDataset"
DATASET_ROOT_DEFAULT = os.environ.get(DATASET_ROOT_ENV) or (
    str(_DATASET_REPO) if _DATASET_REPO.is_dir() else None)

PROJECT_ROOT = Path(__file__).resolve().parent
PROCESSED_DIR = PROJECT_ROOT / "processed_data"
# Resultados y modelos de la réplica de Pacheco et al. (carpeta pruebas_pacheco/ del repositorio)
REPO_ROOT = PROJECT_ROOT.parent
MODELS_DIR = REPO_ROOT / "pruebas_pacheco" / "modelos"
RESULTS_DIR = REPO_ROOT / "pruebas_pacheco" / "resultados"
LOGS_DIR = PROJECT_ROOT / "logs"

RECORDS_DIR = PROCESSED_DIR / "records"          # un CSV por (escenario, IED)
MANIFEST_FILE = PROCESSED_DIR / "manifest.json"
INVENTORY_FILE = LOGS_DIR / "inventory.json"
DISCREPANCIES_FILE = LOGS_DIR / "discrepancias.txt"
AUDIT_FILE = LOGS_DIR / "auditoria_muestras.json"

# Cambiar este valor cuando se modifique el significado de una fila procesada.
PROCESSED_SCHEMA_VERSION = 2

# El dataset original NUNCA se escribe. Este flag es solo documentación.
DATASET_IS_READ_ONLY = True

# ==========================================================================
# 2. Clases  (sec. 4 del requerimiento)
# ==========================================================================
CLASS_NAMES = ["Normal", "Disturbance", "Attack"]   # 0, 1, 2
CLASS_TO_IDX = {c: i for i, c in enumerate(CLASS_NAMES)}
N_CLASSES = len(CLASS_NAMES)

# Carpetas de primer nivel del dataset -> clase.
# Se comparan de forma normalizada (sin espacios/guiones/mayúsculas).
CLASS_DIR_ALIASES = {
    "normal": "Normal",
    "disturbance": "Disturbance",
    "disturbances": "Disturbance",
    "attack": "Attack",
    "attacks": "Attack",
}

# Carpetas de primer nivel que NO son datos (se ignoran en el inventario).
IGNORED_TOP_DIRS = {"sclfiles", "scl", "docs", "images", "git"}

# ==========================================================================
# 3. IEDs (sec. 3 — Tabla II del paper). Selección por defecto.
# ==========================================================================
# NOTA (auditoría de replicación, audit_muestras.py):
# La Tabla II lista para Attack solo "LIED10 and LIED12". Sin embargo, el
# README del dataset documenta que en DM/AS3 interviene LIED22. La auditoría
# debe verificar esa hipótesis sobre cada copia concreta del dataset.
#
# Por eso el PARSEO extrae los MISMOS 4 IEDs en las tres clases. Qué trazas
# entran finalmente en cada reconstrucción NO se decide aquí, sino de forma
# explícita en paper_reproduction.py (modos full / documented / paper29).
# Parsear de más es inocuo; parsear de menos impide evaluar la hipótesis.
TABLE_II_IEDS = {
    "Normal":      ["LIED10", "LIED22", "LIED12", "LIED21"],
    "Disturbance": ["LIED10", "LIED22", "LIED12", "LIED21"],
    "Attack":      ["LIED10", "LIED12"],
}

# Se extraen cuatro IEDs también en Attack para que la auditoría pueda probar
# la hipótesis LIED22 sin volver a parsear. La selección experimental posterior
# usa TABLE_II_IEDS y no confunde este superconjunto con la Tabla II.
PARSE_IEDS = {
    "Normal":      ["LIED10", "LIED22", "LIED12", "LIED21"],
    "Disturbance": ["LIED10", "LIED22", "LIED12", "LIED21"],
    "Attack":      ["LIED10", "LIED22", "LIED12", "LIED21"],
}
USE_SELECTED_IEDS = True  # --all-ieds lo desactiva (experimentos posteriores)

# ==========================================================================
# 4. Escenarios excluidos en la réplica del paper
# ==========================================================================
# El paper (Sec. II.A) analiza todos los casos EXCEPTO DoS y CompositeAttack.
# Se excluyen por defecto y la decisión queda registrada como discrepancia
# frente a "mapear todo lo que haya en la carpeta".
PAPER_EXCLUDED_PATTERNS = ["dos", "denialofservice", "composite", "others"]
EXCLUDE_PAPER_SCENARIOS = True    # --include-all-scenarios lo desactiva

# ==========================================================================
# 5. Features (sec. 6). Orden fijo. NO añadir nada más al tensor.
# ==========================================================================
FEATURES = ["I_L1", "I_L2", "I_L3", "stNum", "sqNum"]
N_FEATURES = len(FEATURES)

# --------------------------------------------------------------------------
# 5.1 De dónde salen las corrientes — VERIFICADO con inspect_payload.py
# --------------------------------------------------------------------------
# Estructura real del dataset público. Cada IED publica TRES bloques GOOSE:
#
#   <IED>CTRL/LLN0$Status        numDatSetEntries=5   -> 4 enteros + 1 booleano
#   <IED>PROT/LLN0$Alarm         numDatSetEntries=5   -> 1 entero  + 4 booleanos
#   <IED>MEAS/LLN0$Measurement   numDatSetEntries=10  -> 8 enteros + 2 flotantes
#
# Contenido del bloque Measurement (ejemplo real de LIED10 en Normal):
#     [0] 313        INTEGER  corriente fase A   <-- I_L1
#     [1] 308        INTEGER  corriente fase B   <-- I_L2
#     [2] 315        INTEGER  corriente fase C   <-- I_L3
#     [3] 38107      INTEGER  tensión fase A     (66 kV / sqrt(3) = 38.1 kV)
#     [4] 38092      INTEGER  tensión fase B
#     [5] 38116      INTEGER  tensión fase C
#     [6] 30001762   INTEGER  potencia
#     [7] 18499266   INTEGER  potencia
#     [8] 49.95      FLOAT    frecuencia [Hz]
#     [9] 0.84       FLOAT    factor de potencia
#
# Es decir: las corrientes son ENTEROS en las posiciones 0, 1 y 2, no
# flotantes. Lo confirma el README del dataset, que describe el ataque DM
# como la inyección del valor 380 en la magnitud de corriente de fase A.
#
# Si tu copia del dataset difiere, vuelve a ejecutar:
#     python inspect_payload.py --pcap "<captura>.pcapng" --ied LIED10
CURRENT_SOURCE = "int"          # "int" (enteros) | "float" (flotantes)
CURRENT_INDICES = (0, 1, 2)     # posiciones dentro de la lista elegida
# Las tramas Status/Alarm no traen corrientes. Se les asigna la medición más
# reciente del mismo IED; las tramas anteriores a la primera Measurement usan
# esa primera medición para no introducir ceros artificiales.
CURRENT_FILL_POLICY = "forward_then_initial"

# Solo se extraen corrientes de los bloques cuyo gocbRef/datSet/goID contenga
# alguno de estos patrones (comparación normalizada, sin mayúsculas ni signos).
# Los bloques Status y Alarm llevan enteros que NO son corrientes, así que
# nunca deben usarse como fuente de fasores.
MEASUREMENT_PATTERNS = ("meas",)

# Campos que se guardan en processed_data pero NO entran al modelo
# (identificación y orden temporal, sec. 6 y 15).
META_COLUMNS = ["class", "class_id", "scenario", "ied", "order",
                "t_epoch", "t_rel", "gocbRef", "src_mac"]

# ==========================================================================
# 6. Ventana temporal (sec. 8)
# ==========================================================================
WINDOW_SIZE = 700
WINDOW_START = 0
WINDOW_STRIDE = 0      # 0 => una ventana por traza (como el paper)

# ==========================================================================
# 7. Split (secs. 9 y 10)
# ==========================================================================
VAL_FRACTION = 0.20
GROUP_BY = "scenario"          # unidad de división: el escenario completo
# Política cuando una clase tiene un solo escenario y por tanto no se puede
# dividir sin leakage:
#   "stop"        -> abortar y reportar (por defecto, sec. 20)
#   "time_blocks" -> partir la traza en bloques temporales disjuntos que actúan
#                    como pseudo-escenarios (documentado, sin solape de ventanas)
SINGLE_SCENARIO_POLICY = "stop"
TIME_BLOCKS = 2

# ==========================================================================
# 8. Balanceo (sec. 11) — SOLO sobre training
# ==========================================================================
BALANCE_STRATEGY = "oversample"   # oversample | undersample | class_weight | none

# ==========================================================================
# 9. Normalización (sec. 12)
# ==========================================================================
SCALER = "standard"    # z-score ajustado únicamente con training

# ==========================================================================
# 10. Modelo (sec. 13) — arquitectura del paper, sin modificaciones
# ==========================================================================
LSTM_1_UNITS = 64
LSTM_1_RETURN_SEQUENCES = True
DROPOUT_1 = 0.30
LSTM_2_UNITS = 32
LSTM_2_RETURN_SEQUENCES = False
DROPOUT_2 = 0.30
DENSE_UNITS = 32
DENSE_ACTIVATION = "relu"
DROPOUT_3 = 0.20
OUTPUT_ACTIVATION = "softmax"

# ==========================================================================
# 11. Entrenamiento (sec. 14)
# ==========================================================================
OPTIMIZER = "adam"
LEARNING_RATE = 0.001          # "standard initial learning rate" del paper
LOSS = "categorical_crossentropy"
EPOCHS = 20
BATCH_SIZE = 32
RANDOM_SEED = 42

# ==========================================================================
# 12. Parseo GOOSE
# ==========================================================================
GOOSE_ETHERTYPE = 0x88B8
VLAN_ETHERTYPES = (0x8100, 0x88A8, 0x9100)
PCAP_EXTENSIONS = {".pcap", ".pcapng", ".cap"}
CSV_EXTENSIONS = {".csv"}

# Fuente principal de datos (sec. 2). El CSV solo sirve como verificación.
PRIMARY_SOURCE = "pcap"

# En el dataset público los CSV del directorio Attack son COPIA de los del
# directorio Normal (lo dice su propio README), por lo que no distinguen la
# clase Attack. Si esto se detecta, se reporta y se bloquea el uso de CSV
# como fuente principal.
CSV_ATTACK_EQUALS_NORMAL_IS_FATAL = True


# ==========================================================================
# Utilidades
# ==========================================================================
def ensure_dirs() -> None:
    for d in (PROCESSED_DIR, RECORDS_DIR, MODELS_DIR, RESULTS_DIR, LOGS_DIR):
        d.mkdir(parents=True, exist_ok=True)


def configure_console() -> None:
    """Evita fallos de Unicode en consolas Windows con cp1252."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def validate() -> None:
    """Falla pronto si la configuración central contiene valores no soportados."""
    if PRIMARY_SOURCE != "pcap":
        raise ValueError("PRIMARY_SOURCE debe ser 'pcap'; CSV es solo verificación")
    if GROUP_BY != "scenario":
        raise ValueError("GROUP_BY debe ser 'scenario'")
    if SCALER != "standard":
        raise ValueError("SCALER debe ser 'standard'")
    if OPTIMIZER != "adam":
        raise ValueError("OPTIMIZER debe ser 'adam'")
    if CURRENT_SOURCE not in {"int", "float"}:
        raise ValueError("CURRENT_SOURCE debe ser 'int' o 'float'")
    if CURRENT_FILL_POLICY != "forward_then_initial":
        raise ValueError("CURRENT_FILL_POLICY no soportada")
    if len(CURRENT_INDICES) != 3 or min(CURRENT_INDICES) < 0:
        raise ValueError("CURRENT_INDICES debe contener tres índices no negativos")
    if not 0 < VAL_FRACTION < 1:
        raise ValueError("VAL_FRACTION debe estar entre 0 y 1")
    if WINDOW_SIZE <= 0 or WINDOW_START < 0 or WINDOW_STRIDE < 0:
        raise ValueError("WINDOW_SIZE/START/STRIDE inválidos")
    if TIME_BLOCKS < 2:
        raise ValueError("TIME_BLOCKS debe ser al menos 2")
    if EPOCHS <= 0 or BATCH_SIZE <= 0 or LEARNING_RATE <= 0:
        raise ValueError("Parámetros de entrenamiento inválidos")


def set_global_seeds(seed: int = RANDOM_SEED) -> None:
    """Semillas fijas para reproducibilidad (sec. 14/18)."""
    import random

    os.environ["PYTHONHASHSEED"] = str(seed)
    os.environ.setdefault("TF_DETERMINISTIC_OPS", "1")
    random.seed(seed)
    try:
        import numpy as np
        np.random.seed(seed)
    except ImportError:
        pass
    try:
        import tensorflow as tf
        # Incluye inicializadores Keras, Python y NumPy cuando están disponibles.
        try:
            tf.keras.utils.set_random_seed(seed)
        except AttributeError:
            tf.random.set_seed(seed)
        try:
            tf.config.experimental.enable_op_determinism()
        except Exception:      # noqa: BLE001  (no disponible en toda versión)
            pass
    except ImportError:
        pass


def as_dict() -> dict:
    """Snapshot serializable de la configuración (sec. 18)."""
    out = {}
    for k, v in globals().items():
        if k.isupper() and not k.startswith("_"):
            out[k] = str(v) if isinstance(v, Path) else v
    return out
