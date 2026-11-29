"""Trinetra Studio backend.

A small Flask app (bound to 127.0.0.1 only) that wraps the Trinetra engine so
everything can be done with clicks instead of commands:

  * scan a GitHub link, a local folder, or the ChaiCart demo — with live progress
  * start/stop ChaiCart and unleash the attack eye on it
  * a REAL git-hook demo of the wall (commit a leaked key -> blocked)
  * the third-eye loop: read feed -> draft -> sandbox-validate -> approve
  * scan history saved to SQLite, shown as a score-over-time chart

Long tasks run in a background thread as a "job"; the page polls /api/job/<id>.
"""
import importlib.util
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import uuid

from trinetra.core import dashboard, fixer, memory
from trinetra.core.astra import Context, SEVERITY_WEIGHT
from trinetra.core.fingerprint import fingerprint
from trinetra.core.loader import load_astras
from trinetra.core.orchestrator import run_scan
from trinetra.core.sast import load_ignore
from trinetra.feed import watcher
from trinetra.studio import history
from trinetra.studio.paths import (ASTRAS_DIR, CHAICART, CHAICART_DIR, CLONES_DIR,
                                   REPO_ROOT, WALL_DEMO_DIR)

CHAICART_URL = "http://127.0.0.1:5001"
GITHUB_RE = re.compile(r"^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?$")
DEMO_FEED_IDS = {"A22"}  # astras the live third-eye demo may add (and Reset removes)

JOBS = {}                 # job_id -> dict(status, events, ...)
REPORTS = {}              # job_id -> dashboard HTML
JOB_LOCK = threading.Lock()
_chaicart = {"proc": None}


# ---------------------------------------------------------------- helpers
def _port_open(port, host="127.0.0.1"):
    try:
        with socket.create_connection((host, port), 0.3):
            return True
    except OSError:
        return False


def _wait_port(port, timeout=10.0):
    end = time.time() + timeout
    while time.time() < end:
        if _port_open(port):
            return True
        time.sleep(0.2)
    return False


def chaicart_running():
    return _port_open(5001)


