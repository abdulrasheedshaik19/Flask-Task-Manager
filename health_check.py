"""Smoke-check a running Flask Task Manager instance.

Usage: python health_check.py [BASE_URL] [--wait SECONDS]
Exit code 0 when every check passes, 1 otherwise.
"""
import argparse
import sys
import time
import urllib.error
import urllib.request

CHECKS = [
    ("/", "Task Manager"),
    ("/add", 'data-testid="add-task-form"'),
]


def fetch(url, timeout=5):
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return resp.status, resp.read().decode("utf-8", errors="replace")


def check(base_url):
    failures = []
    for path, expected in CHECKS:
        url = base_url + path
        try:
            status, body = fetch(url)
        except (urllib.error.URLError, OSError) as exc:
            failures.append(f"{url}: {exc}")
            continue
        if status != 200:
            failures.append(f"{url}: expected HTTP 200, got {status}")
        elif expected not in body:
            failures.append(f"{url}: response is missing {expected!r}")
        else:
            print(f"OK   {url}")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("base_url", nargs="?", default="http://localhost:5000")
    parser.add_argument("--wait", type=int, default=0, help="keep retrying for this many seconds")
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    deadline = time.time() + args.wait
    while True:
        failures = check(base_url)
        if not failures or time.time() >= deadline:
            break
        time.sleep(1)

    for line in failures:
        print(f"FAIL {line}")
    if failures:
        sys.exit(1)
    print("Health check passed.")


if __name__ == "__main__":
    main()
