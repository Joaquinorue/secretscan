"""
CLI de secretscan.

Comandos:
  scan            -> escanea lo que está en stage (usado por el pre-commit hook)
  scan-commit REF -> escanea un commit puntual ya hecho (default: HEAD)
  accept FP       -> marca un fingerprint como falso positivo aceptado
  list            -> muestra hallazgos actuales en stage con su fingerprint
"""

import argparse
import sys

from . import memory as memory_module
from . import scanner


RED = "\033[91m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
RESET = "\033[0m"


def _print_findings(findings, accepted_findings):
    if accepted_findings:
        print(f"{YELLOW}⚠ {len(accepted_findings)} hallazgo(s) ya aceptados previamente (ignorados):{RESET}")
        for f in accepted_findings:
            print(f"  - [{f.fingerprint}] {f.file_path}:{f.line_number} ({f.pattern_name})")

    if findings:
        print(f"{RED}✖ {len(findings)} posible(s) secreto(s) detectado(s):{RESET}\n")
        for f in findings:
            print(f"  {RED}{f.file_path}:{f.line_number}{RESET}  [{f.pattern_name}]")
            print(f"    {f.content[:120]}")
            print(f"    fingerprint: {f.fingerprint}")
            print(f"    Si es un falso positivo: python -m secretscan.cli accept {f.fingerprint} "
                  f"\"{f.file_path}\" \"{f.pattern_name}\"\n")
    else:
        print(f"{GREEN}✔ No se detectaron secretos nuevos.{RESET}")


def cmd_scan(args):
    findings, accepted = scanner.scan_staged(repo_path=args.repo)
    _print_findings(findings, accepted)

    mem = memory_module.load_memory(args.repo)
    memory_module.record_scan(mem, len(findings))
    memory_module.save_memory(mem, args.repo)

    if findings:
        print(f"\n{RED}Commit bloqueado.{RESET} Corregí el secreto o acéptalo si es un falso positivo.")
        return 1
    return 0


def cmd_scan_commit(args):
    findings, accepted = scanner.scan_commit(commit_ref=args.ref, repo_path=args.repo)
    _print_findings(findings, accepted)
    return 1 if findings else 0


def cmd_scan_all(args):
    print(f"Escaneando todo el proyecto en '{args.repo}' (puede tardar según el tamaño)...\n")
    findings, accepted = scanner.scan_all_project(repo_path=args.repo)

    if args.init_baseline:
        mem = memory_module.load_memory(args.repo)
        for f in findings:
            memory_module.accept_finding(mem, f.fingerprint, f.file_path, f.pattern_name)
        memory_module.save_memory(mem, args.repo)
        total = len(findings) + len(accepted)
        print(f"{GREEN}✔ Baseline inicial creada: {total} hallazgo(s) marcados como conocidos.{RESET}")
        print("  A partir de ahora, el hook de pre-commit solo te avisará de secretos NUEVOS.")
        print(f"{YELLOW}  Importante: revisá igual estos hallazgos y rotá cualquier secreto real "
              f"que encuentres — marcarlo como 'conocido' no lo hace seguro, solo evita que te "
              f"bloquee futuros commits por algo que ya estaba ahí.{RESET}")
        return 0

    _print_findings(findings, accepted)
    if findings:
        print(f"\n{YELLOW}Sugerencia: si estos son secretos ya existentes en tu historia y querés "
              f"que dejen de bloquear futuros commits, corré:{RESET}")
        print(f"  python -m secretscan.cli --repo {args.repo} scan-all --init-baseline")
    return 1 if findings else 0


def cmd_accept(args):
    mem = memory_module.load_memory(args.repo)
    memory_module.accept_finding(mem, args.fingerprint, args.file, args.pattern)
    memory_module.save_memory(mem, args.repo)
    print(f"{GREEN}✔ Fingerprint {args.fingerprint} marcado como aceptado.{RESET}")
    return 0


def cmd_list(args):
    findings, accepted = scanner.scan_staged(repo_path=args.repo)
    _print_findings(findings, accepted)
    return 0


def main():
    parser = argparse.ArgumentParser(prog="secretscan")
    parser.add_argument("--repo", default=".", help="Ruta al repositorio (default: .)")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_scan = subparsers.add_parser("scan", help="Escanea lo que está en stage")
    p_scan.set_defaults(func=cmd_scan)

    p_scan_commit = subparsers.add_parser("scan-commit", help="Escanea un commit puntual")
    p_scan_commit.add_argument("ref", nargs="?", default="HEAD")
    p_scan_commit.set_defaults(func=cmd_scan_commit)

    p_scan_all = subparsers.add_parser(
        "scan-all", help="Escanea TODO el proyecto (estado actual), no solo el diff"
    )
    p_scan_all.add_argument(
        "--init-baseline",
        action="store_true",
        help="Acepta automáticamente todo lo encontrado como 'conocido', para no bloquear "
        "commits futuros por secretos que ya estaban en el repo",
    )
    p_scan_all.set_defaults(func=cmd_scan_all)

    p_accept = subparsers.add_parser("accept", help="Acepta un hallazgo como falso positivo")
    p_accept.add_argument("fingerprint")
    p_accept.add_argument("file")
    p_accept.add_argument("pattern")
    p_accept.set_defaults(func=cmd_accept)

    p_list = subparsers.add_parser("list", help="Lista hallazgos actuales en stage")
    p_list.set_defaults(func=cmd_list)

    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
