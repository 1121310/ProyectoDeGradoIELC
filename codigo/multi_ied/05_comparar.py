"""
05_comparar.py - Tabla y figura comparando los experimentos guardados.

Lee pruebas_propias/ y pruebas_conjuntas/resultados/experimentos/*<sufijo>/resumen.json (por defecto los de 5
semillas, _s0-1-2-3-4), excepto los de un solo IED, que van en el ranking.
Reporta media y desviacion entre semillas.

Salidas:
    pruebas_conjuntas/resultados/comparacion.csv
    pruebas_conjuntas/resultados/comparacion.png
    pruebas_conjuntas/resultados/deteccion_por_escenario.csv   (fraccion de semillas que detectan
                                              cada evento; en Normal, falsas alarmas)

Uso:
    python multi_ied/05_comparar.py                  # 5 semillas
    python multi_ied/05_comparar.py --sufijo _s0     # una semilla
"""

from __future__ import annotations

import argparse
import json
import re

import numpy as np
import pandas as pd

import comun as K

NOMBRES = {
    "tabla_ii_clase": "Tabla II por clase",
    "tabla_ii": "Tabla II (4 IED)",
    "todos": "Los 18 IED",
    "evidencia": "IED con evidencia",
    "LIED10,LIED11,LIED12,LIED21,LIED22": "Tabla II + LIED11 (5 IED)",
    "LIED10,LIED11,LIED12,LIED32": "LIED10, 11, 12 y 32 (4 IED)",
}
REPR = {"absoluta": "", "diferencial": " | stNum/sqNum diferencial", "invariante": " | invariante"}


def nombre(c: dict) -> str:
    n = f"{c['modo']} | {NOMBRES.get(c['conjunto'], c['conjunto'])} | {c['etiquetado']}"
    n += REPR[c.get("representacion", "absoluta")]
    if c["ventana"] != 60:
        n += f" | ventana {c['ventana']} s"
    return n


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sufijo", default="_s0-1-2-3-4")
    a = ap.parse_args()

    filas, det = [], []
    for p in sorted((q for d in K.dirs_experimentos() for q in d.glob(f"*{a.sufijo}/resumen.json")), key=lambda p: p.parent.name):
        r = json.load(open(p, encoding="utf-8"))
        c, m = r["config"], r["metricas"]
        if c["conjunto"] not in NOMBRES and "," not in c["conjunto"]:
            continue            # experimentos de un solo IED -> 04_ranking_ied.py
        rs = r.get("resumen_semillas") or {}
        ms = r.get("metricas_por_semilla") or {"0": m}

        def mm(k):
            return (round(rs[k]["media"], 3), round(rs[k]["std"], 3)) if k in rs else (None, None)

        f = {"experimento": nombre(c), "id": p.parent.name,
             "modo": c["modo"], "conjunto": c["conjunto"], "etiquetado": c["etiquetado"],
             "representacion": c.get("representacion", "absoluta"), "ventana": c["ventana"],
             "n_semillas": rs.get("n_semillas", 1)}
        for k in ("macro_f1", "accuracy", "recall_Normal", "recall_Disturbance",
                  "recall_Attack", "eventos_detectados", "falsas_alarmas_normal"):
            f[k], f[k + "_std"] = mm(k)
        f["eventos_total"] = int(rs["eventos_total"]["media"]) if "eventos_total" in rs else None
        filas.append(f)

        # Deteccion por escenario: fraccion de semillas que detectan el evento.
        n = len(ms)
        for e in m["por_escenario"]:
            vals = [s["por_escenario"][e] for s in ms.values()]
            if vals[0]["clase"] == "Normal":
                v = float(np.mean([x["falsas_alarmas"] for x in vals]))
            else:
                v = float(np.mean([x["detectado"] for x in vals]))
            det.append({"experimento": nombre(c), "escenario": e,
                        "clase": vals[0]["clase"], "valor": round(v, 3), "n_semillas": n})

    if not filas:
        raise SystemExit("No hay experimentos. Corre antes 03_experimento.py y 07_unir_semillas.py")
    df = pd.DataFrame(filas).sort_values("macro_f1", ascending=False)
    df.to_csv(K.CONJUNTAS / "comparacion.csv", index=False)
    D = pd.DataFrame(det).pivot(index="escenario", columns="experimento", values="valor")
    orden = [e for c in K.CLASES for e in pd.DataFrame(det).query("clase == @c").escenario.unique()]
    D = D.loc[[e for e in dict.fromkeys(orden) if e in D.index]]
    D.to_csv(K.CONJUNTAS / "deteccion_por_escenario.csv")
    dibujar(df)
    pd.set_option("display.width", 250)
    cols = ["experimento", "macro_f1", "macro_f1_std", "eventos_detectados",
            "eventos_detectados_std", "falsas_alarmas_normal", "falsas_alarmas_normal_std"]
    print(df[cols].to_string(index=False))
    print("\nDeteccion por escenario (fraccion de semillas; en Normal, falsas alarmas):")
    print(D.round(2).T.to_string())
    return 0


def dibujar(df: pd.DataFrame) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    df = df.sort_values("macro_f1")
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(14, 0.5 * len(df) + 2), sharey=True,
                                  gridspec_kw={"width_ratios": [2.2, 1]})
    y = np.arange(len(df))
    h = 0.2
    colores = {"Normal": "#9ecae1", "Disturbance": "#fd8d3c", "Attack": "#a63603"}
    etiquetas = {"Normal": "Recall Normal", "Disturbance": "Recall Perturbación",
                 "Attack": "Recall Ataque"}
    for k, c in enumerate(K.CLASES):
        ax.barh(y + (k - 1) * h, df[f"recall_{c}"].fillna(0), h,
                xerr=df[f"recall_{c}_std"].fillna(0), color=colores[c], label=etiquetas[c],
                error_kw={"elinewidth": 0.8, "capsize": 1.5})
    ax.errorbar(df["macro_f1"], y, xerr=df["macro_f1_std"], fmt="kD", ms=5, capsize=2,
                label="Macro-F1")
    ax.set_yticks(y)
    ax.set_yticklabels(df["experimento"], fontsize=8)
    ax.set_xlim(0, 1.05)
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.06), frameon=False, fontsize=8)
    ax2.barh(y + h / 2, df["eventos_detectados"] / df["eventos_total"], h,
             xerr=df["eventos_detectados_std"] / df["eventos_total"], color="#525252",
             label="Eventos detectados (fracción)")
    ax2.barh(y - h / 2, df["falsas_alarmas_normal"], h, xerr=df["falsas_alarmas_normal_std"],
             color="#de2d26", label="Falsas alarmas en Normal")
    ax2.set_xlim(0, 1.05)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.06), frameon=False, fontsize=8)
    n = int(df["n_semillas"].max())
    fig.suptitle(f"Comparación de conjuntos de IED (validación dejando un escenario fuera; "
                 f"media ± desviación, {n} semilla{'s' if n > 1 else ''})")
    fig.tight_layout()
    fig.savefig(K.CONJUNTAS / "comparacion.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    raise SystemExit(main())