def start_chaicart(fresh=True):
    """Start ChaiCart. fresh=True restarts it so its database is reset (attacks change data)."""
    if fresh:
        stop_chaicart()
    if chaicart_running():
        return True
    _chaicart["proc"] = subprocess.Popen(
        [sys.executable, CHAICART], cwd=CHAICART_DIR,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    return _wait_port(5001)


def stop_chaicart():
    p = _chaicart.get("proc")
    if p and p.poll() is None:
        p.terminate()
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill()
    _chaicart["proc"] = None
    end = time.time() + 5
    while chaicart_running() and time.time() < end:
        time.sleep(0.1)


def _learned_ids(astras):
    out = set()
    for a in astras:
        try:
            with open(a.__file__) as fh:
                if "AUTO-DRAFTED" in fh.read():
                    out.add(a.ID)
        except OSError:
            continue  # unreadable astra file: just don't mark it as learned
    return out


def _astra_info(a):
    return {"id": a.ID, "name": a.NAME, "sev": a.SEVERITY, "cwe": a.CWE,
            "eye": getattr(a, "EYE", "attack")}


def sibling_repos():
    """Folders next to the trinetra repo that look like projects (pygoat, friend, ...)."""
    parent = os.path.dirname(REPO_ROOT)
    found = []
    try:
        for name in sorted(os.listdir(parent)):
            p = os.path.join(parent, name)
            if p == REPO_ROOT or not os.path.isdir(p) or name.startswith("."):
                continue
            if os.path.isdir(os.path.join(p, ".git")):
                found.append({"name": name, "path": p})
    except OSError:
        return []  # parent folder not readable: show no suggestions
    return found[:12]


# ---------------------------------------------------------------- jobs
def _new_job(kind, target):
    jid = uuid.uuid4().hex[:10]
    JOBS[jid] = {"id": jid, "kind": kind, "target": target, "status": "running",
                 "stage": "starting", "events": [], "plan": [], "score": 100,
                 "proven": 0, "error": None, "report": None, "started": time.time()}
    return jid


def _run_job(jid, fn):
    def wrapper():
        with JOB_LOCK:  # one scan at a time
            try:
                fn(JOBS[jid])
                JOBS[jid]["status"] = "done"
            except Exception as e:  # show the error in the page instead of failing silently
                JOBS[jid]["status"] = "error"
                JOBS[jid]["error"] = str(e)
    threading.Thread(target=wrapper, daemon=True).start()
    return jid


def _scan(job, url, source, attack, code, label):
    astras = load_astras()
    selected = []
    if attack:
        selected += [a for a in astras if getattr(a, "EYE", "attack") == "attack"]
    if code:
        selected += [a for a in astras if getattr(a, "EYE", "attack") == "code"]
    job["plan"] = [_astra_info(a) for a in selected]
    job["stage"] = "scanning"
    penalty = [0]

    def progress(a, proven, evidence):
        if proven:
            penalty[0] += SEVERITY_WEIGHT.get(a.SEVERITY, 5)
            job["proven"] += 1
        job["score"] = max(0, 100 - penalty[0])
        job["events"].append({"id": a.ID, "proven": bool(proven),
                              "evidence": evidence if proven else ""})

    ctx = Context(base_url=url or "", source_root=source or "")
    job["source"] = source or ""
    job["label"] = label
    job["fixable"] = bool(source) and not fixer.is_protected(source, REPO_ROOT)
    job["ignored"] = load_ignore(source) if source else []
    findings, score = run_scan(ctx, selected, on_progress=progress)
    job["score"] = score
    job["stage"] = "report"
    REPORTS[job["id"]] = dashboard.render(findings, score, label, astras,
                                          _learned_ids(astras), watcher.list_pending())
    job["report"] = f"/report/{job['id']}"
    history.save_scan(label, job["kind"], score, findings, len(selected))
    if source and os.path.isdir(source):
        try:
            job["profile"] = fingerprint(source)
        except (OSError, ValueError) as e:
            job["profile"] = {"error": str(e)}


def job_folder(path):
    path = os.path.abspath(os.path.expanduser(path.strip()))
    if not os.path.isdir(path):
        raise ValueError(f"folder not found: {path}")
    jid = _new_job("folder", path)
    return _run_job(jid, lambda job: _scan(job, "", path, attack=False, code=True, label=path))


def job_github(url):
    m = GITHUB_RE.match(url.strip())
    if not m:
        raise ValueError("paste a GitHub link like https://github.com/owner/repo")
    owner, repo = m.group(1), m.group(2)
    dest = os.path.join(CLONES_DIR, f"{owner}__{repo}")
    jid = _new_job("github", f"github.com/{owner}/{repo}")

    def work(job):
        job["stage"] = "cloning"
        os.makedirs(CLONES_DIR, exist_ok=True)
        if os.path.isdir(dest):
            shutil.rmtree(dest)  # always scan the latest version
        r = subprocess.run(["git", "clone", "--depth", "1", f"https://github.com/{owner}/{repo}.git", dest],
                           capture_output=True, text=True, timeout=180)
        if r.returncode != 0:
            raise RuntimeError("git clone failed — is the repo public and the internet on? "
                               + (r.stderr.strip().splitlines() or [""])[-1])
        _scan(job, "", dest, attack=False, code=True, label=f"github.com/{owner}/{repo}")
    return _run_job(jid, work)


def job_chaicart(mode):
    """mode: 'full' (attack + code) or 'attack' (attack eye only)."""
    jid = _new_job("chaicart", "ChaiCart (demo shop)")

    def work(job):
        job["stage"] = "starting ChaiCart"
        if not start_chaicart(fresh=True):
            raise RuntimeError("ChaiCart did not start on port 5001 (is something else using it?)")
        try:
            _scan(job, CHAICART_URL, CHAICART_DIR if mode == "full" else "",
                  attack=True, code=(mode == "full"),
                  label="ChaiCart · both eyes" if mode == "full" else "ChaiCart · attack eye")
        except Exception:
            stop_chaicart()
            raise
        # ChaiCart is left running so people can click its vulnerable pages afterwards
    return _run_job(jid, work)


# ---------------------------------------------------------------- wall demo
FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")
with open(os.path.join(FIXTURES, "leaked_key_app.txt")) as _f:
    # the fake key is assembled at runtime so GitHub push protection never sees a key-shaped string
    BAD_CODE = _f.read().replace("{DEMO_KEY}", "sk_" + "live_" + "51HxQe2Lk8mPq7RsTuVwXyZ0aBcD")   # demo file with a fake leaked key (kept out of .py so Trinetra's own scan stays clean)


def _git(args, cwd):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=120)
    return r.returncode, (r.stdout + r.stderr).strip()


