"""
05_comparar.py - Tabla y figura comparando todos los experimentos guardados.

Lee resultados/experimentos/*/resumen.json (excepto los de un solo IED, que
van en el ranking) y genera:
    resultados/comparacion.csv
    resultados/comparacion.png
    resultados/deteccion_por_escenario.csv   (que escenario detecta cada conjunto)
"""

from __future__ import annotations

import json

import pandas as pd

import comun as K

NOMBRES = {
    "tabla_ii_clase": "Tabla II por clase",
    "tabla_ii": "Tabla II (4 IED)",
    "todos": "Los 18 IED",
    "evidencia": "IED con evidencia",
}


def main() -> int:
    filas, det = [], []
    for p in sorted((K.RESULTADOS / "experimentos").glob("*/resumen.json")):
        r = json.load(open(p, encoding="utf-8"))
        c, m = r["config"], r["metricas"]
        if c["conjunto"] not in NOMBRES and "," not in c["conjunto"]:
            continue            # experimentos de un solo IED -> 04_ranking_ied.py
        nombre = f"{c['modo']} | {NOMBRES.get(c['conjunto'], c['conjunto'])} | {c['etiquetado']}"
        eventos = [v for v in m["por_escenario"].values() if v["clase"] != "Normal"]
        normales = [v for v in m["por_escenario"].values() if v["clase"] == "Normal"]
        filas.append({
            "experimento": nombre, "id": p.parent.name,
            "macro_f1": round(m["macro_f1"], 3), "accuracy": round(m["accuracy"], 3),
            **{f"recall_{k}": (round(v, 3) if v is not None else None)
               for k, v in m["recall"].items()},
            "eventos_detectados": f"{sum(v['detectado'] for v in eventos)}/{len(eventos)}",
            "falsas_alarmas_normal": round(sum(v["falsas_alarmas"] for v in normales)
                                           / max(len(normales), 1), 3),
        })
        for e, v in m["por_escenario"].items():
            det.append({"experimento": nombre, "escenario": e, "clase": v["clase"],
                        "valor": v.get("recall_evento", v.get("falsas_alarmas"))})

    if not filas:
        raise SystemExit("No hay experimentos. Corre antes 03_experimento.py")
    df = pd.DataFrame(filas).sort_values("macro_f1", ascending=False)
    df.to_csv(K.RESULTADOS / "comparacion.csv", index=False)
    D = pd.DataFrame(det).pivot(index="escenario", columns="experimento", values="valor")
    D.to_csv(K.RESULTADOS / "deteccion_por_escenario.csv")
    dibujar(df)
    pd.set_option("display.width", 200)
    print(df.drop(columns="id").to_string(index=False))
    print("\nRecall del evento por escenario (en Normal, fraccion de falsas alarmas):")
    print(D.round(2).to_string())
    return 0


def dibujar(df: pd.DataFrame) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    df = df.sort_values("macro_f1")
    fig, ax = plt.subplots(figsize=(10, 0.55 * len(df) + 1.5))
    y = np.arange(len(df))
    h = 0.2
    colores = {"Normal": "#9ecae1", "Disturbance": "#fd8d3c", "Attack": "#a63603"}
    etiquetas = {"Normal": "Recall Normal", "Disturbance": "Recall Perturbación",
                 "Attack": "Recall Ataque"}
    for k, c in enumerate(K.CLASES):
        ax.barh(y + (k - 1) * h, df[f"recall_{c}"].fillna(0), h,
                color=colores[c], label=etiquetas[c])
    ax.plot(df["macro_f1"], y, "kD", label="Macro-F1")
    ax.set_yticks(y)
    ax.set_yticklabels(df["experimento"])
    ax.set_xlim(0, 1.05)
    ax.set_title("Comparación de conjuntos de IED (validación dejando un escenario fuera)")
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.45, -0.08), frameon=False)
    fig.tight_layout()
    fig.savefig(K.RESULTADOS / "comparacion.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    raise SystemExit(main())
