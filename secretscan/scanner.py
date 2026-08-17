"""
Orquesta el escaneo: toma el diff, aplica los patrones y filtra
los hallazgos ya aceptados en la memoria.
"""

from dataclasses import dataclass

from . import memory as memory_module
from .diff_parser import (
    AddedLine,
    get_commit_diff,
    get_staged_diff,
    get_tracked_files,
    parse_added_lines,
    read_file_as_added_lines,
)
from .patterns import scan_line


@dataclass
class Finding:
    fingerprint: str
    file_path: str
    line_number: int
    pattern_name: str
    content: str


def scan_added_lines(added_lines: list[AddedLine], repo_path: str = ".") -> tuple[list[Finding], list[Finding]]:
    """
    Devuelve (hallazgos_nuevos, hallazgos_ya_aceptados) para las líneas dadas.
    """
    mem = memory_module.load_memory(repo_path)
    new_findings = []
    accepted_findings = []

    for line in added_lines:
        matched_patterns = scan_line(line.content)
        for pattern_name in matched_patterns:
            fingerprint = memory_module.make_fingerprint(
                line.file_path, pattern_name, line.content
            )
            finding = Finding(
                fingerprint=fingerprint,
                file_path=line.file_path,
                line_number=line.line_number,
                pattern_name=pattern_name,
                content=line.content.strip(),
            )
            if memory_module.is_accepted(mem, fingerprint):
                accepted_findings.append(finding)
            else:
                new_findings.append(finding)

    return new_findings, accepted_findings


def scan_staged(repo_path: str = ".") -> tuple[list[Finding], list[Finding]]:
    """Escanea lo que está en stage (listo para commit)."""
    diff_text = get_staged_diff(repo_path)
    added_lines = parse_added_lines(diff_text)
    return scan_added_lines(added_lines, repo_path)


def scan_commit(commit_ref: str = "HEAD", repo_path: str = ".") -> tuple[list[Finding], list[Finding]]:
    """Escanea un commit ya realizado (para auditoría puntual, no todo el historial)."""
    diff_text = get_commit_diff(commit_ref, repo_path)
    added_lines = parse_added_lines(diff_text)
    return scan_added_lines(added_lines, repo_path)


def scan_all_project(repo_path: str = ".") -> tuple[list[Finding], list[Finding]]:
    """
    Escanea TODO el estado actual del proyecto (todos los archivos trackeados
    por git), no solo el diff. Pensado para un escaneo inicial 'desde cero'
    cuando se conecta el scanner a un repo que ya tiene código/historia.

    Nota: esto sí lee archivos completos (a diferencia del flujo normal de
    pre-commit), porque es una operación puntual de una sola vez, no algo
    que corre en cada commit.
    """
    files = get_tracked_files(repo_path)
    all_lines: list[AddedLine] = []
    for file_path in files:
        all_lines.extend(read_file_as_added_lines(file_path, repo_path))
    return scan_added_lines(all_lines, repo_path)