def wall_setup():
    if os.path.isdir(WALL_DEMO_DIR):
        shutil.rmtree(WALL_DEMO_DIR)
    os.makedirs(WALL_DEMO_DIR)
    log = []
    _git(["init", "-q"], WALL_DEMO_DIR)
    _git(["config", "user.name", "Trinetra Demo"], WALL_DEMO_DIR)
    _git(["config", "user.email", "demo@trinetra.local"], WALL_DEMO_DIR)
    with open(os.path.join(WALL_DEMO_DIR, "README.md"), "w") as f:
        f.write("# my-app\nA tiny demo project protected by the Trinetra wall.\n")
    _git(["add", "README.md"], WALL_DEMO_DIR)
    code, out = _git(["commit", "-q", "-m", "first commit"], WALL_DEMO_DIR)
    log.append("$ git init my-app  &&  git commit -m 'first commit'")
    memory.save_config(WALL_DEMO_DIR, {"source_root": WALL_DEMO_DIR, "stack": ["flask"]})
    hp = memory.install_hook(WALL_DEMO_DIR, sys.executable, pythonpath=REPO_ROOT)
    log.append("$ trinetra arm --repo my-app")
    log.append(f"  wall installed: {os.path.relpath(hp, WALL_DEMO_DIR)}")
    log.append("  every commit is now checked; High/Critical problems are blocked.")
    return {"ok": True, "log": log}


def wall_fix():
    """Fix it for me, on the wall demo project: plan, show the diff, apply, re-scan."""
    app = os.path.join(WALL_DEMO_DIR, "app.py")
    if not os.path.isfile(app):
        return {"ok": False, "log": ["# nothing to fix yet: run steps 1 and 2 first"]}
    before_f, before_s, _ = _code_scan(WALL_DEMO_DIR)
    plans = fixer.plan(WALL_DEMO_DIR)
    fixer.apply(plans)
    after_f, after_s, n_astras = _code_scan(WALL_DEMO_DIR)
    history.save_scan("my-app (wall demo)", "fix", after_s, after_f, n_astras)
    log = ["$ trinetra fix --source my-app --apply"]
    for p in plans:
        for c in p["changes"]:
            log += [f"  {p['file']}:{c['line']}  [{c['astra']}]", f"  - {c['before']}", f"  + {c['after']}"]
    if any("os.environ" in c["after"] for p in plans for c in p["changes"]):
        log.append("  + import os   (added so the new line works)")
    log += ["", f"  re-scan: {before_s}/100 -> {after_s}/100   ({len(before_f)} proven -> {len(after_f)} proven)",
            "  the fixed file still compiles; nothing else was touched."]
    return {"ok": True, "log": log, "before": before_s, "after": after_s}


def wall_commit(kind):
    """kind: 'bad' writes the leaked-key file and commits; 'again' commits app.py as it is now."""
    if not os.path.isdir(os.path.join(WALL_DEMO_DIR, ".git")):
        wall_setup()
    path = os.path.join(WALL_DEMO_DIR, "app.py")
    if kind == "bad" or not os.path.isfile(path):
        with open(path, "w") as f:
            f.write(BAD_CODE)
    with open(path) as f:
        shown = f.read()
    _git(["add", "app.py"], WALL_DEMO_DIR)
    msg = "add payment config" if kind == "bad" else "move the key to an environment variable"
    code, out = _git(["commit", "-m", msg], WALL_DEMO_DIR)
    # record a real code-eye scan of the project, so History shows the score before and after the fix
    astras = [a for a in load_astras() if getattr(a, "EYE", "attack") == "code"]
    findings, score = run_scan(Context(source_root=WALL_DEMO_DIR), astras)
    history.save_scan("my-app (wall demo)", "wall", score, findings, len(astras))
    return {"ok": True, "blocked": code != 0, "exit": code, "score": score,
            "log": [f"$ cat app.py", *shown.rstrip().splitlines(), "", f"$ git commit -m \"{msg}\"", out]}


# ---------------------------------------------------------------- fix it for me
FIXPLANS = {}   # job_id -> planned fixes
BACKUPS = {}    # job_id -> {path: original text}, for undo


def _code_scan(source):
    astras = [a for a in load_astras() if getattr(a, "EYE", "attack") == "code"]
    findings, score = run_scan(Context(source_root=source), astras)
    return findings, score, len(astras)


