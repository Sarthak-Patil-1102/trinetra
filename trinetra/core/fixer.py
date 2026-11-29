"""Fix it for me: safe, automatic fixes for the simplest code-eye findings.

Only patterns with one clear safe rewrite are fixed automatically:

  C01  hardcoded secret / key            ->  read it from an environment variable
  C02  debug mode switched on            ->  debug only when FLASK_DEBUG=1 is set
  C08  TLS certificate check turned off  ->  turned back on
  C19  server open on every interface    ->  bound to 127.0.0.1 (this machine only)
  C23  insecure cookie / weak key        ->  secure cookie flags, key from environment

Everything else keeps its written "how to fix" guidance, because a wrong
automatic change could break someone's app. A fix is always:
  1. planned and shown as a before/after diff,
  2. applied only when the user says so,
  3. checked: the new file must still compile, or it is not written,
  4. reversible: the original text is kept so it can be undone.
"""
import os
import re

from trinetra.core.sast import rel, walk_code

FIXABLE = {"C01", "C02", "C08", "C19", "C23"}

_SECRET_NAMES = r"secret_key|SECRET_KEY|api_key|API_KEY|aws_secret|AWS_SECRET|token|TOKEN|password|PASSWORD"
# name = "value"   or   app.config["SECRET_KEY"] = "value"
_SECRET_ASSIGN = re.compile(
    r"^(?P<left>.*?\b(?P<name>" + _SECRET_NAMES + r")(?:[\"']\])?\s*=\s*)"
    r"(?P<q>[\"'])(?P<val>[^\"']{6,})(?P=q)(?P<rest>.*)$"
)
_DEBUG = re.compile(r"debug\s*=\s*True")
_VERIFY = re.compile(r"verify\s*=\s*False")
_BIND_ALL = re.compile(r"""host\s*=\s*(['"])0\.0\.0\.0\1""")
_COOKIE = re.compile(r"(SESSION_COOKIE_(?:SECURE|HTTPONLY)\s*=\s*)False")
_WEAK_KEY = re.compile(r"""^(?P<left>.*SECRET_KEY(?:["']\])?\s*=\s*)(["'])(dev|secret|changeme|test|)\2(?P<rest>.*)$""")


def _env_name(name):
    return {"secret_key": "SECRET_KEY", "token": "API_TOKEN", "password": "APP_PASSWORD",
            "aws_secret": "AWS_SECRET_ACCESS_KEY"}.get(name.lower(), name.upper())


def _fix_line(line):
    """Return (astra_id, new_line, needs_import_os) for the first safe fix, or None."""
    m = _WEAK_KEY.match(line)
    if m:
        return "C23", f'{m.group("left")}os.environ["SECRET_KEY"]{m.group("rest")}', True
    m = _SECRET_ASSIGN.match(line)
    if m:
        rest = m.group("rest")
        if "#" in rest:  # drop the old comment; it often describes the leaked value
            rest = rest[: rest.index("#")].rstrip()
        env = _env_name(m.group("name"))
        return "C01", f'{m.group("left")}os.environ["{env}"]{rest}  # moved to an environment variable by Trinetra', True
    if _DEBUG.search(line):
        return "C02", _DEBUG.sub('debug=os.environ.get("FLASK_DEBUG") == "1"', line), True
    if _VERIFY.search(line):
        return "C08", _VERIFY.sub("verify=True", line), False
    if _BIND_ALL.search(line):
        return "C19", _BIND_ALL.sub(lambda mm: f"host={mm.group(1)}127.0.0.1{mm.group(1)}", line), False
    if _COOKIE.search(line):
        return "C23", _COOKIE.sub(r"\1True", line), False
    return None


def _has_import_os(text):
    return re.search(r"^\s*import os\b|^\s*import .*\bos\b|^\s*from os\b", text, re.M) is not None


def _add_import_os(lines):
    """Insert 'import os' just before the first top-level import (or at the top)."""
    for i, ln in enumerate(lines):
        if ln.startswith(("import ", "from ")):
            return lines[:i] + ["import os"] + lines[i:]
    start = 0
    while start < len(lines) and (lines[start].startswith("#!") or "coding" in lines[start][:25]):
        start += 1
    return lines[:start] + ["import os"] + lines[start:]


def plan(source_root):
    """Find every safe fix under source_root. Returns a list of file plans:
    {"file", "path", "changes": [{"line", "astra", "before", "after"}], "new_text", "old_text"}."""
    plans = []
    for path, text in walk_code(source_root):
        lines = text.splitlines()
        changes, needs_os = [], False
        new_lines = list(lines)
        for i, ln in enumerate(lines):
            after, ids = ln, []
            for _ in range(6):  # one line can hold several problems (e.g. open host and debug mode)
                fixed = _fix_line(after)
                if not fixed or fixed[1] == after:
                    break
                ids.append(fixed[0])
                after = fixed[1]
                needs_os = needs_os or fixed[2]
            if not ids:
                continue
            new_lines[i] = after
            changes.append({"line": i + 1, "astra": "+".join(dict.fromkeys(ids)), "before": ln.strip(), "after": after.strip()})
        if not changes:
            continue
        if needs_os and not _has_import_os(text):
            new_lines = _add_import_os(new_lines)
        new_text = "\n".join(new_lines) + ("\n" if text.endswith("\n") else "")
        try:
            compile(new_text, path, "exec")  # never write a file that no longer runs
        except SyntaxError:
            continue
        plans.append({"file": rel(source_root, path), "path": path, "changes": changes,
                      "new_text": new_text, "old_text": text})
    return plans


def apply(plans):
    """Write the planned files. Returns {path: old_text} so the change can be undone."""
    backup = {}
    for p in plans:
        with open(p["path"], encoding="utf-8") as fh:
            current = fh.read()
        if current != p["old_text"]:
            continue  # the file changed since we planned; leave it alone
        with open(p["path"], "w", encoding="utf-8") as fh:
            fh.write(p["new_text"])
        backup[p["path"]] = p["old_text"]
    return backup


def undo(backup):
    for path, text in backup.items():
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    return len(backup)


def summary(plans):
    return sum(len(p["changes"]) for p in plans), sorted({a for p in plans for c in p["changes"] for a in c["astra"].split("+")})


def is_protected(source_root, repo_root):
    """The bundled demo targets stay broken on purpose."""
    targets = os.path.join(repo_root, "targets")
    return os.path.abspath(source_root).startswith(os.path.abspath(targets))
