"""Helpers for the code-reading eye: walk a source tree, read files safely.

A project can list paths the code eye should skip in a `.trinetraignore` file at its
root (one pattern per line, `#` for comments), like `.gitignore`. Typical uses:
deliberately vulnerable test fixtures, or a security tool's own detection rules.
Ignored paths are always reported, so nothing is hidden silently.
"""
import fnmatch
import os

IGNORE_FILE = ".trinetraignore"

SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules", ".trinetra", "dist", "build", "uploads"}


def load_ignore(root):
    """Return the patterns listed in root/.trinetraignore (empty list if there is none)."""
    path = os.path.join(root or "", IGNORE_FILE)
    if not root or not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8", errors="ignore") as fh:
        lines = [ln.strip() for ln in fh]
    return [ln for ln in lines if ln and not ln.startswith("#")]


def _ignored(relpath, patterns, is_dir=False):
    relpath = relpath.replace(os.sep, "/")
    for pat in patterns:
        pat = pat.lstrip("/")
        if pat.endswith("/"):  # a folder: skip it and everything inside
            folder = pat.rstrip("/")
            if relpath == folder or relpath.startswith(folder + "/"):
                return True
        elif fnmatch.fnmatch(relpath, pat) or (not is_dir and fnmatch.fnmatch(os.path.basename(relpath), pat)):
            return True
    return False


def walk_code(root, exts=(".py",)):
    """Yield (path, text) for every source file under root, skipping junk dirs and ignored paths."""
    if not root or not os.path.isdir(root):
        return
    patterns = load_ignore(root)
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS
                  and not _ignored(os.path.relpath(os.path.join(dp, d), root), patterns, is_dir=True)]
        for fn in fns:
            if fn.endswith(exts):
                p = os.path.join(dp, fn)
                if patterns and _ignored(os.path.relpath(p, root), patterns):
                    continue
                try:
                    with open(p, encoding="utf-8", errors="ignore") as fh:
                        yield p, fh.read()
                except OSError:
                    continue


def rel(root, p):
    try:
        return os.path.relpath(p, root)
    except ValueError:
        return p