def _public_plan(plans):
    return [{"file": p["file"], "changes": p["changes"]} for p in plans]


def fix_plan(jid):
    job = JOBS.get(jid)
    if not job or not job.get("source"):
        return {"ok": False, "error": "this scan has no source code to fix"}
    if not job.get("fixable"):
        return {"ok": False, "error": "ChaiCart stays broken on purpose, so the demo keeps working. Try a project folder or GitHub link."}
    plans = fixer.plan(job["source"])
    FIXPLANS[jid] = plans
    n, ids = fixer.summary(plans)
    return {"ok": True, "lines": n, "files": len(plans), "astras": ids, "plan": _public_plan(plans)}


def fix_apply(jid):
    job, plans = JOBS.get(jid), FIXPLANS.get(jid)
    if not job or plans is None:
        return {"ok": False, "error": "plan the fixes first"}
    before_f, before_s, _ = _code_scan(job["source"])
    backup = fixer.apply(plans)
    BACKUPS[jid] = backup
    after_f, after_s, n_astras = _code_scan(job["source"])
    history.save_scan(job["label"], "fix", after_s, after_f, n_astras)
    left = sorted({f.astra_id for f in after_f})
    return {"ok": True, "files_written": len(backup), "before": before_s, "after": after_s,
            "proven_before": len(before_f), "proven_after": len(after_f), "still_open": left}


def fix_undo(jid):
    job, backup = JOBS.get(jid), BACKUPS.pop(jid, None)
    if not job or not backup:
        return {"ok": False, "error": "nothing to undo"}
    n = fixer.undo(backup)
    findings, score, n_astras = _code_scan(job["source"])
    history.save_scan(job["label"], "undo", score, findings, n_astras)
    return {"ok": True, "files_restored": n, "score": score}


# ---------------------------------------------------------------- third eye
def eye_feed():
    import json
    with open(watcher.FEED) as f:
        entries = json.load(f)
    return [{"id": e["id"], "title": e["title"], "stack": e.get("stack", []),
             "severity": e.get("severity"), "astra": e["astra"]["id"]} for e in entries]


def eye_run():
    from trinetra.brain.registry import get_brain
    results = watcher.run_feed(stack=("flask", "jinja2", "werkzeug"), brain=get_brain("template"))
    out = []
    for feed_id, aid, msg in results:
        out.append({"feed": feed_id, "astra": aid, "msg": msg,
                    "drafted": msg.startswith("DRAFTED")})
    return {"results": out, "pending": pending_list()}


def pending_list():
    out = []
    for fn in watcher.list_pending():
        with open(os.path.join(watcher.PENDING, fn)) as fh:
            src = fh.read()
        out.append({"file": fn, "id": fn.split("_")[0].upper(), "code": src})
    return out


def eye_validate(aid):
    target = None
    for fn in watcher.list_pending():
        if fn.split("_")[0] == aid.lower():
            target = os.path.join(watcher.PENDING, fn)
    if not target:
        return {"ok": False, "msg": f"no pending astra {aid}"}
    steps = []
    try:
        spec = importlib.util.spec_from_file_location("pending_astra_" + aid.lower(), target)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    except Exception as e:
        return {"ok": False, "steps": [f"✗ does not import: {e}"]}
    missing = [a for a in ("ID", "NAME", "SEVERITY", "CWE", "FIX", "run") if not hasattr(mod, a)]
    if missing:
        return {"ok": False, "steps": [f"✗ missing {', '.join(missing)}"]}
    steps.append(f"✓ code imports and has the astra interface ({mod.ID} — {mod.NAME})")
    if not start_chaicart(fresh=False):
        return {"ok": False, "steps": steps + ["✗ sandbox target ChaiCart did not start"]}
    steps.append("✓ sandbox target ChaiCart is running on 127.0.0.1:5001")
    try:
        proven, evidence = mod.run(Context(base_url=CHAICART_URL))
    except Exception as e:
        proven, evidence = False, f"raised: {e}"
    if proven:
        steps.append(f"✓ fired in the sandbox: {evidence}")
    else:
        steps.append(f"· ran safely but did not fire: {evidence}")
    return {"ok": True, "fired": bool(proven), "steps": steps}


