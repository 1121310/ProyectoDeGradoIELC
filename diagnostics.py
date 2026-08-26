#!/usr/bin/env python3
"""
diagnostics.py — Reporte de diagnóstico previo al entrenamiento (sec. 20).

Se ejecuta automáticamente desde train_lstm.py y también puede lanzarse solo:

    python diagnostics.py --window 700 --start 0
    python diagnostics.py --split random     # protocolo del paper (con leakage)

Si alguna comprobación falla, DETIENE el proceso y muestra el problema en vez
de corregir los datos en silencio.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

import config as C
import dataprep as D


class DiagnosticoFallido(Exception):
    pass


# ==========================================================================
def construir(window: int, start: int, stride: int, val_fraction: float,
              seed: int, single_policy: str, time_blocks: int,
              split_mode: str = "scenario") -> tuple[dict, tuple]:
    C.validate()
    if time_blocks < 2:
        raise DiagnosticoFallido("time_blocks debe ser al menos 2")
    manifest = D.cargar_manifest()
    X, meta = D.cargar_todo(manifest)

    Xw, yw, grupos, info, descartes = D.hacer_ventanas(
        X, meta, window, start, stride)

    descartes_frontera = []
    if split_mode == "random":
        m_tr, m_va, esc_tr, esc_va = D.split_aleatorio(
            yw, grupos, val_fraction, seed)
        politica_aplicada = "aleatorio por ventana (PROTOCOLO DEL PAPER, CON LEAKAGE)"
    else:
        politica_aplicada = "escenario"
        try:
            m_tr, m_va, esc_tr, esc_va = D.split_por_escenario(
                yw, grupos, val_fraction, seed)
        except D.SplitImposible as e:
            if single_policy == "time_blocks" and stride > 0:
                keep, grupos_nuevos = D.particionar_en_bloques(
                    grupos, info, yw, time_blocks, window)
                descartes_frontera = [info[i] for i in np.where(~keep)[0]]
                Xw, yw = Xw[keep], yw[keep]
                grupos = grupos_nuevos[keep]
                info = [x for x, conservar in zip(info, keep) if conservar]
                try:
                    m_tr, m_va, esc_tr, esc_va = D.split_por_escenario(
                        yw, grupos, val_fraction, seed)
                except D.SplitImposible as segundo:
                    raise DiagnosticoFallido(
                        f"Los bloques temporales no permiten un split válido: {segundo}"
                    ) from segundo
                politica_aplicada = f"bloques temporales ({time_blocks})"
            else:
                raise DiagnosticoFallido(
                    f"No es posible dividir sin data leakage: {e}.\n"
                    f"Opciones documentadas:\n"
                    f"  1) --include-all-scenarios al parsear, para disponer de "
                    f"más escenarios por clase.\n"
                    f"  2) --single-scenario-policy time_blocks junto con "
                    f"--stride>0, que parte cada traza en tramos temporales "
                    f"disjuntos (alternativa más débil, documéntala).\n"
                    f"  3) Añadir capturas de esa clase al dataset."
                ) from e

    rep = {
        "dataset_root": manifest["dataset_root"],
        "clases": C.CLASS_NAMES,
        "usar_parse_ieds": manifest["usar_parse_ieds"],
        "excluir_dos_composite": manifest["excluir_dos_composite"],
        "window": window, "start": start, "stride": stride,
        "split_mode": split_mode,
        "politica_split": politica_aplicada,
        "escenarios_train": esc_tr,
        "escenarios_validacion": esc_va,
        "n_train": int(m_tr.sum()), "n_val": int(m_va.sum()),
        "tensor_shape": list(Xw.shape),
        "distribucion_train": D.distribucion(yw[m_tr]),
        "distribucion_val": D.distribucion(yw[m_va]),
        "trazas_descartadas_por_longitud": descartes,
        "ventanas_descartadas_por_cruzar_frontera": len(descartes_frontera),
        "escenarios": {},
        "ieds_seleccionados": sorted({t["ied"] for t in manifest["trazas"]}),
        "problemas": [],
        "advertencias": [],
    }

    for esc, e in manifest["escenarios"].items():
        trazas = [t for t in manifest["trazas"] if t["scenario"] == esc]
        rep["escenarios"][esc] = {
            "clase": e["clase"],
            "pcap": e["pcap"],
            "paquetes_totales": e["contadores"]["total"],
            "paquetes_goose": e["contadores"]["goose"],
            "paquetes_no_goose": e["contadores"]["no_goose"],
            "ieds": {t["ied"]: {
                "paquetes": t["n_paquetes"],
                "sin_fasor": t["paquetes_sin_corriente"],
                "t_rel_max_s": t["t_rel_max"],
                "chequeo_st_sq": t["chequeo_st_sq"],
            } for t in trazas},
            "features_disponibles": C.FEATURES,
        }

    # ------------------ Comprobaciones ------------------
    if Xw.shape[1] != window or Xw.shape[2] != C.N_FEATURES:
        rep["problemas"].append(
            f"forma del tensor {Xw.shape}, esperado (n, {window}, {C.N_FEATURES})")
    if not np.isfinite(Xw).all():
        rep["problemas"].append("el tensor contiene NaN o infinito")

    for c in C.CLASS_NAMES:
        if rep["distribucion_train"].get(c, 0) == 0:
            rep["problemas"].append(f"la clase {c} no aparece en TRAIN")
        if rep["distribucion_val"].get(c, 0) == 0:
            rep["problemas"].append(f"la clase {c} no aparece en VALIDACIÓN")

    solape = set(esc_tr) & set(esc_va)
    if solape:
        msg = (f"escenarios presentes en TRAIN y en VALIDACIÓN: "
               f"{sorted(solape)[:5]}{'...' if len(solape) > 5 else ''}")
        if split_mode == "random":
            # Es intencional: así reparte el paper. Se avisa, no se bloquea.
            rep["advertencias"].append(
                "DATA LEAKAGE INTENCIONAL (--split random): " + msg +
                ". El accuracy resultante NO estima generalización; sirve solo "
                "para contrastar con el protocolo del paper.")
        else:
            rep["problemas"].append("LEAKAGE: " + msg)

    if descartes:
        rep["problemas"].append(
            f"{len(descartes)} traza(s) más cortas que start+window="
            f"{start + window}: {descartes[:5]}")
    if descartes_frontera:
        rep["advertencias"].append(
            f"se descartaron {len(descartes_frontera)} ventanas que cruzaban "
            "fronteras de bloques para impedir solape temporal"
        )

    if manifest["usar_parse_ieds"]:
        esperados = set()
        for cls in C.CLASS_NAMES:
            esperados |= set(C.PARSE_IEDS[cls])
        faltan = sorted(esperados - set(rep["ieds_seleccionados"]))
        if faltan:
            rep["problemas"].append(
                f"IEDs de la Tabla II ausentes en los datos procesados: {faltan}")

    # Aviso de tamaño muestral: no bloquea, pero conviene verlo.
    if rep["n_val"] < 10:
        rep["advertencias"].append(
            f"solo {rep['n_val']} ventanas de validación: cada error mueve el "
            f"accuracy {100 / max(1, rep['n_val']):.0f} puntos.")
    if split_mode == "scenario":
        por_clase_val = {}
        for g, lbl in zip(grupos[m_va], yw[m_va]):
            por_clase_val.setdefault(C.CLASS_NAMES[lbl], set()).add(g)
        pobres = [c for c, s in por_clase_val.items() if len(s) == 1]
        if pobres:
            rep["advertencias"].append(
                f"clases con un solo escenario en validación: {pobres}. El "
                f"resultado depende mucho de cuál tocó; usa crossval_loso.py "
                f"para una estimación estable.")

    return rep, (Xw, yw, grupos, info, m_tr, m_va)


# ==========================================================================
def imprimir(rep: dict, detalle_escenarios: bool = True) -> None:
    print("=" * 74)
    print("REPORTE DE DIAGNÓSTICO PREVIO AL ENTRENAMIENTO")
    print("=" * 74)
    print(f"Dataset root      : {rep['dataset_root']}")
    print(f"Classes found     : {', '.join(rep['clases'])}")
    print(f"Scenarios found   : {len(rep['escenarios'])}")
    print(f"IEDs en manifiesto: {', '.join(rep['ieds_seleccionados'])}")
    print(f"IEDs seleccionados: {'sí' if rep['usar_parse_ieds'] else 'no'} | "
          f"DoS/Composite excluidos: "
          f"{'sí' if rep['excluir_dos_composite'] else 'no'}")

    if detalle_escenarios:
        for esc, e in sorted(rep["escenarios"].items()):
            print(f"\n  {esc}   [{e['clase']}]")
            print(f"    total packets   : {e['paquetes_totales']}")
            print(f"    GOOSE packets   : {e['paquetes_goose']}")
            print(f"    non-GOOSE       : {e['paquetes_no_goose']}")
            print(f"    features        : {', '.join(e['features_disponibles'])}")
            for ied, v in sorted(e["ieds"].items()):
                chk = v["chequeo_st_sq"]
                print(f"        {ied:<10s} pkts={v['paquetes']:<6d} "
                      f"sin fasor={v['sin_fasor']:<6d} "
                      f"t=[0, {v['t_rel_max_s']:.1f}] s  "
                      f"ΔstNum={chk['cambios_stNum']} "
                      f"sqNum!=0 tras ΔstNum={chk['sqNum_no_reinicia']}")

    print("\n" + "-" * 74)
    print(f"Política de split : {rep['politica_split']}")
    print(f"\nTRAINING SCENARIOS ({len(rep['escenarios_train'])}):")
    for s in rep["escenarios_train"]:
        print(f"    {s}")
    print(f"\nVALIDATION SCENARIOS ({len(rep['escenarios_validacion'])}):")
    for s in rep["escenarios_validacion"]:
        print(f"    {s}")

    print(f"\nDistribución TRAIN     : {rep['distribucion_train']}")
    print(f"Distribución VALIDATION: {rep['distribucion_val']}")
    print(f"\nFinal tensor shape: ({rep['tensor_shape'][0]}, "
          f"{rep['tensor_shape'][1]}, {rep['tensor_shape'][2]})")
    print(f"  train={rep['n_train']} ventanas | val={rep['n_val']} ventanas")
    print("=" * 74)

    if rep.get("advertencias"):
        print("\nADVERTENCIAS:")
        for a in rep["advertencias"]:
            print(f"  ! {a}")
    if rep["problemas"]:
        print("\nPROBLEMAS DETECTADOS:")
        for p in rep["problemas"]:
            print(f"  x {p}")
    else:
        print("\nTodas las comprobaciones pasaron.")


def guardar(rep: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=2, ensure_ascii=False)


# ==========================================================================
def main() -> int:
    C.configure_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--window", type=int, default=C.WINDOW_SIZE)
    ap.add_argument("--start", type=int, default=C.WINDOW_START)
    ap.add_argument("--stride", type=int, default=C.WINDOW_STRIDE)
    ap.add_argument("--val-fraction", type=float, default=C.VAL_FRACTION)
    ap.add_argument("--seed", type=int, default=C.RANDOM_SEED)
    ap.add_argument("--split", choices=["scenario", "random"], default="scenario")
    ap.add_argument("--single-scenario-policy",
                    choices=["stop", "time_blocks"],
                    default=C.SINGLE_SCENARIO_POLICY)
    ap.add_argument("--time-blocks", type=int, default=C.TIME_BLOCKS)
    ap.add_argument("--breve", action="store_true",
                    help="Omite el detalle por escenario.")
    args = ap.parse_args()

    C.validate()
    C.ensure_dirs()
    try:
        rep, _ = construir(args.window, args.start, args.stride,
                           args.val_fraction, args.seed,
                           args.single_scenario_policy, args.time_blocks,
                           args.split)
    except DiagnosticoFallido as e:
        print("=" * 74)
        print("DIAGNÓSTICO FALLIDO — entrenamiento detenido")
        print("=" * 74)
        print(e)
        return 2

    imprimir(rep, detalle_escenarios=not args.breve)
    guardar(rep, C.LOGS_DIR / "diagnostico.json")
    print(f"\nGuardado en {C.LOGS_DIR / 'diagnostico.json'}")
    return 1 if rep["problemas"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
