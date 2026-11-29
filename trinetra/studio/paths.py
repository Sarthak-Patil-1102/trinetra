"""Where Studio keeps its working files (all inside the repo's .trinetra/ folder, which git ignores)."""
import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STATE_DIR = os.path.join(REPO_ROOT, ".trinetra", "studio")
CLONES_DIR = os.path.join(STATE_DIR, "repos")        # GitHub repos cloned for scanning
WALL_DEMO_DIR = os.path.join(STATE_DIR, "wall_demo")  # throwaway git repo for the wall demo
CHAICART = os.path.join(REPO_ROOT, "targets", "chaicart", "app.py")
CHAICART_DIR = os.path.dirname(CHAICART)
ASTRAS_DIR = os.path.join(REPO_ROOT, "trinetra", "astras")
