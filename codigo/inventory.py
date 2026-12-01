"""
inventory.py — Inspección recursiva del dataset (sec. 1 del requerimiento).

Recorre DATASET_ROOT sin modificar nada y produce un inventario con:
  * clases encontradas
  * escenarios encontrados
  * IEDs encontrados
  * extensiones de archivo
  * número de archivos por escenario
  * qué archivos contienen GOOSE
  * cuántos enteros y flotantes trae cada bloque de control (para verificar
    de dónde salen las corrientes)

Definiciones usadas (documentadas porque el paper no las fija):
  * CLASE     = carpeta de primer nivel (Attack / Disturbance / Normal)
  * ESCENARIO = cada captura PCAP individual, identificada por su ruta
                relativa sin extensión (p.ej. "Attack/Message Suppression (MS)/AS1").
                En este dataset una carpeta como MS contiene varias capturas
                independientes (AS1..AS4); tratarlas como un solo escenario
                reduciría la granularidad del split.
  * IED       = publicador de la trama GOOSE, deducido de gocbRef/goID y
                confirmado por la MAC origen.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import config as C
from goose_lib import ied_from_reference, norm, read_pcap_records


# ==========================================================================
def clase_de_carpeta(nombre: str) -> str | None:
    return C.CLASS_DIR_ALIASES.get(norm(nombre))


def escenario_id(pcap: Path, root: Path) -> str:
    return pcap.relative_to(root).with_suffix("").as_posix()


def escenario_excluido(esc_id: str) -> bool:
    n = norm(esc_id)
    return any(p in n for p in C.PAPER_EXCLUDED_PATTERNS)


# ==========================================================================
def sondear_pcap(path: Path, max_paquetes: int = 4000) -> dict:
    """
    Lectura parcial y barata: cuenta paquetes y descubre IEDs y bloques.
    Para el conteo TOTAL exacto usar read_pcap_records (parse_goose.py).
    """
    from goose_lib import iter_pcap

    total = goose = 0
    ieds: dict[str, dict] = {}
    t_min = t_max = None
    truncado = False

    for i, (kind, t, rec) in enumerate(iter_pcap(path)):
        if i >= max_paquetes:
            truncado = True
            break
        total += 1
        if t_min is None or t < t_min:
            t_min = t
        if t_max is None or t > t_max:
            t_max = t
        if kind == "skip":
            continue
        goose += 1
        if kind != "pkt":
            continue
        ied = ied_from_reference(rec["gocbRef"], rec["goID"], rec["datSet"])
        clave = ied or f"<mac {rec['src_mac']}>"
        d = ieds.setdefault(clave, {"paquetes": 0, "macs": set(), "bloques": {}})
        d["paquetes"] += 1
        d["macs"].add(rec["src_mac"])
        b = d["bloques"].setdefault(
            rec["gocbRef"], {"n": 0, "floats": set(), "ints": set()})
        b["n"] += 1
        b["floats"].add(len(rec["floats"]))
        b["ints"].add(len(rec["ints"]))

    return {
        "archivo": str(path),
        "paquetes_leidos": total,
        "goose": goose,
        "no_goose": total - goose,
        "contiene_goose": goose > 0,
        "muestreo_truncado": truncado,
        "rango_t": [t_min, t_max],
        "ieds": {
            k: {"paquetes": v["paquetes"],
                "macs": sorted(v["macs"]),
                "bloques": {g: {"n": b["n"],
                                "floats": sorted(b["floats"]),
                                "ints": sorted(b["ints"])}
                            for g, b in sorted(v["bloques"].items())}}
            for k, v in sorted(ieds.items())
        },
    }


# ==========================================================================
def construir_inventario(root: Path, sondeo: int = 4000) -> dict:
    if not root.is_dir():
        raise SystemExit(f"DATASET_ROOT no existe o no es carpeta: {root}")
    if sondeo <= 0:
        raise SystemExit("--probe-packets debe ser mayor que cero")

    extensiones = Counter(
        p.suffix.lower() or "<sin extensión>"
        for p in root.rglob("*") if p.is_file()
    )

    inv = {
        "dataset_root": str(root.resolve()),
        "clases": {},
        "extensiones": dict(sorted(extensiones.items())),
        "carpetas_ignoradas": [],
        "avisos": [],
    }

    for top in sorted(p for p in root.iterdir() if p.is_dir()):
        cls = clase_de_carpeta(top.name)
        if cls is None:
            if norm(top.name) in C.IGNORED_TOP_DIRS:
                inv["carpetas_ignoradas"].append(top.name)
            else:
                inv["avisos"].append(
                    f"carpeta de primer nivel no reconocida como clase: {top.name}")
            continue

        entrada = inv["clases"].setdefault(
            cls, {"carpeta": top.name, "escenarios": {}})

        pcaps = sorted(p for p in top.rglob("*")
                       if p.is_file() and p.suffix.lower() in C.PCAP_EXTENSIONS)
        if not pcaps:
            inv["avisos"].append(f"la clase {cls} no contiene capturas PCAP")

        for pcap in pcaps:
            esc = escenario_id(pcap, root)
            if esc in entrada["escenarios"]:
                raise SystemExit(
                    f"Dos capturas generan el mismo scenario id {esc!r}; "
                    "renómbralas o sepáralas en carpetas distintas"
                )
            info = sondear_pcap(pcap, sondeo)
            carpeta = pcap.parent
            csvs = sorted(p.name for p in carpeta.iterdir()
                          if p.is_file() and p.suffix.lower() in C.CSV_EXTENSIONS)
            archivos = [p for p in carpeta.iterdir() if p.is_file()]
            otros = sorted({p.suffix.lower() or "<sin extensión>" for p in archivos})

            entrada["escenarios"][esc] = {
                "pcap": str(pcap.relative_to(root).as_posix()),
                "carpeta": str(carpeta.relative_to(root).as_posix()),
                "n_archivos_en_carpeta": len(archivos),
                "csv_por_ied": csvs,
                "n_csv": len(csvs),
                "extensiones": otros,
                "excluido_por_paper": escenario_excluido(esc),
                "sondeo": info,
            }

    todos_ieds = set()
    for cls, d in inv["clases"].items():
        for esc, e in d["escenarios"].items():
            todos_ieds.update(e["sondeo"]["ieds"].keys())
    inv["ieds_encontrados"] = sorted(todos_ieds)
    inv["n_escenarios"] = sum(len(d["escenarios"]) for d in inv["clases"].values())

    return inv


# ==========================================================================
def imprimir_inventario(inv: dict, detalle_bloques: bool = True) -> None:
    print("=" * 74)
    print("INVENTARIO DEL DATASET")
    print("=" * 74)
    print(f"Dataset root : {inv['dataset_root']}")
    print(f"Clases       : {', '.join(inv['clases']) or '(ninguna)'}")
    print(f"Escenarios   : {inv['n_escenarios']}")
    print(f"Extensiones  : {dict(sorted(inv['extensiones'].items()))}")
    if inv["carpetas_ignoradas"]:
        print(f"Ignoradas    : {', '.join(inv['carpetas_ignoradas'])}")
    print(f"IEDs vistos  : {len(inv['ieds_encontrados'])} -> "
          f"{', '.join(inv['ieds_encontrados'][:24])}"
          f"{' ...' if len(inv['ieds_encontrados']) > 24 else ''}")

    for cls, d in inv["clases"].items():
        print("\n" + "-" * 74)
        print(f"CLASE {cls}   ({len(d['escenarios'])} escenarios)")
        print("-" * 74)
        for esc, e in sorted(d["escenarios"].items()):
            s = e["sondeo"]
            marca = "  [EXCLUIDO por réplica del paper]" if e["excluido_por_paper"] else ""
            print(f"\n  {esc}{marca}")
            print(f"    pcap            : {e['pcap']}")
            print(f"    archivos carpeta: {e['n_archivos_en_carpeta']} "
                  f"({e['n_csv']} CSV, extensiones {e['extensiones']})")
            trunc = " (muestreo parcial)" if s["muestreo_truncado"] else ""
            print(f"    paquetes leídos : {s['paquetes_leidos']}{trunc} | "
                  f"GOOSE {s['goose']} | no-GOOSE {s['no_goose']}")
            print(f"    contiene GOOSE  : {'sí' if s['contiene_goose'] else 'NO'}")
            print(f"    IEDs detectados : {len(s['ieds'])}")
            for ied, v in list(s["ieds"].items())[:4]:
                print(f"        {ied:<12s} pkts={v['paquetes']:<6d} "
                      f"bloques={len(v['bloques'])}")
                if detalle_bloques:
                    for g, b in v["bloques"].items():
                        print(f"            {g:<34s} n={b['n']:<5d} "
                              f"enteros={b['ints']} flotantes={b['floats']}")
            if len(s["ieds"]) > 4:
                print(f"        ... y {len(s['ieds']) - 4} IED(s) más")

    if inv["avisos"]:
        print("\nAVISOS:")
        for a in inv["avisos"]:
            print(f"  - {a}")
    print("=" * 74)


# ==========================================================================
def guardar(inv: dict, path: Path = C.INVENTORY_FILE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(inv, fh, indent=2, ensure_ascii=False)
    print(f"\nInventario guardado en {path}")
