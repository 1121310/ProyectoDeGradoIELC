"""Utilidades de integridad, procedencia y rutas seguras del proyecto."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


_RUN_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,119}\Z")


def sha256_file(path: Path) -> str:
    """SHA-256 completo de un archivo, leído por bloques."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def fingerprint_json(value) -> str:
    """Hash estable de una estructura serializable como JSON."""
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False,
                     separators=(",", ":"), default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def manifest_fingerprint(path: Path) -> str:
    """Hash del contenido del manifiesto procesado."""
    return sha256_file(path)


def code_fingerprint(root: Path, names: list[str] | None = None) -> str:
    """Hash estable de los módulos que determinan un experimento."""
    if names is None:
        names = sorted(p.name for p in root.glob("*.py"))
    h = hashlib.sha256()
    for name in sorted(names):
        path = root / name
        if not path.is_file():
            continue
        h.update(name.encode("utf-8"))
        h.update(b"\0")
        h.update(path.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


def experiment_signature(payload: dict) -> str:
    """Identificador corto, estable y legible para una configuración."""
    return fingerprint_json(payload)[:16]


def safe_run_id(run_id: str) -> str:
    """Valida que un identificador no pueda escapar del directorio de salida."""
    if not _RUN_ID_RE.fullmatch(run_id or ""):
        raise ValueError(
            "run-id inválido: usa 1-120 caracteres alfanuméricos, '.', '_' o '-'"
        )
    return run_id


def safe_output_dir(base: Path, run_id: str) -> Path:
    """Construye un subdirectorio validado dentro de ``base``."""
    rid = safe_run_id(run_id)
    base_resolved = base.resolve()
    out = (base_resolved / rid).resolve()
    if out.parent != base_resolved:
        raise ValueError(f"run-id fuera del directorio permitido: {run_id}")
    return out
