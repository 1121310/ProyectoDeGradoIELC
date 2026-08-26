#!/usr/bin/env python3
"""Reproduce la evaluación guardada de un modelo sin volver a entrenarlo."""

from __future__ import annotations

import argparse
import json

import numpy as np

import config as C
import dataprep as D
import diagnostics as DIAG
from metrics import guardar_metricas, reporte_completo
from model_io import MODEL_JSON, MODEL_WEIGHTS, load_model_bundle
from provenance import code_fingerprint, manifest_fingerprint, safe_output_dir


def main() -> int:
    C.configure_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--allow-code-change", action="store_true",
                    help="Permite evaluar aunque los módulos hayan cambiado.")
    args = ap.parse_args()
    C.validate()
    try:
        model_dir = safe_output_dir(C.MODELS_DIR, args.run_id)
        result_dir = safe_output_dir(C.RESULTS_DIR, args.run_id)
    except ValueError as exc:
        ap.error(str(exc))
    for path in (model_dir / MODEL_JSON, model_dir / MODEL_WEIGHTS,
                 model_dir / "scaler.json",
                 model_dir / "split.json"):
        if not path.is_file():
            ap.error(f"falta artefacto: {path}")

    with open(model_dir / "split.json", encoding="utf-8") as fh:
        split = json.load(fh)
    spec = split.get("spec", split)
    esperado_manifest = spec.get("manifest_sha256") or split.get("manifest_sha256")
    actual_manifest = manifest_fingerprint(C.MANIFEST_FILE)
    if esperado_manifest != actual_manifest:
        raise SystemExit("manifest.json cambió desde el entrenamiento; no es evaluable")
    esperado_codigo = spec.get("code_sha256") or split.get("code_sha256")
    actual_codigo = code_fingerprint(C.PROJECT_ROOT)
    if esperado_codigo and esperado_codigo != actual_codigo and not args.allow_code_change:
        raise SystemExit("El código cambió; usa --allow-code-change solo para una auditoría")

    tipo = split.get("artifact_type")
    if tipo == "train_lstm":
        with open(model_dir / "config_usada.json", encoding="utf-8") as fh:
            usados = json.load(fh)["argumentos"]
        _, datos = DIAG.construir(
            int(usados["window"]), int(usados["start"]), int(usados["stride"]),
            float(usados["val_fraction"]), int(usados["seed"]),
            usados["single_scenario_policy"], int(usados["time_blocks"]),
            usados["split"],
        )
        Xw, yw, _, info, _, _ = datos
    elif tipo == "paper_reproduction":
        from paper_reproduction import cargar_evidencia, filtrar_trazas
        manifest = D.cargar_manifest()
        evidencia = cargar_evidencia(manifest)
        trazas = filtrar_trazas(manifest, split["mode"], evidencia)
        X = [D.cargar_traza(t["archivo"]) for t in trazas]
        Xw, yw, _, info, descartes = D.hacer_ventanas(
            X, trazas, int(spec["window"]), int(spec["start"]), 0)
        if descartes:
            raise SystemExit(f"Trazas descartadas al reconstruir: {descartes[:5]}")
    else:
        raise SystemExit(f"Tipo de artefacto desconocido: {tipo!r}")

    indices = np.asarray(split["indices_validacion"], dtype=int)
    if indices.ndim != 1 or not len(indices) or np.any(indices < 0) \
            or np.any(indices >= len(Xw)):
        raise SystemExit("Índices de validación inválidos")
    info_va = [info[i] for i in indices]
    if split.get("info_validacion") and info_va != split["info_validacion"]:
        raise SystemExit("Las muestras de validación ya no coinciden con split.json")

    scaler = D.Scaler.load(model_dir / "scaler.json")
    Xva = scaler.transform(Xw[indices])
    modelo = load_model_bundle(model_dir)
    pred = modelo.predict(Xva, verbose=0).argmax(axis=1)
    reporte = reporte_completo(yw[indices], pred, info_va)
    out = result_dir / "evaluation_replay"
    guardar_metricas(reporte, out)

    previo = result_dir / "classification_report.json"
    if previo.is_file():
        with open(previo, encoding="utf-8") as fh:
            accuracy_previo = float(json.load(fh)["accuracy"])
        if not np.isclose(accuracy_previo, reporte["accuracy"], atol=1e-12):
            raise SystemExit(
                f"La evaluación no coincide: antes={accuracy_previo}, "
                f"ahora={reporte['accuracy']}"
            )
    print(f"Evaluación reproducida en {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
