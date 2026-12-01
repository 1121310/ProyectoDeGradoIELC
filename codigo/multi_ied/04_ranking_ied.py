"""
04_ranking_ied.py - Que tan util es cada IED por si solo.

Entrena y evalua un clasificador por cada IED, usando unicamente las trazas
de ese IED (modo traza, validacion dejando un escenario fuera). El resultado
dice que IED aportan informacion para cada clase y cuales no.

Uso:
    python multi_ied/04_ranking_ied.py                 # los 18 IED
    python multi_ied/04_ranking_ied.py --ieds LIED10 LIED11 UFIED

Salidas:
    pruebas_propias/resultados/ranking_ied.csv
    pruebas_propias/resultados/ranking_ied.png
    pruebas_propias/resultados/experimentos/traza_<IED>_.../   (un experimento por IED)
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys

import numpy as np
import pandas as pd

import comun as K
import config as C
from experimento import Config


def main() -> int:
    C.configure_console()
    ap = argparse.ArgumentParser(description="Ranking de IED individuales")
    ap.add_argument("--ieds", nargs="+", default=None)
    ap.add_argument("--etiquetado", choices=["evento", "escenario"], default="evento")
    ap.add_argument("--semillas", type=int, nargs="+", default=[0])
    ap.add_argument("--epocas", type=int, default=20)
    a = ap.parse_args()

    man = K.cargar_manifest()
    ieds = a.ieds or sorted({t["ied"] for t in man["trazas"]})
    filas = []
    for ied in ieds:
        cfg = Config(modo="traza", conjunto=ied, etiquetado=a.etiquetado,
                     semillas=a.semillas, epocas=a.epocas)
        dest = K.dir_experimento(cfg.ident()) / "resumen.json"
        if dest.exists():
            print(f"{ied}: ya existe, se reutiliza")
        else:
            # Un proceso por IED para que TensorFlow libere la memoria entre corridas.
            print(f"\n=== {ied} ===", flush=True)
            subprocess.run([sys.executable, str(K.AQUI / "03_experimento.py"),
                            "--conjunto", ied, "--etiquetado", a.etiquetado,
                            "--epocas", str(a.epocas),
                            "--semillas", *map(str, a.semillas)],
                           check=True, stdout=subprocess.DEVNULL)
        r = json.load(open(dest, encoding="utf-8"))
        m, rs = r["metricas"], r.get("resumen_semillas") or {}
        det = [v for v in m["por_escenario"].values() if v["clase"] != "Normal"]
        ms = r.get("metricas_por_semilla") or {"0": m}
        # Eventos que el IED detecta en la mayoria de las semillas
        mayoria = [e for e, v in m["por_escenario"].items() if v["clase"] != "Normal"
                   and np.mean([s["por_escenario"][e]["detectado"] for s in ms.values()]) > 0.5]
        fila = {"ied": ied, "n_semillas": rs.get("n_semillas", 1),
                "eventos_total": len(det),
                "eventos_mayoria_semillas": " ".join(mayoria)}
        for k in ("eventos_detectados", "macro_f1", "accuracy", "falsas_alarmas_normal",
                  *[f"recall_{c}" for c in K.CLASES]):
            fila[k] = rs[k]["media"] if k in rs else None
            fila[k + "_std"] = rs[k]["std"] if k in rs else None
        filas.append(fila)
        print(f"{ied}: macro-F1={fila['macro_f1']:.3f}  "
              f"eventos detectados {fila['eventos_detectados']:.1f}/{len(det)}")

    # Se ordena por eventos detectados. El macro-F1 solo promedia las clases con
    # ventanas reales, asi que un IED que no ve ningun ataque lo calcula con dos
    # clases y no es comparable con uno que ve las tres.
    df = pd.DataFrame(filas).sort_values(["eventos_detectados", "macro_f1"],
                                         ascending=False)
    df.to_csv(K.RESULTADOS / "ranking_ied.csv", index=False)
    dibujar(df)
    print("\n" + df.to_string(index=False))
    return 0


def dibujar(df: pd.DataFrame) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    tii = set(K.IEDS_TABLA_II["Normal"])
    fig, (ax0, ax) = plt.subplots(2, 1, figsize=(11, 7), sharex=True,
                                  gridspec_kw={"height_ratios": [1, 1.6]})
    x = np.arange(len(df))
    w = 0.27
    tot = df["eventos_total"].iloc[0]
    ax0.bar(x, df["eventos_detectados"], yerr=df["eventos_detectados_std"].fillna(0),
            color="#525252", capsize=2)
    ax0.set_ylim(0, tot + 0.5)
    ax0.yaxis.set_major_locator(plt.MaxNLocator(integer=True))
    ax0.set_ylabel(f"Eventos detectados\n(de {tot})")
    n = int(df["n_semillas"].max())
    ax0.set_title("Desempeño con un solo IED (en negrita los IED de la Tabla II de Pacheco et al.; "
                  f"media ± desviación, {n} semilla{'s' if n > 1 else ''})")
    colores = {"Normal": "#9ecae1", "Disturbance": "#fd8d3c", "Attack": "#a63603"}
    nombres = {"Normal": "Normal", "Disturbance": "Perturbación", "Attack": "Ataque"}
    for k, c in enumerate(K.CLASES):
        ax.bar(x + (k - 1) * w, df[f"recall_{c}"].fillna(0), w,
               yerr=df[f"recall_{c}_std"].fillna(0), capsize=1.5,
               error_kw={"elinewidth": 0.7},
               color=colores[c], label=f"Recall {nombres[c]}")
    ax.set_xticks(x)
    ax.set_xticklabels(df["ied"], rotation=60, ha="right")
    for lab, ied in zip(ax.get_xticklabels(), df["ied"]):
        if ied in tii:
            lab.set_fontweight("bold")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Recall por clase")
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.28), frameon=False)
    fig.tight_layout()
    fig.savefig(K.RESULTADOS / "ranking_ied.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    raise SystemExit(main())
