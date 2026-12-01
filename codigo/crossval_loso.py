#!/usr/bin/env python3
"""
crossval_loso.py — Validación cruzada dejando un escenario fuera.

Con 12 escenarios y una única partición 80/20, el accuracy depende demasiado
de qué escenario tocó en validación. Leave-One-Scenario-Out entrena tantos
modelos como escenarios haya, dejando cada vez uno fuera, y agrega TODAS las
predicciones en una sola matriz de confusión.

Sigue sin haber leakage: el escenario de validación de cada fold nunca aparece
en el entrenamiento de ese fold.

Uso
---
    python crossval_loso.py
    python crossval_loso.py --window 700 --start 300
    python crossval_loso.py --repeats 3        # promedia sobre 3 semillas

Salida: pruebas_pacheco/resultados/loso_w<W>_s<S>/  con la matriz de confusión agregada, el
accuracy por fold y el classification report global.
"""

from __future__ import annotations

import argparse
import csv
import json

import numpy as np

import config as C
import dataprep as D
from metrics import guardar_metricas, matriz_confusion, reporte_completo
from train_lstm import construir_modelo
from provenance import code_fingerprint, manifest_fingerprint, safe_output_dir


def main() -> int:
    C.configure_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--window", type=int, default=C.WINDOW_SIZE)
    ap.add_argument("--start", type=int, default=C.WINDOW_START)
    ap.add_argument("--stride", type=int, default=C.WINDOW_STRIDE)
    ap.add_argument("--balance", default=C.BALANCE_STRATEGY,
                    choices=["oversample", "undersample", "class_weight", "none"])
    ap.add_argument("--epochs", type=int, default=C.EPOCHS)
    ap.add_argument("--batch-size", type=int, default=C.BATCH_SIZE)
    ap.add_argument("--learning-rate", type=float, default=C.LEARNING_RATE)
    ap.add_argument("--seed", type=int, default=C.RANDOM_SEED)
    ap.add_argument("--repeats", type=int, default=1,
                    help="Semillas por fold; promedia para reducir varianza.")
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    C.validate()
    if (args.window <= 0 or args.start < 0 or args.stride < 0
            or args.epochs <= 0 or args.batch_size <= 0
            or args.learning_rate <= 0 or args.repeats <= 0):
        ap.error("parámetros numéricos fuera de rango")
    C.ensure_dirs()
    run_id = args.run_id or (
        f"loso_w{args.window}_s{args.start}_st{args.stride}_"
        f"{args.balance}_e{args.epochs}_r{args.repeats}_seed{args.seed}"
    )
    try:
        out = safe_output_dir(C.RESULTS_DIR, run_id)
    except ValueError as e:
        ap.error(str(e))
    if out.exists() and any(out.iterdir()) and not args.overwrite:
        ap.error(f"el run-id ya contiene resultados: {out}; usa --overwrite")

    C.set_global_seeds(args.seed)
    from tensorflow import keras

    manifest = D.cargar_manifest()
    X, meta = D.cargar_todo(manifest)
    Xw, yw, grupos, info, descartes = D.hacer_ventanas(
        X, meta, args.window, args.start, args.stride)
    if descartes:
        raise SystemExit(f"Trazas descartadas por longitud: {descartes[:5]}")
    if not np.isfinite(Xw).all():
        raise SystemExit("El tensor contiene NaN o infinito")

    escenarios = sorted(set(grupos))
    clase_de = {}
    for g, lbl in zip(grupos, yw):
        clase_de.setdefault(g, int(lbl))

    print("=" * 74)
    print("VALIDACIÓN CRUZADA LEAVE-ONE-SCENARIO-OUT")
    print("=" * 74)
    print(f"window={args.window} start={args.start} "
          f"ventanas={Xw.shape} escenarios={len(escenarios)}")
    print(f"balance={args.balance} epochs={args.epochs} repeats={args.repeats}\n")

    y_true_total, y_pred_total, info_total = [], [], []
    filas_fold = []

    for k, esc in enumerate(escenarios, 1):
        # No tiene sentido dejar fuera el único escenario de una clase:
        # el modelo no vería esa clase en entrenamiento.
        clase = clase_de[esc]
        hermanos = [g for g, c in clase_de.items() if c == clase and g != esc]
        if not hermanos:
            print(f"[{k}/{len(escenarios)}] {esc}: omitido (único escenario de "
                  f"la clase {C.CLASS_NAMES[clase]})")
            continue

        m_va = np.array([g == esc for g in grupos])
        m_tr = ~m_va

        preds_repeticiones = []
        for r in range(args.repeats):
            semilla = args.seed + r
            C.set_global_seeds(semilla)

            Xtr, ytr = Xw[m_tr], yw[m_tr]
            Xva, yva = Xw[m_va], yw[m_va]
            Xtr, ytr, cw, _ = D.balancear_train(Xtr, ytr, args.balance, semilla)

            sc = D.Scaler().fit(Xtr)
            Xtr_n, Xva_n = sc.transform(Xtr), sc.transform(Xva)

            modelo = construir_modelo(args.window, Xw.shape[-1],
                                      args.learning_rate)
            modelo.fit(Xtr_n, keras.utils.to_categorical(ytr, C.N_CLASSES),
                       epochs=args.epochs, batch_size=args.batch_size,
                       class_weight=cw, shuffle=True, verbose=0)
            preds_repeticiones.append(
                modelo.predict(Xva_n, verbose=0))
            keras.backend.clear_session()

        # Promedio de probabilidades entre semillas
        proba = np.mean(preds_repeticiones, axis=0)
        pred = proba.argmax(axis=1)
        real = yw[m_va]

        acc = float((pred == real).mean())
        y_true_total += list(real)
        y_pred_total += list(pred)
        info_total += [i for i, sel in zip(info, m_va) if sel]

        filas_fold.append({"escenario": esc, "clase": C.CLASS_NAMES[clase],
                           "n_ventanas": int(m_va.sum()),
                           "accuracy": round(acc, 4)})
        print(f"[{k}/{len(escenarios)}] {esc:<48s} "
              f"[{C.CLASS_NAMES[clase]:<11s}] n={int(m_va.sum()):2d} "
              f"acc={acc:.3f}")

    if not y_true_total:
        print("\nNingún fold pudo evaluarse.")
        return 1

    print("\n" + "=" * 74)
    print("RESULTADO AGREGADO (todas las predicciones de todos los folds)")
    print("=" * 74)
    rep = reporte_completo(np.array(y_true_total), np.array(y_pred_total),
                           info_total)

    accs = [f["accuracy"] for f in filas_fold]
    print(f"\nAccuracy por escenario: media={np.mean(accs):.4f} "
          f"desv={np.std(accs):.4f} min={min(accs):.3f} max={max(accs):.3f}")

    guardar_metricas(rep, out)

    with open(out / "accuracy_por_fold.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas_fold[0].keys()))
        w.writeheader()
        w.writerows(filas_fold)

    with open(out / "resumen_loso.json", "w", encoding="utf-8") as fh:
        json.dump({"window": args.window, "start": args.start,
                   "stride": args.stride, "repeats": args.repeats,
                   "epochs": args.epochs, "batch_size": args.batch_size,
                   "learning_rate": args.learning_rate,
                   "seed": args.seed, "balance": args.balance,
                   "manifest_sha256": manifest_fingerprint(C.MANIFEST_FILE),
                   "code_sha256": code_fingerprint(C.PROJECT_ROOT),
                   "accuracy_agregado": rep["accuracy"],
                   "accuracy_media_por_fold": float(np.mean(accs)),
                   "accuracy_std_por_fold": float(np.std(accs)),
                   "folds": filas_fold}, fh, indent=2, ensure_ascii=False)

    print(f"\nResultados en {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
