"""Run every project script, several at a time. Exit code 1 when one of them fails."""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build(script):
    r = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, cwd=ROOT)
    return script.name, r.returncode, (r.stdout + r.stderr).strip()


if __name__ == "__main__":
    scripts = sorted((ROOT / "projects").glob("p*.py"))
    with ThreadPoolExecutor(min(6, os.cpu_count() or 1)) as pool:
        results = list(pool.map(build, scripts))
    for name, code, text in results:
        print("ok  " if code == 0 else "FAIL", name)
        if code:
            print(text[-1500:])
    sys.exit(any(code for _, code, _ in results))
