"""Rebuild 4 - A simple AI coding assistant: it proposes, you review, tests decide.

    export LLM_URL=http://127.0.0.1:11434/v1       (Ollama on this device or your PC)
    export LLM_MODEL=qwen2.5-coder:3b
    python rebuild/mini_assistant.py lab3d/check.py "add a docstring to every function"

The steps are the same as in the large tools: read, propose, show the difference, ask,
write, test, and restore the old file when the tests fail. A key, if your service needs one,
comes from the LLM_KEY environment variable and is never stored.
"""
import argparse
import difflib
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

RULES = ("You edit one source file. Reply with the complete new file inside a single ``` block "
         "and nothing else. Keep everything the request does not mention exactly as it is.")


def ask_model(messages):
    """Works with any service that offers the OpenAI-style /chat/completions address."""
    headers = {"Content-Type": "application/json"}
    if os.environ.get("LLM_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["LLM_KEY"]
    body = {"model": os.environ.get("LLM_MODEL", "qwen2.5-coder:3b"), "messages": messages,
            "temperature": 0.1}
    url = os.environ.get("LLM_URL", "http://127.0.0.1:11434/v1").rstrip("/") + "/chat/completions"
    request = urllib.request.Request(url, json.dumps(body).encode(), headers)
    try:
        with urllib.request.urlopen(request, timeout=600) as r:
            return json.load(r)["choices"][0]["message"]["content"]
    except (urllib.error.URLError, OSError) as e:
        raise SystemExit(f"No answer from {url}: {e}") from None


def extract(reply):
    found = re.findall(r"```[^\n]*\n(.*?)```", reply, re.S)
    if len(found) != 1:
        raise ValueError(f"expected one code block, got {len(found)}")
    return found[0]


def edit(path, request, model=ask_model, confirm=input, test=None):
    """Return 'unchanged', 'refused', 'kept' or 'restored'."""
    old = path.read_text(encoding="utf-8")
    new = extract(model([{"role": "system", "content": RULES},
                         {"role": "user", "content": f"File {path.name}:\n```\n{old}```\n\n{request}"}]))
    diff = list(difflib.unified_diff(old.splitlines(), new.splitlines(), "before", "after", lineterm=""))
    if not diff:
        return "unchanged"
    print("\n".join(diff))
    removed = sum(line.startswith("-") for line in diff) - 1
    if removed > len(old.splitlines()) / 2:
        print("WARNING: more than half of the file would disappear.")
    if confirm("Write this change? Type yes: ").strip().lower() != "yes":
        return "refused"
    path.write_text(new, encoding="utf-8")
    if subprocess.run(test or [sys.executable, "-m", "pytest", "-q"]).returncode:
        path.write_text(old, encoding="utf-8")
        return "restored"
    return "kept"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    ap.add_argument("request")
    a = ap.parse_args()
    try:
        print("Result:", edit(a.file, a.request))
    except ValueError as e:
        raise SystemExit(f"The model's answer was not usable: {e}") from None
