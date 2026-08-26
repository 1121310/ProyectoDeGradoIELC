"""
goose_lib.py — Decodificación de GOOSE IEC 61850 y utilidades comunes.

No tiene CLI; lo usan inventory.py, parse_goose.py y diagnostics.py.

Contenido:
  * norm()                 normalización de nombres (carpetas, columnas)
  * extract_goose()        filtro Ethernet: devuelve el payload GOOSE o None
  * decode_goose_pdu()     decodificador BER del goosePdu
  * iter_pcap()            recorre un PCAP contando TOTAL / GOOSE / NO-GOOSE
  * ied_from_reference()   deduce el IED a partir de gocbRef / goID / datSet
"""

from __future__ import annotations

import re
import struct
from pathlib import Path

import config as C

# ==========================================================================
# Nombres
# ==========================================================================

_NORM_RE = re.compile(r"[\s_\-\.\(\)\[\]/\\]+")


def norm(s) -> str:
    """'No_Variable Loading' -> 'novariableloading'; 'goose.stNum' -> 'goosestnum'."""
    return _NORM_RE.sub("", str(s)).lower()


# Tokens válidos del dataset: LIED10, TIED13, BIED20, UIED1 y UFIED.
# UFIED puede no llevar número; el resto sí debe llevarlo para evitar convertir
# la palabra genérica "IED" en una identidad válida. Sin \b final porque las
# referencias aparecen concatenadas, p. ej. "LIED10CTRL/LLN0$GO$gcb".
_IED_RE = re.compile(
    r"\b(UFIED(?:\s?\d{1,3})?|(?:L|T|B|U)?IED\s?\d{1,3})",
    re.IGNORECASE,
)


def ied_from_reference(*refs: str, mac: str | None = None,
                       mac_map: dict | None = None) -> str | None:
    """
    Extrae el nombre del IED de gocbRef/goID/datSet.

    Si no aparece y se proporciona `mac_map` (MAC origen -> nombre de IED),
    se usa como respaldo. Devuelve None si no hay forma de identificarlo:
    el llamador debe reportarlo, no inventarlo.
    """
    for r in refs:
        if not r:
            continue
        m = _IED_RE.search(r)
        if m:
            return m.group(1).replace(" ", "").upper()
    if mac_map and mac:
        return mac_map.get(mac.lower())
    return None


def mac_str(b: bytes) -> str:
    return ":".join(f"{x:02x}" for x in b)


# ==========================================================================
# Capa Ethernet
# ==========================================================================

def extract_goose(raw: bytes):
    """
    Devuelve (payload_goose, src_mac, dst_mac) si la trama es GOOSE
    (EtherType 0x88B8, saltando etiquetas VLAN). Si no, devuelve None.

    Esto es el ÚNICO filtro de protocolo: TCP/UDP/ARP/ICMP y cualquier otro
    tráfico Ethernet quedan descartados porque su EtherType no es 0x88B8.
    """
    if len(raw) < 14:
        return None
    dst, src = raw[0:6], raw[6:12]
    off = 12
    ethertype = int.from_bytes(raw[off:off + 2], "big")
    while ethertype in C.VLAN_ETHERTYPES:
        off += 4
        if off + 2 > len(raw):
            return None
        ethertype = int.from_bytes(raw[off:off + 2], "big")
    if ethertype != C.GOOSE_ETHERTYPE:
        return None
    return raw[off + 2:], mac_str(src), mac_str(dst)


# ==========================================================================
# BER / goosePdu
# ==========================================================================

class GooseDecodeError(Exception):
    pass


def _read_len(buf: bytes, i: int):
    if i >= len(buf):
        raise GooseDecodeError("longitud truncada")
    b = buf[i]
    i += 1
    if b < 0x80:
        return b, i
    n = b & 0x7F
    if n == 0 or n > 4 or i + n > len(buf):
        raise GooseDecodeError("longitud indefinida o truncada")
    return int.from_bytes(buf[i:i + n], "big"), i + n


def _tlv(buf: bytes):
    i = 0
    while i < len(buf):
        tag = buf[i]
        i += 1
        length, i = _read_len(buf, i)
        if i + length > len(buf):
            raise GooseDecodeError("valor truncado")
        yield tag, buf[i:i + length]
        i += length


def _uint(b: bytes) -> int:
    return int.from_bytes(b, "big", signed=False) if b else 0


def _int(b: bytes) -> int:
    """BER INTEGER (tag 0x85): complemento a dos, CON signo."""
    return int.from_bytes(b, "big", signed=True) if b else 0


def _float(b: bytes) -> float:
    """FloatingPoint IEC 61850: 1er byte = nº de bits de exponente."""
    if len(b) == 5 and b[0] == 8:
        return struct.unpack(">f", b[1:5])[0]
    if len(b) == 9 and b[0] == 11:
        return struct.unpack(">d", b[1:9])[0]
    if len(b) == 4:
        return struct.unpack(">f", b)[0]
    if len(b) == 8:
        return struct.unpack(">d", b)[0]
    raise GooseDecodeError(f"float de {len(b)} bytes")


