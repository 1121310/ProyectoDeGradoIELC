#!/usr/bin/env python3
"""
inspect_payload.py — Volcado del contenido real de `allData` en tramas GOOSE.

Script INDEPENDIENTE: no importa nada del resto del proyecto, solo necesita
scapy. Colócalo junto a los demás .py y ejecútalo.

Para qué sirve
--------------
El inventario reportó `floats/allData=[0, 2]`: cada trama trae 2 valores
FloatingPoint, no 3. Antes de parsear hay que saber qué son realmente esos
valores y dónde están las corrientes de las tres fases. Este script imprime el
árbol completo del payload para que lo contrastes con los ficheros SCL del
dataset.

Uso
---
    python inspect_payload.py --pcap "C:\\Users\\jaime\\Desktop\\TESIS_IELE\\IEC61850SecurityDataset-master\\IEC61850SecurityDataset-master\\Normal\\No_Variable_Loading\\Normal.pcapng"

    # solo un IED concreto
    python inspect_payload.py --pcap "...\\Normal.pcapng" --ied LIED10

    # todos los IEDs, una trama por bloque de control
    python inspect_payload.py --pcap "...\\Normal.pcapng" --ied TODOS
"""

from __future__ import annotations

import argparse
import re
import struct
from pathlib import Path

GOOSE_ETHERTYPE = 0x88B8
VLAN = (0x8100, 0x88A8, 0x9100)

TAGS = {
    0x83: "BOOLEAN", 0x84: "BIT-STRING", 0x85: "INTEGER", 0x86: "UNSIGNED",
    0x87: "FLOAT", 0x89: "OCTET-STRING", 0x8A: "VISIBLE-STRING",
    0x8C: "BINARY-TIME", 0x91: "UTC-TIME", 0xA1: "ARRAY", 0xA2: "STRUCTURE",
    0xAB: "allData",
}

_IED_RE = re.compile(
    r"\b(UFIED(?:\s?\d{1,3})?|(?:L|T|B|U)?IED\s?\d{1,3})",
    re.IGNORECASE,
)


# ==========================================================================
# BER
# ==========================================================================
def read_len(buf: bytes, i: int):
    if i >= len(buf):
        raise ValueError("longitud truncada")
    b = buf[i]; i += 1
    if b < 0x80:
        return b, i
    n = b & 0x7F
    if n == 0 or n > 4 or i + n > len(buf):
        raise ValueError("longitud BER inválida")
    return int.from_bytes(buf[i:i + n], "big"), i + n


def tlv(buf: bytes):
    i = 0
    while i < len(buf):
        tag = buf[i]; i += 1
        length, i = read_len(buf, i)
        if i + length > len(buf):
            raise ValueError("valor TLV truncado")
        yield tag, buf[i:i + length]
        i += length


def uint(b: bytes) -> int:
    return int.from_bytes(b, "big") if b else 0


def sint(b: bytes) -> int:
    return int.from_bytes(b, "big", signed=True) if b else 0


def flt(b: bytes) -> float:
    if len(b) == 5:
        return struct.unpack(">f", b[1:5])[0]
    if len(b) == 9:
        return struct.unpack(">d", b[1:9])[0]
    if len(b) == 4:
        return struct.unpack(">f", b)[0]
    if len(b) == 8:
        return struct.unpack(">d", b)[0]
    raise ValueError(f"float de {len(b)} bytes")


def describe(tag: int, val: bytes) -> str:
    nombre = TAGS.get(tag, f"tag_0x{tag:02X}")
    try:
        if tag == 0x87:
            return f"{nombre:<14s} = {flt(val):.6f}"
        if tag == 0x85:
            return f"{nombre:<14s} = {sint(val)}"
        if tag == 0x86:
            return f"{nombre:<14s} = {uint(val)}"
        if tag == 0x83:
            return f"{nombre:<14s} = {bool(uint(val))}"
        if tag == 0x84:
            bits = "".join(f"{b:08b}" for b in val[1:])
            return f"{nombre:<14s} = {bits[:24]}  (padding={val[0] if val else 0})"
        if tag == 0x8A:
            return f"{nombre:<14s} = '{val.decode('ascii', 'ignore')}'"
        if tag in (0x91, 0x8C):
            return f"{nombre:<14s} = epoch {uint(val[:4])}  ({val.hex()})"
    except Exception:                      # noqa: BLE001
        pass
    return f"{nombre:<14s} = {val.hex()[:40]}  ({len(val)} bytes)"


def volcar(data: bytes, cont: dict, ruta: str = "", nivel: int = 1):
    for i, (tag, val) in enumerate(tlv(data)):
        etq = f"{ruta}[{i}]"
        if tag in (0xA1, 0xA2, 0xAB):
            print("    " * nivel + f"{etq} {TAGS.get(tag, tag)}:")
            volcar(val, cont, etq, nivel + 1)
        else:
            if tag == 0x87:
                cont["float"].append((etq, flt(val)))
            elif tag in (0x85, 0x86):
                cont["int"].append((etq, sint(val) if tag == 0x85 else uint(val)))
            elif tag == 0x83:
                cont["bool"].append(etq)
            print("    " * nivel + f"{etq} {describe(tag, val)}")


