"""
Memoria persistente del scanner: guarda qué hallazgos ya fueron revisados
y aceptados como falsos positivos, para no volver a alertar sobre ellos.

Se guarda como JSON dentro de .secretscan/memory.json en la raíz del repo.
"""

import hashlib
import json
import os
from datetime import datetime, timezone

MEMORY_DIR = ".secretscan"
MEMORY_FILE = "memory.json"


def _memory_path(repo_path: str = ".") -> str:
    return os.path.join(repo_path, MEMORY_DIR, MEMORY_FILE)


def make_fingerprint(file_path: str, pattern_name: str, content: str) -> str:
    """
    Genera un identificador estable para un hallazgo, INDEPENDIENTE del número
    de línea (así si el archivo se edita más arriba, seguimos reconociendo
    el mismo hallazgo ya aceptado).
    """
    raw = f"{file_path}|{pattern_name}|{content.strip()}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def load_memory(repo_path: str = ".") -> dict:
    path = _memory_path(repo_path)
    if not os.path.exists(path):
        return {"accepted_findings": {}, "history": []}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_memory(memory: dict, repo_path: str = ".") -> None:
    directory = os.path.join(repo_path, MEMORY_DIR)
    os.makedirs(directory, exist_ok=True)
    with open(_memory_path(repo_path), "w", encoding="utf-8") as f:
        json.dump(memory, f, indent=2, ensure_ascii=False)


def is_accepted(memory: dict, fingerprint: str) -> bool:
    return fingerprint in memory.get("accepted_findings", {})


def accept_finding(memory: dict, fingerprint: str, file_path: str, pattern_name: str) -> None:
    memory.setdefault("accepted_findings", {})[fingerprint] = {
        "file": file_path,
        "pattern": pattern_name,
        "accepted_at": datetime.now(timezone.utc).isoformat(),
    }


def record_scan(memory: dict, findings_count: int) -> None:
    memory.setdefault("history", []).append(
        {
            "scanned_at": datetime.now(timezone.utc).isoformat(),
            "new_findings": findings_count,
        }
    )
    # No dejamos crecer el historial indefinidamente
    memory["history"] = memory["history"][-100:]
