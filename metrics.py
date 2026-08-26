"""
metrics.py — Accuracy, precision, recall, F1, matriz de confusión (sec. 17).

Sin dependencias externas: solo numpy, para que el resultado sea idéntico en
train_lstm.py y en evaluate.py.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

import config as C


def matriz_confusion(y_true, y_pred, n: int = C.N_CLASSES) -> np.ndarray:
    if n <= 0:
        raise ValueError("n debe ser positivo")
    yt = np.asarray(y_true)
    yp = np.asarray(y_pred)
    if yt.ndim != 1 or yp.ndim != 1 or len(yt) != len(yp):
        raise ValueError("y_true e y_pred deben ser vectores del mismo tamaño")
    if not np.issubdtype(yt.dtype, np.integer) or not np.issubdtype(yp.dtype, np.integer):
        if np.any(yt != np.floor(yt)) or np.any(yp != np.floor(yp)):
            raise ValueError("las etiquetas deben ser enteras")
    yt, yp = yt.astype(int), yp.astype(int)
    if np.any((yt < 0) | (yt >= n)) or np.any((yp < 0) | (yp >= n)):
        raise ValueError("etiqueta fuera del rango de la matriz de confusión")
    cm = np.zeros((n, n), dtype=int)
    for t, p in zip(yt, yp):
        cm[t, p] += 1
    return cm


def por_clase(cm: np.ndarray) -> dict:
    cm = np.asarray(cm)
    if cm.shape != (C.N_CLASSES, C.N_CLASSES) or np.any(cm < 0):
        raise ValueError(f"matriz de confusión inválida: {cm.shape}")
    out = {}
    for i, nombre in enumerate(C.CLASS_NAMES):
        tp = int(cm[i, i])
        fp = int(cm[:, i].sum() - tp)
        fn = int(cm[i, :].sum() - tp)
        p = tp / (tp + fp) if tp + fp else 0.0
        r = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * p * r / (p + r) if p + r else 0.0
        out[nombre] = {"precision": p, "recall": r, "f1": f1,
                       "support": int(cm[i].sum()), "tp": tp, "fp": fp, "fn": fn}
    return out


def reporte_completo(y_true, y_pred, info=None, mostrar: bool = True) -> dict:
    if info is not None and len(info) != len(y_true):
        raise ValueError("info debe tener una entrada por predicción")
    cm = matriz_confusion(y_true, y_pred)
    pc = por_clase(cm)
    soporte = cm.sum()
    acc = float(np.trace(cm) / soporte) if soporte else 0.0
    macro = {m: float(np.mean([pc[c][m] for c in C.CLASS_NAMES]))
             for m in ("precision", "recall", "f1")}
    pesos = np.array([pc[c]["support"] for c in C.CLASS_NAMES], dtype=float)
    w = pesos / pesos.sum() if pesos.sum() else pesos
    ponderado = {m: float(np.sum(w * [pc[c][m] for c in C.CLASS_NAMES]))
                 for m in ("precision", "recall", "f1")}

    detalle = []
    if info is not None:
        for meta, t, p in zip(info, np.asarray(y_true, int), np.asarray(y_pred, int)):
            detalle.append({**meta, "real": C.CLASS_NAMES[t],
                            "predicho": C.CLASS_NAMES[p], "acierto": bool(t == p)})

    rep = {"accuracy": acc, "confusion_matrix": cm.tolist(),
           "clases": C.CLASS_NAMES, "por_clase": pc,
           "macro_avg": macro, "weighted_avg": ponderado,
           "n_muestras": int(soporte), "detalle": detalle}
    if mostrar:
        imprimir(rep)
    return rep


def imprimir(rep: dict) -> None:
    cm = np.array(rep["confusion_matrix"])
    ini = [c[0] for c in C.CLASS_NAMES]        # N, D, A

    print("\n" + "=" * 60)
    print("RESULTADOS DE VALIDACIÓN")
    print("=" * 60)
    print("\n                    Predicted")
    print("             " + "".join(f"{x:>5s}" for x in ini))
    for i, nombre in enumerate(C.CLASS_NAMES):
        print(f"  Actual {ini[i]}   " + "".join(f"{v:>5d}" for v in cm[i])
              + f"    ({nombre})")

    print(f"\n{'Clase':<14s}{'Precision':>11s}{'Recall':>9s}{'F1':>9s}{'Support':>9s}")
    for nombre in C.CLASS_NAMES:
        m = rep["por_clase"][nombre]
        print(f"{nombre:<14s}{m['precision']:>11.4f}{m['recall']:>9.4f}"
              f"{m['f1']:>9.4f}{m['support']:>9d}")
    ma, wa = rep["macro_avg"], rep["weighted_avg"]
    print(f"{'macro avg':<14s}{ma['precision']:>11.4f}{ma['recall']:>9.4f}"
          f"{ma['f1']:>9.4f}{rep['n_muestras']:>9d}")
    print(f"{'weighted avg':<14s}{wa['precision']:>11.4f}{wa['recall']:>9.4f}"
          f"{wa['f1']:>9.4f}{rep['n_muestras']:>9d}")
    print(f"\nAccuracy: {rep['accuracy']:.4f}  ({rep['n_muestras']} ventanas)")

    if rep["detalle"]:
        print("\nDetalle por ventana de validación:")
        for d in rep["detalle"]:
            marca = "OK " if d["acierto"] else "ERR"
            print(f"  [{marca}] {d.get('scenario',''):<28s} "
                  f"{d.get('ied',''):<9s} start={d.get('start',0):<5d} "
                  f"real={d['real']:<12s} pred={d['predicho']}")
    print("=" * 60)


def guardar_metricas(rep: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    with open(out_dir / "classification_report.json", "w", encoding="utf-8") as fh:
        json.dump({k: v for k, v in rep.items() if k != "detalle"},
                  fh, indent=2, ensure_ascii=False)

    cm = np.array(rep["confusion_matrix"])
    with open(out_dir / "confusion_matrix.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([""] + [f"pred_{c}" for c in C.CLASS_NAMES])
        for i, c in enumerate(C.CLASS_NAMES):
            w.writerow([f"real_{c}"] + list(cm[i]))

    if rep["detalle"]:
        with open(out_dir / "predicciones_validacion.csv", "w", newline="",
                  encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rep["detalle"][0].keys()))
            w.writeheader()
            w.writerows(rep["detalle"])

    _plot_cm(cm, out_dir / "confusion_matrix.png")


def _plot_cm(cm: np.ndarray, path: Path) -> None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    fig, ax = plt.subplots(figsize=(4.6, 4.2))
    ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(C.N_CLASSES), C.CLASS_NAMES, rotation=20)
    ax.set_yticks(range(C.N_CLASSES), C.CLASS_NAMES)
    ax.set_xlabel("Predicted"); ax.set_ylabel("Actual")
    umbral = cm.max() / 2 if cm.max() else 0
    for i in range(C.N_CLASSES):
        for j in range(C.N_CLASSES):
            ax.text(j, i, cm[i, j], ha="center", va="center",
                    color="white" if cm[i, j] > umbral else "black")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
