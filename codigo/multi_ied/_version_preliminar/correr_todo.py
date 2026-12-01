"""
correr_todo.py - Corre la bateria preliminar completa en orden.

    python multi_ied/correr_todo.py --dataset-root "C:/ruta/IEC61850SecurityDataset"

Pasos que ya tienen resultados guardados se saltan, asi que se puede
interrumpir y volver a lanzar. Usa --rapido para una prueba corta (3 epocas).
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent

EXPERIMENTOS = [
    # Protocolo de Pacheco (IED por clase, etiqueta por escenario) evaluado por escenarios
    ["--conjunto", "tabla_ii_clase", "--etiquetado", "escenario"],
    # Mismos 4 IED con etiquetado por evento
    ["--conjunto", "tabla_ii"],
    # Ampliaciones
    ["--conjunto", "todos"],
    ["--conjunto", "evidencia"],
    # Fusion: una muestra con los canales de varios IED
    ["--modo", "fusion", "--conjunto", "tabla_ii"],
    ["--modo", "fusion", "--conjunto", "evidencia"],
    ["--modo", "fusion", "--conjunto", "todos"],
]


def correr(script: str, *args: str) -> None:
    cmd = [sys.executable, str(AQUI / script), *args]
    print("\n>>>", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset-root", default=None)
    ap.add_argument("--rapido", action="store_true")
    a = ap.parse_args()
    extra = ["--epocas", "3"] if a.rapido else []

    if not (AQUI / "datos" / "manifest.json").exists():
        if not a.dataset_root:
            sys.exit("Falta --dataset-root para extraer las trazas la primera vez.")
        correr("01_extraer_todos.py", "--dataset-root", a.dataset_root)
    correr("02_mapa_evidencia.py")
    for args in EXPERIMENTOS:
        correr("03_experimento.py", *args, *extra)
    correr("04_ranking_ied.py", *extra)
    correr("05_comparar.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