def _walk(data: bytes, floats: list, ints: list, bools: list, depth: int = 0):
    if depth > 12:
        return
    for tag, val in _tlv(data):
        if tag in (0xA2, 0xAB, 0xA1):          # structure / array
            _walk(val, floats, ints, bools, depth + 1)
        elif tag == 0x87:                      # floating-point
            try:
                floats.append(_float(val))
            except (GooseDecodeError, struct.error):
                pass
        elif tag == 0x85:                      # integer (con signo)
            ints.append(_int(val))
        elif tag == 0x86:                      # unsigned
            ints.append(_uint(val))
        elif tag == 0x83:                      # boolean
            bools.append(bool(_uint(val)))
        # 0x84 bit-string, 0x8A visible-string, 0x91 utc-time: ignorados


def decode_goose_pdu(payload: bytes) -> dict | None:
    """
    Decodifica el payload posterior al EtherType 0x88B8.

    Cabecera: APPID(2) Length(2) Reserved1(2) Reserved2(2), luego goosePdu
    (tag 0x61). Devuelve None si no es un PDU GOOSE válido.
    """
    if len(payload) < 10:
        return None
    declared = int.from_bytes(payload[2:4], "big")
    if declared < 10 or declared > len(payload):
        return None
    # IEC 61850-8-1: después de la cabecera fija de 8 bytes comienza goosePdu.
    payload = payload[:declared]
    i = 8
    if payload[i] != 0x61:
        return None
    try:
        length, j = _read_len(payload, i + 1)
        if j + length > len(payload):
            raise GooseDecodeError("goosePdu truncado")
        pdu = payload[j:j + length]
        res = {"gocbRef": "", "datSet": "", "goID": "", "t": None,
               "stNum": 0, "sqNum": 0, "confRev": 0, "numDatSetEntries": 0,
               "floats": [], "ints": [], "bools": []}
        for tag, val in _tlv(pdu):
            if tag == 0x80:
                res["gocbRef"] = val.decode("ascii", "ignore")
            elif tag == 0x82:
                res["datSet"] = val.decode("ascii", "ignore")
            elif tag == 0x83:
                res["goID"] = val.decode("ascii", "ignore")
            elif tag == 0x84 and len(val) >= 4:
                res["t"] = _uint(val[:4]) + _uint(val[4:7]) / 2 ** 24
            elif tag == 0x85:
                res["stNum"] = _int(val)
            elif tag == 0x86:
                res["sqNum"] = _uint(val)
            elif tag == 0x88:
                res["confRev"] = _uint(val)
            elif tag == 0x8A:
                res["numDatSetEntries"] = _uint(val)
            elif tag == 0xAB:
                _walk(val, res["floats"], res["ints"], res["bools"])
        return res
    except (GooseDecodeError, struct.error, IndexError, UnicodeDecodeError):
        return None


# ==========================================================================
# Recorrido de PCAP
# ==========================================================================

def iter_pcap(path: Path):
    """
    Itera sobre TODAS las tramas de un PCAP/PCAPNG.

    Devuelve (n_total, n_goose, n_no_goose) al final vía el atributo
    `.counts` del generador no es posible; por eso se devuelven tuplas:
        ("pkt", t_epoch, registro_goose)    para cada trama GOOSE
    y el llamador cuenta. Para contar el total se emite también
        ("skip", t_epoch, None)             para cada trama no GOOSE.
    """
    try:
        import logging

        logging.getLogger("scapy.runtime").setLevel(logging.ERROR)
        # Se importa scapy.all (no scapy.utils) para que queden registrados los
        # link-layer types y no se emitan avisos "unknown LL type".
        from scapy.all import PcapReader        # type: ignore
    except ImportError as e:
        raise SystemExit(
            "Se requiere scapy para leer capturas.  pip install scapy"
        ) from e

    with PcapReader(str(path)) as rd:
        for pkt in rd:
            t = float(getattr(pkt, "time", 0.0))
            raw = bytes(pkt)
            hit = extract_goose(raw)
            if hit is None:
                yield ("skip", t, None)
                continue
            payload, src, dst = hit
            rec = decode_goose_pdu(payload)
            if rec is None:
                # Es GOOSE por EtherType pero el PDU no decodifica.
                yield ("bad", t, {"src_mac": src, "dst_mac": dst})
                continue
            rec["src_mac"] = src
            rec["dst_mac"] = dst
            yield ("pkt", t, rec)


def read_pcap_records(path: Path) -> tuple[list[dict], dict]:
    """
    Devuelve (registros_goose, contadores).

    contadores = {total, goose, no_goose, goose_no_decodificable}
    Cada registro conserva t_epoch, src_mac, gocbRef, stNum, sqNum, floats...
    """
    registros = []
    c = {"total": 0, "goose": 0, "no_goose": 0, "goose_malformado": 0}
    for kind, t, rec in iter_pcap(path):
        c["total"] += 1
        if kind == "skip":
            c["no_goose"] += 1
        elif kind == "bad":
            c["goose"] += 1
            c["goose_malformado"] += 1
        else:
            c["goose"] += 1
            rec["t_epoch"] = t
            registros.append(rec)
    return registros, c
