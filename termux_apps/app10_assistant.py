"""App 10 - A personal assistant that can only run tasks you have approved in advance.

    python app10_assistant.py list            what it can do
    python app10_assistant.py run backup      shows the exact command, asks, runs, logs
Tasks live in tasks.json as fixed argument lists. Nothing you type becomes a command.
"""
import argparse
import json
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKS, LOG = HERE / "tasks.json", Path.home() / "assistant.log"


def load(path=TASKS):
    tasks = json.loads(path.read_text(encoding="utf-8"))
    for name, t in tasks.items():
        if not (isinstance(t.get("run"), list) and t["run"] and
                all(isinstance(x, str) for x in t["run"])):
            raise ValueError(f"task {name}: 'run' must be a list of words")
    return tasks


def run(task, ask=input, log=LOG):
    print("Will run:", " ".join(task["run"]))
    if task.get("ask", True) and ask("Type yes to go ahead: ").strip().lower() != "yes":
        print("Skipped.")
        return None
    try:
        done = subprocess.run(task["run"], cwd=HERE.parent, timeout=task.get("timeout", 120),
                              stdin=subprocess.DEVNULL)         # no shell, so no surprises
        code = done.returncode
    except FileNotFoundError:
        code = "program not installed"
    except subprocess.TimeoutExpired:
        code = "stopped, took too long"
    with open(log, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%F %T')}  {' '.join(task['run'])}  -> {code}\n")
    print("Finished" if code == 0 else f"Problem: {code}")
    return code


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["list", "run"])
    ap.add_argument("task", nargs="?")
    a = ap.parse_args()
    tasks = load()
    if a.action == "list" or a.task not in tasks:
        for name, t in tasks.items():
            print(f"{name:<12}{t['about']}")
    else:
        run(tasks[a.task])
