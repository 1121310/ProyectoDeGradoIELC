#!/usr/bin/env python3
"""
paper_grid.py — Búsqueda masiva en proceso de la configuración que reproduce
el 100 % de accuracy de validación reportado en la Sección II del paper.

A diferencia de run_experiments.py (un proceso por punto, artefactos completos
por corrida), aquí cada punto entrena en memoria y solo se guarda su fila en un
CSV. Sirve para explorar miles de combinaciones; la corrida ganadora se vuelve
a ejecutar después con paper_reproduction.py para dejar el artefacto auditable.

La arquitectura, el optimizador, la pérdida, las épocas y el batch son los de la
Tabla III del paper y no se tocan salvo que se pidan explícitamente por CLI.

Uso
---
    python paper_grid.py --modos paper29 --balances none oversample \
        --seeds 0-29 --starts 0 300 470 600 --window 700 --out fase1.csv
"""

from __future__ import annotations

import argparse
import csv
import itertools
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import config as C
import dataprep as D
import paper_reproduction as PR


# --------------------------------------------------------------------------
# Estado por worker (se construye una vez por proceso)
# --------------------------------------------------------------------------
_ESTADO: dict = {}


def _init_worker() -> None:
    for var in ("OMP_NUM_THREADS", "MKL_NUM_THREADS",
                "TF_NUM_INTRAOP_THREADS", "TF_NUM_INTEROP_THREADS"):
        os.environ[var] = "1"
    os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
    manifest = D.cargar_manifest()
    evidencia = PR.cargar_evidencia(manifest, C.AUDIT_FILE)
    trazas_por_modo, datos_por_modo = {}, {}
    for modo in PR.MODO_ETIQUETA:
        trazas = PR.filtrar_trazas(manifest, modo, evidencia)
        trazas_por_modo[modo] = trazas
        datos_por_modo[modo] = [D.cargar_traza(t["archivo"]) for t in trazas]
    _ESTADO["trazas"] = trazas_por_modo
    _ESTADO["datos"] = datos_por_modo
    import tensorflow as tf                      # noqa: F401  (calienta el import)


def _entrenar(punto: dict) -> dict:
    modo = punto["modo"]
    C.set_global_seeds(punto["seed"])
    trazas = _ESTADO["trazas"][modo]
    X = _ESTADO["datos"][modo]

    Xw, yw, grupos, info, descartes = D.hacer_ventanas(
        X, trazas, punto["window"], punto["start"], 0)
    if descartes:
        return {**punto, "accuracy": None, "error": f"descartes={len(descartes)}"}

    m_tr, m_va, _, _ = D.split_aleatorio(yw, grupos, punto["val_fraction"],
                                         punto["seed"])
    info_va = [i for i, k in zip(info, m_va) if k]
    Xtr_raw, ytr = Xw[m_tr], yw[m_tr]
    Xva_raw, yva = Xw[m_va], yw[m_va]
    try:
        Xtr_raw, ytr, class_weight, _ = D.balancear_train(
            Xtr_raw, ytr, punto["balance"], punto["seed"])
    except D.SplitImposible as exc:
        return {**punto, "accuracy": None, "error": str(exc)}
    scaler = D.Scaler().fit(Xtr_raw)
    Xtr, Xva = scaler.transform(Xtr_raw), scaler.transform(Xva_raw)

    from tensorflow import keras
    modelo = PR.construir_modelo(punto["window"], Xw.shape[-1], punto["lr"])
    hist = modelo.fit(
        Xtr, keras.utils.to_categorical(ytr, C.N_CLASSES),
        validation_data=(Xva, keras.utils.to_categorical(yva, C.N_CLASSES)),
        epochs=punto["epochs"], batch_size=punto["batch_size"],
        class_weight=class_weight, shuffle=True, verbose=0,
    )
    proba = modelo.predict(Xva, verbose=0)
    pred = proba.argmax(axis=1)
    acc = float((pred == yva).mean())
    keras.backend.clear_session()

    # ¿el modelo distingue muestras, o repite el mismo vector de salida?
    dispersion = float(np.abs(proba - proba.mean(axis=0)).max())
    return {
        **punto,
        "n_muestras": len(trazas), "n_train": int(m_tr.sum()),
        "n_val": int(m_va.sum()), "accuracy": acc,
        "train_acc_final": float(hist.history["accuracy"][-1]),
        "val_loss_final": float(hist.history["val_loss"][-1]),
        "dispersion_proba": dispersion,
        "val_ids": ";".join(f"{i['scenario']}|{i['ied']}" for i in info_va),
        "error": "",
    }


