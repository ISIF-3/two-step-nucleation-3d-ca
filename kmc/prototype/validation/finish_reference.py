"""Compute or reuse the 15 conditional endpoints, then let reproduce.sh audit all runs."""
from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    for tag in ("iso423", "iso473", "iso523", "iso573", "iso588"):
        subprocess.run([sys.executable, "simulation.py", tag, "64"], cwd=root, check=True)
