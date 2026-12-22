import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
APP_FILES = ["app.py", "forms.py", "models.py", "routes.py", "init_db.py"]


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def live_server(tmp_path_factory):
    """Run a throwaway copy of the app with its own SQLite file on a free port."""
    workdir = tmp_path_factory.mktemp("app")
    for name in APP_FILES:
        shutil.copy(ROOT / name, workdir / name)
    shutil.copytree(ROOT / "templates", workdir / "templates")

    env = {**os.environ, "SECRET_KEY": "e2e-test-key"}
    subprocess.run([sys.executable, "init_db.py"], cwd=workdir, env=env, check=True)

    port = _free_port()
    proc = subprocess.Popen(
        [sys.executable, "-c", f"from app import app; app.run(host='127.0.0.1', port={port})"],
        cwd=workdir,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    url = f"http://127.0.0.1:{port}"
    deadline = time.time() + 30
    while time.time() < deadline:
        try:
            urllib.request.urlopen(url, timeout=1)
            break
        except Exception:
            if proc.poll() is not None:
                raise RuntimeError("Flask test server exited during startup")
            time.sleep(0.3)
    else:
        proc.terminate()
        raise RuntimeError("Flask test server did not start in time")

    yield url

    proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()


@pytest.fixture(scope="session")
def base_url(live_server):
    return live_server
