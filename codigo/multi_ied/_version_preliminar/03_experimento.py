"""
03_experimento.py - Corre un experimento con un conjunto de IED.

Ejemplos:
    # Linea base con los IED de la Tabla II y etiquetado por escenario
    python multi_ied/03_experimento.py --conjunto tabla_ii_clase --etiquetado escenario

    # Los 18 IED, etiquetado por evento
    python multi_ied/03_experimento.py --conjunto todos

    # Fusion de los IED con evidencia en entrenamiento
    python multi_ied/03_experimento.py --modo fusion --conjunto evidencia

    # Lista propia
    python multi_ied/03_experimento.py --conjunto LIED10,LIED11,LIED12

Resultados en resultados/experimentos/<id>/ (resumen.json y predicciones.csv).
"""

from __future__ import annotations

import argparse
import json

import comun as K
import config as C
from experimento import Config, ejecutar, guardar


def main() -> int:
    C.configure_console()
    ap = argparse.ArgumentParser(description="Experimento multi-IED")
    ap.add_argument("--modo", choices=["traza", "fusion"], default="traza")
    ap.add_argument("--conjunto", default="todos",
                    help="tabla_ii | tabla_ii_clase | todos | evidencia | LIED10,LIED11,...")
    ap.add_argument("--etiquetado", choices=["evento", "escenario"], default="evento")
    ap.add_argument("--ventana", type=int, default=60)
    ap.add_argument("--paso", type=int, default=30)
    ap.add_argument("--sin-tasa", action="store_true")
    ap.add_argument("--sin-dos-composite", action="store_true")
    ap.add_argument("--semillas", type=int, nargs="+", default=[0])
    ap.add_argument("--epocas", type=int, default=20)
    ap.add_argument("--forzar", action="store_true", help="Repetir aunque ya exista")
    a = ap.parse_args()

    cfg = Config(modo=a.modo, conjunto=a.conjunto, etiquetado=a.etiquetado,
                 ventana=a.ventana, paso=a.paso, con_tasa=not a.sin_tasa,
                 incluir_dos_composite=not a.sin_dos_composite,
                 semillas=a.semillas, epocas=a.epocas)
    print(f"Experimento {cfg.ident()}")
    if (K.RESULTADOS / "experimentos" / cfg.ident() / "resumen.json").exists() and not a.forzar:
        print("Ya existe. Usa --forzar para repetirlo.")
        return 0
    res = ejecutar(cfg)
    guardar(res)
    m = res["metricas"]
    print(f"\naccuracy={m['accuracy']:.3f}  macro-F1={m['macro_f1']:.3f}")
    print("recall por clase:", json.dumps(m["recall"]))
    print("por escenario:")
    for e, v in m["por_escenario"].items():
        print(f"  {e:22s} {v}")
    print(f"\nGuardado en {K.RESULTADOS / 'experimentos' / res['id']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
