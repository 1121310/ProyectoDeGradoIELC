#!/usr/bin/env python3
"""Reconstrucciones auditables del experimento de 29 muestras del paper.

El paper no publica la lista de las 29 combinaciones escenario×IED. Este script
mantiene cuatro hipótesis explícitas y exige una auditoría vigente de los PCAP
para no presentar selecciones manuales como evidencia forense.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

import config as C
import dataprep as D
from metrics import guardar_metricas, reporte_completo
from model_io import save_model_bundle
from provenance import (code_fingerprint, experiment_signature,
                        manifest_fingerprint, safe_output_dir, sha256_file)
from train_lstm import construir_modelo


# IED directamente involucrado según el README público del dataset.
ATTACK_INVOLVED_IEDS = {
    "Data Manipulation (DM)/AS1": {"LIED10"},
    "Data Manipulation (DM)/AS2": set(),       # el README señala LIED11
    "Data Manipulation (DM)/AS3": set(),       # LIED11/LIED22, fuera Tabla II Attack
    "Message Suppression (MS)/AS1": {"LIED10", "LIED12"},
    "Message Suppression (MS)/AS2": {"LIED10", "LIED12"},
    "Message Suppression (MS)/AS3": {"LIED10", "LIED12"},
    "Message Suppression (MS)/AS4": {"LIED10"},
}
ATTACK_MINIMAL_SCENARIOS = {
    "Data Manipulation (DM)/AS1", "Message Suppression (MS)/AS1",
}
MODO_ETIQUETA = {
    "full": "A — Tabla II literal; etiqueta a nivel de captura",
    "documented": "B — Tabla II + IED involucrado según README",
    "paper29": "C — diferencias verificadas en PCAP, restringidas a 4 IEDs",
    "minimal": "D — un PCAP por tipo y los 2 IEDs Attack de Tabla II",
}


def cargar_evidencia(manifest: dict, path: Path = C.AUDIT_FILE) -> dict[tuple, list[int]]:
    """Carga y valida la auditoría; devuelve índices alterados por traza."""
    if not path.is_file():
        raise SystemExit(
            f"Falta la auditoría {path}. Ejecuta primero audit_muestras.py."
        )
    with open(path, encoding="utf-8") as fh:
        audit = json.load(fh)
    if audit.get("schema_version") != 2:
        raise SystemExit("La auditoría es antigua; vuelve a ejecutar audit_muestras.py")
    if Path(audit.get("dataset_root", "")).resolve() != Path(manifest["dataset_root"]).resolve():
        raise SystemExit("La auditoría pertenece a otra raíz de dataset")

    for rel, digest in audit.get("source_sha256", {}).items():
        scenario = Path(rel).with_suffix("").as_posix()
        registrado = manifest.get("escenarios", {}).get(scenario, {}).get("pcap_sha256")
        if registrado and registrado != digest:
            raise SystemExit(f"La captura cambió desde la auditoría: {rel}")

    evidencia = {}
    for item in audit.get("manipuladas", []):
        clave = (item["scenario"], item["ied"])
        evidencia[clave] = sorted({int(i) for i in item["indices_cambio"]})
    return evidencia


def filtrar_trazas(manifest: dict, modo: str,
                   evidencia: dict[tuple, list[int]] | None = None) -> list[dict]:
    salida = []
    evidencia = evidencia or {}
    ieds_attack = set(C.TABLE_II_IEDS["Attack"])
    ieds_cuatro = set(C.TABLE_II_IEDS["Normal"])
    for t in manifest["trazas"]:
        if t["class"] != "Attack":
            if t["ied"] in set(C.TABLE_II_IEDS[t["class"]]):
                salida.append(t)
            continue
        suf = t["scenario"].split("Attack/", 1)[-1]
        if modo == "full" and t["ied"] in ieds_attack:
            salida.append(t)
        elif modo == "documented" and t["ied"] in ATTACK_INVOLVED_IEDS.get(suf, set()):
            salida.append(t)
        elif modo == "paper29" and t["ied"] in ieds_cuatro \
                and (t["scenario"], t["ied"]) in evidencia:
            salida.append(t)
        elif modo == "minimal" and suf in ATTACK_MINIMAL_SCENARIOS \
                and t["ied"] in ieds_attack:
            salida.append(t)
        elif modo not in MODO_ETIQUETA:
            raise ValueError(f"modo desconocido: {modo}")
    return salida


def indices_ataque(t: dict, evidencia: dict[tuple, list[int]]) -> list[int]:
    if t["class"] != "Attack":
        return []
    return evidencia.get((t["scenario"], t["ied"]), [])


def contiene_ataque(t: dict, evidencia: dict[tuple, list[int]],
                    start: int | None = None, window: int | None = None) -> bool:
    idx = indices_ataque(t, evidencia)
    if start is None or window is None:
        return bool(idx)
    return any(start <= i < start + window for i in idx)


def imprimir_derivacion(modo: str, trazas: list[dict], window: int, start: int,
                        evidencia: dict[tuple, list[int]],
                        val_ids: set | None = None) -> None:
    print("=" * 124)
    print(f"RECONSTRUCCIÓN '{modo}': {MODO_ETIQUETA[modo]}")
    print("=" * 124)
    print(f"{'id':>3} {'class':<12} {'scenario':<40} {'IED':<8} {'start':>6} "
          f"{'end':>6} {'n_pkts':>7} {'señal?':>8} {'conjunto':>11}")
    por_clase = {c: 0 for c in C.CLASS_NAMES}
    visibles = 0
    for n, t in enumerate(sorted(
            trazas, key=lambda x: (C.CLASS_NAMES.index(x["class"]),
                                   x["scenario"], x["ied"])), 1):
        por_clase[t["class"]] += 1
        visible = contiene_ataque(t, evidencia, start, window)
        visibles += int(visible)
        esc = t["scenario"] if len(t["scenario"]) <= 40 else t["scenario"][:37] + "..."
        clave = (t["scenario"], t["ied"])
        conjunto = "-" if val_ids is None else ("VALIDACION" if clave in val_ids else "train")
        print(f"{n:>3} {t['class']:<12} {esc:<40} {t['ied']:<8} {start:>6} "
              f"{start + window:>6} {t['n_paquetes']:>7} "
              f"{('SI' if visible else 'no'):>8} {conjunto:>11}")
    print("-" * 124)
    for c in C.CLASS_NAMES:
        print(f"    {c:<12}: {por_clase[c]:2d} muestras")
    print(f"  Ventanas Attack que contienen diferencias verificadas: {visibles}")
    print(f"  TOTAL: {len(trazas)} (paper reporta 29; diferencia={len(trazas)-29:+d})")
    print("=" * 124)


def main() -> int:
    C.configure_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=list(MODO_ETIQUETA), required=True)
    ap.add_argument("--window", type=int, default=C.WINDOW_SIZE)
    ap.add_argument("--start", type=int, default=C.WINDOW_START)
    ap.add_argument("--stride", type=int, default=0,
                    help="Debe ser 0: el paper usa una ventana por traza.")
    ap.add_argument("--val-fraction", type=float, default=C.VAL_FRACTION)
    ap.add_argument("--balance", default=C.BALANCE_STRATEGY,
                    choices=["oversample", "undersample", "class_weight", "none"])
    ap.add_argument("--epochs", type=int, default=C.EPOCHS)
    ap.add_argument("--batch-size", type=int, default=C.BATCH_SIZE)
    ap.add_argument("--learning-rate", type=float, default=C.LEARNING_RATE)
    ap.add_argument("--seed", type=int, default=C.RANDOM_SEED)
    ap.add_argument("--audit-file", type=Path, default=C.AUDIT_FILE)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    C.validate()
    if (args.window <= 0 or args.start < 0 or args.stride != 0
            or not 0 < args.val_fraction < 1 or args.epochs <= 0
            or args.batch_size <= 0 or args.learning_rate <= 0):
        ap.error("parámetros inválidos; stride debe ser 0")
    C.ensure_dirs()
    try:
        res_dir = safe_output_dir(C.RESULTS_DIR, args.run_id)
        model_dir = safe_output_dir(C.MODELS_DIR, args.run_id)
    except ValueError as e:
        ap.error(str(e))
    if not args.overwrite:
        ocupados = [p for p in (res_dir, model_dir) if p.exists() and any(p.iterdir())]
        if ocupados:
            ap.error(f"run-id ya contiene artefactos: {ocupados}; usa --overwrite")

    C.set_global_seeds(args.seed)
    manifest = D.cargar_manifest()
    evidencia = cargar_evidencia(manifest, args.audit_file)
    trazas = filtrar_trazas(manifest, args.mode, evidencia)
    if args.mode == "paper29" and len(trazas) != 29:
        raise SystemExit(
            f"La auditoría vigente produce {len(trazas)} muestras, no 29; "
            "no se ejecutará un modo llamado paper29 con otra cantidad."
        )

    X = [D.cargar_traza(t["archivo"]) for t in trazas]
    Xw, yw, grupos, info, descartes = D.hacer_ventanas(
        X, trazas, args.window, args.start, 0)
    if descartes:
        raise SystemExit(f"Trazas descartadas por longitud: {descartes[:5]}")
    m_tr, m_va, esc_tr, esc_va = D.split_aleatorio(
        yw, grupos, args.val_fraction, args.seed)
    info_tr = [i for i, k in zip(info, m_tr) if k]
    info_va = [i for i, k in zip(info, m_va) if k]
    val_ids = {(i["scenario"], i["ied"]) for i in info_va}
    imprimir_derivacion(args.mode, trazas, args.window, args.start,
                        evidencia, val_ids)

    solape = sorted(set(esc_tr) & set(esc_va))
    print("\n! PROTOCOLO DEL PAPER: split aleatorio con fuga entre escenarios.")
    print(f"  train={int(m_tr.sum())}, validación={int(m_va.sum())}, "
          f"escenarios compartidos={len(solape)}")
    print("  Este resultado reproduce el paper; NO estima generalización.\n")

    Xtr_raw, ytr = Xw[m_tr], yw[m_tr]
    Xva_raw, yva = Xw[m_va], yw[m_va]
    Xtr_raw, ytr, class_weight, bal = D.balancear_train(
        Xtr_raw, ytr, args.balance, args.seed)
    scaler = D.Scaler().fit(Xtr_raw)
    Xtr, Xva = scaler.transform(Xtr_raw), scaler.transform(Xva_raw)

    from tensorflow import keras
    modelo = construir_modelo(args.window, Xw.shape[-1], args.learning_rate)
    hist = modelo.fit(
        Xtr, keras.utils.to_categorical(ytr, C.N_CLASSES),
        validation_data=(Xva, keras.utils.to_categorical(yva, C.N_CLASSES)),
        epochs=args.epochs, batch_size=args.batch_size,
        class_weight=class_weight, shuffle=True, verbose=1,
    )
    proba = modelo.predict(Xva, verbose=0)
    met = reporte_completo(yva, proba.argmax(axis=1), info_va)

    res_dir.mkdir(parents=True, exist_ok=True)
    model_dir.mkdir(parents=True, exist_ok=True)
    save_model_bundle(modelo, model_dir)
    scaler.save(model_dir / "scaler.json")
    guardar_metricas(met, res_dir)

    manifest_sha = manifest_fingerprint(C.MANIFEST_FILE)
    code_sha = code_fingerprint(C.PROJECT_ROOT)
    spec = {
        "mode": args.mode, "balance": args.balance, "start": args.start,
        "window": args.window, "stride": 0, "seed": args.seed,
        "val_fraction": args.val_fraction, "epochs": args.epochs,
        "batch_size": args.batch_size, "learning_rate": args.learning_rate,
        "manifest_sha256": manifest_sha, "audit_sha256": sha256_file(args.audit_file),
        "code_sha256": code_sha,
    }
    derivacion = {
        "schema_version": 2, "artifact_type": "paper_reproduction",
        "execution_signature": experiment_signature(spec), "spec": spec,
        "modo": args.mode, "n_muestras": len(trazas),
        "n_ventanas": len(Xw), "balanceo": bal,
        "train": [i["scenario"] + "|" + i["ied"] for i in info_tr],
        "validacion": [i["scenario"] + "|" + i["ied"] for i in info_va],
        "escenarios_compartidos": solape,
        "predicciones_validacion": [
            {"scenario": d["scenario"], "ied": d["ied"],
             "start": d["start"], "real": d["real"],
             "predicho": d["predicho"], "acierto": d["acierto"],
             "contiene_diferencia_en_ventana": contiene_ataque(
                 next(t for t in trazas if t["scenario"] == d["scenario"]
                      and t["ied"] == d["ied"]), evidencia,
                 d["start"], args.window),
             "prob": {c: round(float(pr[k]), 6)
                      for k, c in enumerate(C.CLASS_NAMES)}}
            for d, pr in zip(met["detalle"], proba)
        ],
        "n_train": len(info_tr), "n_val": len(info_va),
        "accuracy": met["accuracy"],
    }
    with open(res_dir / "derivacion.json", "w", encoding="utf-8") as fh:
        json.dump(derivacion, fh, indent=2, ensure_ascii=False)
    with open(res_dir / "history.json", "w", encoding="utf-8") as fh:
        json.dump({k: [float(x) for x in v] for k, v in hist.history.items()}, fh, indent=2)
    with open(model_dir / "config_usada.json", "w", encoding="utf-8") as fh:
        json.dump({"config": C.as_dict(), "argumentos": vars(args), "spec": spec},
                  fh, indent=2, ensure_ascii=False, default=str)
    with open(model_dir / "split.json", "w", encoding="utf-8") as fh:
        json.dump({"artifact_type": "paper_reproduction", "mode": args.mode,
                   "indices_validacion": [int(i) for i in np.where(m_va)[0]],
                   "info_validacion": info_va, "spec": spec},
                  fh, indent=2, ensure_ascii=False)
    print(f"\nModelo: {model_dir}\nResultados: {res_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
