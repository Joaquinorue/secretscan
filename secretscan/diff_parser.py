"""
Obtiene y parsea el diff de git para extraer SOLO las líneas añadidas
(nunca el archivo completo, para no gastar tokens/tiempo de más).
"""

import os
import subprocess
from dataclasses import dataclass


@dataclass
class AddedLine:
    file_path: str
    line_number: int
    content: str


def get_staged_diff(repo_path: str = ".") -> str:
    """Devuelve el diff crudo de lo que está en stage (git add) listo para commitear."""
    result = subprocess.run(
        ["git", "diff", "--cached", "--unified=0", "--no-color"],
        cwd=repo_path,
        capture_output=True,
        text=True,
    )
    return result.stdout


def get_commit_diff(commit_ref: str = "HEAD", repo_path: str = ".") -> str:
    """Devuelve el diff introducido por un commit ya hecho (para auditar historial puntual)."""
    result = subprocess.run(
        ["git", "show", commit_ref, "--unified=0", "--no-color", "--format="],
        cwd=repo_path,
        capture_output=True,
        text=True,
    )
    return result.stdout


# Límite de tamaño por archivo para el escaneo completo del proyecto.
# Evita perder tiempo/memoria en archivos gigantes (logs, dumps, binarios grandes).
MAX_FILE_SIZE_BYTES = 2 * 1024 * 1024  # 2 MB

# Rutas que nunca tiene sentido escanear
DEFAULT_EXCLUDED_PREFIXES = (".secretscan/",)


def get_tracked_files(repo_path: str = ".") -> list[str]:
    """
    Lista todos los archivos que git ya conoce (trackeados), respetando
    .gitignore. Es la base para el escaneo 'desde 0' de un proyecto completo.
    """
    result = subprocess.run(
        ["git", "ls-files"],
        cwd=repo_path,
        capture_output=True,
        text=True,
    )
    files = [f for f in result.stdout.splitlines() if f.strip()]
    return [f for f in files if not f.startswith(DEFAULT_EXCLUDED_PREFIXES)]


def read_file_as_added_lines(file_path: str, repo_path: str = ".") -> list[AddedLine]:
    """
    Lee un archivo completo del working tree y lo devuelve como si todas
    sus líneas fueran 'añadidas' (mismo formato que usa el resto del scanner),
    con el número de línea real dentro del archivo.

    Se salta archivos binarios y archivos que superan MAX_FILE_SIZE_BYTES,
    para no perder tiempo escaneando cosas que no son código/config.
    """
    full_path = os.path.join(repo_path, file_path)

    try:
        if os.path.getsize(full_path) > MAX_FILE_SIZE_BYTES:
            return []
    except OSError:
        return []

    try:
        with open(full_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except (UnicodeDecodeError, OSError):
        # Binario o ilegible como texto: no tiene sentido aplicarle regex de texto
        return []

    return [
        AddedLine(file_path=file_path, line_number=i + 1, content=line.rstrip("\n"))
        for i, line in enumerate(lines)
    ]


def parse_added_lines(diff_text: str) -> list[AddedLine]:
    """
    Parsea un diff unificado y devuelve solo las líneas agregadas (+),
    con su archivo y número de línea real dentro del archivo nuevo.
    """
    added_lines = []
    current_file = None
    current_line_number = None

    for raw_line in diff_text.splitlines():
        if raw_line.startswith("+++ "):
            # +++ b/path/to/file.py
            path = raw_line[4:]
            current_file = path[2:] if path.startswith("b/") else path
            continue

        if raw_line.startswith("@@"):
            # @@ -a,b +c,d @@  -> nos interesa el "c" (línea inicial en el archivo nuevo)
            try:
                new_range = raw_line.split("+")[1].split(" ")[0]
                current_line_number = int(new_range.split(",")[0])
            except (IndexError, ValueError):
                current_line_number = None
            continue

        if raw_line.startswith("+++") or raw_line.startswith("---"):
            continue

        if raw_line.startswith("+"):
            if current_file is not None and current_line_number is not None:
                added_lines.append(
                    AddedLine(
                        file_path=current_file,
                        line_number=current_line_number,
                        content=raw_line[1:],
                    )
                )
                current_line_number += 1
        elif raw_line.startswith("-"):
            # línea eliminada: no avanza el contador del archivo nuevo
            continue
        else:
            if current_line_number is not None:
                current_line_number += 1

    return added_lines
