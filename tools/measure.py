"""Measure the original MVP and the current checkout using isolated databases."""

import ast
import gc
import importlib.util
import sqlite3
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from unittest.mock import patch

from radon.complexity import cc_visit
from radon.raw import analyze

MVP = "d220d84d9df57bf24e49eb2b75354ebe1b47d34b"
SLOT = dict(
    day="2026-12-17", room="А-101", start="09:00", end="10:00", title="Практика"
)
URL = "/api/bookings"


def metrics(files):
    complexity, sloc, mixed = [], 0, []
    for file in files:
        source = file.read_text(encoding="utf-8")
        sloc += analyze(source).sloc
        complexity.extend(b.complexity for b in cc_visit(source) if b.letter == "F")
        for fn in ast.parse(source).body:
            if isinstance(fn, ast.FunctionDef):
                names = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)}
                if "sqlite3" in names and names & {
                    "request",
                    "jsonify",
                    "render_template",
                }:
                    mixed.append(fn.name)
    print(
        "SLOC",
        sloc,
        "functions",
        len(complexity),
        "CC max",
        max(complexity),
        "mean",
        round(sum(complexity) / len(complexity), 2),
        "HTTP+SQLite",
        mixed,
    )
    return sloc


def race(app, baseline):
    barrier = Barrier(2)
    connect = sqlite3.connect

    def traced_connect(*args, **kwargs):
        db = connect(*args, **kwargs)

        # В MVP синхронизируем потоки после обеих проверок свободного места.
        def before_insert(statement):
            if statement.startswith("INSERT"):
                barrier.wait(timeout=10)

        if baseline:
            db.set_trace_callback(before_insert)
        return db

    def send(_):
        with app.test_client() as client:
            if not baseline:
                barrier.wait(timeout=10)
            return client.post(URL, json=SLOT).status_code

    with (
        patch.object(sqlite3, "connect", traced_connect),
        ThreadPoolExecutor(2) as pool,
    ):
        codes = sorted(pool.map(send, range(2)))
    assert not barrier.broken
    count = len(app.test_client().get(URL, query_string={"day": SLOT["day"]}).json)
    print("parallel", codes, "stored", count)
    return codes != [201, 409] or count != 1


def probes(app, directory, baseline):
    app.logger.disabled = True
    app.config.update(
        PROPAGATE_EXCEPTIONS=False, DATABASE=str(directory / "parallel.db")
    )
    failures = int(race(app, baseline))
    for i, changes in enumerate(
        [{"day": "2026-02-30"}, {"start": "09:15"}, {"title": "x" * 81}, {"title": 3}]
    ):
        app.config["DATABASE"] = str(directory / f"check{i}.db")
        result = app.test_client().post(URL, json=SLOT | changes)
        print(i + 1, list(changes)[0], result.status_code)
        failures += int(result.status_code != 400)
    return failures


def compare(baseline):
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        if baseline:
            source = subprocess.check_output(["git", "show", f"{MVP}:app.py"])
            files = [directory / "app.py"]
            files[0].write_bytes(source)
        else:
            files = [Path(name + ".py") for name in ("app", "domain", "storage")]
        spec = importlib.util.spec_from_file_location("measured", files[0])
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        sloc = metrics(files)
        failures = probes(module.app, directory, baseline)
        # MVP leaves connections in reference cycles. Release Windows file handles.
        gc.collect()
        print("failed", failures, "per KLOC", round(failures * 1000 / sloc, 2))


if __name__ == "__main__":
    for baseline in (True, False):
        print("MVP" if baseline else "Current")
        compare(baseline)
