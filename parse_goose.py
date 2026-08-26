#!/usr/bin/env python3
"""
parse_goose.py — ETAPA 1.

    dataset  →  descubrir archivos  →  seleccionar IEDs  →  filtrar GOOSE
             →  extraer features    →  ordenar temporalmente
             →  guardar datos procesados

Nunca escribe en el dataset original.

Uso
---
    # inventario, sin escribir datos procesados
    python parse_goose.py --dataset-root /ruta/IEC61850SecurityDataset --inventory

    # parseo completo (IEDs del paper, DoS/Composite excluidos)
    python parse_goose.py --dataset-root /ruta/IEC61850SecurityDataset

    # experimentos posteriores
    python parse_goose.py --dataset-root ... --all-ieds --include-all-scenarios

Salida
------
    processed_data/records/<clase>__<escenario>__<IED>.csv
        class, class_id, scenario, ied, order, t_epoch, t_rel, gocbRef,
        src_mac, I_L1, I_L2, I_L3, stNum, sqNum
    processed_data/manifest.json     metadata de cada traza (para el split)
    logs/inventory.json              inventario completo
    logs/discrepancias.txt           paper vs dataset, sin resolver por mi cuenta
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import config as C
import inventory as INV
from goose_lib import ied_from_reference, norm, read_pcap_records
from provenance import code_fingerprint, sha256_file

DISCREPANCIAS: list[str] = []


def discrepancia(msg: str) -> None:
    DISCREPANCIAS.append(msg)
    print(f"  [DISCREPANCIA] {msg}")


# ==========================================================================
# Selección de IEDs
# ==========================================================================

def ieds_objetivo(clase: str, usar_seleccion: bool) -> set[str] | None:
    """None = aceptar todos los IEDs presentes."""
    if not usar_seleccion:
        return None
    return {norm(i) for i in C.PARSE_IEDS[clase]}


# ==========================================================================
# Extracción de features de un registro GOOSE
# ==========================================================================

def es_measurement(rec: dict) -> bool:
    """True si el bloque de control es el de medidas (no Status ni Alarm)."""
    blob = norm(f"{rec.get('gocbRef','')} {rec.get('datSet','')} "
                f"{rec.get('goID','')}")
    return any(norm(p) in blob for p in C.MEASUREMENT_PATTERNS)


def features_de(rec: dict):
    """
    Devuelve (I_L1, I_L2, I_L3, stNum, sqNum) o None si la trama no transporta
    corrientes (bloques Status/Alarm, o dataset con menos entradas de las
    esperadas). El llamador arrastra el último valor válido.

    Las posiciones y el tipo (entero o flotante) salen de config.py, que a su
    vez está verificado con inspect_payload.py sobre el dataset real.
    """
    if not es_measurement(rec):
        return None
    if C.CURRENT_SOURCE == "int":
        vals = rec["ints"]
    elif C.CURRENT_SOURCE == "float":
        vals = rec["floats"]
    else:  # C.validate() normalmente lo detecta antes.
        raise ValueError(f"CURRENT_SOURCE no soportado: {C.CURRENT_SOURCE}")
    idx = C.CURRENT_INDICES
    if len(vals) <= max(idx):
        return None
    return (float(vals[idx[0]]), float(vals[idx[1]]), float(vals[idx[2]]),
            float(rec["stNum"]), float(rec["sqNum"]))


# ==========================================================================
# Verificación stNum / sqNum (sec. 7.4)
# ==========================================================================

def verificar_st_sq(filas: list[dict]) -> dict:
    """
    En operación normal stNum es constante y sqNum se incrementa; al cambiar
    de estado stNum aumenta y sqNum se reinicia a 0. Se cuentan las
    violaciones para reportarlas (no se corrigen).
    """
    tot = {"cambios_stNum": 0, "sqNum_no_reinicia": 0,
           "sqNum_retrocede": 0, "stNum_retrocede": 0, "n": len(filas),
           "por_bloque": {}}
    por_bloque: dict[str, list[dict]] = defaultdict(list)
    for r in filas:
        por_bloque[r["gocbRef"]].append(r)

    for bloque, secuencia in sorted(por_bloque.items()):
        v = {"cambios_stNum": 0, "sqNum_no_reinicia": 0,
             "sqNum_retrocede": 0, "stNum_retrocede": 0,
             "n": len(secuencia)}
        for prev, actual in zip(secuencia, secuencia[1:]):
            if actual["stNum"] > prev["stNum"]:
                v["cambios_stNum"] += 1
                if actual["sqNum"] != 0:
                    v["sqNum_no_reinicia"] += 1
            elif actual["stNum"] < prev["stNum"]:
                v["stNum_retrocede"] += 1
            elif actual["sqNum"] < prev["sqNum"]:
                v["sqNum_retrocede"] += 1
        tot["por_bloque"][bloque] = v
        for clave in ("cambios_stNum", "sqNum_no_reinicia",
                      "sqNum_retrocede", "stNum_retrocede"):
            tot[clave] += v[clave]
    return tot


# ==========================================================================
# Parseo de un escenario (una captura PCAP)
# ==========================================================================

def parsear_escenario(pcap: Path, clase: str, esc_id: str,
                      objetivo: set[str] | None,
                      mac_map: dict | None = None) -> tuple[dict, dict]:
    """
    Devuelve (trazas_por_ied, contadores).
    trazas_por_ied: {IED: {...}} con las filas ya ordenadas temporalmente.
    """
    registros, cont = read_pcap_records(pcap)

    por_ied: dict[str, list[dict]] = defaultdict(list)
    macs_por_ied: dict[str, set] = defaultdict(set)
    desconocidos: dict[str, int] = defaultdict(int)

    for rec in registros:
        ied = ied_from_reference(rec["gocbRef"], rec["goID"], rec["datSet"],
                                 mac=rec["src_mac"], mac_map=mac_map)
        if ied is None:
            desconocidos[rec["src_mac"]] += 1
            continue
        if objetivo is not None and norm(ied) not in objetivo:
            continue
        macs_por_ied[ied].add(rec["src_mac"])
        por_ied[ied].append(rec)

    trazas = {}
    sin_medicion = []
    for ied, recs in por_ied.items():
        # ---- 3. orden cronológico estricto (estable) ----
        recs.sort(key=lambda r: r["t_epoch"])
        t0 = recs[0]["t_epoch"]

        primera = None
        for rec in recs:
            candidata = features_de(rec)
            if candidata is not None:
                primera = candidata
                break
        if primera is None:
            sin_medicion.append(ied)
            continue

        # Evita dos ceros artificiales al comienzo (Status/Alarm suelen llegar
        # milisegundos antes que la primera trama Measurement).
        filas, ultimo_i = [], tuple(float(x) for x in primera[:3])
        n_sin_corriente = 0
        n_con_corriente = 0
        n_imputados = 0
        bloques = defaultdict(int)
        for k, rec in enumerate(recs):
            bloques[rec["gocbRef"]] += 1
            f = features_de(rec)
            if f is None:
                n_sin_corriente += 1
                n_imputados += 1
                i1, i2, i3 = ultimo_i          # arrastre del último MEASUREMENT
                st, sq = float(rec["stNum"]), float(rec["sqNum"])
            else:
                i1, i2, i3, st, sq = f
                ultimo_i = (i1, i2, i3)
                n_con_corriente += 1
            filas.append({
                "class": clase, "class_id": C.CLASS_TO_IDX[clase],
                "scenario": esc_id, "ied": ied, "order": k,
                "t_epoch": f"{rec['t_epoch']:.6f}",
                "t_rel": f"{rec['t_epoch'] - t0:.6f}",
                "gocbRef": rec["gocbRef"], "src_mac": rec["src_mac"],
                "I_L1": i1, "I_L2": i2, "I_L3": i3, "stNum": st, "sqNum": sq,
            })
        trazas[ied] = {
            "filas": filas,
            "macs": sorted(macs_por_ied[ied]),
            "n_sin_corriente": n_sin_corriente,
            "n_con_corriente": n_con_corriente,
            "n_imputados": n_imputados,
            "bloques": dict(bloques),
            "chequeo_st_sq": verificar_st_sq(filas),
        }

    cont["ieds_sin_identificar"] = dict(desconocidos)
    cont["ieds_sin_medicion"] = sorted(sin_medicion)
    return trazas, cont


# ==========================================================================
# Verificación cruzada con los CSV del dataset
# ==========================================================================

def hash_csv(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def verificar_csvs(root: Path, inv: dict) -> bool:
    """
    El README del dataset avisa de que los CSV del directorio Attack son los
    mismos que los del directorio Normal. Se comprueba por hash y, si se
    confirma, se registra como discrepancia bloqueante para usar CSV como
    fuente principal.
    """
    hashes: dict[str, list[str]] = defaultdict(list)
    n = 0
    for cls, d in inv["clases"].items():
        for esc, e in d["escenarios"].items():
            carpeta = root / e["carpeta"]
            for nombre in e["csv_por_ied"]:
                try:
                    hashes[hash_csv(carpeta / nombre)].append(f"{cls}:{esc}/{nombre}")
                    n += 1
                except OSError:
                    pass

    if n == 0:
        print("  (esta copia del dataset no contiene archivos CSV)")
        return False

    colisiones = {h: v for h, v in hashes.items()
                  if len({x.split(":")[0] for x in v}) > 1}
    if colisiones:
        ejemplo = next(iter(colisiones.values()))[:4]
        discrepancia(
            f"{len(colisiones)} archivo(s) CSV son idénticos entre clases "
            f"distintas (p.ej. {ejemplo}). Los CSV NO distinguen la clase "
            f"Attack; la fuente de etiquetado debe ser el PCAP."
        )
    return bool(colisiones)


# ==========================================================================
# Guardado
# ==========================================================================

CAMPOS = C.META_COLUMNS + C.FEATURES


def guardar_traza(clase: str, esc_id: str, ied: str, filas: list[dict]) -> Path:
    slug = f"{clase}__{esc_id.replace('/', '_')}__{ied}.csv"
    out = C.RECORDS_DIR / slug
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS)
        w.writeheader()
        w.writerows(filas)
    return out


# ==========================================================================
def main() -> int:
    C.configure_console()
    ap = argparse.ArgumentParser(description="Etapa 1: inventario y parseo GOOSE")
    ap.add_argument("--dataset-root", type=Path, default=C.DATASET_ROOT_DEFAULT,
                    help="Ruta raíz del dataset (o variable de entorno "
                         f"{C.DATASET_ROOT_ENV}). Obligatoria.")
    ap.add_argument("--inventory", action="store_true",
                    help="Solo inventario; no escribe processed_data/.")
    ap.add_argument("--all-ieds", action="store_true",
                    help="Usar todos los IEDs en vez de los de la Tabla II.")
    ap.add_argument("--include-all-scenarios", action="store_true",
                    help="Incluir DoS y CompositeAttack (el paper los excluye).")
    ap.add_argument("--probe-packets", type=int, default=4000,
                    help="Paquetes muestreados por captura en el inventario.")
    ap.add_argument("--skip-csv-check", action="store_true")
    ap.add_argument("--ied-map", type=Path, default=None,
                    help="JSON {\"mac\": \"LIED10\"} de respaldo cuando el "
                         "gocbRef no contiene el nombre del IED.")
    args = ap.parse_args()

    C.validate()
    DISCREPANCIAS.clear()

    if args.dataset_root is None:
        sys.exit(f"Falta --dataset-root (o define {C.DATASET_ROOT_ENV}).")
    root = Path(args.dataset_root).expanduser().resolve()

    mac_map = None
    if args.ied_map:
        with open(args.ied_map, encoding="utf-8") as fh:
            mac_map = {k.lower(): v for k, v in json.load(fh).items()}
        print(f"Mapa MAC→IED cargado: {len(mac_map)} entradas")

    # El modo inventario solo crea logs; no crea processed_data/models/results.
    C.LOGS_DIR.mkdir(parents=True, exist_ok=True)
    usar_parse_ieds = C.USE_SELECTED_IEDS and not args.all_ieds
    excluir = C.EXCLUDE_PAPER_SCENARIOS and not args.include_all_scenarios

    # ---------------- 1. Inventario ----------------
    print("Inspeccionando el dataset (no se modifica ningún archivo)...\n")
    inv = INV.construir_inventario(root, args.probe_packets)
    INV.imprimir_inventario(inv)
    INV.guardar(inv)

    faltan = [c for c in C.CLASS_NAMES if c not in inv["clases"]]
    if faltan:
        discrepancia(f"clases ausentes en el dataset: {faltan}")

    if args.inventory:
        escribir_discrepancias()
        return 0

    C.ensure_dirs()

    if not args.skip_csv_check:
        print("\nVerificando los CSV del dataset...")
        colision_csv = verificar_csvs(root, inv)
        if (colision_csv and C.PRIMARY_SOURCE == "csv"
                and C.CSV_ATTACK_EQUALS_NORMAL_IS_FATAL):
            raise SystemExit("CSV no puede usarse como fuente: hay copias entre clases")

    # ---------------- 2. Parseo ----------------
    print("\n" + "=" * 74)
    print("PARSEO GOOSE")
    print("=" * 74)
    print(f"IEDs        : {'superconjunto auditable configurado' if usar_parse_ieds else 'todos'}")
    print(f"Escenarios  : {'sin DoS/Composite (paper)' if excluir else 'todos'}")
    print(f"Corrientes  : {C.CURRENT_SOURCE} en posiciones {C.CURRENT_INDICES} "
          f"de los bloques que casen con {C.MEASUREMENT_PATTERNS}\n")

    manifest = {"schema_version": C.PROCESSED_SCHEMA_VERSION,
                "created_utc": datetime.now(timezone.utc).isoformat(),
                "code_sha256": code_fingerprint(C.PROJECT_ROOT),
                "dataset_root": str(root), "clases": C.CLASS_NAMES,
                "features": C.FEATURES, "usar_parse_ieds": usar_parse_ieds,
                "excluir_dos_composite": excluir,
                "current_source": C.CURRENT_SOURCE,
                "current_indices": list(C.CURRENT_INDICES),
                "current_fill_policy": C.CURRENT_FILL_POLICY,
                "trazas": [], "escenarios": {}}

    for cls, d in inv["clases"].items():
        objetivo = ieds_objetivo(cls, usar_parse_ieds)
        for esc_id, e in sorted(d["escenarios"].items()):
            if excluir and e["excluido_por_paper"]:
                print(f"[omitido] {esc_id} (excluido en la réplica del paper)")
                continue
            pcap = root / e["pcap"]
            print(f"\n{esc_id}")
            trazas, cont = parsear_escenario(pcap, cls, esc_id, objetivo, mac_map)
            print(f"  paquetes: total={cont['total']} GOOSE={cont['goose']} "
                  f"no-GOOSE={cont['no_goose']} "
                  f"malformados={cont['goose_malformado']}")
            if cont["ieds_sin_identificar"]:
                n = sum(cont["ieds_sin_identificar"].values())
                discrepancia(f"{esc_id}: {n} trama(s) GOOSE cuyo IED no pudo "
                             f"deducirse de gocbRef/goID "
                              f"(MACs {list(cont['ieds_sin_identificar'])[:3]})")
            if cont["ieds_sin_medicion"]:
                discrepancia(
                    f"{esc_id}: IEDs omitidos porque no publican Measurement: "
                    f"{cont['ieds_sin_medicion']}"
                )

            if objetivo is not None:
                presentes = {norm(i) for i in trazas}
                ausentes = sorted(objetivo - presentes)
                if ausentes:
                    discrepancia(f"{esc_id}: IEDs del paper no encontrados en la "
                                 f"captura: {ausentes}")

            manifest["escenarios"][esc_id] = {
                "clase": cls, "pcap": e["pcap"],
                "pcap_sha256": sha256_file(pcap), "contadores": cont}

            for ied, t in sorted(trazas.items()):
                path = guardar_traza(cls, esc_id, ied, t["filas"])
                chk = t["chequeo_st_sq"]
                manifest["trazas"].append({
                    "class": cls, "class_id": C.CLASS_TO_IDX[cls],
                    "scenario": esc_id, "ied": ied,
                    "n_paquetes": len(t["filas"]),
                    "archivo": path.name, "macs": t["macs"],
                    "archivo_sha256": sha256_file(path),
                    "paquetes_sin_corriente": t["n_sin_corriente"],
                    "paquetes_con_corriente": t["n_con_corriente"],
                    "paquetes_corriente_imputada": t["n_imputados"],
                    "politica_imputacion": C.CURRENT_FILL_POLICY,
                    "bloques": t["bloques"],
                    "t_rel_max": float(t["filas"][-1]["t_rel"]),
                    "chequeo_st_sq": chk,
                })
                print(f"    {ied:<10s} {len(t['filas']):5d} paquetes | "
                      f"con fasor: {t['n_con_corriente']:5d} | "
                      f"ΔstNum={chk['cambios_stNum']} "
                      f"sqNum sin reinicio={chk['sqNum_no_reinicia']}")

                # --- salvaguarda: si nunca se leyó una corriente, avisar ---
                if t["n_con_corriente"] == 0:
                    discrepancia(
                        f"{esc_id}/{ied}: NINGUNA trama aportó corrientes. "
                        f"Bloques vistos: {list(t['bloques'])}. Revisa "
                        f"MEASUREMENT_PATTERNS, CURRENT_SOURCE y "
                        f"CURRENT_INDICES en config.py con inspect_payload.py.")
                if chk["sqNum_no_reinicia"]:
                    discrepancia(
                        f"{esc_id}/{ied}: {chk['sqNum_no_reinicia']} cambio(s) "
                        f"de stNum con sqNum != 0 (esperado sqNum=0). "
                        f"Compatible con inyección tipo MS; se reporta sin "
                        f"corregir.")

    if not manifest["trazas"]:
        sys.exit("No se generó ninguna traza. Revisa el inventario y los IEDs.")

    with open(C.MANIFEST_FILE, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)

    # ---------------- 3. Resumen ----------------
    print("\n" + "=" * 74)
    print("RESUMEN DEL PARSEO")
    print("=" * 74)
    por_clase = defaultdict(int)
    escenarios_clase = defaultdict(set)
    for t in manifest["trazas"]:
        por_clase[t["class"]] += 1
        escenarios_clase[t["class"]].add(t["scenario"])
    for c in C.CLASS_NAMES:
        print(f"  {c:<12s} {por_clase[c]:3d} trazas en "
              f"{len(escenarios_clase[c])} escenario(s)")
    longs = [t["n_paquetes"] for t in manifest["trazas"]]
    print(f"  longitud de traza: min={min(longs)} max={max(longs)}")
    con = [t["paquetes_con_corriente"] for t in manifest["trazas"]]
    print(f"  paquetes con fasor por traza: min={min(con)} max={max(con)}")
    print(f"\n  manifest : {C.MANIFEST_FILE}")
    print(f"  registros: {C.RECORDS_DIR}")

    escribir_discrepancias()
    return 0


def escribir_discrepancias() -> None:
    C.LOGS_DIR.mkdir(parents=True, exist_ok=True)
    with open(C.DISCREPANCIES_FILE, "w", encoding="utf-8") as fh:
        if not DISCREPANCIAS:
            fh.write("Sin discrepancias detectadas.\n")
        for d in DISCREPANCIAS:
            fh.write(d + "\n")
    print(f"\nDiscrepancias registradas ({len(DISCREPANCIAS)}): "
          f"{C.DISCREPANCIES_FILE}")


if __name__ == "__main__":
    raise SystemExit(main())
