"""Talking to the canvas server, which runs in Docker (docker-compose.yml)."""

import json
import subprocess
import time
import urllib.error
import urllib.request

from . import APP, DEFAULT_PORT

URL = f"http://localhost:{DEFAULT_PORT}"


class ServerError(RuntimeError):
    pass


def url(path=""):
    return URL + path


def call(path, body=None, timeout=10):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url(path), data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise ServerError(json.loads(e.read() or b"{}").get("error") or f"server answered {e.code}") from None
    except (urllib.error.URLError, ConnectionError, TimeoutError):
        raise ServerError("the canvas server is not running") from None


def health():
    try:
        return call("/health", timeout=1)
    except ServerError:
        return None


def compose(*args):
    subprocess.run(["docker", "compose", "--project-directory", str(APP), *args], check=True)


def ensure_running():
    """Start the server's container if it is not up. Returns True if it was started now."""
    if health():
        return False
    compose("up", "-d")
    for _ in range(120):  # the first start pulls the Python image
        time.sleep(0.5)
        if health():
            return True
    raise ServerError("the canvas container did not answer; see: docker compose --project-directory app logs")
