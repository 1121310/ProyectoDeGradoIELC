#!/usr/bin/env python3
"""Grafica accuracy frente a start sin ocultar réplicas ni metadatos."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np

import config as C


ETIQUETAS = {
    "full": "A - Tabla II literal",
    "documented": "B - Tabla II + README",
    "paper29": "C - diferencias verificadas",
}
COLORES = {"full": "#777777", "documented": "#1f77b4", "paper29": "#d62728"}


def main() -> int:
    C.configure_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=C.RESULTS_DIR / "curvas_accuracy.png")
    ap.add_argument("--paper-reference", action="store_true",
                    help="Añade los starts 300/470/600 citados por la Fig. 3.")
    ap.add_argument("--title", default=None)
    args = ap.parse_args()
    if not args.csv.is_file():
        ap.error(f"no existe {args.csv}")

    datos: dict[str, dict[int, list[float]]] = defaultdict(lambda: defaultdict(list))
    configs = set()
    with open(args.csv, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for row in rows:
        try:
            modo, start, acc = row["modo"], int(row["start"]), float(row["accuracy"])
        except (KeyError, TypeError, ValueError) as exc:
            raise SystemExit(f"Fila inválida en {args.csv}: {row}") from exc
        if not 0 <= acc <= 1:
            raise SystemExit(f"Accuracy fuera de rango: {acc}")
        datos[modo][start].append(acc)
        configs.add((row.get("window", "?"), row.get("balance", "?"),
                     row.get("epochs", "?"), row.get("batch_size", "?"),
                     row.get("learning_rate", "?")))
    if not datos:
        raise SystemExit("El CSV no contiene resultados")
    if len(configs) != 1:
        raise SystemExit(f"El CSV mezcla configuraciones incompatibles: {sorted(configs)}")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(11, 5.5))
    if args.paper_reference:
        for x in (300, 470, 600):
            ax.axvline(x, color="orange", ls=":", lw=1.2, alpha=.8)
        ax.axhline(1.0, color="green", ls="--", lw=1.0, alpha=.6)

    for modo, por_start in sorted(datos.items()):
        xs = sorted(por_start)
        media = np.array([np.mean(por_start[x]) for x in xs])
        desv = np.array([np.std(por_start[x]) for x in xs])
        color = COLORES.get(modo)
        ax.plot(xs, media, marker="o", ms=3.5, lw=1.8,
                label=ETIQUETAS.get(modo, modo), color=color)
        if any(len(por_start[x]) > 1 for x in xs):
            ax.fill_between(xs, media - desv, media + desv, alpha=.15, color=color,
                            label=f"{modo} ±1σ entre semillas")

    window, balance, epochs, batch, lr = next(iter(configs))
    ax.set_xlabel("Índice inicial de la ventana")
    ax.set_ylabel("Accuracy de validación (media entre semillas)")
    ax.set_title(args.title or
                 f"Accuracy vs. start | window={window}, balance={balance}, "
                 f"epochs={epochs}, batch={batch}, lr={lr}")
    ax.set_ylim(0, 1.05)
    todos_x = [x for por_start in datos.values() for x in por_start]
    margen = max(1, (max(todos_x) - min(todos_x)) * .02)
    ax.set_xlim(min(todos_x) - margen, max(todos_x) + margen)
    ax.grid(alpha=.3); ax.legend(fontsize=9)
    fig.tight_layout()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out, dpi=180)
    plt.close(fig)
    print(f"Figura: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
