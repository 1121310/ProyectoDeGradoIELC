"""
07_unir_semillas.py - Une corridas de una semilla en un solo experimento.

Correr cada semilla por separado (03_experimento.py --semillas k) permite
repartir la bateria en varios procesos y retomarla si se interrumpe. Este
script junta las corridas _s0, _s1, ... de cada configuracion en un
experimento _s0-1-2-3-4 con las metricas agregadas y por semilla.

    python multi_ied/07_unir_semillas.py --semillas 0 1 2 3 4
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict

import pandas as pd

import comun as K
from experimento import Config, guardar, metricas, resumir


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--semillas", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    a = ap.parse_args()
    grupos = defaultdict(dict)
    for p in (q for raiz in K.dirs_experimentos() for q in raiz.glob("*_s[0-9]*")):
        m = re.fullmatch(r"(.*)_s(\d+)", p.name)
        if m and (p / "resumen.json").exists():
            grupos[m.group(1)][int(m.group(2))] = p
    hechos = 0
    for base, por in sorted(grupos.items()):
        if not all(s in por for s in a.semillas):
            faltan = [s for s in a.semillas if s not in por]
            print(f"[incompleto] {base}: faltan semillas {faltan}")
            continue
        cfg_d = json.load(open(por[a.semillas[0]] / "resumen.json", encoding="utf-8"))["config"]
        cfg = Config(**{**cfg_d, "semillas": list(a.semillas)})
        pred = pd.concat([pd.read_csv(por[s] / "predicciones.csv") for s in a.semillas],
                         ignore_index=True)
        por_semilla = {int(s): metricas(g) for s, g in pred.groupby("semilla")}
        guardar({"config": cfg.__dict__ | {"semillas": list(a.semillas)}, "id": cfg.ident(),
                 "predicciones": pred, "metricas": metricas(pred),
                 "metricas_por_semilla": por_semilla, "resumen_semillas": resumir(por_semilla)})
        hechos += 1
    print(f"{hechos} experimentos unidos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