def _rango(spec: list[str]) -> list[int]:
    """Acepta '0-29', '0-1100:10' (con paso), '0 1 2' o una mezcla."""
    out: list[int] = []
    for token in spec:
        paso = 1
        if ":" in token:
            token, p = token.split(":", 1)
            paso = int(p)
        if "-" in token[1:]:
            a, b = token.split("-", 1)
            out += list(range(int(a), int(b) + 1, paso))
        else:
            out.append(int(token))
    return out


def main() -> int:
    C.configure_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--modos", nargs="+", default=["paper29"],
                    choices=list(PR.MODO_ETIQUETA))
    ap.add_argument("--balances", nargs="+", default=["oversample"],
                    choices=["oversample", "undersample", "class_weight", "none"])
    ap.add_argument("--seeds", nargs="+", default=["0-9"])
    ap.add_argument("--starts", nargs="+", default=["0"])
    ap.add_argument("--windows", nargs="+", default=["700"])
    ap.add_argument("--val-fraction", type=float, default=C.VAL_FRACTION)
    ap.add_argument("--epochs", type=int, default=C.EPOCHS)
    ap.add_argument("--batch-size", type=int, default=C.BATCH_SIZE)
    ap.add_argument("--learning-rate", type=float, default=C.LEARNING_RATE)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    C.validate()
    seeds = _rango(args.seeds)
    starts = _rango(args.starts)
    windows = _rango(args.windows)
    puntos = [
        {"modo": m, "balance": b, "seed": sd, "start": st, "window": w,
         "val_fraction": args.val_fraction, "epochs": args.epochs,
         "batch_size": args.batch_size, "lr": args.learning_rate}
        for m, b, sd, st, w in itertools.product(
            args.modos, args.balances, seeds, starts, windows)
    ]
    out = args.out if args.out.is_absolute() else C.RESULTS_DIR / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"{len(puntos)} puntos | {args.workers} workers | salida {out}")

    campos = ["modo", "balance", "seed", "start", "window", "val_fraction",
              "epochs", "batch_size", "lr", "n_muestras", "n_train", "n_val",
              "accuracy", "train_acc_final", "val_loss_final",
              "dispersion_proba", "val_ids", "error"]
    t0 = time.time()
    hechos = perfectos = 0
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=campos, extrasaction="ignore")
        writer.writeheader()
        with ProcessPoolExecutor(max_workers=args.workers,
                                 initializer=_init_worker) as ex:
            for fila in ex.map(_entrenar, puntos, chunksize=1):
                hechos += 1
                writer.writerow(fila)
                fh.flush()
                acc = fila.get("accuracy")
                if acc is not None and acc >= 1.0:
                    perfectos += 1
                    print(f"  [100%] modo={fila['modo']} bal={fila['balance']} "
                          f"seed={fila['seed']} start={fila['start']} "
                          f"win={fila['window']}", flush=True)
                if hechos % 25 == 0 or hechos == len(puntos):
                    eta = (time.time() - t0) / hechos * (len(puntos) - hechos)
                    print(f"[{hechos}/{len(puntos)}] perfectos={perfectos} "
                          f"| ETA {eta/60:.1f} min", flush=True)
    print(f"\nTerminado en {(time.time()-t0)/60:.1f} min. "
          f"Puntos con accuracy 1.0: {perfectos}. CSV: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
