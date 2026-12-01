#!/usr/bin/env python3
"""Auditoría reproducible de diferencias entre capturas Attack y Normal.

Compara el contenido GOOSE decodificado completo (sin timestamps Ethernet) del
mismo IED mediante un alineamiento de secuencias. Distingue inserciones,
eliminaciones y sustituciones; no supone que toda diferencia sea una inserción.
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path

import config as C
from goose_lib import ied_from_reference, read_pcap_records
from provenance import code_fingerprint, sha256_file


ATTACK_PCAPS = [
    ("DM/AS1", "Attack/Data Manipulation (DM)/AS1.pcapng"),
    ("DM/AS2", "Attack/Data Manipulation (DM)/AS2.pcapng"),
    ("DM/AS3", "Attack/Data Manipulation (DM)/AS3.pcapng"),
    ("MS/AS1", "Attack/Message Suppression (MS)/AS1.pcapng"),
    ("MS/AS2", "Attack/Message Suppression (MS)/AS2.pcapng"),
    ("MS/AS3", "Attack/Message Suppression (MS)/AS3.pcapng"),
    ("MS/AS4", "Attack/Message Suppression (MS)/AS4.pcapng"),
]
NORMAL_PCAP = "Normal/No_Variable_Loading/Normal.pcapng"


def firma_paquete(rec: dict) -> tuple:
    """Firma comparable del contenido GOOSE, excluyendo tiempo y MAC destino."""
    return (
        rec.get("gocbRef", ""), rec.get("datSet", ""), rec.get("goID", ""),
        int(rec.get("stNum", 0)), int(rec.get("sqNum", 0)),
        int(rec.get("confRev", 0)), int(rec.get("numDatSetEntries", 0)),
        tuple(rec.get("ints", ())), tuple(rec.get("floats", ())),
        tuple(rec.get("bools", ())),
    )


def trazas_por_ied(pcap: Path) -> dict[str, list[tuple]]:
    """Extrae la secuencia de firmas GOOSE completa de cada IED."""
    recs, _ = read_pcap_records(pcap)
    por: dict[str, list[dict]] = defaultdict(list)
    for rec in recs:
        ied = ied_from_reference(rec["gocbRef"], rec["goID"], rec["datSet"])
        if ied:
            por[ied].append(rec)
    out = {}
    for ied, secuencia in por.items():
        secuencia.sort(key=lambda r: r["t_epoch"])
        out[ied] = [firma_paquete(r) for r in secuencia]
    return out


def comparar_trazas(ataque: list[tuple], base: list[tuple]) -> dict:
    """Devuelve un edit script exacto a nivel de firmas decodificadas."""
    matcher = SequenceMatcher(a=base, b=ataque, autojunk=False)
    operaciones = []
    indices_ataque: set[int] = set()
    for tag, b0, b1, a0, a1 in matcher.get_opcodes():
        if tag == "equal":
            continue
        if a1 > a0:
            indices_ataque.update(range(a0, a1))
        elif ataque:
            indices_ataque.add(min(a0, len(ataque) - 1))
        operaciones.append({
            "tipo": {"insert": "insercion", "delete": "eliminacion",
                     "replace": "sustitucion"}[tag],
            "base": [b0, b1], "ataque": [a0, a1],
            "n_base": b1 - b0, "n_ataque": a1 - a0,
        })
    indices = sorted(indices_ataque)
    return {
        "identica": not operaciones and len(ataque) == len(base),
        "similitud": matcher.ratio(), "operaciones": operaciones,
        "indices_cambio": indices,
        "idx_min": indices[0] if indices else None,
        "idx_max": indices[-1] if indices else None,
    }


def localizar_inyecciones(ataque: list, base: list) -> list[int]:
    """Compatibilidad: índices alterados; usar ``comparar_trazas`` para detalle."""
    return comparar_trazas(ataque, base)["indices_cambio"]


def _rango(valores: list[int]) -> list[int | None]:
    return [min(valores), max(valores)] if valores else [None, None]


def main() -> int:
    C.configure_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset-root", type=Path, default=C.DATASET_ROOT_DEFAULT)
    ap.add_argument("--out", type=Path, default=C.AUDIT_FILE)
    args = ap.parse_args()
    C.validate()
    if args.dataset_root is None:
        raise SystemExit("Falta --dataset-root")
    root = Path(args.dataset_root).expanduser().resolve()
    normal_path = root / NORMAL_PCAP
    faltan = [str(root / rel) for _, rel in ATTACK_PCAPS
              if not (root / rel).is_file()]
    if not normal_path.is_file():
        faltan.append(str(normal_path))
    if faltan:
        raise SystemExit(f"Capturas requeridas ausentes: {faltan[:5]}")

    print("Parseando línea base Normal/No_Variable_Loading...")
    base = trazas_por_ied(normal_path)
    print(f"  IEDs en la línea base: {len(base)}\n")

    tabla = []
    hashes = {NORMAL_PCAP: sha256_file(normal_path)}
    for corto, rel in ATTACK_PCAPS:
        path = root / rel
        hashes[rel] = sha256_file(path)
        print(f"Comparando {corto}...")
        at = trazas_por_ied(path)
        scenario = Path(rel).with_suffix("").as_posix()
        for ied in sorted(set(at) | set(base)):
            a, b = at.get(ied), base.get(ied)
            if a is None or b is None:
                tabla.append({
                    "escenario_corto": corto, "scenario": scenario, "ied": ied,
                    "comparable": False,
                    "motivo": "IED ausente en ataque" if a is None else "IED ausente en base",
                })
                continue
            cmp = comparar_trazas(a, b)
            tabla.append({
                "escenario_corto": corto, "scenario": scenario, "ied": ied,
                "comparable": True, "n_paquetes": len(a), "n_base": len(b),
                "exceso_vs_base": len(a) - len(b),
                "n_operaciones": len(cmp["operaciones"]),
                "n_indices_cambio": len(cmp["indices_cambio"]),
                "indices_cambio": cmp["indices_cambio"],
                "idx_min": cmp["idx_min"], "idx_max": cmp["idx_max"],
                "similitud": cmp["similitud"],
                "identica_a_normal": cmp["identica"],
                "operaciones": cmp["operaciones"],
            })

    con = [t for t in tabla if t.get("comparable") and not t["identica_a_normal"]]
    sin = [t for t in tabla if t.get("comparable") and t["identica_a_normal"]]
    seleccionados = set().union(*map(set, C.TABLE_II_IEDS.values()))
    con_sel = [t for t in con if t["ied"] in seleccionados]
    idx_sel = [i for t in con_sel for i in t["indices_cambio"]]
    idx_t2 = [i for t in con if t["ied"] in {"LIED10", "LIED12"}
              for i in t["indices_cambio"]]
    idx_todos = [i for t in con for i in t["indices_cambio"]]

    print("\n" + "=" * 96)
    print("TRAZAS DE ATAQUE QUE DIFIEREN DE NORMAL")
    print("=" * 96)
    print(f"{'escenario':<10}{'IED':<9}{'ops':>5}{'índices':>9}{'rango':>16}{'similitud':>12}")
    for t in con:
        rango = f"{t['idx_min']}..{t['idx_max']}"
        print(f"{t['escenario_corto']:<10}{t['ied']:<9}{t['n_operaciones']:>5}"
              f"{t['n_indices_cambio']:>9}{rango:>16}{t['similitud']:>12.6f}")
    print(f"\nComparables: {len(con) + len(sin)} | con diferencias: {len(con)} | "
          f"idénticas: {len(sin)}")

    salida = {
        "schema_version": 2, "dataset_root": str(root),
        "code_sha256": code_fingerprint(C.PROJECT_ROOT),
        "source_sha256": hashes,
        "comparison": "SequenceMatcher sobre contenido GOOSE decodificado completo",
        "tabla": tabla,
        "manipuladas": [
            {"scenario": t["scenario"], "ied": t["ied"],
             "indices_cambio": t["indices_cambio"]}
            for t in con
        ],
        "resumen": {
            "n_trazas_comparables": len(con) + len(sin),
            "con_diferencias": len(con), "identicas_a_normal": len(sin),
            "con_diferencias_ieds_seleccionados": len(con_sel),
            "idx_senal_tabla_ii": _rango(idx_t2),
            "idx_senal_ieds_seleccionados": _rango(idx_sel),
            "idx_senal_todos": _rango(idx_todos),
        },
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(salida, fh, indent=2, ensure_ascii=False)
    print(f"\nJSON: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
