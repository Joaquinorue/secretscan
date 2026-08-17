import sys
import os
import shutil
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from secretscan import memory as memory_module


def setup_function():
    global tmp_dir
    tmp_dir = tempfile.mkdtemp()


def teardown_function():
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_fingerprint_is_stable_for_same_input():
    fp1 = memory_module.make_fingerprint("a.py", "AWS Access Key ID", "KEY=123")
    fp2 = memory_module.make_fingerprint("a.py", "AWS Access Key ID", "KEY=123")
    assert fp1 == fp2


def test_fingerprint_differs_for_different_content():
    fp1 = memory_module.make_fingerprint("a.py", "AWS Access Key ID", "KEY=123")
    fp2 = memory_module.make_fingerprint("a.py", "AWS Access Key ID", "KEY=456")
    assert fp1 != fp2


def test_load_memory_returns_empty_structure_if_missing():
    mem = memory_module.load_memory(tmp_dir)
    assert mem == {"accepted_findings": {}, "history": []}


def test_accept_finding_persists_across_save_and_load():
    mem = memory_module.load_memory(tmp_dir)
    fp = memory_module.make_fingerprint("a.py", "Generic Password", "pw=123")
    memory_module.accept_finding(mem, fp, "a.py", "Generic Password")
    memory_module.save_memory(mem, tmp_dir)

    reloaded = memory_module.load_memory(tmp_dir)
    assert memory_module.is_accepted(reloaded, fp)


def test_is_accepted_false_for_unknown_fingerprint():
    mem = memory_module.load_memory(tmp_dir)
    assert not memory_module.is_accepted(mem, "unknown123")
