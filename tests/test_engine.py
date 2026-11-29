"""Tests for Trinetra's engine. Run with:  python3 -m pytest -q

They check the parts everything else depends on: the plugin loader, scoring,
the code eye on small sample projects, .trinetraignore, and the attack eye
against the bundled ChaiCart demo shop.
"""
import os
import socket
import subprocess
import sys
import time

import pytest

from trinetra.core.astra import Context, Finding
from trinetra.core.fingerprint import fingerprint
from trinetra.core.loader import REQUIRED, load_astras
from trinetra.core.orchestrator import compute_score, run_scan

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAICART = os.path.join(ROOT, "targets", "chaicart", "app.py")


def astra(aid):
    return {a.ID: a for a in load_astras()}[aid]


def write(folder, name, text):
    path = os.path.join(folder, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        fh.write(text)
    return path


# ---------------------------------------------------------------- loader & score
def test_loader_finds_every_astra_with_the_full_interface():
    astras = load_astras()
    assert len(astras) >= 56
    for a in astras:
        assert all(hasattr(a, name) for name in REQUIRED), a.__name__
        assert a.SEVERITY in ("CRITICAL", "HIGH", "MEDIUM", "LOW")


def test_astra_ids_are_unique():
    ids = [a.ID for a in load_astras()]
    assert len(ids) == len(set(ids))


def test_score_starts_at_100_and_never_goes_below_zero():
    assert compute_score([]) == 100
    one_high = [Finding("C01", "x", "HIGH", "CWE-798", "proof", "fix", "code")]
    assert compute_score(one_high) == 82
    many = [Finding("A01", "x", "CRITICAL", "CWE-89", "p", "f")] * 10
    assert compute_score(many) == 0


def test_a_crashing_astra_does_not_crash_the_scan():
    class Broken:
        ID, NAME, SEVERITY, CWE, FIX = "Z99", "broken", "HIGH", "CWE-0", "-"

        @staticmethod
        def run(ctx):
            raise RuntimeError("boom")

    findings, score = run_scan(Context(), [Broken])
    assert findings == [] and score == 100


# ---------------------------------------------------------------- code eye
def test_hardcoded_secret_is_found_with_file_and_line(tmp_path):
    write(str(tmp_path), "app.py", 'x = 1\napp.secret_key = "sk_live_abcdefghijkl"\n')
    proven, evidence = astra("C01").run(Context(source_root=str(tmp_path)))
    assert proven and "app.py:2" in evidence


def test_clean_code_produces_no_findings(tmp_path):
    write(str(tmp_path), "app.py", "import os\nSECRET = os.environ['SECRET_KEY']\nprint('hello')\n")
    code_astras = [a for a in load_astras() if getattr(a, "EYE", "attack") == "code"]
    findings, score = run_scan(Context(source_root=str(tmp_path)), code_astras)
    assert findings == [] and score == 100


def test_c18_ignores_llm_token_counts_but_catches_reset_tokens(tmp_path):
    # regression test for the false positive found on a classmate's project
    write(str(tmp_path), "llm.py", "import random\noutput_tokens = random.randint(120, 320)\n")
    assert astra("C18").run(Context(source_root=str(tmp_path)))[0] is False
    write(str(tmp_path), "auth.py", "import random\nreset_token = random.choice('abcdef')\n")
    assert astra("C18").run(Context(source_root=str(tmp_path)))[0] is True


def test_trinetraignore_skips_listed_paths(tmp_path):
    write(str(tmp_path), "fixtures/demo.py", 'debug=True\n')
    proven, _ = astra("C02").run(Context(source_root=str(tmp_path)))
    assert proven
    write(str(tmp_path), ".trinetraignore", "# demo files\nfixtures/\n")
    proven, _ = astra("C02").run(Context(source_root=str(tmp_path)))
    assert not proven


def test_trinetra_scans_itself_clean():
    code_astras = [a for a in load_astras() if getattr(a, "EYE", "attack") == "code"]
    findings, score = run_scan(Context(source_root=ROOT), code_astras)
    assert score == 100, [f"{f.astra_id}: {f.evidence}" for f in findings]


def test_fingerprint_detects_flask_from_real_imports_only(tmp_path):
    write(str(tmp_path), "README.md", "Built with express and django in mind.\n")
    write(str(tmp_path), "app.py", "from flask import Flask\n")
    profile = fingerprint(str(tmp_path))
    assert "flask" in profile["frameworks"]
    assert "express" not in profile["frameworks"] and "django" not in profile["frameworks"]


# ---------------------------------------------------------------- attack eye (needs ChaiCart)
def _port_open(port):
    try:
        with socket.create_connection(("127.0.0.1", port), 0.3):
            return True
    except OSError:
        return False


@pytest.fixture(scope="module")
def chaicart():
    if _port_open(5001):
        pytest.skip("port 5001 is busy; stop the running ChaiCart first")
    proc = subprocess.Popen([sys.executable, CHAICART], cwd=os.path.dirname(CHAICART),
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        if _port_open(5001):
            break
        time.sleep(0.2)
    yield "http://127.0.0.1:5001"
    proc.terminate()
    proc.wait(timeout=5)


def test_sql_injection_is_proven_on_chaicart(chaicart):
    proven, evidence = astra("A01").run(Context(base_url=chaicart))
    assert proven and "admin" in evidence


def test_attack_eye_proves_all_21_chaicart_bugs(chaicart):
    attack = [a for a in load_astras() if getattr(a, "EYE", "attack") == "attack"]
    findings, _ = run_scan(Context(base_url=chaicart), attack)
    assert len(findings) == len(attack) == 21


# ---------------------------------------------------------------- fix it for me
from trinetra.core import fixer  # noqa: E402


def test_fixer_moves_a_leaked_key_to_the_environment_and_rescan_is_clean(tmp_path):
    write(str(tmp_path), "app.py", 'from flask import Flask\napp = Flask(__name__)\napp.secret_key = "sk_live_abcdefghijkl"  # oops\n')
    assert astra("C01").run(Context(source_root=str(tmp_path)))[0]
    plans = fixer.plan(str(tmp_path))
    fixer.apply(plans)
    text = open(tmp_path / "app.py").read()
    assert 'os.environ["SECRET_KEY"]' in text and "import os" in text
    compile(text, "app.py", "exec")
    assert astra("C01").run(Context(source_root=str(tmp_path)))[0] is False


def test_fixer_fixes_every_problem_on_one_line(tmp_path):
    write(str(tmp_path), "run.py", "app.run(host='0.0.0.0', debug=True)\n")
    fixer.apply(fixer.plan(str(tmp_path)))
    code = [astra("C02"), astra("C19")]
    findings, score = run_scan(Context(source_root=str(tmp_path)), code)
    assert findings == [] and score == 100


def test_fixer_leaves_unclear_cases_alone_and_can_undo(tmp_path):
    write(str(tmp_path), "cfg.py", 'KEYS = {"api_key": "sk_live_abcdefghijkl"}\n')
    assert fixer.plan(str(tmp_path)) == []          # a dict entry needs a human
    write(str(tmp_path), "app.py", "requests.get(url, verify=False)\n")
    plans = fixer.plan(str(tmp_path))
    backup = fixer.apply(plans)
    assert "verify=True" in open(tmp_path / "app.py").read()
    fixer.undo(backup)
    assert "verify=False" in open(tmp_path / "app.py").read()


def test_fixer_never_touches_the_demo_targets():
    assert fixer.is_protected(os.path.join(ROOT, "targets", "chaicart"), ROOT)