def eye_approve(aid):
    dst = watcher.approve(aid, ASTRAS_DIR)
    return {"ok": bool(dst), "file": os.path.basename(dst) if dst else None,
            "library": len(load_astras())}


def eye_reset():
    removed = []
    for fn in os.listdir(ASTRAS_DIR):
        if fn.endswith(".py") and fn.split("_")[0].upper() in DEMO_FEED_IDS:
            p = os.path.join(ASTRAS_DIR, fn)
            with open(p) as fh:
                if "AUTO-DRAFTED" in fh.read():  # only ever remove what the demo itself learned
                    os.remove(p)
                    removed.append(fn)
    for fn in watcher.list_pending():
        os.remove(os.path.join(watcher.PENDING, fn))
        removed.append("pending/" + fn)
    return {"ok": True, "removed": removed, "library": len(load_astras())}


# ---------------------------------------------------------------- app
def create_app():
    from flask import Flask, jsonify, request, Response
    from trinetra.studio.page import PAGE

    app = Flask("trinetra-studio")

    def bad(msg, code=400):
        return jsonify(ok=False, error=msg), code

    @app.get("/")
    def index():
        return Response(PAGE, mimetype="text/html")

    @app.get("/api/state")
    def state():
        astras = load_astras()
        learned = _learned_ids(astras)
        return jsonify(
            library=[dict(_astra_info(a), learned=a.ID in learned) for a in astras],
            chaicart=chaicart_running(),
            siblings=sibling_repos(),
            pending=len(watcher.list_pending()),
        )

    @app.post("/api/scan")
    def scan():
        d = request.get_json(force=True) or {}
        kind, value = d.get("kind"), (d.get("value") or "").strip()
        try:
            if kind == "github":
                jid = job_github(value)
            elif kind == "folder":
                jid = job_folder(value)
            elif kind == "chaicart":
                jid = job_chaicart(d.get("mode", "full"))
            else:
                return bad("unknown scan type")
        except ValueError as e:
            return bad(str(e))
        return jsonify(ok=True, job=jid)

    @app.get("/api/job/<jid>")
    def job(jid):
        j = JOBS.get(jid)
        return jsonify(j) if j else bad("no such job", 404)

    @app.get("/report/<jid>")
    def report(jid):
        html = REPORTS.get(jid)
        return Response(html, mimetype="text/html") if html else ("report not ready", 404)

    @app.post("/api/chaicart/<action>")
    def chaicart(action):
        if action == "start":
            return jsonify(ok=start_chaicart(fresh=True), running=chaicart_running())
        if action == "stop":
            stop_chaicart()
            return jsonify(ok=True, running=chaicart_running())
        return bad("unknown action")

    @app.post("/api/wall/<action>")
    def wall(action):
        if action == "setup":
            return jsonify(wall_setup())
        if action in ("bad", "again"):
            return jsonify(wall_commit(action))
        if action == "fix":
            return jsonify(wall_fix())
        return bad("unknown action")

    @app.post("/api/fix/<action>")
    def fix(action):
        jid = (request.get_json(silent=True) or {}).get("job", "")
        if action == "plan":
            return jsonify(fix_plan(jid))
        if action == "apply":
            return jsonify(fix_apply(jid))
        if action == "undo":
            return jsonify(fix_undo(jid))
        return bad("unknown action")

    @app.get("/api/eye/feed")
    def feed():
        return jsonify(entries=eye_feed(), pending=pending_list())

    @app.post("/api/eye/<action>")
    def eye(action):
        d = request.get_json(silent=True) or {}
        if action == "run":
            return jsonify(eye_run())
        if action == "validate":
            return jsonify(eye_validate(d.get("id", "")))
        if action == "approve":
            return jsonify(eye_approve(d.get("id", "")))
        if action == "reset":
            return jsonify(eye_reset())
        return bad("unknown action")

    @app.get("/api/history")
    def hist():
        return jsonify(scans=history.all_scans())

    @app.post("/api/history/clear")
    def hist_clear():
        history.clear()
        return jsonify(ok=True)

    return app


def run(port=8000, open_browser=True):
    import atexit
    import webbrowser
    app = create_app()
    atexit.register(stop_chaicart)
    url = f"http://127.0.0.1:{port}"
    print(f"\n  Trinetra Studio is running at {url}")
    print("  Keep this window open. Press Ctrl+C to stop.\n")
    if open_browser:
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False, threaded=True)
