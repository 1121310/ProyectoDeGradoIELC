"""
dataprep.py — Carga, ventaneo, split, balanceo y normalización.

Lo usan diagnostics.py, train_lstm.py, evaluate.py y crossval_loso.py, de modo
que el reporte de diagnóstico y el entrenamiento describen exactamente el mismo
reparto de datos.
"""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

import config as C
from provenance import sha256_file


# ==========================================================================
# Carga
# ==========================================================================

def cargar_manifest(path: Path = C.MANIFEST_FILE) -> dict:
    if not path.exists():
        raise SystemExit(
            f"No existe {path}. Ejecuta primero:  python parse_goose.py "
            f"--dataset-root <ruta>"
        )
    with open(path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    requeridas = {"schema_version", "dataset_root", "features", "trazas",
                  "escenarios", "usar_parse_ieds", "excluir_dos_composite"}
    faltan = requeridas - set(manifest)
    if faltan:
        raise SystemExit(f"Manifiesto incompleto; faltan {sorted(faltan)}. Reparsea.")
    if manifest["schema_version"] != C.PROCESSED_SCHEMA_VERSION:
        raise SystemExit(
            f"Manifiesto schema={manifest['schema_version']}, código espera "
            f"{C.PROCESSED_SCHEMA_VERSION}. Ejecuta de nuevo parse_goose.py."
        )
    if manifest["features"] != C.FEATURES:
        raise SystemExit(
            f"Features del manifiesto {manifest['features']} no coinciden con "
            f"config.py {C.FEATURES}. Reparsea los datos."
        )
    return manifest


def cargar_traza(nombre: str, records_dir: Path = C.RECORDS_DIR) -> np.ndarray:
    """Devuelve la matriz (T, 5) con las columnas en el orden de C.FEATURES."""
    root = records_dir.resolve()
    path = (root / nombre).resolve()
    if path.parent != root:
        raise ValueError(f"Ruta de traza fuera de records_dir: {nombre}")
    with open(path, newline="", encoding="utf-8") as fh:
        rd = csv.DictReader(fh)
        faltan = set(C.FEATURES) - set(rd.fieldnames or [])
        if faltan:
            raise ValueError(f"{nombre}: faltan columnas {sorted(faltan)}")
        filas = [[float(r[f]) for f in C.FEATURES] for r in rd]
    arr = np.asarray(filas, dtype=np.float64)
    if arr.ndim != 2 or arr.shape[1:] != (C.N_FEATURES,):
        raise ValueError(f"{nombre}: forma inválida {arr.shape}")
    if not np.isfinite(arr).all():
        raise ValueError(f"{nombre}: contiene NaN o infinito")
    return arr


def cargar_todo(manifest: dict, records_dir: Path = C.RECORDS_DIR):
    """Devuelve (lista_de_matrices, lista_de_metadatos)."""
    X, meta = [], []
    root = records_dir.resolve()
    for t in manifest["trazas"]:
        path = (root / t["archivo"]).resolve()
        if path.parent != root:
            raise ValueError(f"Ruta fuera de records_dir: {t['archivo']}")
        if t.get("archivo_sha256") and sha256_file(path) != t["archivo_sha256"]:
            raise ValueError(f"La traza fue modificada después del parseo: {path}")
        X.append(cargar_traza(t["archivo"], records_dir))
        meta.append(t)
    return X, meta


# ==========================================================================
# Ventaneo (sec. 8)
# ==========================================================================

def hacer_ventanas(X, meta, window: int, start: int, stride: int = 0):
    """
    stride == 0  -> una ventana por traza: [start, start+window).
                    Es el esquema del paper (una muestra = un IED × escenario).
    stride  > 0  -> ventanas deslizantes dentro de la traza.

    Devuelve (Xw, yw, grupos, info, descartes) donde `grupos` es el escenario
    de cada ventana: la unidad de división por defecto.
    """
    if window <= 0 or start < 0 or stride < 0:
        raise ValueError("window debe ser >0 y start/stride deben ser >=0")
    if len(X) != len(meta):
        raise ValueError("X y meta deben tener la misma longitud")

    Xw, yw, grupos, info = [], [], [], []
    descartes = []

    for M, m in zip(X, meta):
        T = M.shape[0]
        inicios = ([start] if stride <= 0
                   else list(range(start, T - window + 1, stride)))
        if not inicios or start + window > T:
            descartes.append((m["scenario"], m["ied"], T))
            continue
        for s in inicios:
            if s + window > T:
                continue
            Xw.append(M[s:s + window])
            yw.append(m["class_id"])
            grupos.append(m["scenario"])
            info.append({"scenario": m["scenario"], "ied": m["ied"],
                         "class": m["class"], "start": s})

    if not Xw:
        raise SystemExit(
            f"Ninguna traza alcanza {start}+{window} paquetes GOOSE.\n"
            f"Trazas más cortas: "
            f"{sorted(descartes, key=lambda d: d[2])[:5]}"
        )
    return (np.asarray(Xw, dtype=np.float32),
            np.asarray(yw, dtype=np.int64),
            np.asarray(grupos), info, descartes)


# ==========================================================================
# Split
# ==========================================================================

class SplitImposible(Exception):
    """Una clase no tiene escenarios suficientes para dividir sin leakage."""


def split_por_escenario(y, grupos, val_fraction: float, seed: int):
    """
    Reparte ESCENARIOS COMPLETOS. Ninguna ventana de un escenario asignado a
    train puede aparecer en validación. Es el protocolo correcto.
    """
    _validar_split(y, grupos, val_fraction)
    rng = np.random.default_rng(seed)
    clase_de = {}
    for g, lbl in zip(grupos, y):
        anterior = clase_de.setdefault(g, int(lbl))
        if anterior != int(lbl):
            raise ValueError(f"El grupo {g!r} aparece con más de una clase")

    problemas, val = [], []
    for c in range(C.N_CLASSES):
        esc = sorted([g for g, lbl in clase_de.items() if lbl == c])
        if len(esc) == 0:
            problemas.append(f"la clase {C.CLASS_NAMES[c]} no tiene escenarios")
            continue
        if len(esc) == 1:
            problemas.append(
                f"la clase {C.CLASS_NAMES[c]} solo tiene 1 escenario "
                f"({esc[0]}): no se puede dividir por escenario sin dejarla "
                f"fuera de train o de validación")
            continue
        n_val = min(max(1, int(round(val_fraction * len(esc)))), len(esc) - 1)
        val += list(rng.permutation(esc)[:n_val])

    if problemas:
        raise SplitImposible("; ".join(problemas))

    val = set(val)
    m_val = np.array([g in val for g in grupos])
    train_esc = sorted({g for g in grupos if g not in val})
    return ~m_val, m_val, train_esc, sorted(val)


def split_aleatorio(y, grupos, val_fraction: float, seed: int):
    """
    Reparte VENTANAS al azar, estratificando por clase.

    Es el protocolo del paper (80/20 sobre las 29 muestras) y produce data
    leakage: ventanas del mismo escenario caen en train y en validación.
    Se incluye ÚNICAMENTE para poder reproducir y contrastar su resultado.
    No debe reportarse como estimación de generalización.
    """
    _validar_split(y, grupos, val_fraction)
    rng = np.random.default_rng(seed)
    m_val = np.zeros(len(y), dtype=bool)
    for c in range(C.N_CLASSES):
        idx = np.where(y == c)[0]
        if len(idx) == 0:
            continue
        if len(idx) < 2:
            raise SplitImposible(
                f"la clase {C.CLASS_NAMES[c]} solo tiene una muestra"
            )
        n_val = min(max(1, int(round(val_fraction * len(idx)))), len(idx) - 1)
        m_val[rng.permutation(idx)[:n_val]] = True

    esc_tr = sorted(set(np.asarray(grupos)[~m_val]))
    esc_va = sorted(set(np.asarray(grupos)[m_val]))
    return ~m_val, m_val, esc_tr, esc_va


def _validar_split(y, grupos, val_fraction: float) -> None:
    y = np.asarray(y)
    grupos = np.asarray(grupos)
    if y.ndim != 1 or grupos.ndim != 1 or len(y) != len(grupos) or not len(y):
        raise ValueError("y y grupos deben ser vectores no vacíos del mismo tamaño")
    if not 0 < val_fraction < 1:
        raise ValueError("val_fraction debe estar estrictamente entre 0 y 1")
    if np.any((y < 0) | (y >= C.N_CLASSES)):
        raise ValueError("y contiene etiquetas fuera del rango configurado")


def particionar_en_bloques(grupos, info, y, n_bloques: int, window: int):
    """
    Política alternativa para clases con un solo escenario: dividir cada
    escenario en `n_bloques` tramos temporales DISJUNTOS que actúan como
    pseudo-escenarios. Requiere ventanas deslizantes (stride>0).
    """
    if n_bloques < 2 or window <= 0:
        raise ValueError("n_bloques debe ser >=2 y window >0")
    if not (len(grupos) == len(info) == len(y)):
        raise ValueError("grupos, info e y deben tener la misma longitud")

    por_esc = defaultdict(list)
    for i, g in enumerate(grupos):
        por_esc[g].append(i)

    nuevos = list(grupos)
    keep = np.ones(len(grupos), dtype=bool)
    grupos_por_clase = defaultdict(set)
    for g, lbl in zip(grupos, y):
        grupos_por_clase[int(lbl)].add(g)
    singleton = set().union(*(s for s in grupos_por_clase.values() if len(s) == 1))

    for g, idxs in por_esc.items():
        if g not in singleton:
            continue
        starts = sorted({int(info[i]["start"]) for i in idxs})
        if len(starts) < n_bloques:
            keep[idxs] = False
            continue
        inicio, fin = starts[0], starts[-1] + window
        limites = np.linspace(inicio, fin, n_bloques + 1)
        for i in idxs:
            s, e = int(info[i]["start"]), int(info[i]["start"]) + window
            asignado = None
            for k in range(n_bloques):
                izq = int(np.floor(limites[k]))
                der = int(np.ceil(limites[k + 1]))
                if s >= izq and e <= der:
                    asignado = k
                    break
            if asignado is None:
                keep[i] = False  # ventana que cruza una frontera: se descarta
            else:
                nuevos[i] = f"{g}#b{asignado}"
    return keep, np.asarray(nuevos)


# ==========================================================================
# Balanceo (sec. 11) — SOLO training
# ==========================================================================

def distribucion(y) -> dict:
    c = np.bincount(np.asarray(y, dtype=int), minlength=C.N_CLASSES)
    return {C.CLASS_NAMES[i]: int(c[i]) for i in range(C.N_CLASSES)}


def balancear_train(Xtr, ytr, estrategia: str, seed: int):
    """
    Devuelve (X, y, class_weight, resumen). Nunca toca validación/test.

    oversample   : replica muestras de las clases minoritarias
    undersample  : recorta las mayoritarias
    class_weight : no cambia los datos; pondera la pérdida
    none         : sin balanceo
    """
    if estrategia not in {"oversample", "undersample", "class_weight", "none"}:
        raise ValueError(f"estrategia de balanceo desconocida: {estrategia}")
    if len(Xtr) != len(ytr) or not len(ytr):
        raise ValueError("training vacío o X/y desalineados")
    antes = distribucion(ytr)
    rng = np.random.default_rng(seed)
    cuentas = np.bincount(ytr, minlength=C.N_CLASSES)
    presentes = [c for c in range(C.N_CLASSES) if cuentas[c] > 0]
    if len(presentes) != C.N_CLASSES:
        faltan = [C.CLASS_NAMES[c] for c in range(C.N_CLASSES) if not cuentas[c]]
        raise SplitImposible(f"faltan clases en training: {faltan}")

    if estrategia == "class_weight":
        total = cuentas.sum()
        cw = {c: float(total / (len(presentes) * cuentas[c])) for c in presentes}
        return Xtr, ytr, cw, {"estrategia": estrategia, "antes": antes,
                              "despues": antes, "class_weight": cw}

    if estrategia == "none":
        return Xtr, ytr, None, {"estrategia": estrategia, "antes": antes,
                                "despues": antes}

    objetivo = (max(cuentas[presentes]) if estrategia == "oversample"
                else min(cuentas[presentes]))
    idx = []
    for c in presentes:
        pool = np.where(ytr == c)[0]
        if len(pool) >= objetivo:
            idx += list(rng.permutation(pool)[:objetivo])
        else:
            extra = rng.choice(pool, size=objetivo - len(pool), replace=True)
            idx += list(pool) + list(extra)
    idx = np.array(sorted(idx))
    rng.shuffle(idx)
    return (Xtr[idx], ytr[idx], None,
            {"estrategia": estrategia, "antes": antes,
             "despues": distribucion(ytr[idx])})


# ==========================================================================
# Normalización (sec. 12) — ajustada SOLO con train
# ==========================================================================

class Scaler:
    """Z-score por feature. Se serializa a JSON para reproducibilidad."""

    def __init__(self, mu=None, sd=None, features=None):
        self.mu = np.asarray(mu) if mu is not None else None
        self.sd = np.asarray(sd) if sd is not None else None
        self.features = features or list(C.FEATURES)

    def fit(self, X):
        X = np.asarray(X)
        if X.ndim != 3 or X.shape[-1] != len(self.features) or not X.size:
            raise ValueError(f"Tensor de training inválido para Scaler: {X.shape}")
        if not np.isfinite(X).all():
            raise ValueError("El tensor de training contiene NaN o infinito")
        plano = X.reshape(-1, X.shape[-1])
        self.mu = plano.mean(axis=0)
        self.sd = plano.std(axis=0)
        self.sd[self.sd == 0] = 1.0
        return self

    def transform(self, X):
        X = np.asarray(X)
        if self.mu is None or self.sd is None:
            raise RuntimeError("Scaler sin ajustar")
        if X.ndim != 3 or X.shape[-1] != len(self.mu):
            raise ValueError(f"Tensor incompatible con Scaler: {X.shape}")
        if not np.isfinite(X).all() or not np.isfinite(self.mu).all() \
                or not np.isfinite(self.sd).all() or np.any(self.sd <= 0):
            raise ValueError("Scaler o tensor contiene valores no finitos/inválidos")
        return ((X - self.mu) / self.sd).astype(np.float32)

    def save(self, path: Path):
        if self.mu is None or self.sd is None:
            raise RuntimeError("No se puede guardar un Scaler sin ajustar")
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"tipo": "standard", "features": self.features,
                       "mu": self.mu.tolist(), "sd": self.sd.tolist()},
                      fh, indent=2)

    @staticmethod
    def load(path: Path) -> "Scaler":
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        if d.get("tipo") != "standard" or d.get("features") != C.FEATURES:
            raise ValueError("Scaler incompatible con la configuración actual")
        sc = Scaler(d["mu"], d["sd"], d["features"])
        if sc.mu.shape != (C.N_FEATURES,) or sc.sd.shape != (C.N_FEATURES,) \
                or not np.isfinite(sc.mu).all() or not np.isfinite(sc.sd).all() \
                or np.any(sc.sd <= 0):
            raise ValueError("Parámetros inválidos en scaler.json")
        return sc