# ==========================================================================
# Ethernet / PDU
# ==========================================================================
def payload_goose(raw: bytes):
    if len(raw) < 14:
        return None
    src = ":".join(f"{x:02x}" for x in raw[6:12])
    off = 12
    et = int.from_bytes(raw[off:off + 2], "big")
    while et in VLAN:
        off += 4
        if off + 2 > len(raw):
            return None
        et = int.from_bytes(raw[off:off + 2], "big")
    if et != GOOSE_ETHERTYPE:
        return None
    return raw[off + 2:], src


def cabecera(payload: bytes):
    if len(payload) < 10:
        return None
    declared = int.from_bytes(payload[2:4], "big")
    if declared < 10 or declared > len(payload):
        return None
    payload = payload[:declared]
    i = 8
    if payload[i] != 0x61:
        return None
    length, j = read_len(payload, i + 1)
    if j + length > len(payload):
        raise ValueError("goosePdu truncado")
    pdu = payload[j:j + length]
    info = {"gocbRef": "", "datSet": "", "goID": "", "stNum": 0, "sqNum": 0,
            "numDatSetEntries": 0, "allData": None}
    for tag, val in tlv(pdu):
        if tag == 0x80:
            info["gocbRef"] = val.decode("ascii", "ignore")
        elif tag == 0x82:
            info["datSet"] = val.decode("ascii", "ignore")
        elif tag == 0x83:
            info["goID"] = val.decode("ascii", "ignore")
        elif tag == 0x85:
            info["stNum"] = uint(val)
        elif tag == 0x86:
            info["sqNum"] = uint(val)
        elif tag == 0x8A:
            info["numDatSetEntries"] = uint(val)
        elif tag == 0xAB:
            info["allData"] = val
    return info


def ied_de(*refs) -> str | None:
    for r in refs:
        if r:
            m = _IED_RE.search(r)
            if m:
                return m.group(1).replace(" ", "").upper()
    return None


# ==========================================================================
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pcap", type=Path, required=True)
    ap.add_argument("--ied", default="LIED10",
                    help="Nombre del IED, o TODOS.")
    ap.add_argument("--por-bloque", type=int, default=1,
                    help="Tramas a volcar por cada gocbRef.")
    ap.add_argument("--max-paquetes", type=int, default=30000)
    args = ap.parse_args()

    if not args.pcap.exists():
        print(f"No existe la captura: {args.pcap}")
        return 1

    import logging
    logging.getLogger("scapy.runtime").setLevel(logging.ERROR)
    try:
        from scapy.all import PcapReader   # type: ignore
    except ImportError:
        print("Falta scapy:  pip install scapy")
        return 1

    todos = args.ied.upper() in ("TODOS", "ALL", "*")
    print(f"Captura: {args.pcap}")
    print(f"IED    : {'todos' if todos else args.ied}\n")

    vistos: dict[str, int] = {}
    resumen: dict[str, dict] = {}

    with PcapReader(str(args.pcap)) as rd:
        for n, pkt in enumerate(rd):
            if n >= args.max_paquetes:
                break
            hit = payload_goose(bytes(pkt))
            if hit is None:
                continue
            payload, src = hit
            try:
                info = cabecera(payload)
            except Exception:              # noqa: BLE001
                continue
            if info is None or info["allData"] is None:
                continue

            ied = ied_de(info["gocbRef"], info["goID"], info["datSet"])
            if not todos and (ied is None or ied.upper() != args.ied.upper()):
                continue

            clave = f"{ied or src} | {info['gocbRef']}"
            vistos[clave] = vistos.get(clave, 0) + 1
            if vistos[clave] > args.por_bloque:
                continue

            print("=" * 78)
            print(f"IED     : {ied or '(no identificado)'}    MAC: {src}")
            print(f"gocbRef : {info['gocbRef']}")
            print(f"datSet  : {info['datSet']}")
            print(f"goID    : {info['goID']}")
            print(f"stNum={info['stNum']}  sqNum={info['sqNum']}  "
                  f"numDatSetEntries={info['numDatSetEntries']}")
            print("-" * 78)
            print("  allData:")
            cont = {"float": [], "int": [], "bool": []}
            try:
                volcar(info["allData"], cont)
            except Exception as e:         # noqa: BLE001
                print(f"    (error al decodificar: {e})")
            print("-" * 78)
            print(f"  FLOATS  ({len(cont['float'])}): "
                  f"{[(p, round(v, 4)) for p, v in cont['float']]}")
            print(f"  ENTEROS ({len(cont['int'])}): {cont['int']}")
            print(f"  BOOLEANOS ({len(cont['bool'])})")
            print()
            resumen[clave] = {k: len(v) for k, v in cont.items()}

    if not resumen:
        print("No se encontró ninguna trama de ese IED. Prueba con --ied TODOS.")
        return 1

    print("=" * 78)
    print("RESUMEN POR BLOQUE DE CONTROL")
    print("=" * 78)
    for k, c in sorted(resumen.items()):
        print(f"  {k}")
        print(f"      floats={c['float']}  enteros={c['int']}  "
              f"booleanos={c['bool']}  tramas vistas={vistos[k]}")
    print("\nBusca arriba el bloque con valores numéricos que parezcan")
    print("corrientes y anota las posiciones (p. ej. [0][1], [0][2], [0][3]).")
    print("Con eso ajustamos la extracción en config.py.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
