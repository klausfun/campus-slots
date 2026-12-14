"""Run the same tests locally and in CI."""

import subprocess
import sys


def run(*args):
    subprocess.run([sys.executable, "-m", "coverage", *args], check=True)


run("run", "--source=domain", "-m", "pytest", "-q", "test_domain.py")
run("report", "--fail-under=90", "domain.py")
run("run", "-m", "pytest", "-q")
run("report")
run("xml")
