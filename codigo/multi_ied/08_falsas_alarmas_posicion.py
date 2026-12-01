"""
08_falsas_alarmas_posicion.py - Donde ocurren las falsas alarmas.

En el dataset todos los eventos ocurren cerca del inicio de la captura
(ataques entre los segundos 10 y 66, salvo DM/AS3; perturbaciones en el
segundo ~10), y las 14 capturas repiten la misma secuencia de corrientes.
Por eso una ventana inicial de una captura Normal es casi identica a la
ventana con el ataque de las capturas Attack, salvo por el paquete inyectado.

Este script separa las falsas alarmas de los escenarios Normal en dos zonas:
    zona del evento   ventanas que tocan los primeros ZONA_S segundos
    resto             ventanas posteriores
y cuenta en que clase cae cada falsa alarma. Si un experimento solo falla
en la zona del evento, su error se debe a la ambiguedad del dataset y no a
la operacion normal en si.

Salidas:
    pruebas_conjuntas/resultados/falsas_alarmas_posicion.csv
    pruebas_conjuntas/resultados/falsas_alarmas_posicion.png
"""

from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd

import comun as K

ZONA_S = 70  # s; el ultimo evento temprano (DoS en LIED12) termina en ~66 s


def analizar(dir_exp) -> list[dict]:
    r = json.load(open(dir_exp / "resumen.json", encoding="utf-8"))
    cfg = r["config"]
    p = pd.read_csv(dir_exp / "predicciones.csv")
    p = p[p.clase_escenario == "Normal"].copy()
    p["inicio_s"] = p.groupby(["semilla", "escenario", "ied"]).cumcount() * cfg["paso"]
    p["zona"] = np.where(p["inicio_s"] < ZONA_S, "zona_evento", "resto")
    filas = []
    for (esc, zona), g in p.groupby(["escenario", "zona"]):
        por_sem = g.groupby("semilla").apply(lambda x: (x.pred != 0).mean(), include_groups=False)
        filas.append({"id": dir_exp.name, "escenario": K.nombre_corto(esc), "zona": zona,
                      "ventanas_por_semilla": int(len(g) / g.semilla.nunique()),
                      "falsas_alarmas_media": float(por_sem.mean()),
                      "falsas_alarmas_std": float(por_sem.std(ddof=1)) if len(por_sem) > 1 else 0.0,
                      "como_Disturbance": float((g.pred == 1).mean()),
                      "como_Attack": float((g.pred == 2).mean())})
    return filas


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sufijo", default="_s0-1-2-3-4",
                    help="Analiza los experimentos cuyo id termina asi")
    a = ap.parse_args()
    import re
    dirs = []
    for d in sorted((q for r in K.dirs_experimentos() for q in r.glob(f"*{a.sufijo}")), key=lambda p: p.name):
        if not (d / "resumen.json").exists():
            continue
        conj = json.load(open(d / "resumen.json", encoding="utf-8"))["config"]["conjunto"]
        if conj in ("tabla_ii", "tabla_ii_clase", "todos", "evidencia") or "," in conj:
            # los de un solo IED van en el ranking
            dirs.append(d)
    filas = [f for d in dirs for f in analizar(d)]
    if not filas:
        raise SystemExit("No hay experimentos con ese sufijo.")
    df = pd.DataFrame(filas)
    df.to_csv(K.CONJUNTAS / "falsas_alarmas_posicion.csv", index=False)
    pd.set_option("display.width", 220)
    print(df.round(3).to_string(index=False))
    dibujar(df)
    return 0


def dibujar(df: pd.DataFrame) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    T = df.pivot_table(index="id", columns=["escenario", "zona"], values="falsas_alarmas_media")
    T = T.sort_index()
    cols = [(e, z) for e in ("No_Variable_Loading", "Variable_Loading")
            for z in ("zona_evento", "resto") if (e, z) in T.columns]
    T = T[cols]
    fig, ax = plt.subplots(figsize=(10, 0.5 * len(T) + 2))
    im = ax.imshow(T.to_numpy(), vmin=0, vmax=1, cmap="Reds", aspect="auto")
    for i in range(T.shape[0]):
        for j in range(T.shape[1]):
            v = T.iat[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                    color="white" if v > 0.6 else "black", fontsize=9)
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels([f"{e}\n{'0–70 s' if z == 'zona_evento' else '> 70 s'}" for e, z in cols])
    ax.set_yticks(range(len(T)))
    ax.set_yticklabels([i.replace("_s0-1-2-3-4", "") for i in T.index], fontsize=8)
    fig.colorbar(im, ax=ax, label="Fracción de ventanas Normal clasificadas como evento")
    ax.set_title("Falsas alarmas en operación normal según la posición de la ventana")
    fig.tight_layout()
    fig.savefig(K.CONJUNTAS / "falsas_alarmas_posicion.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    raise SystemExit(main())
