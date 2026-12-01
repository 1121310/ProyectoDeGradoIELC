#!/usr/bin/env python3
"""
paper_figures.py — Reproduce las figuras de la Sección II del paper.

    Fig. 2  Accuracy en función del intervalo de adquisición (100…1800 paquetes).
    Fig. 3  Accuracy en función del índice inicial, con intervalo de 700.
    Fig. 4  a) pérdida y b) accuracy de entrenamiento y validación.
    Fig. 5  Matriz de confusión sobre las 6 muestras de validación.

Las Fig. 2 y 3 se construyen a partir de los CSV de paper_grid.py. Cada punto
del paper es UN modelo entrenado; aquí se entrenan varias semillas por punto y
se dibuja tanto la mejor semilla (la curva comparable con el paper) como la
media ±1σ, para no ocultar la varianza real del experimento.

Uso
---
    python paper_figures.py --fig2-csv results/fig2_interval.csv \
        --fig3-csv results/fig3_start.csv --run results/paper_100_seed3_start0
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

import config as C


PAPER_LABEL = {"Normal": "Normal", "Disturbance": "Failure", "Attack": "Attack"}


def _mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def _leer_grid(path: Path, eje: str):
    """Devuelve ({x: [accuracy de cada semilla]}, {x: {semilla: accuracy}})."""
    datos: dict[int, list[float]] = defaultdict(list)
    por_semilla: dict[int, dict[int, float]] = defaultdict(dict)
    with open(path, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("error"):
                continue
            acc = row.get("accuracy")
            if acc in (None, ""):
                continue
            x, a = int(row[eje]), float(acc)
            datos[x].append(a)
            por_semilla[x][int(row["seed"])] = a
    if not datos:
        raise SystemExit(f"{path} no contiene puntos válidos")
    return dict(datos), dict(por_semilla)


def _curva(ax, datos, por_semilla, color: str, seed_ref: int,
           estilo: str = "auditoria") -> None:
    """Dibuja la curva de accuracy sobre el eje barrido.

    estilo="paper"     : una sola curva, la del modelo fijo, como en el paper.
    estilo="auditoria" : añade la media ±1σ entre semillas y la mejor semilla
                         de cada punto, que el paper no reporta pero que
                         determina cuánto vale ese 100 %.
    """
    xs = sorted(datos)
    hay_ref = all(seed_ref in por_semilla[x] for x in xs)
    if estilo != "paper":
        media = np.array([float(np.mean(datos[x])) for x in xs])
        desv = np.array([float(np.std(datos[x])) for x in xs])
        mejor = np.array([max(datos[x]) for x in xs])
        n = min(len(v) for v in datos.values())
        ax.fill_between(xs, np.clip(media - desv, 0, 1),
                        np.clip(media + desv, 0, 1),
                        color="#999999", alpha=.20, lw=0,
                        label=f"Media ±1σ de {n} semillas")
        ax.plot(xs, media, color="#666666", ls="--", lw=1.1, alpha=.9)
        ax.plot(xs, mejor, color="#2ca02c", ls=":", lw=1.2, alpha=.9,
                label="Mejor semilla en cada punto")
        ax.axhline(1.0, color="green", ls=":", lw=1.0, alpha=.7)
    if hay_ref:
        ref = np.array([por_semilla[x][seed_ref] for x in xs])
        ax.plot(xs, ref, color=color, marker="o" if estilo != "paper" else None,
                ms=3.5, lw=2,
                label=None if estilo == "paper"
                else f"Modelo del paper (semilla {seed_ref}, fija)")
    elif estilo == "paper":
        raise SystemExit(f"la semilla {seed_ref} no cubre todo el eje")
    ax.set_ylim(0, 1.06)
    ax.set_yticks(np.arange(0, 1.01, 0.1))
    ax.grid(alpha=.3)


def fig2(path_csv: Path, out: Path, seed_ref: int, estilo: str) -> None:
    datos, por_semilla = _leer_grid(path_csv, "window")
    plt = _mpl()
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    _curva(ax, datos, por_semilla, "#1f77b4", seed_ref, estilo)
    ax.set_xlabel("Acquisition interval [number of GOOSE packets]")
    ax.set_ylabel("Accuracy")
    ax.set_title("Fig. 2 — Model accuracy as a function of the acquisition interval")
    perfectos = sorted(w for w, v in datos.items() if max(v) >= 1.0)
    if estilo != "paper":
        if perfectos:
            ax.annotate(f"Alguna semilla alcanza 100 % en: "
                        f"{', '.join(str(p) for p in perfectos)}",
                        xy=(.02, .04), xycoords="axes fraction", ha="left",
                        fontsize=8, color="green")
        ax.legend(fontsize=8, loc="lower right")
    fig.tight_layout(); fig.savefig(out, dpi=200); plt.close(fig)
    print(f"Fig. 2 -> {out}   (100 % en ventanas {perfectos})")


def fig3(path_csv: Path, out: Path, seed_ref: int, estilo: str) -> None:
    datos, por_semilla = _leer_grid(path_csv, "start")
    plt = _mpl()
    fig, ax = plt.subplots(figsize=(9.0, 4.2))
    _curva(ax, datos, por_semilla, "#d62728", seed_ref, estilo)
    ax.set_xlabel("Starting index of the acquisition interval [packet]")
    ax.set_ylabel("Accuracy")
    ax.set_title("Fig. 3 — Model accuracy vs. starting index (interval = 700 packets)")
    if estilo != "paper":
        for x in (300, 470, 600):
            ax.axvline(x, color="orange", ls=":", lw=1.1, alpha=.8)
        ax.legend(fontsize=8, loc="lower right")
    fig.tight_layout(); fig.savefig(out, dpi=200); plt.close(fig)
    perfectos = sorted(s for s, v in datos.items() if max(v) >= 1.0)
    print(f"Fig. 3 -> {out}   (100 % en {len(perfectos)} índices; "
          f"ej. {perfectos[:12]})")


def fig4(run_dir: Path, out: Path) -> None:
    with open(run_dir / "history.json", encoding="utf-8") as fh:
        h = json.load(fh)
    ep = np.arange(1, len(h["loss"]) + 1)
    plt = _mpl()
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.5, 4.0))
    a.plot(ep, h["loss"], lw=1.8, label="Training")
    a.plot(ep, h["val_loss"], lw=1.8, ls="--", label="Validation")
    a.set_xlabel("Epoch"); a.set_ylabel("Loss"); a.set_title("a) Loss")
    a.grid(alpha=.3); a.legend(fontsize=9)
    b.plot(ep, h["accuracy"], lw=1.8, label="Training")
    b.plot(ep, h["val_accuracy"], lw=1.8, ls="--", label="Validation")
    b.set_xlabel("Epoch"); b.set_ylabel("Accuracy"); b.set_title("b) Accuracy")
    b.set_ylim(0, 1.06); b.grid(alpha=.3); b.legend(fontsize=9)
    fig.suptitle("Fig. 4 — Loss and accuracy for training and validation data",
                 fontsize=11)
    fig.tight_layout(); fig.savefig(out, dpi=200); plt.close(fig)
    print(f"Fig. 4 -> {out}   (val_accuracy final = {h['val_accuracy'][-1]:.4f})")


def fig5(run_dir: Path, out: Path) -> None:
    with open(run_dir / "classification_report.json", encoding="utf-8") as fh:
        rep = json.load(fh)
    cm = np.array(rep["confusion_matrix"])
    etiquetas = [PAPER_LABEL[c] for c in rep["clases"]]
    plt = _mpl()
    fig, ax = plt.subplots(figsize=(5.0, 4.4))
    im = ax.imshow(cm, cmap="Blues", vmin=0, vmax=max(1, cm.max()))
    ax.set_xticks(range(len(etiquetas)), etiquetas)
    ax.set_yticks(range(len(etiquetas)), etiquetas)
    ax.set_xlabel("Predicted label"); ax.set_ylabel("True label")
    ax.set_title(f"Fig. 5 — Confusion matrix (accuracy = {rep['accuracy']*100:.0f} %, "
                 f"n = {rep['n_muestras']})", fontsize=10)
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, cm[i, j], ha="center", va="center", fontsize=14,
                    color="white" if cm[i, j] > cm.max() / 2 else "black")
    fig.colorbar(im, ax=ax, shrink=.8)
    fig.tight_layout(); fig.savefig(out, dpi=200); plt.close(fig)
    print(f"Fig. 5 -> {out}")


def main() -> int:
    C.configure_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--fig2-csv", type=Path)
    ap.add_argument("--fig3-csv", type=Path)
    ap.add_argument("--run", type=Path,
                    help="directorio de results/<run-id> para las Fig. 4 y 5")
    ap.add_argument("--out-dir", type=Path, default=C.RESULTS_DIR / "figuras_paper")
    ap.add_argument("--estilo", choices=["paper", "auditoria"],
                    default="auditoria",
                    help="'paper' dibuja solo la curva del modelo fijo")
    ap.add_argument("--seed-ref", type=int, default=3,
                    help="semilla de la configuración que reproduce el 100 %%")
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.fig2_csv:
        sufijo = "_fiel" if args.estilo == "paper" else ""
        fig2(args.fig2_csv,
             args.out_dir / f"fig2_intervalo_adquisicion{sufijo}.png",
             args.seed_ref, args.estilo)
    if args.fig3_csv:
        sufijo = "_fiel" if args.estilo == "paper" else ""
        fig3(args.fig3_csv, args.out_dir / f"fig3_indice_inicial{sufijo}.png",
             args.seed_ref, args.estilo)
    if args.run:
        fig4(args.run, args.out_dir / "fig4_curvas_loss_accuracy.png")
        fig5(args.run, args.out_dir / "fig5_matriz_confusion.png")
    if not (args.fig2_csv or args.fig3_csv or args.run):
        ap.error("nada que graficar: usa --fig2-csv, --fig3-csv y/o --run")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
