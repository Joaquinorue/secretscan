import sys
import os
import shutil
import subprocess
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from secretscan import scanner


def _run(cmd, cwd):
    subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=True)


def setup_function():
    global repo_dir
    repo_dir = tempfile.mkdtemp()
    _run(["git", "init", "-q"], repo_dir)
    _run(["git", "config", "user.email", "t@t.com"], repo_dir)
    _run(["git", "config", "user.name", "T"], repo_dir)

    # Archivo "legacy" con un secreto, ya commiteado previamente (sin pasar por el hook)
    with open(os.path.join(repo_dir, "legacy_config.py"), "w") as f:
        f.write('API_KEY = "AKIAIOSFODNN7EXAMPLE"\n')
    with open(os.path.join(repo_dir, "clean.py"), "w") as f:
        f.write("def add(a, b):\n    return a + b\n")

    _run(["git", "add", "."], repo_dir)
    _run(["git", "commit", "-m", "initial"], repo_dir)


def teardown_function():
    shutil.rmtree(repo_dir, ignore_errors=True)


def test_scan_all_finds_secret_in_existing_tracked_file():
    findings, accepted = scanner.scan_all_project(repo_path=repo_dir)
    files_with_findings = {f.file_path for f in findings}
    assert "legacy_config.py" in files_with_findings


def test_scan_all_ignores_clean_files():
    findings, accepted = scanner.scan_all_project(repo_path=repo_dir)
    files_with_findings = {f.file_path for f in findings}
    assert "clean.py" not in files_with_findings


def test_scan_all_respects_previously_accepted_baseline():
    from secretscan import memory as memory_module

    # Primera pasada: se encuentra el secreto
    findings, _ = scanner.scan_all_project(repo_path=repo_dir)
    assert len(findings) >= 1

    # Lo aceptamos (simulando --init-baseline)
    mem = memory_module.load_memory(repo_dir)
    for f in findings:
        memory_module.accept_finding(mem, f.fingerprint, f.file_path, f.pattern_name)
    memory_module.save_memory(mem, repo_dir)

    # Segunda pasada: ya no debería aparecer como hallazgo NUEVO
    findings_after, accepted_after = scanner.scan_all_project(repo_path=repo_dir)
    assert len(findings_after) == 0
    assert len(accepted_after) >= 1
