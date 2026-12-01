"""
01_extraer_todos.py - Extrae las trazas GOOSE de LOS 18 IED en TODOS los escenarios.

A diferencia de la linea base (parse_goose.py), aqui:
  * no se filtra por IED (se guardan los 18),
  * se incluyen DoS y el ataque compuesto.

La decodificacion es exactamente la del proyecto principal
(parse_goose.parsear_escenario), asi que las trazas de los 4 IED de la
linea base salen identicas a las de processed_data/.

Uso:
    python multi_ied/01_extraer_todos.py --dataset-root "C:/ruta/IEC61850SecurityDataset"
"""

from __future__ import annotations

import argparse
import csv
import sys
from datetime import datetime, timezone
from pathlib import Path

import comun as K
import config as C
from goose_lib import norm
from parse_goose import CAMPOS, parsear_escenario
from provenance import sha256_file


def clase_de(pcap: Path, root: Path) -> str | None:
    top = pcap.relative_to(root).parts[0]
    return C.CLASS_DIR_ALIASES.get(norm(top))


def main() -> int:
    C.configure_console()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--dataset-root", type=Path, default=C.DATASET_ROOT_DEFAULT)
    args = ap.parse_args()
    if args.dataset_root is None:
        sys.exit(f"Falta --dataset-root (o la variable {C.DATASET_ROOT_ENV}).")
    root = Path(args.dataset_root).expanduser().resolve()
    K.asegurar_dirs()

    pcaps = sorted(p for p in root.rglob("*") if p.suffix.lower() in C.PCAP_EXTENSIONS)
    if not pcaps:
        sys.exit(f"No hay capturas en {root}")

    manifest = {"creado_utc": datetime.now(timezone.utc).isoformat(),
                "dataset_root": str(root), "features": K.FEATURES,
                "trazas": [], "escenarios": {}}

    for pcap in pcaps:
        cls = clase_de(pcap, root)
        if cls is None:
            print(f"[omitido] {pcap.name}: carpeta sin clase")
            continue
        esc_id = pcap.relative_to(root).with_suffix("").as_posix()
        print(f"\n{esc_id}")
        trazas, cont = parsear_escenario(pcap, cls, esc_id, objetivo=None)
        manifest["escenarios"][esc_id] = {
            "clase": cls, "corto": K.nombre_corto(esc_id),
            "pcap": pcap.relative_to(root).as_posix(),
            "pcap_sha256": sha256_file(pcap), "contadores": cont}
        for ied, t in sorted(trazas.items()):
            archivo = f"{cls}__{esc_id.replace('/', '_')}__{ied}.csv"
            with open(K.TRAZAS / archivo, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=CAMPOS)
                w.writeheader()
                w.writerows(t["filas"])
            manifest["trazas"].append({
                "clase": cls, "escenario": esc_id, "corto": K.nombre_corto(esc_id),
                "ied": ied, "archivo": archivo, "n_paquetes": len(t["filas"]),
                "t_rel_max": float(t["filas"][-1]["t_rel"]),
                "chequeo_st_sq": {k: v for k, v in t["chequeo_st_sq"].items()
                                  if k != "por_bloque"},
            })
        print(f"  GOOSE={cont['goose']}  IED={len(trazas)}  "
              f"sin identificar={sum(cont['ieds_sin_identificar'].values())}")

    K.guardar_json(manifest, K.MANIFEST)
    n_esc = len(manifest["escenarios"])
    print(f"\n{len(manifest['trazas'])} trazas de {n_esc} escenarios -> {K.TRAZAS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
