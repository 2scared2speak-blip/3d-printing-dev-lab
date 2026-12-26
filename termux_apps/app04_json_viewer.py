"""App 4 - Explore JSON: from a file, a web address or a pipe.

    python app04_json_viewer.py data.json
    python app04_json_viewer.py data.json --path result.status.extruder
    curl -s http://IP:4408/printer/info | python app04_json_viewer.py -
"""
import argparse
import json
import sys
import urllib.request


def pick(data, path):
    """Follow a path such as jobs.0.filename."""
    for part in filter(None, path.split(".")):
        data = data[int(part)] if isinstance(data, list) else data[part]
    return data


def tree(data, depth=3, indent=0):
    pad = "  " * indent
    if isinstance(data, (dict, list)) and data:
        items = list(data.items()) if isinstance(data, dict) else list(enumerate(data))
        for key, value in items[:40]:
            if isinstance(value, (dict, list)) and value:
                size = f"{len(value)} {'keys' if isinstance(value, dict) else 'items'}"
                yield f"{pad}{key}  ({size})"
                if indent + 1 < depth:
                    yield from tree(value, depth, indent + 1)
            else:
                yield f"{pad}{key} = {json.dumps(value)[:80]}"
        if len(items) > 40:
            yield f"{pad}... {len(items) - 40} more"
    else:
        yield pad + json.dumps(data)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source")
    ap.add_argument("--path", default="")
    ap.add_argument("--depth", type=int, default=3)
    a = ap.parse_args()
    try:
        if a.source == "-":
            text = sys.stdin.read()
        elif a.source.startswith(("http://", "https://")):
            with urllib.request.urlopen(a.source, timeout=8) as r:
                text = r.read().decode()
        else:
            with open(a.source, encoding="utf-8") as f:
                text = f.read()
        print("\n".join(tree(pick(json.loads(text), a.path), a.depth)))
    except json.JSONDecodeError as e:
        raise SystemExit(f"Not valid JSON: {e}") from None
    except (KeyError, IndexError, ValueError, TypeError) as e:
        raise SystemExit(f"Path not found: {e}") from None
    except OSError as e:
        raise SystemExit(f"Cannot read it: {e}") from None


if __name__ == "__main__":
    main()
