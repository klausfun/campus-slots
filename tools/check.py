"""Run the same tests locally and in CI."""

import subprocess
import sys
from pathlib import Path


def run(*args):
    subprocess.run([sys.executable, "-m", "coverage", *args], check=True)


run("run", "-m", "pytest", "-q")
run("report")
if Path("domain.py").exists():
    run("report", "domain.py", "--fail-under=90")
run("xml")
