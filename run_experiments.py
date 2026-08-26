#!/usr/bin/env python3
"""Ejecuta una rejilla reproducible de reconstrucciones del paper.

Cada punto corre en un proceso independiente. La caché se acepta únicamente si
coinciden código, manifiesto, auditoría y todos los hiperparámetros.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import config as C
from provenance import (code_fingerprint, experiment_signature,
                        manifest_fingerprint, safe_output_dir, sha256_file)


PY = sys.executable
MODOS = ["full", "documented", "paper29"]


def construir_spec(modo: str, balance: str, seed: int, start: int, args) -> dict:
    return {
        "mode": modo, "balance": balance, "start": start,
        "window": args.window, "stride": 0, "seed": seed,
        "val_fraction": args.val_fraction, "epochs": args.epochs,
        "batch_size": args.batch_size, "learning_rate": args.learning_rate,
        "manifest_sha256": args.manifest_sha256,
        "audit_sha256": args.audit_sha256, "code_sha256": args.code_sha256,
    }


def run_id_de(modo: str, balance: str, seed: int, start: int,
              signature: str | None = None) -> str:
    base = f"exp_{modo}_{balance}_seed{seed}_start{start}"
    return f"{base}_{signature[:10]}" if signature else base


def lanzar(modo: str, balance: str, seed: int, start: int, args) -> dict | None:
    spec = construir_spec(modo, balance, seed, start, args)
    signature = experiment_signature(spec)
    rid = run_id_de(modo, balance, seed, start, signature)
    res_dir = safe_output_dir(C.RESULTS_DIR, rid)
    deriv = res_dir / "derivacion.json"
    if deriv.is_file():
        with open(deriv, encoding="utf-8") as fh:
            d = json.load(fh)
        if d.get("execution_signature") == signature:
            d["_cache"] = True
            return d

    env = dict(os.environ)
    env.update({"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
                "TF_NUM_INTRAOP_THREADS": "1", "TF_NUM_INTEROP_THREADS": "1",
                "TF_CPP_MIN_LOG_LEVEL": "3", "PYTHONIOENCODING": "utf-8"})
    cmd = [
        PY, "paper_reproduction.py", "--mode", modo,
        "--start", str(start), "--window", str(args.window),
        "--val-fraction", str(args.val_fraction), "--seed", str(seed),
        "--balance", balance, "--epochs", str(args.epochs),
        "--batch-size", str(args.batch_size),
        "--learning-rate", str(args.learning_rate),
        "--audit-file", str(args.audit_file), "--run-id", rid, "--overwrite",
    ]
    result = subprocess.run(
        cmd, cwd=str(C.PROJECT_ROOT), env=env, capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    res_dir.mkdir(parents=True, exist_ok=True)
    (res_dir / "stdout.log").write_text(result.stdout, encoding="utf-8")
    (res_dir / "stderr.log").write_text(result.stderr, encoding="utf-8")
    if result.returncode != 0 or not deriv.is_file():
        print(f"  [FALLO] {rid} (exit={result.returncode})\n"
              f"{result.stdout[-800:]}\n{result.stderr[-800:]}", flush=True)
        return None
    with open(deriv, encoding="utf-8") as fh:
        d = json.load(fh)
    if d.get("execution_signature") != signature:
        print(f"  [FALLO] firma de ejecución inesperada en {rid}", flush=True)
        return None
    d["_cache"] = False
    return d


def main() -> int:
    C.configure_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--fase", choices=["sweep", "seeds"], required=True)
    ap.add_argument("--balance", default="none",
                    choices=["none", "oversample", "undersample", "class_weight"])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--seeds", type=int, nargs="*", default=[0, 1, 2, 3, 4])
    ap.add_argument("--starts", type=int, nargs="*", default=None)
    ap.add_argument("--min", type=int, default=0)
    ap.add_argument("--max", type=int, default=1100)
    ap.add_argument("--step", type=int, default=25)
    ap.add_argument("--modos", nargs="*", choices=MODOS, default=MODOS)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--window", type=int, default=C.WINDOW_SIZE)
    ap.add_argument("--val-fraction", type=float, default=C.VAL_FRACTION)
    ap.add_argument("--epochs", type=int, default=C.EPOCHS)
    ap.add_argument("--batch-size", type=int, default=C.BATCH_SIZE)
    ap.add_argument("--learning-rate", type=float, default=C.LEARNING_RATE)
    ap.add_argument("--audit-file", type=Path, default=C.AUDIT_FILE)
    args = ap.parse_args()

    C.validate()
    args.audit_file = (C.PROJECT_ROOT / args.audit_file).resolve() \
        if not args.audit_file.is_absolute() else args.audit_file.resolve()
    if (args.workers <= 0 or args.window <= 0 or args.epochs <= 0
            or args.batch_size <= 0 or args.learning_rate <= 0
            or not 0 < args.val_fraction < 1 or args.step <= 0
            or args.min < 0 or args.max < args.min
            or any(s < 0 for s in (args.starts or []))):
        ap.error("parámetros numéricos fuera de rango")
    if not C.MANIFEST_FILE.is_file() or not args.audit_file.is_file():
        ap.error("faltan manifest.json o auditoria_muestras.json")

    C.ensure_dirs()
    args.manifest_sha256 = manifest_fingerprint(C.MANIFEST_FILE)
    args.audit_sha256 = sha256_file(args.audit_file)
    args.code_sha256 = code_fingerprint(C.PROJECT_ROOT)
    if args.fase == "sweep":
        starts = args.starts if args.starts is not None \
            else list(range(args.min, args.max + 1, args.step))
        combos = [(m, args.balance, args.seed, s) for m in args.modos for s in starts]
    else:
        starts = args.starts if args.starts is not None else [0, 300, 470, 600]
        combos = [(m, args.balance, sd, s)
                  for m in args.modos for sd in args.seeds for s in starts]
    if not combos:
        ap.error("la rejilla está vacía")

    lote = experiment_signature({
        "fase": args.fase, "combos": combos, "window": args.window,
        "epochs": args.epochs, "batch": args.batch_size,
        "lr": args.learning_rate, "manifest": args.manifest_sha256,
        "audit": args.audit_sha256, "code": args.code_sha256,
    })[:10]
    print("=" * 78)
    print(f"FASE {args.fase.upper()} | {len(combos)} puntos | "
          f"{args.workers} workers | lote={lote}")
    print("=" * 78)

    progreso = C.RESULTS_DIR / f"progreso_{args.fase}_{lote}.csv"
    with open(progreso, "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerow(["hechos", "total", "modo", "seed", "start", "accuracy"])

    filas, hechos = [], 0
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futuros = {executor.submit(lanzar, *combo, args): combo for combo in combos}
        for futuro in as_completed(futuros):
            modo, balance, seed, start = futuros[futuro]
            try:
                d = futuro.result()
            except Exception as exc:  # un punto no invalida los demás
                print(f"  [ERROR] {modo} seed={seed} start={start}: {exc}", flush=True)
                d = None
            hechos += 1
            if d is None:
                continue
            eta = (time.time() - t0) / hechos * (len(combos) - hechos)
            print(f"[{hechos:>3}/{len(combos)}] {modo:<11} seed={seed:<3} "
                  f"start={start:<5} acc={d['accuracy']:.4f}"
                  f"{' (cache)' if d.get('_cache') else ''} | ETA {eta/60:.1f} min",
                  flush=True)
            with open(progreso, "a", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerow(
                    [hechos, len(combos), modo, seed, start, d["accuracy"]])
            filas.append({
                "modo": modo, "balance": balance, "seed": seed, "start": start,
                "window": args.window, "epochs": args.epochs,
                "batch_size": args.batch_size, "learning_rate": args.learning_rate,
                "n_muestras": d["n_muestras"], "n_train": d["n_train"],
                "n_val": d["n_val"], "accuracy": d["accuracy"],
                "execution_signature": d["execution_signature"],
                "run_id": run_id_de(modo, balance, seed, start,
                                     d["execution_signature"]),
            })

    if not filas:
        print("Sin resultados válidos.")
        return 1
    filas.sort(key=lambda f: (f["modo"], f["seed"], f["start"]))
    out = C.RESULTS_DIR / f"grid_{args.fase}_{lote}.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(filas[0]))
        writer.writeheader(); writer.writerows(filas)

    print("\nRESUMEN (exploratorio; no es un test independiente)")
    for modo in args.modos:
        sub = [f for f in filas if f["modo"] == modo]
        if sub:
            acc = [float(f["accuracy"]) for f in sub]
            print(f"  {modo:<11}: n={len(sub)}, min={min(acc):.4f}, "
                  f"media={sum(acc)/len(acc):.4f}, max={max(acc):.4f}")
    print(f"\nCSV: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
