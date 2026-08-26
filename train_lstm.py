#!/usr/bin/env python3
"""
train_lstm.py — ETAPA 2.

    processed data → diagnóstico → split → ventanas → balance de training
                   → normalización → construir LSTM → entrenar → guardar

El diagnóstico (sec. 20) se ejecuta SIEMPRE antes de entrenar y aborta si algo
no cuadra, salvo que se pase --force.

Uso
---
    # Protocolo correcto: split por escenario, sin leakage
    python train_lstm.py --run-id replica_paper

    # Protocolo del paper: 80/20 aleatorio sobre las muestras (CON leakage).
    # Sirve para reproducir su 100% y contrastarlo, no para reportar.
    python train_lstm.py --split random --run-id protocolo_paper

    # Ventana e índice de inicio distintos
    python train_lstm.py --window 700 --start 300 --run-id w700_s300
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

import numpy as np

import config as C
import dataprep as D
import diagnostics as DIAG
from metrics import guardar_metricas, reporte_completo
from model_io import save_model_bundle
from provenance import code_fingerprint, manifest_fingerprint, safe_output_dir


# ==========================================================================
# Modelo (sec. 13) — arquitectura del paper, sin variaciones
# ==========================================================================

def construir_modelo(window: int, n_features: int, lr: float):
    from tensorflow import keras
    from tensorflow.keras import layers

    m = keras.Sequential([
        layers.Input(shape=(window, n_features), name="entrada"),
        layers.LSTM(C.LSTM_1_UNITS, return_sequences=C.LSTM_1_RETURN_SEQUENCES),
        layers.Dropout(C.DROPOUT_1),
        layers.LSTM(C.LSTM_2_UNITS, return_sequences=C.LSTM_2_RETURN_SEQUENCES),
        layers.Dropout(C.DROPOUT_2),
        layers.Dense(C.DENSE_UNITS, activation=C.DENSE_ACTIVATION),
        layers.Dropout(C.DROPOUT_3),
        layers.Dense(C.N_CLASSES, activation=C.OUTPUT_ACTIVATION),
    ], name="LSTM_GOOSE")

    if C.OPTIMIZER != "adam":
        raise ValueError(f"Optimizador no soportado: {C.OPTIMIZER}")
    m.compile(optimizer=keras.optimizers.Adam(learning_rate=lr),
              loss=C.LOSS, metrics=["accuracy"])
    return m


# ==========================================================================
def main() -> int:
    C.configure_console()
    ap = argparse.ArgumentParser(description="Etapa 2: entrenamiento LSTM")
    ap.add_argument("--window", type=int, default=C.WINDOW_SIZE)
    ap.add_argument("--start", type=int, default=C.WINDOW_START)
    ap.add_argument("--stride", type=int, default=C.WINDOW_STRIDE)
    ap.add_argument("--split", choices=["scenario", "random"], default="scenario",
                    help="'scenario' = sin leakage (por defecto). "
                         "'random' = protocolo del paper, CON leakage.")
    ap.add_argument("--val-fraction", type=float, default=C.VAL_FRACTION)
    ap.add_argument("--balance", default=C.BALANCE_STRATEGY,
                    choices=["oversample", "undersample", "class_weight", "none"])
    ap.add_argument("--epochs", type=int, default=C.EPOCHS)
    ap.add_argument("--batch-size", type=int, default=C.BATCH_SIZE)
    ap.add_argument("--learning-rate", type=float, default=C.LEARNING_RATE)
    ap.add_argument("--seed", type=int, default=C.RANDOM_SEED)
    ap.add_argument("--single-scenario-policy", choices=["stop", "time_blocks"],
                    default=C.SINGLE_SCENARIO_POLICY)
    ap.add_argument("--time-blocks", type=int, default=C.TIME_BLOCKS)
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--force", action="store_true",
                    help="Entrenar aunque el diagnóstico reporte problemas.")
    ap.add_argument("--breve", action="store_true",
                    help="Diagnóstico resumido (sin detalle por escenario).")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--overwrite", action="store_true",
                    help="Permite sobrescribir artefactos del mismo run-id.")
    args = ap.parse_args()

    C.validate()
    if (args.epochs <= 0 or args.batch_size <= 0 or args.learning_rate <= 0
            or args.window <= 0 or args.start < 0 or args.stride < 0
            or not 0 < args.val_fraction < 1 or args.time_blocks < 2):
        ap.error("parámetros numéricos fuera de rango")
    C.ensure_dirs()
    run_id = args.run_id or (f"w{args.window}_s{args.start}_{args.split}_"
                             f"{datetime.now():%Y%m%d-%H%M%S}")
    try:
        run_dir = safe_output_dir(C.MODELS_DIR, run_id)
        res_dir = safe_output_dir(C.RESULTS_DIR, run_id)
    except ValueError as e:
        ap.error(str(e))
    if not args.overwrite:
        ocupados = [p for p in (run_dir, res_dir) if p.exists() and any(p.iterdir())]
        if ocupados:
            ap.error(f"run-id ya contiene artefactos: {ocupados}; usa --overwrite")
    C.set_global_seeds(args.seed)

    # ---------------- 1. Diagnóstico obligatorio ----------------
    try:
        rep, datos = DIAG.construir(
            args.window, args.start, args.stride, args.val_fraction,
            args.seed, args.single_scenario_policy, args.time_blocks,
            args.split)
    except DIAG.DiagnosticoFallido as e:
        print("=" * 74)
        print("DIAGNÓSTICO FALLIDO — entrenamiento detenido")
        print("=" * 74)
        print(e)
        return 2

    DIAG.imprimir(rep, detalle_escenarios=not args.breve)
    if rep["problemas"] and not args.force:
        print("\nEntrenamiento DETENIDO por los problemas anteriores.")
        print("Corrige el dataset/parámetros, o repite con --force si has "
              "verificado que son aceptables y quieres dejarlo documentado.")
        return 2

    if args.split == "random":
        print("\n" + "!" * 74)
        print("PROTOCOLO DEL PAPER: reparto aleatorio de ventanas.")
        print("Hay ventanas del mismo escenario en train y validación, así que")
        print("el accuracy resultante NO mide generalización. Úsalo solo para")
        print("contrastar con el número que reporta el paper.")
        print("!" * 74)

    Xw, yw, grupos, info, m_tr, m_va = datos

    # ---------------- 2. Split, balanceo, normalización ----------------
    Xtr_raw, ytr = Xw[m_tr], yw[m_tr]
    Xva_raw, yva = Xw[m_va], yw[m_va]
    info_va = [i for i, k in zip(info, m_va) if k]

    Xtr_raw, ytr, class_weight, bal = D.balancear_train(
        Xtr_raw, ytr, args.balance, args.seed)

    print("\n" + "-" * 74)
    print(f"BALANCEO ({bal['estrategia']}) — solo sobre TRAIN")
    print(f"  antes  : {bal['antes']}")
    print(f"  después: {bal['despues']}")
    if class_weight:
        print(f"  class_weight: { {k: round(v, 3) for k, v in class_weight.items()} }")
    print(f"  validación intacta: {D.distribucion(yva)}")

    scaler = D.Scaler().fit(Xtr_raw)      # ajustado SOLO con training
    Xtr, Xva = scaler.transform(Xtr_raw), scaler.transform(Xva_raw)
    print("\nNormalización (ajustada solo con train)")
    for f, mu, sd in zip(C.FEATURES, scaler.mu, scaler.sd):
        print(f"  {f:<6s} mu={mu:12.4f}  sd={sd:12.4f}")

    # ---------------- 3. Modelo ----------------
    from tensorflow import keras

    modelo = construir_modelo(args.window, Xw.shape[-1], args.learning_rate)
    if not args.quiet:
        modelo.summary()

    Ytr = keras.utils.to_categorical(ytr, C.N_CLASSES)
    Yva = keras.utils.to_categorical(yva, C.N_CLASSES)

    hist = modelo.fit(
        Xtr, Ytr,
        validation_data=(Xva, Yva),
        epochs=args.epochs,
        batch_size=args.batch_size,
        class_weight=class_weight,
        shuffle=True,
        verbose=0 if args.quiet else 1,
    )

    # ---------------- 4. Evaluación ----------------
    y_pred = modelo.predict(Xva, verbose=0).argmax(axis=1)
    met = reporte_completo(yva, y_pred, info_va)

    # ---------------- 5. Guardado (sec. 18) ----------------
    run_dir.mkdir(parents=True, exist_ok=True)
    res_dir.mkdir(parents=True, exist_ok=True)

    manifest_sha = manifest_fingerprint(C.MANIFEST_FILE)
    code_sha = code_fingerprint(C.PROJECT_ROOT)

    save_model_bundle(modelo, run_dir)
    scaler.save(run_dir / "scaler.json")

    with open(run_dir / "config_usada.json", "w", encoding="utf-8") as fh:
        json.dump({"config": C.as_dict(),
                   "argumentos": {**vars(args), "run_id": run_id},
                   "manifest_sha256": manifest_sha,
                   "code_sha256": code_sha,
                   "tensorflow_version": keras.__version__},
                  fh, indent=2, ensure_ascii=False, default=str)

    with open(run_dir / "split.json", "w", encoding="utf-8") as fh:
        json.dump({
            "split_mode": args.split,
            "artifact_type": "train_lstm",
            "manifest_sha256": manifest_sha,
            "code_sha256": code_sha,
            "escenarios_train": rep["escenarios_train"],
            "escenarios_validacion": rep["escenarios_validacion"],
            "politica_split": rep["politica_split"],
            "indices_validacion": [int(i) for i in np.where(m_va)[0]],
            "info_validacion": info_va,
            "window": args.window, "start": args.start, "stride": args.stride,
            "val_fraction": args.val_fraction, "seed": args.seed,
            "balanceo": bal,
            "distribucion_train_original": rep["distribucion_train"],
            "distribucion_val": rep["distribucion_val"],
            "advertencias": rep.get("advertencias", []),
        }, fh, indent=2, ensure_ascii=False)

    with open(res_dir / "history.json", "w", encoding="utf-8") as fh:
        json.dump({k: [float(x) for x in v] for k, v in hist.history.items()},
                  fh, indent=2)

    DIAG.guardar(rep, res_dir / "diagnostico.json")
    guardar_metricas(met, res_dir)
    graficar(hist.history, res_dir)

    print(f"\nModelo y artefactos : {run_dir}")
    print(f"Resultados           : {res_dir}")
    print(f"\nEvalúa de nuevo con:  python evaluate.py --run-id {run_id}")
    return 0


# ==========================================================================
def graficar(history: dict, out: Path) -> None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].plot(history["loss"], label="train")
    ax[0].plot(history["val_loss"], label="validation")
    ax[0].set_title("a) Loss"); ax[0].set_xlabel("Época"); ax[0].legend()
    ax[0].grid(alpha=.3)
    ax[1].plot(history["accuracy"], label="train")
    ax[1].plot(history["val_accuracy"], label="validation")
    ax[1].set_title("b) Accuracy"); ax[1].set_xlabel("Época"); ax[1].legend()
    ax[1].set_ylim(0, 1.05); ax[1].grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(out / "curvas_loss_accuracy.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    raise SystemExit(main())
